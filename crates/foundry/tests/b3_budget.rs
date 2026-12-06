//! Serial product-store and broker-frame observations on private fixture data.
#![cfg(all(feature = "product-pack-pins", feature = "p2-test-support", unix))]
#[path = "support/b3/mod.rs"]
mod cuts;
#[path = "../src/isolation/paid_exchange.rs"]
mod paid_exchange;
#[allow(dead_code)]
#[path = "support/b2_w1.rs"]
mod support;
use chrono::{Duration, Utc};
use foundry_exec::{Attempt, AttemptLedger, Epoch, ExecutionIntent, Generation, OrderId, RunId};
use foundry_ledger::{
    ProductCapability, ProductConfig, ProductDelivery, ProductError, ProductPollCursor,
    ProductStore, ProductWorkClaim, ScopeMutation,
    product::{
        b3::OperatorRecord,
        code_change::{ModelGrant, ProducerAttemptLedger},
    },
};
use foundry_watch::model_proxy::{ModelProxy, ProxyRequest};
use rusqlite::{Connection, OpenFlags, params};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::time::Instant;
use std::{
    fs,
    io::Write,
    os::unix::fs::PermissionsExt,
    path::{Path, PathBuf},
    process::{Command, Stdio},
    sync::{Arc, Barrier},
};
use support::RuntimeFixture;
include!("support/w2_fixture.rs");
include!("support/b3/http_fixture.rs");

