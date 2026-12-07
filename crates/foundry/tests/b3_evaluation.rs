//! Production ledger, HTTP router and selected pack host, with a local fixture stage executor.
#![cfg(all(feature = "product-pack-pins", feature = "p2-test-support", unix))]
#[path = "support/b3/mod.rs"]
mod cuts;
#[allow(dead_code)]
#[path = "support/b2_w1.rs"]
mod support;
use chrono::{Duration, Utc};
use foundry_exec::{Attempt, AttemptLedger, Epoch, ExecutionIntent, Generation, OrderId, RunId};
use foundry_ledger::{
    ProductApprovalIntent, ProductCapability, ProductDelivery, ProductPollCursor,
    ProductResultExpectation, ProductResultInfo, ProductStore, ScopeMutation,
    product::{b3::OperatorRecord, code_change::ModelGrant},
};
use rusqlite::{Connection, OpenFlags, params};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    fs,
    os::unix::fs::PermissionsExt,
    path::{Path, PathBuf},
    process::Command,
};
use support::RuntimeFixture;
include!("support/w2_fixture.rs");
const ORDER: &str = "evaluation-order";
const KEY: &str = "w3-0000000000000000000000000000000000000000000000000000000000000001";
const GRANT_TOKEN: &str = "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd";
const PASSWORD: &str = "local-fixture-human";
const SOURCE_COMMIT: &str = "e3631b1ba40511159b58ff7b2c2c0817a44d2cc5";