const ORDER: &str = "fixture-order";
const RUN: &str = "w3-0000000000000000000000000000000000000000000000000000000000000001";
struct Case {
    f: Fixture,
    grant: ModelGrant,
    image: String,
    terms: OperatorRecord,
    claim: ProductWorkClaim,
    ledger: ProducerAttemptLedger,
}
impl Case {
    fn new(raw: i64, grant_cap: i64, input: u32, output: u32, slots: u32) -> Self {
        Self::priced(raw, grant_cap, input, output, slots, 1, 10)
    }
    fn priced(
        raw: i64,
        grant_cap: i64,
        input: u32,
        output: u32,
        slots: u32,
        input_price: u32,
        grant_minutes: i64,
    ) -> Self {
        let c = Self::reserved(
            raw,
            grant_cap,
            input,
            output,
            slots,
            input_price,
            grant_minutes,
        );
        c.ledger
            .consume(&OrderId(ORDER.into()), Attempt(1), RunId(1))
            .unwrap();
        c
    }
    fn reserved(
        raw: i64,
        grant_cap: i64,
        input: u32,
        output: u32,
        slots: u32,
        input_price: u32,
        grant_minutes: i64,
    ) -> Self {
        let mut f = Fixture::with_runtime(RuntimeFixture::new_b3(), None);
        f.f.root.arm_failure_preservation();
        f.paid = true;
        f.approved(ORDER);
        let image = format!("sha256:{}", "e".repeat(64));
        let grant = ModelGrant {
            grant_id: "fixture-grant".into(),
            provider: "fixture".into(),
            model: "fixture-model".into(),
            origin: "https://fixture.invalid".into(),
            disclosure: "admitted-task-checkout-and-tool-results".into(),
            expires_at: Utc::now() + Duration::minutes(grant_minutes),
            max_calls: slots,
            max_cost_microusd: grant_cap,
            max_input_tokens: input,
            max_output_tokens: output,
            input_microusd_per_token: input_price,
            output_microusd_per_token: 2,
        };
        let terms = OperatorRecord {
            installation_id: f.f.config.installation_id.clone(),
            database_id: f.f.config.database_id.clone(),
            order_id: ORDER.into(),
            lifecycle: 1,
            operator_ceiling_microusd: raw,
            max_attempts: 1,
        };
        let mut store = f.f.store();
        let r = store.code_change_for_producer(&f.f.service, ORDER).unwrap();
        assert!(
            store
                .reserve_model_producer(&f.f.service, &f.f.owner_session, &r, &image, RUN, &grant)
                .is_err()
        );
        assert!(store.provision_b3_order("invalid", &terms).is_err());
        for bad in [
            OperatorRecord {
                operator_ceiling_microusd: -1,
                ..terms.clone()
            },
            OperatorRecord {
                max_attempts: 0,
                ..terms.clone()
            },
            OperatorRecord {
                database_id: "other".into(),
                ..terms.clone()
            },
        ] {
            assert!(store.provision_b3_order(&f.f.owner_session, &bad).is_err());
        }
        store
            .provision_b3_order(&f.f.owner_session, &terms)
            .unwrap();
        if input_price != 1 {
            let bad = ModelGrant {
                max_input_tokens: u32::MAX,
                input_microusd_per_token: u32::MAX,
                max_output_tokens: u32::MAX,
                output_microusd_per_token: u32::MAX,
                ..grant.clone()
            };
            assert!(
                store
                    .reserve_model_producer(&f.f.service, &f.f.owner_session, &r, &image, RUN, &bad)
                    .is_err()
            );
            assert_eq!(reader(&f.f.db_path).query_row(
                "SELECT (SELECT count(*) FROM product_model_grants_v2) + (SELECT count(*) FROM product_exec_budget_v1)
                + (SELECT count(*) FROM product_exec_runs_v1) + (SELECT count(*) FROM product_exec_stops_v1)",
                [], |r| r.get::<_,i64>(0)).unwrap(), 0);
        }
        let claim = store
            .reserve_model_producer(&f.f.service, &f.f.owner_session, &r, &image, RUN, &grant)
            .unwrap();
        let ledger = producer_ledger(&f, &store, &claim, RUN);
        assert!(
            store
                .reserve_model_attempt(
                    &f.f.service,
                    &claim,
                    RUN,
                    "authorized-producer",
                    &image,
                    &grant,
                    "no-run"
                )
                .is_err()
        );
        println!("fixture evidence {}", f.f.root.0.display());
        Self {
            f,
            grant,
            image,
            terms,
            claim,
            ledger,
        }
    }
    fn store(&self) -> ProductStore {
        self.f.f.store()
    }
    fn reserve(&self, key: &str) -> Result<String, ProductError> {
        self.store().reserve_model_attempt(
            &self.f.f.service,
            &self.claim,
            RUN,
            "authorized-producer",
            &self.image,
            &self.grant,
            key,
        )
    }
    fn settle(&self, key: &str, a: &str, cost: i64) -> Result<(), ProductError> {
        self.store()
            .settle_model_exchange(&self.grant.grant_id, RUN, key, a, cost)
    }
    fn exposure(&self) -> (i64, i64, i64, i64) {
        reader(&self.f.f.db_path).query_row("SELECT count(*),coalesce(sum(actual),0),coalesce(sum(CASE WHEN actual IS NULL THEN reserved ELSE 0 END),0),coalesce(sum(delivered),0) FROM product_model_attempts_v2",[],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?))).unwrap()
    }
    fn stops(&self) -> Vec<String> {
        reader(&self.f.f.db_path)
            .prepare("SELECT reason FROM product_exec_stops_v1")
            .unwrap()
            .query_map([], |r| r.get(0))
            .unwrap()
            .collect::<Result<_, _>>()
            .unwrap()
    }
    fn broker(&self, key: &str, a: &str, usage: &str, cut: &str) -> Option<i64> {
        let request = json!({"attempt":a,"request_id":key,"request":{"run":RUN,"provider":"fixture","budget_scope":[ORDER,self.claim.review_binding().fence.to_string(),RUN],
            "body":json!({"model":"fixture-model","messages":[],"max_tokens":1}).to_string()},"policy":self.grant,"deadline_ms":(Utc::now()+Duration::seconds(50)).timestamp_millis()});
        let data = self.broker_frame(&request, usage, cut)?;
        let reply: Value = serde_json::from_slice(&data).unwrap();
        assert_eq!(reply["request_id"], key);
        assert_eq!(reply["attempt"], a);
        reply["actual_microusd"].as_i64()
    }
    fn broker_frame(&self, request: &Value, usage: &str, cut: &str) -> Option<Vec<u8>> {
        let root = &self.f.f.root.0;
        let module = Path::new(env!("CARGO_MANIFEST_DIR"));
        let mut p = Command::new("python3")
            .env_clear()
            .env("PATH", "/usr/bin:/bin")
            .arg("-B")
            .arg(module.join("tests/support/b3/broker_fixture.py"))
            .arg(module.join("../../deploy/broker.py"))
            .arg(root)
            .args([
                serde_json::to_string(&self.grant).unwrap().as_str(),
                usage,
                cut,
            ])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        let frame = serde_json::to_vec(&request).unwrap();
        let mut stdin = p.stdin.take().unwrap();
        stdin
            .write_all(&(frame.len() as u32).to_be_bytes())
            .unwrap();
        stdin.write_all(&frame).unwrap();
        drop(stdin);
        let out = p.wait_with_output().unwrap();
        if !out.status.success() {
            assert_ne!(cut, "ok", "{}", String::from_utf8_lossy(&out.stderr));
            return None;
        }
        let data = out.stdout;
        assert_eq!(
            u32::from_be_bytes(data[..4].try_into().unwrap()) as usize,
            data.len() - 4
        );
        Some(data[4..].to_vec())
    }
    fn exchange(&self, key: &str) -> (paid_exchange::Budget, ProxyRequest, String) {
        let budget = paid_exchange::Budget {
            active: Arc::new(true.into()),
            db: self.store().product_database(),
            service: self.f.f.service.clone(),
            claim: self.claim.clone(),
            image: self.image.clone(),
            grant: self.grant.clone(),
        };
        let req=ProxyRequest{run:RUN.into(),provider:"fixture".into(),budget_scope:vec![ORDER.into(),self.claim.review_binding().fence.to_string(),RUN.into()],
            body:json!({"model":"fixture-model","messages":[{"role":"user","content":key}],"max_tokens":1}).to_string()};
        let id = ModelProxy::new(vec![], |_| Ok(())).request_id(&req);
        (budget, req, id)
    }
    fn counters(&self) -> (usize, usize) {
        let count = |name| {
            fs::read_to_string(self.f.f.root.0.join(name))
                .map(|s| s.lines().count())
                .unwrap_or(0)
        };
        (count("frames"), count("posts"))
    }
    fn retry(&self, changed: i64) {
        assert!(
            self.store()
                .provision_b3_order(
                    &self.f.f.owner_session,
                    &OperatorRecord {
                        operator_ceiling_microusd: changed,
                        ..self.terms.clone()
                    }
                )
                .is_err()
        );
        assert_eq!(
            reader(&self.f.f.db_path)
                .query_row(
                    "SELECT operator_ceiling_microusd FROM product_exec_budget_v1",
                    [],
                    |r| r.get::<_, i64>(0)
                )
                .unwrap(),
            self.terms.operator_ceiling_microusd
        );
        // Dispatch checks an existing producer through code_change_status on replay.
        let replay = || {
            self.store()
                .code_change_status(&self.f.f.service, ORDER, RUN)
        };
        let original = replay().unwrap();
        let before = support::snapshot(&self.f.f.db_path);
        self.replace_stored_ceiling(changed);
        let changed_state = support::snapshot(&self.f.f.db_path);
        // The owner lookup decoded and authenticated the changed operand.
        assert!(matches!(
            self.store()
                .provision_b3_order(&self.f.f.owner_session, &self.terms),
            Err(ProductError::Invariant(
                "operator terms already provisioned"
            ))
        ));
        assert!(matches!(replay(), Err(ProductError::ContractMismatch)));
        support::assert_snapshot_unchanged(&changed_state, &self.f.f.db_path);
        assert_eq!(self.counters(), (0, 0));
        self.replace_stored_ceiling(self.terms.operator_ceiling_microusd);
        assert_eq!(replay().unwrap(), original);
        support::assert_snapshot_unchanged(&before, &self.f.f.db_path);
    }

    fn replace_stored_ceiling(&self, raw: i64) {
        // Only this disposable fixture connection may overwrite the immutable
        // receipt. Keep its digest valid so replay reaches the pinned comparison.
        let db = Connection::open(&self.f.f.db_path).unwrap();
        db.set_db_config(
            rusqlite::config::DbConfig::SQLITE_DBCONFIG_ENABLE_TRIGGER,
            false,
        )
        .unwrap();
        let receipt = serde_json::to_string(&OperatorRecord {
            operator_ceiling_microusd: raw,
            ..self.terms.clone()
        })
        .unwrap();
        let mut digest = Sha256::new();
        for field in ["b3-operator-record-v1", &receipt] {
            digest.update((field.len() as u64).to_be_bytes());
            digest.update(field.as_bytes());
        }
        let n = db
            .execute(
                "UPDATE product_scope_operations_v1 SET request_digest=?1, receipt_json=?2
             WHERE substr(CAST(request_key AS BLOB),1,12)=CAST('b3-operator'||char(0) AS BLOB)
               AND json_extract(receipt_json,'$.order_id')=?3",
                params![hex::encode(digest.finalize()), receipt, ORDER],
            )
            .unwrap();
        assert_eq!(n, 1);
    }
    fn inspect(&self) {
        exercise_inspector(&self.f, ORDER, RUN);
    }
    fn cut_settlement(&self, key: &str, a: &str, phase: &str, selector: &str) {
        let root = &self.f.f.root.0;
        let library = cuts::cut_library(root);
        let mut cmd = Command::new(std::env::current_exe().unwrap());
        cmd.args([selector, "--exact"])
            .env("B3_CHILD_DB", &self.f.f.db_path)
            .env("B3_CHILD_REQUEST", key)
            .env("B3_CHILD_ATTEMPT", a);
        cuts::cut(&mut cmd, &library, &self.f.f.db_path, phase);
        assert_eq!(
            cmd.status().unwrap().code(),
            Some(if phase == "db-sync" { 81 } else { 82 })
        );
    }
}

fn producer_ledger(
    f: &Fixture,
    store: &ProductStore,
    claim: &ProductWorkClaim,
    key: &str,
) -> ProducerAttemptLedger {
    let intent = ExecutionIntent {
        order: OrderId(claim.order_id().into()),
        attempt: Attempt(1),
        run: RunId(1),
        activation: 1,
        generation: Generation(0),
        epoch: Epoch(claim.review_binding().fence as u64),
        recorded_at: Utc::now(),
        external_ref: key.into(),
    };
    store
        .producer_attempt_ledger(&f.f.service, claim, &intent)
        .unwrap()
        .unwrap()
}

fn exercise_inspector(f: &Fixture, order: &str, key: &str) {
    let mut store = f.f.store();
    let service = &f.f.service;
    store
        .seal_code_change(service, order, key, &f.repo, &f.head)
        .unwrap();
    let (intent, claim, binding) = store.collect_code_change(service, order, key).unwrap();
    let mut host = foundry_line::PackReviewHost::with_selected_product_pack(
        &f.f.pack,
        Inspect(f.repo.clone()),
        f.f.store(),
        f.f.artifact_root(),
        f.f.session_root(),
        f.f.claim_root(),
    )
    .unwrap()
    .with_source_commit(&f.base)
    .unwrap();
    let reviewed = host
        .try_dispatch_selected_product_work(&intent, &claim, binding, key)
        .unwrap();
    assert_eq!(reviewed.exit_code, 0);
    assert!(reviewed.held.is_none());
    let original =
        f.f.store()
            .collected_host_result(service, order, key)
            .unwrap()
            .unwrap();
    assert_eq!(original.1, reviewed);
}

fn settlement_child() {
    let path = PathBuf::from(std::env::var_os("B3_CHILD_DB").unwrap());
    let config = ProductConfig {
        installation_id: "b2-w1-runtime-install".into(),
        database_id: "b2-w1-runtime-database".into(),
    };
    let mut store = ProductStore::open_b3(path.parent().unwrap(), &path, config).unwrap();
    store
        .settle_model_exchange(
            "fixture-grant",
            RUN,
            &std::env::var("B3_CHILD_REQUEST").unwrap(),
            &std::env::var("B3_CHILD_ATTEMPT").unwrap(),
            3,
        )
        .unwrap();
    panic!("selected commit cut was not reached");
}