fn reserved() -> Fixture {
    reserved_for("passed")
}
fn reserved_for(terminal: &str) -> Fixture {
    let mut f = Fixture::with_runtime(RuntimeFixture::new_b3(), None);
    f.paid = true;
    if terminal != "passed" {
        let path = f.f.pack.join("policy.toml");
        let action = match terminal {
            "failed" | "no_verify" => r#"do = "emit(InspectionFailed, summary)""#,
            "held" => r#"goto = "end_hold""#,
            _ => panic!("unknown fixture terminal state"),
        };
        let policy = fs::read_to_string(&path)
            .unwrap()
            .replace(r#"do = "emit(InspectionPassed, summary)""#, action);
        let policy = if terminal == "held" {
            policy.replace("resume_targets = []", r#"resume_targets = ["scan"]"#)
        } else {
            policy
        };
        let policy = if terminal == "no_verify" {
            policy.replace(r#"role = "verify""#, r#"role = "lens""#)
        } else {
            policy
        };
        fs::write(path, policy).unwrap();
        f.pack = support::refresh_fixture_manifest(&f.f.pack);
        f.f.store()
            .change_pack_approval(
                &f.f.owner_session,
                SOURCE,
                &f.pack,
                0,
                true,
                "terminal-variant",
                Utc::now(),
            )
            .unwrap();
    }
    reserve_paid(&f, ORDER, KEY, "eval-grant");
    provision_reviewer(&f);
    f
}

fn reserve_paid(f: &Fixture, order: &str, key: &str, grant_id: &str) {
    f.approved(order);
    let mut store = f.f.store();
    let task = store.code_change_for_producer(&f.f.service, order).unwrap();
    let grant = ModelGrant {
        grant_id: grant_id.into(),
        provider: "fixture".into(),
        model: "local".into(),
        origin: "https://fixture.invalid".into(),
        disclosure: "admitted-task-checkout-and-tool-results".into(),
        expires_at: Utc::now() + Duration::minutes(9),
        max_calls: 2,
        max_cost_microusd: 256,
        max_input_tokens: 64,
        max_output_tokens: 32,
        input_microusd_per_token: 1,
        output_microusd_per_token: 2,
    };
    let image = format!("sha256:{}", "a".repeat(64));
    store
        .provision_b3_order(
            &f.f.owner_session,
            &OperatorRecord {
                installation_id: task.installation.clone(),
                database_id: task.database.clone(),
                order_id: order.into(),
                lifecycle: 1,
                operator_ceiling_microusd: 256,
                max_attempts: 1,
            },
        )
        .unwrap();
    let claim = store
        .reserve_model_producer(&f.f.service, &f.f.owner_session, &task, &image, key, &grant)
        .unwrap();
    let intent = ExecutionIntent {
        order: OrderId(order.into()),
        attempt: Attempt(1),
        run: RunId(1),
        activation: 1,
        generation: Generation(0),
        epoch: Epoch(claim.review_binding().fence as u64),
        recorded_at: Utc::now(),
        external_ref: key.into(),
    };
    store
        .producer_attempt_ledger(&f.f.service, &claim, &intent)
        .unwrap()
        .unwrap()
        .consume(&intent.order, intent.attempt, intent.run)
        .unwrap();
    let attempt = store
        .reserve_model_attempt(
            &f.f.service,
            &claim,
            key,
            "authorized-producer",
            &image,
            &grant,
            "paid",
        )
        .unwrap();
    store
        .settle_model_exchange(&grant.grant_id, key, "paid", &attempt, 3)
        .unwrap();
}

fn provision_reviewer(f: &Fixture) {
    let mut store = f.f.store();
    let phc = foundry_ledger::product_identity::ProductPasswordKdf::hash(PASSWORD).unwrap();
    store
        .create_account(&f.f.owner_session, "reviewer", "approver", &phc, Utc::now())
        .unwrap();
    for cap in [
        ProductCapability::ReadArtifact,
        ProductCapability::ApproveOrder,
    ] {
        scope(&f.f, "reviewer", cap, ScopeMutation::Grant, cap.as_str());
    }
    let actor = store.login("reviewer", PASSWORD, Utc::now()).unwrap();
    fs::write(f.f.root.0.join("reviewer"), actor.bearer()).unwrap();
    store
        .issue_approval_grant(
            actor.digest(),
            "human",
            &sha(GRANT_TOKEN.as_bytes()),
            ORDER,
            Utc::now(),
        )
        .unwrap();
}

fn seal(f: &Fixture) {
    f.f.store()
        .seal_code_change(&f.f.service, ORDER, KEY, &f.repo, &f.head)
        .unwrap();
}
fn inspect(f: &Fixture) -> foundry_line::PackReviewHost {
    let (i, w, b) =
        f.f.store()
            .collect_code_change(&f.f.service, ORDER, KEY)
            .unwrap();
    let mut host = foundry_line::PackReviewHost::with_selected_product_pack(
        &f.f.pack,
        Inspect(f.repo.clone()),
        f.f.store(),
        f.f.artifact_root(),
        f.f.session_root(),
        f.f.claim_root(),
    )
    .unwrap()
    .with_source_commit(SOURCE_COMMIT)
    .unwrap();
    let h = host
        .try_dispatch_selected_product_work(&i, &w, b, KEY)
        .unwrap();
    assert_eq!(h.result_commit, f.head);
    host
}
fn finalize(
    store: &mut ProductStore,
    service: &foundry_ledger::ProductServiceContext,
) -> ProductResultInfo {
    let (key, host) = store
        .collected_host_result(service, ORDER, KEY)
        .unwrap()
        .unwrap();
    let expect = ProductResultExpectation {
        host_key: key,
        host_result_digest: foundry_ledger::product_host_result_digest(&host).unwrap(),
    };
    store
        .finalize_product_review_result(service, &expect)
        .unwrap()
}
fn approval(head: &str, tuple: &str) -> ProductApprovalIntent {
    ProductApprovalIntent {
        grant_id: "human".into(),
        token_digest: sha(GRANT_TOKEN.as_bytes()),
        request_key: "decision".into(),
        order_id: ORDER.into(),
        expected_source_revision: 1,
        expected_attempt: 1,
        run_id: 1,
        generation: 0,
        artifact_digest: head.into(),
        tuple_digest: tuple.into(),
        intent: "approve inspected patch".into(),
        now: Utc::now(),
    }
}
fn human(f: &Fixture) -> String {
    fs::read_to_string(f.f.root.0.join("reviewer")).unwrap()
}

async fn send<S: axum::ServiceExt<axum::http::Request<axum::body::Body>>>(
    mut s: S,
    req: axum::http::Request<axum::body::Body>,
) -> S::Response
where
    S::Error: std::fmt::Debug,
{
    futures::future::poll_fn(|cx| s.poll_ready(cx))
        .await
        .unwrap();
    s.call(req).await.unwrap()
}
fn get(router: &axum::Router, bearer: &str, order: &str, key: &str) -> (u16, Vec<u8>) {
    let req = axum::http::Request::builder()
        .uri(format!("/b3/orders/{order}/runs/{key}/evaluation"))
        .header("Authorization", format!("Bearer {bearer}"))
        .body(axum::body::Body::empty())
        .unwrap();
    tokio::runtime::Builder::new_current_thread()
        .build()
        .unwrap()
        .block_on(async {
            let res = send(router.clone(), req).await;
            assert_eq!(res.headers()["cache-control"], "no-store");
            (
                res.status().as_u16(),
                axum::body::to_bytes(res.into_body(), 16000)
                    .await
                    .unwrap()
                    .to_vec(),
            )
        })
}
fn router(store: ProductStore) -> axum::Router {
    foundry_serve::http::product_router(foundry_serve::auth_http::ProductHttpState::new(store))
}
fn read(f: &Fixture) -> Value {
    let (status, bytes) = get(&router(f.f.store()), &human(f), ORDER, KEY);
    assert_eq!(status, 200, "{}", String::from_utf8_lossy(&bytes));
    serde_json::from_slice(&bytes).unwrap()
}
fn count(f: &Fixture, table: &str) -> i64 {
    reader(&f.f.db_path)
        .query_row(&format!("SELECT count(*) FROM {table}"), [], |r| r.get(0))
        .unwrap()
}
fn finalize_fixture(f: &Fixture) -> ProductResultInfo {
    let mut s = f.f.store();
    s.configure_product_artifact_root(f.f.artifact_root())
        .unwrap();
    finalize(&mut s, &f.f.service)
}
fn response(
    router: axum::Router,
    request: axum::http::Request<axum::body::Body>,
) -> (u16, Vec<u8>) {
    tokio::runtime::Builder::new_current_thread()
        .build()
        .unwrap()
        .block_on(async {
            let res = send(router, request).await;
            (
                res.status().as_u16(),
                axum::body::to_bytes(res.into_body(), 32000)
                    .await
                    .unwrap()
                    .to_vec(),
            )
        })
}
fn approval_http(
    store: ProductStore,
    bearer: &str,
    intent: &ProductApprovalIntent,
) -> (u16, Vec<u8>) {
    let body = json!({"grant_id":intent.grant_id,"grant_token":GRANT_TOKEN,"expected_source_revision":intent.expected_source_revision,
        "expected_attempt":intent.expected_attempt,"run_id":intent.run_id,"generation":intent.generation,
        "artifact_digest":intent.artifact_digest,"tuple_digest":intent.tuple_digest,"intent":intent.intent});
    let req = axum::http::Request::post(format!("/api/product/orders/{ORDER}/approve"))
        .header("Authorization", format!("Bearer {bearer}"))
        .header("idempotency-key", &intent.request_key)
        .header("Content-Type", "application/json")
        .body(axum::body::Body::from(serde_json::to_vec(&body).unwrap()))
        .unwrap();
    response(router(store), req)
}
fn approve(f: &Fixture, r: &ProductResultInfo) -> Vec<u8> {
    let (status, bytes) =
        approval_http(f.f.store(), &human(f), &approval(&f.head, &r.tuple_digest));
    assert_eq!(status, 200);
    bytes
}
fn result_http(f: &Fixture, r: &ProductResultInfo) -> Vec<u8> {
    let mut s = f.f.store();
    s.configure_product_artifact_root(f.f.artifact_root())
        .unwrap();
    let req = axum::http::Request::get(format!(
        "/api/product/orders/{ORDER}/results/{}",
        r.result_id
    ))
    .header("Authorization", format!("Bearer {}", human(f)))
    .body(axum::body::Body::empty())
    .unwrap();
    let (status, bytes) = response(router(s), req);
    assert_eq!(status, 200);
    bytes
}
fn record_delivery(f: &Fixture) {
    let paid: String = reader(&f.f.db_path)
        .query_row("SELECT attempt FROM product_model_attempts_v2", [], |r| {
            r.get(0)
        })
        .unwrap();
    f.f.store()
        .record_model_exchange_delivery("eval-grant", KEY, "paid", &paid)
        .unwrap();
}

#[test]
fn e01() {
    let f = reserved();
    let uncertain = reserved();
    uncertain
        .f
        .store()
        .mark_code_change_uncertain(&uncertain.f.service, ORDER, KEY)
        .unwrap();
    assert_eq!(count(&uncertain, "product_run_evaluations_v1"), 0);
    assert_eq!(
        get(&router(uncertain.f.store()), &human(&uncertain), ORDER, KEY),
        (409, br#"{"error":"evaluation_unavailable"}"#.to_vec())
    );
    seal(&f);
    let mut collect = f.cli_command(
        "product-producer",
        &[
            "--action",
            "collect",
            "--service-file",
            f.f.root.0.join("service").to_str().unwrap(),
            "--connector",
            "github-primary",
            "--repository-id",
            "repo:1",
            "--order",
            ORDER,
            "--request-key",
            KEY,
        ],
    );
    assert_eq!(count(&f, "product_run_evaluations_v1"), 0);
    let sealed = support::snapshot(&f.f.db_path);
    assert_eq!(collect.output().unwrap().status.code(), Some(1));
    support::assert_snapshot_unchanged(&sealed, &f.f.db_path);
    let first = collect
        .env("FOUNDRY_REVIEW_PACK", &f.f.pack)
        .output()
        .unwrap();
    assert!(
        first.status.success(),
        "E01 CLI first collection: {}",
        String::from_utf8_lossy(&first.stderr)
    );
    let status: Value = serde_json::from_slice(&first.stdout).unwrap();
    assert_eq!(status["state"], "collected");
    assert_eq!(status["order_id"], ORDER);
    assert_eq!(status["operation_key"], KEY);
    assert_eq!(count(&f, "product_run_evaluations_v1"), 1);
    // A live-claim replay uses the collection evidence retained by the first process.
    let collected = support::snapshot(&f.f.db_path);
    let replay = collect.env_remove("FOUNDRY_REVIEW_PACK").output().unwrap();
    assert!(replay.status.success());
    assert_eq!(replay.stdout, first.stdout);
    support::assert_snapshot_unchanged(&collected, &f.f.db_path);
    let pending = read(&f);
    let patch = git(
        &f.repo,
        &["diff", "--binary", "--full-index", &f.base, &f.head, "--"],
    );
    let task =
        f.f.store()
            .code_change_for_producer(&f.f.service, ORDER)
            .unwrap();
    let (seq,hash):(i64,String)=reader(&f.f.db_path).query_row("SELECT seq,event_hash FROM product_transition_receipts_v1 WHERE order_id=?1 AND operation='code-change-collected'",[ORDER],|r|Ok((r.get(0)?,r.get(1)?))).unwrap();
    for (k, v) in [
        ("operation_key", json!(KEY)),
        ("order_id", json!(ORDER)),
        ("attempt", json!(1)),
        ("run_id", json!(1)),
        ("task_sha256", json!(task.task_sha256)),
        ("pack_digest", json!(f.pack)),
        ("admission_hash", json!(task.admission_hash)),
        ("base_commit", json!(f.base)),
        ("result_commit", json!(f.head)),
        ("patch_sha256", json!(sha(&patch))),
        ("patch_bytes", json!(patch.len())),
        ("collection_seq", json!(seq)),
        ("collection_hash", json!(hash)),
        ("call_count", json!(1)),
        ("delivered_count", json!(0)),
        ("known_microusd", json!(3)),
        ("held_microusd", json!(0)),
        ("uncertain_calls", json!(0)),
        ("review_state", json!("pending")),
        ("decision_state", json!("unavailable")),
        ("has_findings", Value::Null),
        ("approval_seq", Value::Null),
    ] {
        assert_eq!(pending[k], v, "{k}");
    }
    let allowed = "operation_key order_id source_instance_id repository_key admission_hash task_sha256 pack_digest base_commit lifecycle admission_seq attempt run_id result_commit patch_sha256 collected_at patch_bytes collection_seq collection_hash call_count delivered_count known_microusd held_microusd uncertain_calls version review_state exit_code has_findings result_id binding_digest tuple_digest generation final_artifact_id decision_state approval_operation_id approval_seq approval_receipt_sha256";
    assert_eq!(
        pending
            .as_object()
            .unwrap()
            .keys()
            .map(String::as_str)
            .collect::<std::collections::BTreeSet<_>>(),
        allowed.split_whitespace().collect()
    );
    record_delivery(&f);
    assert_eq!(
        pending,
        read(&f),
        "late delivery changed the collection snapshot"
    );
    assert_eq!(count(&f, "product_run_evaluations_v1"), 1);
    inspect(&f);
    let r = finalize_fixture(&f);
    let before = support::snapshot(&f.f.db_path);
    let ready = read(&f);
    assert_eq!(
        (
            ready["review_state"].as_str(),
            ready["decision_state"].as_str(),
            ready["has_findings"].as_bool()
        ),
        (Some("passed"), Some("pending_human"), Some(false))
    );
    assert_eq!(ready["result_id"], r.result_id);
    assert_eq!(count(&f, "product_approval_result_bindings_v1"), 0);
    support::assert_snapshot_unchanged(&before, &f.f.db_path);
    let result_bytes = result_http(&f, &r);
    let receipt = approve(&f, &r);
    let done = read(&f);
    assert_eq!(done["decision_state"], "approved");
    let decoded: Value = serde_json::from_slice(&receipt).unwrap();
    let raw: String = reader(&f.f.db_path)
        .query_row("SELECT receipt_json FROM product_outcomes_v1", [], |r| {
            r.get(0)
        })
        .unwrap();
    assert_eq!(
        decoded["receipt"],
        serde_json::from_str::<Value>(&raw).unwrap()
    );
    let decoded = &decoded["receipt"];
    assert_eq!(done["approval_operation_id"], decoded["operation_id"]);
    assert_eq!(done["approval_seq"], decoded["sequence"]);
    assert_eq!(done["approval_receipt_sha256"], sha(raw.as_bytes()));
    assert_eq!(
        serde_json::to_vec(&r).unwrap(),
        serde_json::to_vec(&finalize_fixture(&f)).unwrap()
    );
    assert_eq!(result_bytes, result_http(&f, &r));
    assert_eq!(receipt, approve(&f, &r));
    assert_eq!(done, read(&f));
    assert_eq!(count(&f, "product_approval_result_bindings_v1"), 1);
}

#[test]
fn c01_receipts() {
    // The normal v4 store supplies the same bytes to the archived and current CLI.
    let f = Fixture::new();
    f.approved(ORDER);
    f.f.store()
        .reserve_code_change(&f.f.service, ORDER, KEY)
        .unwrap();
    provision_reviewer(&f);
    seal(&f);
    inspect(&f);
    let result = finalize_fixture(&f);
    let file = f.f.root.0.join("reviewer");
    fs::set_permissions(&file, fs::Permissions::from_mode(0o600)).unwrap();
    let cli = f.cli_command(
        "product-result",
        &[
            "--order",
            ORDER,
            "--result-id",
            &result.result_id,
            "--session-file",
            file.to_str().unwrap(),
            "--intent",
            "approve inspected patch",
        ],
    );
    let archived = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../target/w31/debug/foundry");
    let mut outputs = Vec::new();
    for bin in [archived, PathBuf::from(env!("CARGO_BIN_EXE_foundry"))] {
        let out = Command::new(bin)
            .env_clear()
            .envs(cli.get_envs().filter_map(|(k, v)| v.map(|v| (k, v))))
            .env("FOUNDRY_PRODUCT_ARTIFACT_ROOT", f.f.artifact_root())
            .args(cli.get_args())
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "{}",
            String::from_utf8_lossy(&out.stderr)
        );
        outputs.push(out.stdout);
    }
    assert_eq!(outputs[0], outputs[1]);
    let result_bytes = result_http(&f, &result);
    let receipt_bytes = approve(&f, &result);
    let rows = support::snapshot(&f.f.db_path);
    assert_eq!(result_bytes, result_http(&f, &result));
    assert_eq!(receipt_bytes, approve(&f, &result));
    support::assert_snapshot_unchanged(&rows, &f.f.db_path);
}

fn unchanged<T>(f: &Fixture, action: impl FnOnce() -> T) -> T {
    let before = support::snapshot(&f.f.db_path);
    let bytes = fs::read(&f.f.db_path).unwrap();
    let result = action();
    support::assert_snapshot_unchanged(&before, &f.f.db_path);
    assert!(fs::read(&f.f.db_path).unwrap() == bytes);
    result
}

fn denied(f: &Fixture, token: &str, order: &str, key: &str, status: u16, reason: &str) {
    let expected = serde_json::to_vec(&json!({"error":reason})).unwrap();
    for _ in 0..2 {
        unchanged(f, || {
            assert_eq!(
                get(&router(f.f.store()), token, order, key),
                (status, expected.clone())
            )
        });
    }
}
fn damage(
    f: &Fixture,
    table: &str,
    column: &str,
    value: rusqlite::types::Value,
) -> rusqlite::types::Value {
    let db = Connection::open(&f.f.db_path).unwrap();
    db.set_db_config(
        rusqlite::config::DbConfig::SQLITE_DBCONFIG_ENABLE_TRIGGER,
        false,
    )
    .unwrap();
    db.pragma_update(None, "foreign_keys", false).unwrap();
    let old = db
        .query_row(&format!("SELECT {column} FROM {table}"), [], |r| r.get(0))
        .unwrap();
    assert_eq!(
        db.execute(&format!("UPDATE {table} SET {column}=?1"), [value])
            .unwrap(),
        1
    );
    old
}

#[test]
fn e02() {
    for state in ["held", "failed", "no_verify"] {
        let f = reserved_for(state);
        seal(&f);
        let mut host = inspect(&f);
        let v = unchanged(&f, || read(&f));
        if state == "no_verify" {
            assert_eq!(v["review_state"], "failed");
            assert!(v["has_findings"].is_null());
        } else {
            assert_eq!(v["review_state"], state);
            assert_eq!(v["has_findings"], false);
        }
        assert_ne!(v["exit_code"], 0);
        assert_eq!(v["decision_state"], "unavailable");
        assert!(v["result_id"].is_null() && v["approval_operation_id"].is_null());
        if state == "no_verify" {
            // E02.1: a lens output claims verify before any result is finalized.
            assert_eq!(count(&f, "product_result_bindings_v1"), 0);
            let forged: String = reader(&f.f.db_path)
                .query_row(
                    "SELECT json_set(output_json,'$.role','verify') FROM product_review_stages_v1
                 WHERE status='complete' AND json_extract(output_json,'$.role')='lens'",
                    [],
                    |r| r.get(0),
                )
                .unwrap();
            damage(&f, "product_review_stages_v1", "output_json", forged.into());
            assert_eq!(unchanged(&f, || read(&f)), v);
            eprintln!("E02.1 lens output claiming verify before finalization: has_findings=null");
        }
        if state == "held" {
            // E02.2: resolve the real hold through the human acceptance and host continuation.
            for cap in [
                ProductCapability::ReadReview,
                ProductCapability::ResolveReviewHold,
            ] {
                scope(&f.f, "reviewer", cap, ScopeMutation::Grant, cap.as_str());
            }
            let session = sha(human(&f).as_bytes());
            let mut store = f.f.store();
            let hold = store
                .list_product_review_holds(&session, Utc::now())
                .unwrap()
                .pop()
                .unwrap();
            let accepted = store
                .accept_product_review_hold(
                    &session,
                    ORDER,
                    &hold.hold_instance_id,
                    &hold.expectation,
                    "resolve-failed-review",
                    foundry_ledger::ProductHoldDecision::CommitFail,
                    Utc::now(),
                )
                .unwrap();
            host.continue_accepted_product_hold(&session, &accepted.operation_id, Utc::now())
                .unwrap();
            let mut expected = v;
            expected["review_state"] = json!("failed");
            expected["exit_code"] = json!(1);
            assert_eq!(unchanged(&f, || read(&f)), expected);
            eprintln!(
                "E02.2 human CommitFail: review_state=failed exit_code=1 decision_state=unavailable"
            );
        }
    }
    let f = reserved();
    seal(&f);
    inspect(&f);
    let result = finalize_fixture(&f);
    let ready = unchanged(&f, || read(&f));
    assert_eq!(ready["decision_state"], "pending_human");
    let old = damage(
        &f,
        "product_review_stages_v1",
        "status",
        "accepted".to_owned().into(),
    );
    assert!(unchanged(&f, || read(&f))["has_findings"].is_null());
    damage(&f, "product_review_stages_v1", "status", old);
    let token = human(&f);
    denied(&f, &token, "other-order", KEY, 404, "unavailable");
    denied(
        &f,
        &token,
        ORDER,
        &format!("w3-{}", "f".repeat(64)),
        404,
        "unavailable",
    );
    denied(&f, &"a".repeat(64), ORDER, KEY, 401, "unauthenticated");
    denied(&f, &f.f.owner_bearer, ORDER, KEY, 404, "unavailable");
    for (table, col, bad) in [
        ("product_review_runs_v1", "product_lifecycle", 2.into()),
        (
            "product_review_runs_v1",
            "pack_digest",
            "foreign-pack".to_owned().into(),
        ),
        (
            "product_result_bindings_v1",
            "host_result_digest",
            "foreign-result".to_owned().into(),
        ),
        (
            "artifact_tuples",
            "immutable_commit",
            "foreign-commit".to_owned().into(),
        ),
    ] {
        let old = damage(&f, table, col, bad);
        denied(&f, &token, ORDER, KEY, 409, "invalid_evidence");
        damage(&f, table, col, old);
        assert_eq!(ready, read(&f));
    }
    for (uri, body) in [
        (format!("/b3/orders/%FF/runs/{KEY}/evaluation"), ""),
        (
            format!("/b3/orders/{ORDER}/runs/{KEY}/evaluation?lifecycle=2"),
            "",
        ),
        (
            format!("/b3/orders/{ORDER}/runs/{KEY}/evaluation"),
            "unexpected",
        ),
    ] {
        unchanged(&f, || {
            let req = axum::http::Request::get(uri)
                .header("Authorization", format!("Bearer {token}"))
                .body(axum::body::Body::from(body))
                .unwrap();
            assert_eq!(
                response(router(f.f.store()), req),
                (400, br#"{"error":"invalid_request"}"#.to_vec())
            );
        });
    }
    let out: String = reader(&f.f.db_path)
        .query_row(
            "SELECT output_json FROM product_review_stages_v1",
            [],
            |r| r.get(0),
        )
        .unwrap();
    let mut stage: Value = serde_json::from_str(&out).unwrap();
    stage["inspected_commit"] = json!("wrong-commit");
    let old = damage(
        &f,
        "product_review_stages_v1",
        "output_json",
        stage.to_string().into(),
    );
    denied(&f, &token, ORDER, KEY, 409, "invalid_evidence");
    damage(&f, "product_review_stages_v1", "output_json", old);
    let intent = approval(&f.head, &result.tuple_digest);
    let session = sha(token.as_bytes());
    let proof = f.f.store().prepare_approval(&session, &intent).unwrap();
    for _ in 0..2 {
        unchanged(&f, || {
            assert!(
                f.f.store()
                    .approve_product(&f.f.owner_session, &intent, &proof)
                    .is_err()
            )
        });
        unchanged(&f, || {
            assert_eq!(
                approval_http(f.f.store(), &f.f.owner_bearer, &intent).0,
                409
            )
        });
        let mut forged = intent.clone();
        forged.tuple_digest = "0".repeat(64);
        unchanged(&f, || {
            assert_eq!(approval_http(f.f.store(), &token, &forged).0, 409)
        });
        unchanged(&f, || {
            assert!(
                f.f.store()
                    .approve_product(&session, &forged, &proof)
                    .is_err()
            )
        });
    }
    assert_eq!(count(&f, "product_approval_result_bindings_v1"), 0);
    approve(&f, &result);
    let approved = read(&f);
    let old = damage(
        &f,
        "product_operations_v1",
        "actor_id",
        "owner".to_owned().into(),
    );
    denied(&f, &token, ORDER, KEY, 409, "invalid_evidence");
    damage(&f, "product_operations_v1", "actor_id", old);
    assert_eq!(read(&f), approved);
    // E02.5: both original order/key pairs are readable under the same session.
    let other_order = "second-evaluation-order";
    let other_key = format!("w3-{:064x}", 2);
    reserve_paid(&f, other_order, &other_key, "second-eval-grant");
    let mut store = f.f.store();
    store
        .seal_code_change(&f.f.service, other_order, &other_key, &f.repo, &f.head)
        .unwrap();
    store
        .collect_code_change(&f.f.service, other_order, &other_key)
        .unwrap();
    let (status, bytes) = get(&router(store), &token, other_order, &other_key);
    assert_eq!(status, 200);
    let other: Value = serde_json::from_slice(&bytes).unwrap();
    assert_eq!(other["order_id"], other_order);
    assert_eq!(other["operation_key"], other_key);
    denied(&f, &token, other_order, KEY, 404, "unavailable");
    denied(&f, &token, ORDER, &other_key, 404, "unavailable");
    assert_eq!(read(&f), approved);
    eprintln!("E02.5 two real order/key pairs: both crossed reads returned opaque 404");
    scope(
        &f.f,
        "reviewer",
        ProductCapability::ReadArtifact,
        ScopeMutation::Revoke,
        "withdraw-read",
    );
    denied(&f, &token, ORDER, KEY, 404, "unavailable");
    assert_eq!(count(&f, "product_approval_result_bindings_v1"), 1);
}

fn child_store(root: &Path) -> ProductStore {
    let pack = root.join("verify-pack");
    ProductStore::open_b3(
        root,
        &root.join("product.sqlite"),
        foundry_ledger::ProductConfig {
            installation_id: "b2-w1-runtime-install".into(),
            database_id: "b2-w1-runtime-database".into(),
        },
    )
    .unwrap()
    .with_product_registry(foundry_ledger::PackRegistryConfig {
        snapshots: [(support::manifest_digest(&pack), pack)]
            .into_iter()
            .collect(),
    })
}
fn arm_cut(root: &Path) {
    if let Some(marker) = std::env::var_os("B3_CUT_TARGET_FILE") {
        fs::write(
            marker,
            root.join("product.sqlite").as_os_str().as_encoded_bytes(),
        )
        .unwrap();
    }
}

struct CountedInspect(PathBuf);
impl foundry_line::StageExecutor for CountedInspect {
    fn offline_inspector(&self) -> bool {
        true
    }
    fn execute(
        &mut self,
        stage: &foundry_line::StageTask,
    ) -> Result<foundry_line::StageOutput, String> {
        use std::io::Write;
        fs::OpenOptions::new()
            .append(true)
            .create(true)
            .open(self.0.join("stage-calls"))
            .unwrap()
            .write_all(b"1")
            .unwrap();
        Inspect(self.0.join("repo")).execute(stage)
    }
}

// A fresh process follows the same collected-host recovery alternative as
// isolation/dispatch: a completed host goes directly to the normal finalizer.
fn child(root: &Path, action: &str) {
    let mut s = child_store(root);
    let service = s
        .authenticate_product_service_for_action(
            &fs::read_to_string(root.join("service")).unwrap(),
            "github-primary",
            "https://api.github.com",
            "repo:1",
            foundry_ledger::ProductServiceAction::DriveReview,
            Utc::now(),
        )
        .unwrap();
    let actor = fs::read_to_string(root.join("reviewer")).unwrap();
    let db = root.join("product.sqlite");
    if action == "collect" {
        arm_cut(root);
        s.collect_code_change(&service, ORDER, KEY).unwrap();
        return;
    }
    let producer = s.code_change_status(&service, ORDER, KEY).unwrap();
    let completed = producer.state == "collected"
        && s.collected_host_result(&service, ORDER, KEY)
            .unwrap()
            .is_some();
    let handoff = if action == "recover" {
        // E03.4: measure direct collection before the completed-host shortcut at every cut.
        let claim: String = reader(&db)
            .query_row(
                "SELECT state FROM product_work_claims_v1 WHERE order_id=?1",
                [ORDER],
                |r| r.get(0),
            )
            .unwrap();
        let retry = s.collect_code_change(&service, ORDER, KEY);
        match claim.as_str() {
            "claimed" => {
                let handoff = retry.unwrap();
                let outcome = match producer.state.as_str() {
                    "sealed" => "collected",
                    "collected" => "replayed",
                    other => panic!("unexpected producer state: {other}"),
                };
                println!("collection_retry={outcome}");
                Some(handoff)
            }
            "completed" => {
                assert!(completed);
                assert!(
                    matches!(
                        retry,
                        Err(foundry_ledger::ProductError::Database(
                            rusqlite::Error::QueryReturnedNoRows
                        ))
                    ),
                    "{retry:?}"
                );
                println!("collection_retry=rejected_completed_claim");
                None
            }
            other => panic!("unexpected work claim state: {other}"),
        }
    } else if completed {
        None
    } else {
        Some(s.collect_code_change(&service, ORDER, KEY).unwrap())
    };
    if !completed {
        let (i, w, b) = handoff.unwrap();
        let mut host_store = child_store(root);
        if action == "accept" {
            let (reached, wait) = std::sync::mpsc::channel();
            let (release, go) = std::sync::mpsc::channel();
            host_store.arm_product_pin_commit_hook(reached, go);
            let root = root.to_owned();
            std::thread::spawn(move || {
                wait.recv().unwrap();
                arm_cut(&root);
                release.send(()).unwrap();
            });
        }
        let mut host = foundry_line::PackReviewHost::with_selected_product_pack(
            &root.join("verify-pack"),
            CountedInspect(root.into()),
            host_store,
            root.join("artifacts"),
            root.join("sessions"),
            root.join("claims"),
        )
        .unwrap()
        .with_source_commit(SOURCE_COMMIT)
        .unwrap();
        host.try_dispatch_selected_product_work(&i, &w, b, KEY)
            .unwrap();
    }
    if action == "inspect" {
        return;
    }
    s.configure_product_artifact_root(root.join("artifacts"))
        .unwrap();
    if action == "finalize" {
        arm_cut(root)
    }
    let result = finalize(&mut s, &service);
    if action == "finalize" {
        return;
    }
    let (status, bytes) = get(&router(child_store(root)), &actor, ORDER, KEY);
    assert_eq!(status, 200, "{}", String::from_utf8_lossy(&bytes));
    let v: Value = serde_json::from_slice(&bytes).unwrap();
    assert_eq!(v["tuple_digest"], result.tuple_digest);
    let intent = approval(&result.result_commit, &result.tuple_digest);
    let digest = sha(actor.as_bytes());
    let proof = s.prepare_approval(&digest, &intent).unwrap();
    if action == "approve" {
        arm_cut(root)
    }
    let (status, receipt) = approval_http(s, &actor, &intent);
    assert_eq!(status, 200);
    let raw: String = reader(&db)
        .query_row(
            "SELECT receipt_json FROM product_outcomes_v1 WHERE operation_id=?1",
            [proof.operation_id()],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(
        serde_json::from_slice::<Value>(&receipt).unwrap()["receipt"],
        serde_json::from_str::<Value>(&raw).unwrap()
    );
    let (status, bytes) = get(&router(child_store(root)), &actor, ORDER, KEY);
    assert_eq!(status, 200);
    let v: Value = serde_json::from_slice(&bytes).unwrap();
    assert_eq!(v["approval_receipt_sha256"], sha(raw.as_bytes()));
    assert_eq!(v["approval_operation_id"], proof.operation_id());
}

fn subprocess(f: &Fixture, action: &str, cut: Option<(&Path, &str)>) -> String {
    let mut cmd = Command::new(std::env::current_exe().unwrap());
    cmd.args(["e03", "--exact", "--test-threads=1", "--nocapture"])
        .env("B3_E03_ROOT", &f.f.root.0)
        .env("B3_E03_ACTION", action);
    let marker = f.f.root.0.join("armed");
    if let Some((library, phase)) = cut {
        cuts::cut(&mut cmd, library, &f.f.db_path, phase);
        cmd.env_remove("B3_CUT_DB")
            .env("B3_CUT_TARGET_FILE", &marker);
    }
    let out = cmd.output().unwrap();
    assert_eq!(
        out.status.code(),
        Some(match cut {
            Some((_, "db-sync")) => 81,
            Some((_, "unlink")) => 82,
            None => 0,
            _ => unreachable!(),
        }),
        "{action} {:?} {} {}",
        cut.map(|(_, p)| p),
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr)
    );
    if cut.is_some() {
        fs::remove_file(marker).unwrap();
    }
    String::from_utf8(out.stdout).unwrap()
}

#[test]
fn e03() {
    if let Some(root) = std::env::var_os("B3_E03_ROOT") {
        return child(Path::new(&root), &std::env::var("B3_E03_ACTION").unwrap());
    }
    let scratch = cuts::root();
    let library = cuts::cut_library(&scratch);
    for (action, phase) in [
        ("collect", "db-sync"),
        ("collect", "unlink"),
        ("accept", "unlink"),
        ("finalize", "db-sync"),
        ("finalize", "unlink"),
        ("approve", "db-sync"),
        ("approve", "unlink"),
    ] {
        let f = reserved();
        if action == "approve" && phase == "unlink" {
            record_delivery(&f);
        }
        seal(&f);
        if action != "collect" {
            subprocess(&f, "collect", None);
        }
        if matches!(action, "finalize" | "approve") {
            subprocess(&f, "inspect", None);
        }
        if action == "approve" {
            subprocess(&f, "finalize", None);
        }
        subprocess(&f, action, Some((&library, phase)));
        drop(f.f.store()); // qualified writer performs any required hot-journal rollback
        let collected = action != "collect" || phase == "unlink";
        let has_result = action == "approve" || (action == "finalize" && phase == "unlink");
        let approved = action == "approve" && phase == "unlink";
        assert_eq!(
            count(&f, "product_run_evaluations_v1"),
            i64::from(collected)
        );
        let db = reader(&f.f.db_path);
        let receipts:i64=db.query_row("SELECT count(*) FROM product_transition_receipts_v1 WHERE operation='code-change-collected'",[],|r|r.get(0)).unwrap();
        assert_eq!(receipts, i64::from(collected));
        assert_eq!(
            count(&f, "product_result_bindings_v1"),
            i64::from(has_result)
        );
        assert_eq!(
            count(&f, "product_approval_result_bindings_v1"),
            i64::from(approved)
        );
        if action == "accept" {
            assert_eq!(count(&f, "product_review_host_accept_v1"), 1);
            assert_eq!(count(&f, "product_review_stages_v1"), 0);
        }
        let cut_rows = support::snapshot(&f.f.db_path);
        let retry = match (action, phase) {
            ("collect", "db-sync") => "collected",
            ("collect" | "accept", "unlink") => "replayed",
            _ => "rejected_completed_claim",
        };
        assert!(subprocess(&f, "recover", None).contains(&format!("collection_retry={retry}")));
        let recovered = support::snapshot(&f.f.db_path);
        for (present, table) in [
            (collected, "product_run_evaluations_v1"),
            (has_result, "product_result_bindings_v1"),
            (approved, "product_outcomes_v1"),
            (true, "product_model_attempts_v2"),
        ] {
            if present {
                assert_eq!(
                    cut_rows[table], recovered[table],
                    "{action}/{phase} {table}"
                )
            }
        }
        assert_eq!(count(&f, "product_approval_result_bindings_v1"), 1);
        let done = read(&f);
        assert_eq!(
            done["delivered_count"],
            i64::from(action == "approve" && phase == "unlink")
        );
        assert!(
            subprocess(&f, "recover", None).contains("collection_retry=rejected_completed_claim")
        );
        assert_eq!(done, read(&f));
        support::assert_snapshot_unchanged(&recovered, &f.f.db_path);
        assert_eq!(fs::read(f.f.root.0.join("stage-calls")).unwrap(), b"1");
        eprintln!(
            "verified {action}/{phase} collection_retry={retry} collection={collected} finalized={has_result} approved={approved}"
        );
    }
    let f = reserved();
    seal(&f);
    f.f.store()
        .collect_code_change(&f.f.service, ORDER, KEY)
        .unwrap();
    // E03.3: a late delivery cannot authenticate a false collection-time count.
    let at_collection = read(&f);
    assert_eq!(at_collection["delivered_count"], 0);
    record_delivery(&f);
    let live: i64 = reader(&f.f.db_path)
        .query_row(
            "SELECT sum(delivered) FROM product_model_attempts_v2 WHERE run=?1",
            [KEY],
            |r| r.get(0),
        )
        .unwrap();
    assert_eq!(live, 1);
    assert_eq!(read(&f), at_collection);
    let original = damage(
        &f,
        "product_run_evaluations_v1",
        "delivered_count",
        1.into(),
    );
    denied(&f, &human(&f), ORDER, KEY, 409, "invalid_evidence");
    unchanged(&f, || {
        assert!(matches!(
            f.f.store().collect_code_change(&f.f.service, ORDER, KEY),
            Err(foundry_ledger::ProductError::Invariant(
                "invalid evaluation evidence"
            ))
        ))
    });
    damage(
        &f,
        "product_run_evaluations_v1",
        "delivered_count",
        original,
    );
    f.f.store()
        .collect_code_change(&f.f.service, ORDER, KEY)
        .unwrap();
    assert_eq!(read(&f), at_collection);
    eprintln!(
        "E03.3 damaged collection-time deliveries=1 after late delivery: GET 409 and replay rejected"
    );
    let prior = damage(
        &f,
        "product_run_evaluations_v1",
        "result_commit",
        "foreign-head".to_owned().into(),
    );
    unchanged(&f, || {
        assert!(
            f.f.store()
                .collect_code_change(&f.f.service, ORDER, KEY)
                .is_err()
        )
    });
    damage(&f, "product_run_evaluations_v1", "result_commit", prior);
    inspect(&f);
    let r = finalize_fixture(&f);
    approve(&f, &r);
    let old = damage(&f, "product_run_evaluations_v1", "patch_bytes", 999.into());
    denied(&f, &human(&f), ORDER, KEY, 409, "invalid_evidence");
    unchanged(&f, || {
        assert!(
            f.f.store()
                .collected_host_result(&f.f.service, ORDER, KEY)
                .is_err()
        )
    });
    damage(&f, "product_run_evaluations_v1", "patch_bytes", old);
    let db = Connection::open(&f.f.db_path).unwrap();
    db.set_db_config(
        rusqlite::config::DbConfig::SQLITE_DBCONFIG_ENABLE_TRIGGER,
        false,
    )
    .unwrap();
    let binding:(String,String,String,String)=db.query_row("SELECT operation_id,result_id,binding_digest,tuple_digest FROM product_approval_result_bindings_v1",[],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?))).unwrap();
    db.execute("DELETE FROM product_approval_result_bindings_v1", [])
        .unwrap();
    denied(&f, &human(&f), ORDER, KEY, 409, "invalid_evidence");
    db.execute(
        "INSERT INTO product_approval_result_bindings_v1 VALUES(?1,?2,?3,?4)",
        params![binding.0, binding.1, binding.2, binding.3],
    )
    .unwrap();
    db.execute("DELETE FROM product_run_evaluations_v1", [])
        .unwrap();
    denied(&f, &human(&f), ORDER, KEY, 409, "invalid_evidence");
    unchanged(&f, || {
        assert!(
            f.f.store()
                .code_change_status(&f.f.service, ORDER, KEY)
                .is_err()
        )
    });
    assert_eq!(count(&f, "product_run_evaluations_v1"), 0);
}