#[test]
fn b01() {
    let c = Case::new(300000, 250000, 100000, 8192, 2);
    for (i, (key, input, cost)) in [("first", 2451, 2453), ("second", 2521, 2523)]
        .into_iter()
        .enumerate()
    {
        let (budget, req, id) = c.exchange(key);
        let mut wrong = req.clone();
        wrong.budget_scope[0] = "other-order".into();
        assert!(budget.reserve(&wrong, &id).is_err());
        let exchange = budget.reserve(&req, &id).unwrap();
        assert_eq!(c.exposure().2, 116384);
        if i == 0 {
            c.retry(400000);
            assert_eq!(c.counters(), (0, 0));
        }
        let until = Instant::now() + std::time::Duration::from_secs(30);
        let mut frame = json!({"request_id":id,"request":req});
        exchange.authorize_frame(&mut frame, until).unwrap();
        let wire = c
            .broker_frame(
                &frame,
                &format!(r#"{{"input_tokens":{input},"output_tokens":1}}"#),
                "ok",
            )
            .unwrap();
        assert_eq!(
            serde_json::from_slice::<Value>(&wire).unwrap()["actual_microusd"],
            cost
        );
        let response = exchange.accept_reply(&wire, 65536, until).unwrap();
        assert_eq!(response["status"], 200);
        assert!(
            exchange
                .acknowledge(&json!({"received":"different"}))
                .is_err()
        );
        exchange.acknowledge(&json!({"received":id})).unwrap();
    }
    assert_eq!(c.exposure(), (2, 4976, 0, 2));
    assert_eq!(c.counters(), (2, 2));
    assert_eq!(c.ledger.consumed(&OrderId(ORDER.into())).unwrap(), 1);
    assert!(c.reserve(&c.exchange("first").2).is_err());
    assert!(c.stops().is_empty());
    let cap: i64 = reader(&c.f.f.db_path)
        .query_row(
            "SELECT ceiling_microusd FROM product_exec_budget_v1",
            [],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(cap - c.exposure().1, 245024);
    c.inspect();
    assert_eq!(c.exposure(), (2, 4976, 0, 2));
    assert_eq!(c.counters(), (2, 2));
    if let Ok(image) = std::env::var("B3_PARENT_IMAGE") {
        parent_http_fixture(&image);
    }
}

#[test]
fn b02() {
    let c = Case::new(128, 256, 126, 1, 2);
    let barrier = Arc::new(Barrier::new(2));
    let winners = std::thread::scope(|scope| {
        let handles = ["left", "right"].map(|id| {
            let barrier = barrier.clone();
            let c = &c;
            scope.spawn(move || {
                let mut store = c.store();
                barrier.wait();
                (
                    id,
                    store.reserve_model_attempt(
                        &c.f.f.service,
                        &c.claim,
                        RUN,
                        "authorized-producer",
                        &c.image,
                        &c.grant,
                        id,
                    ),
                )
            })
        });
        handles
            .map(|t| t.join().unwrap())
            .into_iter()
            .filter_map(|(id, r)| r.ok().map(|a| (id, a)))
            .collect::<Vec<_>>()
    });
    assert_eq!(winners.len(), 1);
    let (key, a) = &winners[0];
    assert!(c.reserve(key).is_err());
    assert!(c.stops().is_empty());
    c.retry(129);
    let actual = c
        .broker(key, a, r#"{"input_tokens":1,"output_tokens":1}"#, "ok")
        .unwrap();
    c.settle(key, a, actual).unwrap();
    assert!(matches!(
        c.reserve("fresh"),
        Err(ProductError::Invariant("money_limit"))
    ));
    assert!(c.reserve(key).is_err());
    assert_eq!(c.stops(), ["money_limit"]);
    assert_eq!(c.exposure(), (1, 3, 0, 0));
    assert_eq!(c.counters(), (1, 1));
}

#[test]
fn c01_offline_status_requires_consumed_run() {
    let c = Case::reserved(128, 256, 126, 1, 2, 1, 10);
    let db = reader(&c.f.f.db_path);
    let pinned: i64 = db
        .query_row(
            "SELECT count(*) FROM product_producers_v1 p
         JOIN product_exec_budget_v1 b USING(order_id,operation_key)
         JOIN product_model_grants_v2 g USING(order_id,operation_key,grant_id)
         WHERE p.order_id=?1 AND p.operation_key=?2 AND p.state='reserved'",
            params![ORDER, RUN],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(pinned, 1);
    let order = OrderId(ORDER.into());
    assert_eq!(c.ledger.consumed(&order).unwrap(), 0);
    let status = || {
        c.f.cli(
            "product-producer",
            &[
                "--action",
                "status",
                "--service-file",
                c.f.f.root.0.join("service").to_str().unwrap(),
                "--connector",
                "github-primary",
                "--repository-id",
                "repo:1",
                "--order",
                ORDER,
                "--request-key",
                RUN,
            ],
        )
    };
    let before = support::snapshot(&c.f.f.db_path);
    let denied = status();
    assert_eq!(denied.status.code(), Some(1));
    assert!(denied.stdout.is_empty());
    assert_eq!(
        String::from_utf8(denied.stderr).unwrap().trim(),
        "product review request rejected"
    );
    support::assert_snapshot_unchanged(&before, &c.f.f.db_path);

    c.ledger.consume(&order, Attempt(1), RunId(1)).unwrap();
    let before = support::snapshot(&c.f.f.db_path);
    let accepted = status();
    assert!(accepted.status.success());
    let p: Value = serde_json::from_slice(&accepted.stdout).unwrap();
    assert_eq!(p["order_id"], ORDER);
    assert_eq!(p["operation_key"], RUN);
    assert_eq!(p["state"], "reserved");
    support::assert_snapshot_unchanged(&before, &c.f.f.db_path);
}

#[test]
fn b05_competing_stop_causes_keep_first_reason_and_request() {
    let c = Case::new(128, 256, 126, 1, 2);
    let attempt = c.reserve("first").unwrap();
    c.settle("first", &attempt, 3).unwrap();
    assert!(c.stops().is_empty());
    // A fresh request exceeds the remaining 125. A different valid actual
    // for the settled request independently qualifies as settlement_conflict.
    let money = |store: &mut ProductStore| {
        store
            .reserve_model_attempt(
                &c.f.f.service,
                &c.claim,
                RUN,
                "authorized-producer",
                &c.image,
                &c.grant,
                "fresh",
            )
            .unwrap_err()
    };
    let conflict = |store: &mut ProductStore| {
        store
            .settle_model_exchange(&c.grant.grant_id, RUN, "first", &attempt, 4)
            .unwrap_err()
    };
    let barrier = Barrier::new(2);
    let mut left = c.store();
    let mut right = c.store();
    let (money_error, conflict_error) = std::thread::scope(|s| {
        let contender = s.spawn(|| {
            barrier.wait();
            money(&mut left)
        });
        barrier.wait();
        let result = conflict(&mut right);
        (contender.join().unwrap(), result)
    });
    let winner = match money_error {
        ProductError::Invariant(reason @ ("money_limit" | "settlement_conflict")) => reason,
        other => panic!("unexpected reservation error: {other:?}"),
    };
    assert!(matches!(conflict_error, ProductError::Invariant(r) if r == winner));
    let request = if winner == "money_limit" {
        "fresh"
    } else {
        "first"
    };
    let db = reader(&c.f.f.db_path);
    let rows: Vec<(String, String, String)> = db
        .prepare("SELECT order_id,reason,request_id FROM product_exec_stops_v1")
        .unwrap()
        .query_map([], |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)))
        .unwrap()
        .collect::<Result<_, _>>()
        .unwrap();
    assert_eq!(rows, [(ORDER.into(), winner.into(), request.into())]);
    let before = support::snapshot(&c.f.f.db_path);
    assert!(matches!(money(&mut c.store()), ProductError::Invariant(r) if r == winner));
    assert!(matches!(conflict(&mut c.store()), ProductError::Invariant(r) if r == winner));
    support::assert_snapshot_unchanged(&before, &c.f.f.db_path);
    assert_eq!(c.exposure(), (1, 3, 0, 0));
    assert_eq!(c.counters(), (0, 0));
}

#[test]
fn b05_stopped_order_leaves_other_order_eligible_to_spend() {
    let c = Case::new(128, 256, 126, 1, 2);
    let first = c.reserve("first").unwrap();
    c.settle("first", &first, 3).unwrap();
    assert!(matches!(
        c.reserve("over"),
        Err(ProductError::Invariant("money_limit"))
    ));

    let order = "second-order";
    let run = "w3-0000000000000000000000000000000000000000000000000000000000000002";
    c.f.approved(order);
    let mut store = c.store();
    let terms = OperatorRecord {
        order_id: order.into(),
        operator_ceiling_microusd: 200,
        ..c.terms.clone()
    };
    let grant = ModelGrant {
        grant_id: "second-grant".into(),
        ..c.grant.clone()
    };
    let service = &c.f.f.service;
    let session = &c.f.f.owner_session;
    store.provision_b3_order(session, &terms).unwrap();
    let receipt = store.code_change_for_producer(service, order).unwrap();
    let claim = store
        .reserve_model_producer(service, session, &receipt, &c.image, run, &grant)
        .unwrap();
    producer_ledger(&c.f, &store, &claim, run)
        .consume(&OrderId(order.into()), Attempt(1), RunId(1))
        .unwrap();
    let attempt = store
        .reserve_model_attempt(
            service,
            &claim,
            run,
            "authorized-producer",
            &c.image,
            &grant,
            "first",
        )
        .unwrap();
    c.store()
        .settle_model_exchange(&grant.grant_id, run, "first", &attempt, 7)
        .unwrap();
    let db = reader(&c.f.f.db_path);
    let rows = db
        .prepare(
            "SELECT b.order_id,b.ceiling_microusd,a.reserved,a.actual,s.reason
         FROM product_exec_budget_v1 b JOIN product_model_attempts_v2 a
           ON a.grant_id=b.grant_id AND a.run=b.operation_key
         LEFT JOIN product_exec_stops_v1 s USING(order_id) ORDER BY b.order_id",
        )
        .unwrap()
        .query_map([], |r| {
            Ok((
                r.get::<_, String>(0)?,
                r.get::<_, i64>(1)?,
                r.get::<_, i64>(2)?,
                r.get::<_, i64>(3)?,
                r.get::<_, Option<String>>(4)?,
            ))
        })
        .unwrap()
        .collect::<Result<Vec<_>, _>>()
        .unwrap();
    assert_eq!(
        rows,
        [
            (ORDER.into(), 128, 128, 3, Some("money_limit".into())),
            (order.into(), 200, 128, 7, None),
        ]
    );
    assert!(matches!(
        c.reserve("still-stopped"),
        Err(ProductError::Invariant("money_limit"))
    ));
}

#[test]
fn b03() {
    if std::env::var_os("B3_CHILD_DB").is_some() {
        return settlement_child();
    }
    if let Some(arm) = std::env::var_os("B3_CUT_TARGET_FILE") {
        let case = Case::new(128, 256, 126, 1, 2);
        fs::write(arm, case.f.f.db_path.as_os_str().as_encoded_bytes()).unwrap();
        let _ = case.reserve("before-commit");
        panic!("reservation COMMIT cut missed");
    }
    let root = cuts::root();
    let arm = root.join("reservation-target");
    let library = cuts::cut_library(&root);
    let status = Command::new(std::env::current_exe().unwrap())
        .args(["b03", "--exact"])
        .env("LD_PRELOAD", library)
        .env("B3_CUT_TARGET_FILE", &arm)
        .env("B3_CUT_PHASE", "db-sync")
        .status()
        .unwrap();
    assert_eq!(status.code(), Some(81));
    let path = PathBuf::from(fs::read_to_string(arm).unwrap());
    drop(
        ProductStore::open_b3(
            path.parent().unwrap(),
            &path,
            ProductConfig {
                installation_id: "b2-w1-runtime-install".into(),
                database_id: "b2-w1-runtime-database".into(),
            },
        )
        .unwrap(),
    );
    assert_eq!(reader(&path).query_row("SELECT (SELECT count(*) FROM product_model_attempts_v2),(SELECT count(*) FROM product_exec_runs_v1)",[],|r|Ok((r.get::<_,i64>(0)?,r.get::<_,i64>(1)?))).unwrap(),(0,1));
    assert!(!path.parent().unwrap().join("frames").exists());
    assert!(!path.parent().unwrap().join("contacts.sqlite").exists());
    for cut in ["reserved", "post", "reply", "db-sync"] {
        let c = Case::new(128, 256, 126, 1, 2);
        let a = c.reserve("first").unwrap();
        if cut != "reserved" {
            let value = c.broker(
                "first",
                &a,
                r#"{"input_tokens":1,"output_tokens":1}"#,
                if cut == "db-sync" { "ok" } else { cut },
            );
            if cut == "db-sync" {
                assert_eq!(value, Some(3));
                c.cut_settlement("first", &a, cut, "b03");
            }
        }
        if cut == "db-sync" {
            let ro = Connection::open_with_flags(&c.f.f.db_path, OpenFlags::SQLITE_OPEN_READ_ONLY)
                .unwrap();
            let error = ro
                .query_row("SELECT count(*) FROM sqlite_schema", [], |r| {
                    r.get::<_, i64>(0)
                })
                .unwrap_err();
            assert_eq!(
                error.sqlite_error().unwrap().extended_code,
                rusqlite::ffi::SQLITE_READONLY_ROLLBACK
            );
            drop(ro);
        }
        drop(c.store());
        assert_eq!(c.exposure(), (1, 0, 128, 0));
        assert!(c.reserve("first").is_err());
        assert!(c.reserve("new").is_err());
        assert!(c.stops().is_empty());
        let expected = usize::from(cut != "reserved");
        assert_eq!(c.counters(), (expected, expected));
        if cut == "db-sync" {
            let logs = fs::read_dir(&c.f.f.root.0)
                .unwrap()
                .map(|x| x.unwrap().path())
                .filter(|p| p.to_string_lossy().contains(".b3-recovery-"))
                .collect::<Vec<_>>();
            assert_eq!(logs.len(), 1);
            let log: Value = serde_json::from_slice(&fs::read(&logs[0]).unwrap()).unwrap();
            assert_eq!(log["probe"], 0);
            assert!(log["before"]["-journal"].is_string());
            assert!(log["after"]["-journal"].is_null());
        }
        if cut == "reply" {
            let audit = reader(&c.f.f.root.0.join("contacts.sqlite"));
            let cost:i64=audit.query_row("SELECT actual_microusd FROM contacts WHERE grant_id=?1 AND run=?2 AND request_id=?3 AND attempt=?4",params!["fixture-grant",RUN,"first",a],|r|r.get(0)).unwrap();
            assert_eq!(cost, 3);
        }
    }
}

#[test]
fn b04() {
    if std::env::var_os("B3_CHILD_DB").is_some() {
        return settlement_child();
    }
    let c = Case::new(256, 256, 126, 1, 2);
    let a = c.reserve("first").unwrap();
    for (grant, run, key, attempt, cost) in [
        ("other", RUN, "first", a.as_str(), 3),
        ("fixture-grant", "other", "first", &a, 3),
        ("fixture-grant", RUN, "other", &a, 3),
        ("fixture-grant", RUN, "first", "other", 3),
        ("fixture-grant", RUN, "first", &a, -1),
        ("fixture-grant", RUN, "first", &a, 129),
    ] {
        assert!(
            c.store()
                .settle_model_exchange(grant, run, key, attempt, cost)
                .is_err()
        );
        assert_eq!(c.exposure(), (1, 0, 128, 0));
        assert!(c.stops().is_empty());
    }
    let actual = c
        .broker("first", &a, r#"{"input_tokens":1,"output_tokens":1}"#, "ok")
        .unwrap();
    c.cut_settlement("first", &a, "unlink", "b04");
    assert_eq!(c.exposure(), (1, actual, 0, 0));
    c.settle("first", &a, actual).unwrap();
    assert!(matches!(
        c.settle("first", &a, actual + 1),
        Err(ProductError::Invariant("settlement_conflict"))
    ));
    assert!(c.reserve("another").is_err());
    assert_eq!(c.stops(), ["settlement_conflict"]);
    assert_eq!(c.counters(), (1, 1));
    for (mode, usage) in [
        (
            "duplicate",
            r#"{"input_tokens":1,"input_tokens":2,"output_tokens":1}"#,
        ),
        ("malformed", r#"{"input_tokens":"1","output_tokens":0}"#),
        (
            "mixed",
            r#"{"input_tokens":1,"prompt_tokens":1,"completion_tokens":1}"#,
        ),
        ("late", r#"{"input_tokens":1,"output_tokens":1}"#),
        ("stale", r#"{"input_tokens":1,"output_tokens":1}"#),
        ("expired", r#"{"input_tokens":1,"output_tokens":1}"#),
        ("policy", r#"{"input_tokens":1,"output_tokens":1}"#),
    ] {
        let c = Case::new(128, 256, 126, 1, 2);
        let (mut budget, req, id) = c.exchange(mode);
        if mode == "expired" {
            budget.grant.expires_at = Utc::now() - Duration::seconds(1);
            assert!(budget.reserve(&req, &id).is_err());
            assert_eq!(c.exposure(), (0, 0, 0, 0));
            assert_eq!(c.counters(), (0, 0));
            continue;
        }
        if mode == "policy" {
            Connection::open(&c.f.f.db_path)
                .unwrap()
                .execute("UPDATE product_model_grants_v2 SET policy='{}'", [])
                .unwrap();
            assert!(budget.reserve(&req, &id).is_err());
            assert_eq!(c.exposure(), (0, 0, 0, 0));
            assert_eq!(c.counters(), (0, 0));
            continue;
        }
        let ex = budget.reserve(&req, &id).unwrap();
        let until = Instant::now() + std::time::Duration::from_secs(30);
        let mut frame = json!({"request_id":id,"request":req});
        ex.authorize_frame(&mut frame, until).unwrap();
        let wire = c.broker_frame(&frame, usage, mode);
        if let Some(wire) = wire {
            let deadline = if mode == "late" {
                Instant::now()
            } else {
                until
            };
            if mode == "stale" {
                Connection::open(&c.f.f.db_path)
                    .unwrap()
                    .execute(
                        "UPDATE product_work_claims_v1 SET fence=fence+1 WHERE order_id=?1",
                        [ORDER],
                    )
                    .unwrap();
            }
            assert!(ex.accept_reply(&wire, 65536, deadline).is_err());
            assert_eq!(c.exposure(), (1, 3, 0, 0));
        } else {
            assert!(matches!(mode, "duplicate" | "malformed" | "mixed"));
            assert_eq!(c.exposure(), (1, 0, 128, 0));
        }
        assert_eq!(c.counters(), (1, 1));
        assert!(c.stops().is_empty());
    }
}

#[test]
fn b05() {
    numeric_denials();
    deadline_restarts();
    let c = Case::new(256, 256, 126, 1, 1);
    let order = OrderId(ORDER.into());
    c.ledger.consume(&order, Attempt(1), RunId(1)).unwrap();
    assert!(c.ledger.consume(&order, Attempt(1), RunId(2)).is_err());
    assert_eq!(c.ledger.consumed(&order).unwrap(), 1);
    c.ledger.consume(&order, Attempt(1), RunId(1)).unwrap();
    assert!(c.reserve("fresh").is_err());
    assert_eq!(c.stops(), ["run_limit"]);
    assert_eq!(c.counters(), (0, 0));
    let c = Case::new(256, 256, 126, 1, 1);
    let a = c.reserve("last").unwrap();
    let actual = c
        .broker("last", &a, r#"{"input_tokens":1,"output_tokens":1}"#, "ok")
        .unwrap();
    c.settle("last", &a, actual).unwrap();
    assert!(c.stops().is_empty());
    assert!(matches!(
        c.reserve("past-limit"),
        Err(ProductError::Invariant("call_limit"))
    ));
    assert_eq!(c.stops(), ["call_limit"]);
    c.inspect();
    assert_eq!(c.counters(), (1, 1));
    let c = Case::new(256, 256, 126, 1, 2);
    let attempt = c.reserve("corrupt-existing").unwrap();
    let db = Connection::open(&c.f.f.db_path).unwrap();
    db.execute(
        "UPDATE product_model_attempts_v2 SET state='settled',actual=-1 WHERE attempt=?1",
        [attempt],
    )
    .unwrap();
    drop(db);
    assert!(matches!(
        c.reserve("invalid-next"),
        Err(ProductError::Invariant("invalid_accounting"))
    ));
    assert_eq!(c.stops(), ["invalid_accounting"]);
    assert_eq!(c.counters(), (0, 0));
    let f = Fixture::with_runtime(RuntimeFixture::new_b3(), None);
    f.approved("none");
    let mut store = f.f.store();
    let record = OperatorRecord {
        installation_id: f.f.config.installation_id.clone(),
        database_id: f.f.config.database_id.clone(),
        order_id: "none".into(),
        lifecycle: 1,
        operator_ceiling_microusd: 0,
        max_attempts: 1,
    };
    store
        .provision_b3_order(&f.f.owner_session, &record)
        .unwrap();
    let claim = store
        .reserve_code_change(&f.f.service, "none", RUN)
        .unwrap();
    let intent = ExecutionIntent {
        order: OrderId("none".into()),
        attempt: Attempt(1),
        run: RunId(1),
        activation: 1,
        generation: Generation(0),
        epoch: Epoch(claim.review_binding().fence as u64),
        recorded_at: Utc::now(),
        external_ref: RUN.into(),
    };
    let port = store
        .producer_attempt_ledger(&f.f.service, &claim, &intent)
        .unwrap()
        .unwrap();
    port.consume(&intent.order, intent.attempt, intent.run)
        .unwrap();
    exercise_inspector(&f, "none", RUN);
    assert_eq!(reader(&f.f.db_path).query_row("SELECT (SELECT count(*) FROM product_model_attempts_v2)+(SELECT count(*) FROM product_model_grants_v2)",[],|r|r.get::<_,i64>(0)).unwrap(),0);
}

fn numeric_denials() {
    // W fits in a SQLite INTEGER. Two individually valid costs (or S + H)
    // do not. Inject only the second history row on a disposable specimen.
    for fault in [
        "spent-overflow",
        "exposure-overflow",
        "sqlite-real",
        "unrepresentable-price",
        "price-sum-overflow",
    ] {
        let mut c = Case::priced(i64::MAX, i64::MAX, u32::MAX, 1, 2, (1 << 30) + 1, 10);
        let first = c.reserve("first").unwrap();
        let db = Connection::open(&c.f.f.db_path).unwrap();
        let hold = i64::from(u32::MAX) * ((1i64 << 30) + 1) + 2;
        // Use a price just above 2^30 so W is greater than half of i64::MAX.
        match fault {
            "spent-overflow" | "exposure-overflow" => {
                c.settle("first", &first, hold).unwrap();
                let settled = fault == "spent-overflow";
                db.execute("INSERT INTO product_model_attempts_v2
                    SELECT 'second',grant_id,run,stage,worker,epoch,fence,lease,'second',reserved,
                    CASE WHEN ?1 THEN 'settled' ELSE 'uncertain' END,CASE WHEN ?1 THEN actual ELSE NULL END,0
                    FROM product_model_attempts_v2 WHERE attempt=?2", params![settled,first]).unwrap();
            }
            "sqlite-real" => {
                db.execute(
                    "UPDATE product_model_attempts_v2 SET reserved=9223372036854775808",
                    [],
                )
                .unwrap();
            }
            _ => {
                c.grant.input_microusd_per_token = u32::MAX;
                if fault == "price-sum-overflow" {
                    c.grant.max_output_tokens = u32::MAX;
                    c.grant.output_microusd_per_token = u32::MAX;
                }
                db.execute(
                    "UPDATE product_model_grants_v2 SET policy=?1",
                    [serde_json::to_string(&c.grant).unwrap()],
                )
                .unwrap();
            }
        }
        drop(db);
        let history = || {
            let db = reader(&c.f.f.db_path);
            db.prepare("SELECT quote(attempt)||':'||quote(reserved)||':'||state||':'||quote(actual)||':'||delivered FROM product_model_attempts_v2 ORDER BY attempt")
                .unwrap().query_map([], |r| r.get::<_,String>(0)).unwrap().collect::<Result<Vec<_>,_>>().unwrap()
        };
        let before = history();
        let (budget, request, id) = c.exchange(fault);
        assert!(budget.reserve(&request, &id).is_err(), "{fault}");
        assert_eq!(c.stops(), ["invalid_accounting"], "{fault}");
        assert_eq!(
            reader(&c.f.f.db_path)
                .query_row(
                    "SELECT request_id FROM product_exec_stops_v1 WHERE order_id=?1",
                    [ORDER],
                    |r| r.get::<_, String>(0)
                )
                .unwrap(),
            id
        );
        assert!(matches!(
            c.reserve("restart"),
            Err(ProductError::Invariant("invalid_accounting"))
        ));
        assert_eq!(history(), before);
        assert_eq!(c.counters(), (0, 0));
        assert_eq!(c.ledger.consumed(&OrderId(ORDER.into())).unwrap(), 1);
    }
}

struct FixtureClock(chrono::DateTime<Utc>);
impl foundry_ledger::ProductClock for FixtureClock {
    fn now(&self) -> chrono::DateTime<Utc> {
        self.0
    }
}

fn review_at(c: &Case, now: chrono::DateTime<Utc>) -> ProductStore {
    let f = &c.f.f;
    let mut store = ProductStore::open_b3_with_clock(
        &f.root.0,
        &f.db_path,
        f.config.clone(),
        Arc::new(FixtureClock(now)),
    )
    .unwrap();
    store
        .configure_review_backend(foundry_ledger::ProductReviewConfig {
            artifact_root: f.artifact_root(),
            session_root: f.session_root(),
            claim_root: f.claim_root(),
            pack_digest: c.f.pack.clone(),
        })
        .unwrap();
    store
}

fn deadline_restarts() {
    use foundry_exec::{
        HostError, ReviewAdmissionRequest, ReviewAdmissionStore, ReviewDispatchStore,
        ReviewHostStore, ReviewStageStart, SelectedReviewAdmissionRequest,
    };
    use foundry_pack::{GraphEngine, RunInput, load_pack};

    for gate in ["activation", "dispatch", "redrive", "lease", "grant-expiry"] {
        let grant_minutes = if gate == "grant-expiry" { 5 } else { 15 };
        let c = Case::priced(256, 256, 126, 1, 2, 1, grant_minutes);
        let service = &c.f.f.service;
        let first = c.reserve("known").unwrap();
        let cost = c
            .broker(
                "known",
                &first,
                r#"{"input_tokens":1,"output_tokens":1}"#,
                "ok",
            )
            .unwrap();
        c.settle("known", &first, cost).unwrap();
        c.reserve("held").unwrap();
        c.store()
            .seal_code_change(service, ORDER, RUN, &c.f.repo, &c.f.head)
            .unwrap();
        let (intent, claim, binding) = c.store().collect_code_change(service, ORDER, RUN).unwrap();
        let request = SelectedReviewAdmissionRequest {
            review: ReviewAdmissionRequest {
                intent: intent.clone(),
                base_commit: c.f.base.clone(),
                result_commit: c.f.head.clone(),
                pack_digest: c.f.pack.clone(),
                product_work: Some(claim.review_binding()),
            },
            binding,
            request_key: RUN.into(),
        };
        let review_store = || c.f.f.configured_review_store(c.f.pack.clone());
        let admission = review_store()
            .admit_selected_review_activation(request.clone())
            .unwrap();
        let stage = ReviewStageStart {
            intent: intent.clone(),
            journal_run: admission.journal_run,
            sequence: 1,
            stage_id: "lens-a".into(),
            budget_limit: 10_000,
        };
        let db = Connection::open(&c.f.f.db_path).unwrap();
        if matches!(gate, "dispatch" | "redrive") {
            db.execute(
                "INSERT INTO product_review_budget_v1 VALUES(?1,9999)",
                [ORDER],
            )
            .unwrap();
            // Consume the last shared slot through the other kind of charge.
            if gate == "dispatch" {
                review_store().charge_budget(ORDER, &intent).unwrap();
            } else {
                review_store().start_review_stage(stage.clone()).unwrap();
            }
        }
        drop(db);
        let deadline = match gate {
            "lease" => Some(c.claim.lease_until()),
            "grant-expiry" => Some(c.grant.expires_at),
            _ => None,
        };
        let full = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../skills/bmad-review-full/v1");
        let pack = if gate == "redrive" {
            &full
        } else {
            &c.f.f.pack
        };
        let snap = load_pack(pack).unwrap();
        if gate != "redrive" {
            assert!(
                snap.nodes()
                    .iter()
                    .all(|n| n.value["kind"].as_str() != Some("redrive"))
            );
        }
        let engine = GraphEngine::from_snapshot(&snap).unwrap();
        let mut state = engine.initial_state(Default::default());
        let input = RunInput {
            verdicts: vec![],
            has_findings: false,
            budget_exhausted: false,
            timeout: false,
        };
        if gate == "redrive" {
            // Enter the full fixture pack's documented hold. Its fixdie resume
            // starts directly at a redrive node, outside the W23 inspector.
            let entry = engine
                .run_staged(
                    &mut state,
                    &RunInput {
                        timeout: true,
                        ..input.clone()
                    },
                    32,
                    |_, _, _| panic!("expired entry executed"),
                )
                .unwrap();
            assert_eq!(entry.hold.unwrap().node_id, "human");
        }
        let checkpoint = c.f.f.root.0.join("engine-boundary.json");
        fs::write(&checkpoint, serde_json::to_vec(&state).unwrap()).unwrap();
        let before = support::snapshot(&c.f.f.db_path);
        let mut stage_calls = 0;
        for pass in 0..2 {
            let mut store = deadline.map_or_else(review_store, |now| review_at(&c, now));
            let engine = GraphEngine::from_snapshot(&load_pack(pack).unwrap()).unwrap();
            let mut state: foundry_pack::EngineState =
                serde_json::from_slice(&fs::read(&checkpoint).unwrap()).unwrap();
            let db = reader(&c.f.f.db_path);
            let (used, activations, cap): (i64, u32, i64) = db
                .query_row(
                    "SELECT
                COALESCE((SELECT used FROM product_review_budget_v1 WHERE order_id=?1),0),
                (SELECT count(*) FROM product_review_host_accept_v1 WHERE order_id=?1),
                (SELECT ceiling_microusd FROM product_exec_budget_v1 WHERE order_id=?1)",
                    [ORDER],
                    |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)),
                )
                .unwrap();
            assert_eq!((activations, cap), (1, 256));
            assert_eq!(
                used,
                if matches!(gate, "redrive" | "dispatch") {
                    10000
                } else {
                    0
                }
            );
            let counters = state.counters.clone();
            if gate == "activation" {
                let mut next = request.clone();
                next.review.intent.activation += 1;
                assert!(
                    matches!(store.admit_selected_review_activation(next), Err(HostError::Acceptance(ref e)) if e=="collected producer binding changed")
                );
                let remaining = 1u32.checked_sub(activations).unwrap();
                let err = engine
                    .run_staged(&mut state, &input, remaining, |_, _, i| {
                        stage_calls += 1;
                        Ok(i.clone())
                    })
                    .unwrap_err();
                assert_eq!(err.code, "E_EXEC_MAX_STEPS");
            } else if matches!(gate, "lease" | "grant-expiry") {
                let (lease,policy):(String,String) = db.query_row("SELECT p.deadline,g.policy FROM product_producers_v1 p JOIN product_model_grants_v2 g USING(order_id) WHERE p.order_id=?1",[ORDER],|r|Ok((r.get(0)?,r.get(1)?))).unwrap();
                let lease = lease.parse::<chrono::DateTime<Utc>>().unwrap();
                let grant = serde_json::from_str::<ModelGrant>(&policy).unwrap();
                let now = deadline.unwrap();
                assert_eq!(now, lease.min(grant.expires_at));
                assert_eq!(
                    (now >= lease, now >= grant.expires_at),
                    (gate == "lease", gate == "grant-expiry")
                );
                let err = store.start_review_stage(stage.clone()).unwrap_err();
                assert!(
                    matches!(err,HostError::Persistence(ref e) if e.contains("code-change authority or evidence unavailable")),
                    "{err:?}"
                );
                let outcome = engine
                    .run_staged(
                        &mut state,
                        &RunInput {
                            timeout: now >= lease.min(grant.expires_at),
                            ..input.clone()
                        },
                        32,
                        |_, _, i| {
                            stage_calls += 1;
                            Ok(i.clone())
                        },
                    )
                    .unwrap();
                assert_eq!(outcome.hold.unwrap().node_id, "end_hold");
            } else {
                let mut denied = 0;
                let mut execute = |_: &str, redrive: bool, input: &RunInput| {
                    assert_eq!(redrive, gate == "redrive");
                    let result = if redrive {
                        store.charge_budget(ORDER, &intent)
                    } else {
                        store.start_review_stage(stage.clone())
                    };
                    if let Err(error) = result {
                        let reason = if redrive {
                            "product review budget exhausted or corrupt"
                        } else {
                            "product review budget exhausted"
                        };
                        assert_eq!(error, HostError::Worker(reason.into()));
                        denied += 1;
                        return Err(foundry_pack::PackError {
                            code: "E_EXEC_BUDGET",
                            message: reason.into(),
                        });
                    }
                    stage_calls += 1;
                    Ok(input.clone())
                };
                let outcome = if gate == "redrive" {
                    engine.resume_staged(&mut state, "fixdie", |n, r, i, _| execute(n, r, i))
                } else {
                    engine.run_staged(&mut state, &input, 32, &mut execute)
                }
                .unwrap();
                assert!(outcome.hold.is_some());
                assert_eq!(denied, 1);
            }
            // Recovery after persisting the denial also cannot start work.
            // Only a separately authorized human command may resume a held run.
            let denied_state = c.f.f.root.0.join("engine-denied.json");
            if pass == 0 {
                fs::write(&denied_state, serde_json::to_vec(&state).unwrap()).unwrap();
            } else {
                let mut denied: foundry_pack::EngineState =
                    serde_json::from_slice(&fs::read(denied_state).unwrap()).unwrap();
                assert_eq!(
                    serde_json::to_value(&denied).unwrap(),
                    serde_json::to_value(&state).unwrap()
                );
                let steps = if gate == "activation" { 0 } else { 32 };
                let err = engine
                    .run_staged(&mut denied, &input, steps, |_, _, i| {
                        stage_calls += 1;
                        Ok(i.clone())
                    })
                    .unwrap_err();
                assert_eq!(
                    err.code,
                    if gate == "activation" {
                        "E_EXEC_MAX_STEPS"
                    } else {
                        "E_EXEC_HELD"
                    }
                );
                assert_eq!(denied.counters, counters);
            }
            assert_eq!(state.counters, counters);
            assert_eq!(stage_calls, 0, "{gate}");
            assert!(c.stops().is_empty());
            assert_eq!(c.exposure(), (2, 3, 128, 0));
            assert_eq!(c.counters(), (1, 1));
            support::assert_snapshot_unchanged(&before, &c.f.f.db_path);
        }
    }
}
