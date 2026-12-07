#![allow(dead_code)]
//! Private product stores, real scoped HTTP reads and human decision. Charges and
//! delivery acknowledgements are controlled controller inputs, inspection is local.
#![cfg(all(feature = "product-pack-pins", feature = "p2-test-support", unix))]
#[allow(dead_code)]
#[path = "support/b3/mod.rs"]
mod b3;
#[allow(dead_code)]
#[path = "support/b2_w1.rs"]
mod support;
use chrono::{DateTime, Duration, SecondsFormat, Utc};
use foundry_exec::{Attempt, AttemptLedger, Epoch, ExecutionIntent, Generation, OrderId, RunId};
use foundry_ledger::{
    ProductCapability, ProductDelivery, ProductPollCursor, ProductResultExpectation, ProductStore,
    ScopeMutation,
    product::{b3::OperatorRecord, code_change::ModelGrant},
};
use rusqlite::{Connection, OpenFlags, params};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::BTreeMap,
    fs,
    os::unix::fs::PermissionsExt,
    path::{Path, PathBuf},
    process::Command,
};
use support::RuntimeFixture;
include!("support/w2_fixture.rs");
fn setup() -> Fixture {
    let mut f = Fixture::with_runtime(RuntimeFixture::new_b3(), None);
    f.paid = true;
    scope(
        &f.f,
        "owner",
        ProductCapability::ReadArtifact,
        ScopeMutation::Grant,
        "retro-read",
    );
    scope(
        &f.f,
        "owner",
        ProductCapability::ApproveOrder,
        ScopeMutation::Grant,
        "retro-approve",
    );
    f
}
const IMAGE: &str = "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const TOKEN: &str = "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd";
fn key(order: &str) -> String {
    format!("w3-{}", sha(order.as_bytes()))
}

fn admit(f: &Fixture, s: &mut ProductStore, order: &str, task: &str) {
    let d = f.delivery(order, "retrospective fixture", task);
    let cursor = ProductPollCursor {
        connector_id: d.connector_id.clone(),
        query_fingerprint: "retro".into(),
        sweep_id: "retro".into(),
        next_page: 1,
        page_ceiling: 1,
        updated_at: d.observed_updated_at.clone(),
    };
    let now = Utc::now();
    s.persist_intake_page_for_service(&f.f.service, &cursor, std::slice::from_ref(&d), &[], now)
        .unwrap();
    let a = s
        .admit_intake_delivery_for_service(&f.f.service, &d.delivery_id, order, now)
        .unwrap();
    s.mark_intake_acked_for_service(&f.f.service, &d.delivery_id, &a, now)
        .unwrap();
    s.select_order_pack(
        &f.f.owner_session,
        order,
        1,
        f.f.service.source_instance_id(),
        &f.pack,
        0,
        &format!("select-{order}"),
        now,
    )
    .unwrap();
    s.authorize_code_change(
        &f.f.owner_session,
        order,
        1,
        &a.event_hash,
        &sha(task.as_bytes()),
        &format!("authorize-{order}"),
    )
    .unwrap();
}

fn reserve(
    f: &Fixture,
    s: &mut ProductStore,
    order: &str,
    task: &str,
    hold: u32,
    calls: &[(Option<i64>, bool)],
) {
    let cap = i64::from(hold) * 2;
    let grant = ModelGrant {
        grant_id: format!("grant-{order}"),
        provider: "fixture".into(),
        model: "local".into(),
        origin: "https://fixture.invalid".into(),
        disclosure: "admitted-task-checkout-and-tool-results".into(),
        expires_at: Utc::now() + Duration::minutes(9),
        max_calls: 2,
        max_cost_microusd: cap,
        max_input_tokens: hold - 2,
        max_output_tokens: 1,
        input_microusd_per_token: 1,
        output_microusd_per_token: 2,
    };
    reserve_with_grant(f, s, order, task, &grant, calls);
}

fn reserve_with_grant(
    f: &Fixture,
    s: &mut ProductStore,
    order: &str,
    task: &str,
    grant: &ModelGrant,
    calls: &[(Option<i64>, bool)],
) {
    admit(f, s, order, task);
    let op = key(order);
    let receipt = s.code_change_for_producer(&f.f.service, order).unwrap();
    s.provision_b3_order(
        &f.f.owner_session,
        &OperatorRecord {
            installation_id: receipt.installation.clone(),
            database_id: receipt.database.clone(),
            order_id: order.into(),
            lifecycle: 1,
            operator_ceiling_microusd: grant.max_cost_microusd,
            max_attempts: 1,
        },
    )
    .unwrap();
    let claim = s
        .reserve_model_producer(
            &f.f.service,
            &f.f.owner_session,
            &receipt,
            IMAGE,
            &op,
            grant,
        )
        .unwrap();
    let intent = ExecutionIntent {
        order: OrderId(order.into()),
        attempt: Attempt(1),
        run: RunId(1),
        activation: 1,
        generation: Generation(0),
        epoch: Epoch(claim.review_binding().fence as u64),
        recorded_at: Utc::now(),
        external_ref: op.clone(),
    };
    s.producer_attempt_ledger(&f.f.service, &claim, &intent)
        .unwrap()
        .unwrap()
        .consume(&intent.order, intent.attempt, intent.run)
        .unwrap();
    for (i, (cost, delivered)) in calls.iter().enumerate() {
        let req = format!("call-{i}");
        let a = s
            .reserve_model_attempt(
                &f.f.service,
                &claim,
                &op,
                "authorized-producer",
                IMAGE,
                grant,
                &req,
            )
            .unwrap();
        if let Some(cost) = cost {
            s.settle_model_exchange(&grant.grant_id, &op, &req, &a, *cost)
                .unwrap();
        }
        if *delivered {
            s.record_model_exchange_delivery(&grant.grant_id, &op, &req, &a)
                .unwrap();
        }
    }
}

fn collect(f: &Fixture, s: &mut ProductStore, order: &str, finalize: bool) -> Option<String> {
    let op = key(order);
    s.seal_code_change(&f.f.service, order, &op, &f.repo, &f.head)
        .unwrap();
    let (i, w, b) = s.collect_code_change(&f.f.service, order, &op).unwrap();
    if !finalize {
        return None;
    }
    let mut host = foundry_line::PackReviewHost::with_selected_product_pack(
        &f.f.pack,
        Inspect(f.repo.clone()),
        f.f.store(),
        f.f.artifact_root(),
        f.f.session_root(),
        f.f.claim_root(),
    )
    .unwrap()
    .with_source_commit("e3631b1ba40511159b58ff7b2c2c0817a44d2cc5")
    .unwrap();
    host.try_dispatch_selected_product_work(&i, &w, b, &op)
        .unwrap();
    let (host_key, result) = s
        .collected_host_result(&f.f.service, order, &op)
        .unwrap()
        .unwrap();
    s.configure_product_artifact_root(f.f.artifact_root())
        .unwrap();
    let result = s
        .finalize_product_review_result(
            &f.f.service,
            &ProductResultExpectation {
                host_key,
                host_result_digest: foundry_ledger::product_host_result_digest(&result).unwrap(),
            },
        )
        .unwrap();
    Some(result.tuple_digest)
}

fn uncertain(f: &Fixture, s: &mut ProductStore, order: &str) {
    s.mark_code_change_uncertain(&f.f.service, order, &key(order))
        .unwrap();
}

fn oracle(f: &Fixture) -> String {
    let mut s = f.f.store();
    let mut tuple = None;
    for (order, charges) in [("a", [2453, 2523]), ("b", [2483, 2600])] {
        reserve(
            f,
            &mut s,
            order,
            &f.task(),
            4096,
            &[(Some(charges[0]), true), (Some(charges[1]), true)],
        );
        let result = collect(f, &mut s, order, true);
        if order == "a" {
            tuple = result;
        }
    }
    reserve(f, &mut s, "c", &f.task(), 4096, &[(Some(2439), false)]);
    uncertain(f, &mut s, "c");
    s.issue_approval_grant(
        &f.f.owner_session,
        "human",
        &sha(TOKEN.as_bytes()),
        "a",
        Utc::now(),
    )
    .unwrap();
    tuple.unwrap()
}

fn router(f: &Fixture) -> axum::Router {
    foundry_serve::http::product_router(foundry_serve::auth_http::ProductHttpState::new(
        f.f.store(),
    ))
}
async fn send<S: axum::ServiceExt<axum::http::Request<axum::body::Body>>>(
    mut app: S,
    r: axum::http::Request<axum::body::Body>,
) -> S::Response
where
    S::Error: std::fmt::Debug,
{
    futures::future::poll_fn(|cx| app.poll_ready(cx))
        .await
        .unwrap();
    app.call(r).await.unwrap()
}
fn request(app: axum::Router, r: axum::http::Request<axum::body::Body>) -> (u16, Vec<u8>) {
    let retro = r.uri().path() == "/b3/retrospective";
    tokio::runtime::Builder::new_current_thread()
        .build()
        .unwrap()
        .block_on(async {
            let res = send(app, r).await;
            if retro {
                assert_eq!(res.headers()["cache-control"], "no-store");
            }
            (
                res.status().as_u16(),
                axum::body::to_bytes(res.into_body(), 4_000_000)
                    .await
                    .unwrap()
                    .to_vec(),
            )
        })
}
fn approve(app: axum::Router, bearer: &str, head: &str, tuple: &str) {
    let body = json!({"grant_id":"human","grant_token":TOKEN,"expected_source_revision":1,"expected_attempt":1,
        "run_id":1,"generation":0,"artifact_digest":head,"tuple_digest":tuple,"intent":"approve inspected patch"});
    let r = axum::http::Request::post("/api/product/orders/a/approve")
        .header("Authorization", format!("Bearer {bearer}"))
        .header("idempotency-key", "decision")
        .header("Content-Type", "application/json")
        .body(axum::body::Body::from(body.to_string()))
        .unwrap();
    let (status, bytes) = request(app, r);
    assert_eq!(status, 200, "{}", String::from_utf8_lossy(&bytes));
}
fn get(app: axum::Router, bearer: &str, uri: &str) -> (u16, Vec<u8>) {
    observed_request(
        app,
        axum::http::Request::get(uri)
            .header("Authorization", format!("Bearer {bearer}"))
            .body(axum::body::Body::empty())
            .unwrap(),
    )
}
fn observed_request(app: axum::Router, r: axum::http::Request<axum::body::Body>) -> (u16, Vec<u8>) {
    let marker = std::env::var_os("B3_RETRO_ARMED").map(PathBuf::from);
    if let Some(path) = &marker {
        fs::write(path, []).unwrap();
    }
    let result = request(app, r);
    if let Some(path) = marker {
        fs::remove_file(path).unwrap();
    }
    result
}

fn uri(f: &Fixture, from: DateTime<Utc>, to: DateTime<Utc>) -> String {
    let repo:String=reader(&f.f.db_path).query_row("SELECT repository_key FROM product_scope_source_instances_v1 WHERE source_instance_id=?1",[SOURCE],|r|r.get(0)).unwrap();
    format!(
        "/b3/retrospective?query_id=run_outcomes_cost_v1&source_instance_id={SOURCE}&repository_key={repo}&from={}&to={}",
        from.to_rfc3339_opts(SecondsFormat::Nanos, true),
        to.to_rfc3339_opts(SecondsFormat::Nanos, true)
    )
}
fn window(f: &Fixture) -> String {
    uri(
        f,
        f.f.now - Duration::hours(1),
        f.f.now + Duration::hours(1),
    )
}
fn manifest(f: &Fixture) -> BTreeMap<PathBuf, String> {
    fn visit(path: &Path, out: &mut BTreeMap<PathBuf, String>) {
        if path.is_dir() {
            for entry in fs::read_dir(path).unwrap() {
                visit(&entry.unwrap().path(), out);
            }
        } else if path.is_file() {
            out.insert(path.to_owned(), sha(&fs::read(path).unwrap()));
        }
    }
    let mut out = BTreeMap::new();
    for path in [f.f.artifact_root(), f.f.pack.clone()] {
        visit(&path, &mut out);
    }
    let repo = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    for path in [
        "docs/acceptance/w3/w23cand",
        "docs/acceptance/w3/w33-run5-pid-evidence",
        "docs/acceptance/b3/w1-contract.md",
        "deploy/broker.py",
    ] {
        visit(&repo.join(path), &mut out);
    }
    // These two required files have historical names outside the filter below.
    for path in [
        "docs/acceptance/w1/evidence.json",
        "docs/acceptance/w4/w41-run/w1-v3-preimage.manifest",
    ] {
        let path = repo.join(path);
        let hash = sha(&fs::read(&path).unwrap());
        out.insert(path, hash);
    }
    // Hash the retained manifests and pinned image IDs across all four
    // historical evidence trees. Raw historical logs are outside this census.
    fn historical(dir: &Path, out: &mut BTreeMap<PathBuf, String>) {
        for entry in fs::read_dir(dir).unwrap() {
            let entry = entry.unwrap();
            let ty = entry.file_type().unwrap();
            if ty.is_dir() {
                historical(&entry.path(), out);
            } else if ty.is_file() {
                let name = entry.file_name();
                let name = name.to_string_lossy();
                if name == "SHA256SUMS"
                    || name.ends_with(".sha256")
                    || name == "image.id"
                    || name.ends_with("manifest.json")
                {
                    visit(&entry.path(), out);
                }
            }
        }
    }
    for tree in ["w1", "w2", "w3", "w4"] {
        historical(&repo.join("docs/acceptance").join(tree), &mut out);
    }
    out
}
fn checked(f: &Fixture, uri: &str, status: u16) -> (Vec<u8>, Value) {
    checked_on(f, router(f), uri, status)
}
fn checked_on(f: &Fixture, app: axum::Router, uri: &str, status: u16) -> (Vec<u8>, Value) {
    checked_read(f, status, || get(app, &f.f.owner_bearer, uri))
}
fn checked_read(
    f: &Fixture,
    status: u16,
    read: impl FnOnce() -> (u16, Vec<u8>),
) -> (Vec<u8>, Value) {
    let rows = support::snapshot(&f.f.db_path);
    let db = sha(&fs::read(&f.f.db_path).unwrap());
    let files = manifest(f);
    let (code, bytes) = read();
    assert_eq!(code, status, "{}", String::from_utf8_lossy(&bytes));
    support::assert_snapshot_unchanged(&rows, &f.f.db_path);
    assert_eq!(db, sha(&fs::read(&f.f.db_path).unwrap()));
    assert_eq!(files, manifest(f));
    let value = serde_json::from_slice(&bytes).unwrap();
    (bytes, value)
}

fn rejection(f: &Fixture, uri: &str, status: u16, error: &str) {
    let (bytes, _) = checked(f, uri, status);
    assert_eq!(bytes, json!({"error":error}).to_string().as_bytes());
}
fn record(label: &str, bytes: &[u8]) {
    let dir = b3::root();
    fs::write(dir.join("report.json"), bytes).unwrap();
    eprintln!("{label} report SHA-256 {} at {}", sha(bytes), dir.display());
}

// Recompute the frozen input hash independently of the grouping implementation.
// SQL supplies the typed producer census and attempts. The independent W3 GET
// supplies the complete evaluation, including the actual completed receipt.
fn oracle_inputs(f: &Fixture, filters: &Value) -> Vec<u8> {
    let db = reader(&f.f.db_path);
    let mut q=db.prepare("SELECT p.order_id,p.operation_key,p.state,t.lifecycle,e.at,t.receipt
        FROM product_producers_v1 p JOIN product_code_tasks_v1 t USING(order_id)
        JOIN product_producer_events_v1 e USING(order_id) WHERE e.state='reserved' ORDER BY p.operation_key").unwrap();
    let mut rows = q.query([]).unwrap();
    let mut inputs = Vec::new();
    while let Some(r) = rows.next().unwrap() {
        let order: String = r.get(0).unwrap();
        let op: String = r.get(1).unwrap();
        let state: String = r.get(2).unwrap();
        let at = r
            .get::<_, String>(4)
            .unwrap()
            .parse::<DateTime<Utc>>()
            .unwrap();
        let task: Value = serde_json::from_str(&r.get::<_, String>(5).unwrap()).unwrap();
        let mut attempts = db
            .prepare(
                "SELECT json_object('grant_id',grant_id,'run',run,'request_id',request_id,
            'attempt',attempt,'reserved',reserved,'state',state,'actual',actual,'held_microusd',
            CASE WHEN actual IS NULL THEN reserved ELSE 0 END,'delivered',delivered)
            FROM product_model_attempts_v2 WHERE run=?1 ORDER BY grant_id,run,request_id,attempt",
            )
            .unwrap();
        let calls = attempts
            .query_map([&op], |r| r.get::<_, String>(0))
            .unwrap()
            .map(|s| serde_json::from_str::<Value>(&s.unwrap()).unwrap())
            .collect::<Vec<_>>();
        inputs.push(json!({"order_id":order,"operation_key":op,"producer_state":state,"lifecycle":r.get::<_,i64>(3).unwrap(),
            "reserved_at":at.to_rfc3339_opts(SecondsFormat::Nanos,true),"eligibility":"eligible","task_sha256":task["task_sha256"],
            "base_commit":task["base_commit"],"pack_digest":task["pack_digest"],"evaluation":null,"attempts":calls}));
    }
    drop(rows);
    drop(q);
    drop(db);
    for input in &mut inputs {
        if input["producer_state"] == "collected" {
            let order = input["order_id"].as_str().unwrap();
            let op = input["operation_key"].as_str().unwrap();
            input["evaluation"] =
                checked(f, &format!("/b3/orders/{order}/runs/{op}/evaluation"), 200).1;
        }
    }
    assert_eq!(inputs.len(), 3);
    let mut operands = json!({"query_id":"run_outcomes_cost_v1","version":1,"installation_id":f.f.config.installation_id,
        "database_id":f.f.config.database_id,"filters":filters,"inputs":inputs});
    operands.sort_all_objects();
    serde_json::to_vec(&operands).unwrap()
}
#[test]
fn l01() {
    let f = setup();
    let tuple = oracle(&f);
    approve(router(&f), &f.f.owner_bearer, &f.head, &tuple);
    let query = window(&f);
    let (bytes, v) = checked(&f, &query, 200);
    assert_eq!(v["eligible_runs"], 3);
    assert_eq!(
        v["approval"],
        json!({"numerator":1,"denominator":2,"rate":[1,2]})
    );
    assert_eq!(v["excluded_active"], 0);
    assert_eq!(v["packs"].as_array().unwrap().len(), 1);
    let (approved,finalized):(i64,i64)=reader(&f.f.db_path).query_row(
        "SELECT (SELECT count(*) FROM product_approval_result_bindings_v1),(SELECT count(*) FROM product_result_bindings_v1)",[],
        |r|Ok((r.get(0)?,r.get(1)?))).unwrap();
    assert_eq!((approved, finalized), (1, 2));
    let p = &v["packs"][0];
    assert_eq!(p["approval"], v["approval"]);
    assert_eq!(p["unavailable_comparability"], 1);
    for (field, n) in [
        ("collected", 2),
        ("evaluated", 2),
        ("uncertain", 1),
        ("missing_evaluations", 1),
        ("approved", 1),
        ("pending_human", 1),
        ("review_unavailable", 1),
        ("decision_unavailable", 1),
        ("call_count", 5),
        ("delivered_count", 4),
        ("known_microusd", 12498),
        ("held_microusd", 0),
        ("final_cost_microusd", 12498),
    ] {
        assert_eq!(p[field], n, "{field}");
    }
    let group = &p["reproduction"][0];
    assert_eq!(group["evaluated_runs"], 2);
    assert_eq!(group["patches"][0]["distinct_producers"], 2);
    assert_eq!(group["task_sha256"], sha(f.task().as_bytes()));
    assert_eq!(group["base_commit"], f.base);
    assert_eq!(group["pack_digest"], f.pack);
    let conn = reader(&f.f.db_path);
    for (order, expected) in [("a", 4976), ("b", 5083), ("c", 2439)] {
        let op = key(order);
        let (n,d,c):(i64,i64,i64)=conn.query_row("SELECT count(*),sum(delivered),sum(actual) FROM product_model_attempts_v2 WHERE run=?1",[&op],
            |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).unwrap();
        let run = p["runs"]
            .as_array()
            .unwrap()
            .iter()
            .find(|r| r["operation_key"] == op)
            .unwrap();
        assert_eq!(c, expected);
        assert_eq!(run["known_microusd"], c);
        assert_eq!(run["call_count"], n);
        assert_eq!(run["delivered_count"], d);
        if order == "c" {
            assert_eq!(d, 0);
            assert!(run["collection_snapshot"].is_null());
        } else {
            assert_eq!(run["collection_snapshot"]["known_microusd"], c);
        }
    }
    assert_eq!(bytes, serde_json::to_vec(&v).unwrap());
    assert_eq!(bytes, checked(&f, &query, 200).0);
    let operands = oracle_inputs(&f, &v["filters"]);
    assert_eq!(v["input_sha256"], sha(&operands));
    assert_eq!(operands, oracle_inputs(&f, &v["filters"]));
    record("L01 operands", &operands);
    record("L01", &bytes);
}

#[test]
fn l02() {
    wide_pack_totals();
    let mut f = setup();
    let tuple = oracle(&f);
    approve(router(&f), &f.f.owner_bearer, &f.head, &tuple);
    let mut s = f.f.store();
    reserve(&f, &mut s, "exposed", &f.task(), 128, &[(None, false)]);
    uncertain(&f, &mut s, "exposed");
    reserve(&f, &mut s, "active", &f.task(), 128, &[(Some(97), true)]);
    let query = window(&f);
    let (_, v) = checked(&f, &query, 200);
    assert_eq!(v["eligible_runs"], 4);
    assert_eq!(v["excluded_active"], 1);
    assert_eq!(v["approval"]["rate"], json!([1, 2]));
    let p = &v["packs"][0];
    for (field, n) in [
        ("known_microusd", 12498),
        ("held_microusd", 128),
        ("uncertain_calls", 1),
        ("call_count", 6),
        ("delivered_count", 4),
    ] {
        assert_eq!(p[field], n);
    }
    assert!(p["final_cost_microusd"].is_null());
    let db = reader(&f.f.db_path);
    // Each collected operation has three producer events. A direct join of
    // events to attempts demonstrably repeats its charges in this specimen.
    let multiplied:i64=db.query_row("SELECT sum(a.actual) FROM product_model_attempts_v2 a
        JOIN product_producers_v1 p ON p.operation_key=a.run JOIN product_producer_events_v1 e USING(order_id)
        WHERE p.state IN ('collected','uncertain')",[],|r|r.get(0)).unwrap();
    assert_eq!(multiplied, 3 * (4976 + 5083) + 2 * 2439);
    let held: (String, i64, Option<i64>, i64) = db
        .query_row(
            "SELECT state,reserved,actual,delivered FROM product_model_attempts_v2 WHERE run=?1",
            [key("exposed")],
            |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?, r.get(3)?)),
        )
        .unwrap();
    assert_eq!(held, ("uncertain".to_owned(), 128, None, 0));
    let at:String=reader(&f.f.db_path).query_row("SELECT at FROM product_producer_events_v1 WHERE order_id='exposed' AND state='reserved'",[],|r|r.get(0)).unwrap();
    let at = at.parse::<DateTime<Utc>>().unwrap();
    let (_, single) = checked(&f, &uri(&f, at, at + Duration::nanoseconds(1)), 200);
    assert_eq!(single["eligible_runs"], 1);
    assert_eq!(
        single["approval"],
        json!({"denominator":0,"numerator":0,"rate":null})
    );
    let (_, empty) = checked(&f, &uri(&f, at - Duration::nanoseconds(1), at), 200);
    assert_eq!(empty["eligible_runs"], 0);
    assert_eq!(empty["packs"], json!([]));
    assert_eq!(empty["approval"], single["approval"]);
    let start = f.f.now - Duration::days(31);
    checked(&f, &uri(&f, start, f.f.now), 200);
    rejection(
        &f,
        &uri(&f, start, f.f.now + Duration::nanoseconds(1)),
        422,
        "query_limit",
    );
    reserve(
        &f,
        &mut s,
        "other-task",
        &f.task().replace("Add a line", "Append a line"),
        128,
        &[],
    );
    collect(&f, &mut s, "other-task", false);
    let original = f.pack.clone();
    (f.f.pack, f.pack) =
        support::y_pack_with_changed_lenses(&f.f.pack, &f.f.root.0.join("second-pack"));
    s.change_pack_approval(
        &f.f.owner_session,
        SOURCE,
        &f.pack,
        0,
        true,
        "second-pack",
        Utc::now(),
    )
    .unwrap();
    let mut s = f.f.store();
    reserve(&f, &mut s, "other-pack", &f.task(), 128, &[]);
    collect(&f, &mut s, "other-pack", false);
    let (bytes, v) = checked(&f, &query, 200);
    assert_eq!(v["packs"].as_array().unwrap().len(), 2);
    let p = v["packs"]
        .as_array()
        .unwrap()
        .iter()
        .find(|p| p["pack_digest"] == original)
        .unwrap();
    let groups = p["reproduction"].as_array().unwrap();
    assert_eq!(groups.len(), 2);
    assert_ne!(groups[0]["task_sha256"], groups[1]["task_sha256"]);
    assert_eq!(
        groups[0]["patches"][0]["patch_sha256"],
        groups[1]["patches"][0]["patch_sha256"]
    );
    let new_pack = v["packs"]
        .as_array()
        .unwrap()
        .iter()
        .find(|p| p["pack_digest"] == f.pack)
        .unwrap();
    assert_eq!(
        new_pack["reproduction"][0]["patches"][0]["patch_sha256"],
        groups[0]["patches"][0]["patch_sha256"]
    );
    assert_eq!(
        new_pack["reproduction"][0]["patches"][0]["distinct_producers"],
        1
    );
    let mut counts = groups
        .iter()
        .map(|g| g["patches"][0]["distinct_producers"].as_i64().unwrap())
        .collect::<Vec<_>>();
    counts.sort();
    assert_eq!(counts, [1, 2]);
    let (_, filtered) = checked(&f, &format!("{query}&pack_digest={}", f.pack), 200);
    assert_eq!(filtered["eligible_runs"], 1);
    assert_eq!(filtered["excluded_active"], 0);
    assert_eq!(bytes, checked(&f, &query, 200).0);
    record("L02", &bytes);
    cap_boundary();
}
fn wide_pack_totals() {
    #[derive(serde::Deserialize)]
    struct Totals {
        known_microusd: i128,
        held_microusd: i128,
        final_cost_microusd: Option<i128>,
    }
    #[derive(serde::Deserialize)]
    struct Response {
        packs: Vec<Totals>,
    }
    let f = setup();
    let query = window(&f);
    let mut s = f.f.store();
    let totals = || {
        let (bytes, _) = checked(&f, &query, 200);
        let response: Response = serde_json::from_slice(&bytes).unwrap();
        let [pack]: [Totals; 1] = response.packs.try_into().ok().unwrap();
        (
            pack.known_microusd,
            pack.held_microusd,
            pack.final_cost_microusd,
        )
    };
    let max = i64::MAX;
    let orders = ["wide-a", "wide-b", "wide-c"];
    for (i, order) in orders.iter().enumerate() {
        // (2^32 - 1) * 2^31 + (2^31 - 1) = i64::MAX.
        let grant = ModelGrant {
            grant_id: format!("grant-{order}"),
            provider: "fixture".into(),
            model: "local".into(),
            origin: "https://fixture.invalid".into(),
            disclosure: "admitted-task-checkout-and-tool-results".into(),
            expires_at: Utc::now() + Duration::minutes(9),
            max_calls: 2,
            max_cost_microusd: max,
            max_input_tokens: u32::MAX,
            max_output_tokens: 1,
            input_microusd_per_token: 1 << 31,
            output_microusd_per_token: (1 << 31) - 1,
        };
        reserve_with_grant(&f, &mut s, order, &f.task(), &grant, &[(None, false)]);
        uncertain(&f, &mut s, order);
        if i == 1 {
            assert_eq!(totals(), (0, 2 * i128::from(max), None));
        }
    }
    let total = 3 * i128::from(max);
    assert_eq!(totals(), (0, total, None));
    for order in orders {
        let op = key(order);
        let attempt: String = reader(&f.f.db_path)
            .query_row(
                "SELECT attempt FROM product_model_attempts_v2 WHERE run=?1",
                [&op],
                |r| r.get(0),
            )
            .unwrap();
        s.settle_model_exchange(&format!("grant-{order}"), &op, "call-0", &attempt, max)
            .unwrap();
    }
    assert_eq!(totals(), (total, 0, Some(total)));
}

// A second source generation on the same repository. The read grant belongs to
// the original source. The two authenticated requests must continue to differ.
fn hidden(f: &mut Fixture, order: &str) -> String {
    use foundry_ledger::{ProductServiceAction as Action, ProductServiceGrant, RepositoryIdentity};
    let mut s = f.f.store();
    let now = Utc::now();
    let source = s
        .configure_scoped_source(
            &f.f.owner_session,
            "github-primary",
            RepositoryIdentity::canonicalized("acme", "github", "https://api.github.com", "repo:1")
                .unwrap(),
            "acme",
            "project",
            "repo:1",
            "second-generation",
            true,
            1,
            "hidden-source",
            now,
        )
        .unwrap()
        .source_instance_id;
    let admin = fs::read_to_string(f.f.root.0.join("admin-verifier")).unwrap();
    for (rev, cap) in [
        ProductCapability::ReadOrder,
        ProductCapability::AuthorizeTask,
    ]
    .into_iter()
    .enumerate()
    {
        s.change_product_scope(
            &admin,
            "owner",
            &source,
            cap,
            ScopeMutation::Grant,
            rev as i64,
            &format!("hidden-{}", cap.as_str()),
            now,
        )
        .unwrap();
    }
    let actions = [
        Action::IntakeRead,
        Action::AdmitDelivery,
        Action::AckDelivery,
        Action::DriveReview,
    ]
    .into_iter()
    .map(|action| ProductServiceGrant {
        source_instance_id: source.clone(),
        action,
    })
    .collect::<Vec<_>>();
    s.manage_product_service(
        &f.f.owner_session,
        "hidden-service",
        &actions,
        true,
        now + Duration::hours(1),
        0,
        "hidden-actions",
        now,
    )
    .unwrap();
    let token = s
        .issue_product_service_credential(
            &f.f.owner_session,
            "hidden-service",
            1,
            now + Duration::minutes(45),
            "hidden-token",
            now,
        )
        .unwrap();
    f.f.service = s
        .authenticate_product_service_for_action(
            token.expose_once_to_file_writer(),
            "github-primary",
            "https://api.github.com",
            "repo:1",
            Action::DriveReview,
            now,
        )
        .unwrap();
    s.change_pack_approval(
        &f.f.owner_session,
        &source,
        &f.pack,
        0,
        true,
        "hidden-pack",
        now,
    )
    .unwrap();
    reserve(f, &mut s, order, &f.task(), 128, &[(Some(119), false)]);
    uncertain(f, &mut s, order);
    source
}

#[test]
fn l03() {
    #[cfg(target_os = "linux")]
    if std::env::var_os("B3_RETRO_ARMED").is_none() {
        let dir = b3::root();
        let witness = dir.join("socket-witness.so");
        assert!(
            Command::new("cc")
                .args(["-shared", "-fPIC", "-Wall", "-Werror", "-o"])
                .arg(&witness)
                .arg(
                    Path::new(env!("CARGO_MANIFEST_DIR"))
                        .join("tests/support/b3/read_socket_witness.c")
                )
                .arg("-ldl")
                .status()
                .unwrap()
                .success()
        );
        let log = dir.join("socket-operations");
        fs::write(&log, []).unwrap();
        assert!(
            Command::new(std::env::current_exe().unwrap())
                .args(["--exact", "l03", "--test-threads=1", "--nocapture"])
                .env("LD_PRELOAD", witness)
                .env("B3_RETRO_ARMED", dir.join("armed"))
                .env("B3_RETRO_OBSERVATIONS", &log)
                .status()
                .unwrap()
                .success()
        );
        // One local unconnected socket construction by the positive control.
        assert_eq!(fs::read(&log).unwrap(), b"x");
        eprintln!("L03 socket witness: 1 positive control, 0 observed operations during GETs");
        return;
    }
    #[cfg(target_os = "linux")]
    {
        let marker = PathBuf::from(std::env::var_os("B3_RETRO_ARMED").unwrap());
        fs::write(&marker, []).unwrap();
        let _local_control = std::os::unix::net::UnixDatagram::unbound();
        fs::remove_file(marker).unwrap();
    }
    let mut f = setup();
    let authorized_empty = window(&f);
    let (_, empty) = checked(&f, &authorized_empty, 200);
    assert_eq!(empty["eligible_runs"], 0);
    let empty_operands = json!({"query_id":"run_outcomes_cost_v1","version":1,"filters":empty["filters"],
        "installation_id":f.f.config.installation_id,"database_id":f.f.config.database_id,"inputs":[]});
    let mut sorted = empty_operands;
    sorted.sort_all_objects();
    assert_eq!(
        empty["input_sha256"],
        sha(&serde_json::to_vec(&sorted).unwrap())
    );
    rejection(
        &f,
        &authorized_empty.replace(SOURCE, "absent"),
        404,
        "unavailable",
    );
    let app = router(&f);
    let (err, _) = checked_read(&f, 401, || {
        get(app.clone(), &"0".repeat(64), &authorized_empty)
    });
    assert_eq!(err, br#"{"error":"unauthenticated"}"#);
    let body = axum::http::Request::get(&authorized_empty)
        .header("Authorization", format!("Bearer {}", f.f.owner_bearer))
        .body(axum::body::Body::from("SELECT 1"))
        .unwrap();
    let (err, _) = checked_read(&f, 400, || observed_request(app, body));
    assert_eq!(err, br#"{"error":"invalid_request"}"#);
    let tuple = oracle(&f);
    let mut s = f.f.store();
    reserve(&f, &mut s, "late", &f.task(), 128, &[(None, false)]);
    uncertain(&f, &mut s, "late");
    let query = window(&f);
    let phc =
        foundry_ledger::product_identity::ProductPasswordKdf::hash("retro-fixture-reader").unwrap();
    s.create_account(&f.f.owner_session, "readonly", "approver", &phc, Utc::now())
        .unwrap();
    scope(
        &f.f,
        "readonly",
        ProductCapability::ReadArtifact,
        ScopeMutation::Grant,
        "only-read",
    );
    let ro = s
        .login("readonly", "retro-fixture-reader", Utc::now())
        .unwrap();
    let ro_app = router(&f);
    let (read_only_bytes, _) = checked_read(&f, 200, || get(ro_app, ro.bearer(), &query));
    let (pre, p) = checked(&f, &query, 200);
    assert_eq!(pre, read_only_bytes);
    assert_eq!(pre, checked(&f, &query, 200).0);
    let read = router(&f);
    let write = router(&f);
    let frozen_files = manifest(&f);
    let pre_rows = support::snapshot(&f.f.db_path);
    let barrier = std::sync::Barrier::new(2);
    let race = std::thread::scope(|scope| {
        let handle = scope.spawn(|| {
            barrier.wait();
            approve(write, &f.f.owner_bearer, &f.head, &tuple);
        });
        barrier.wait();
        let raced = get(read, &f.f.owner_bearer, &query);
        handle.join().unwrap();
        assert_eq!(raced.0, 200);
        raced.1
    });
    let (post, after) = checked(&f, &query, 200);
    let post_rows = support::snapshot(&f.f.db_path);
    assert_eq!(frozen_files, manifest(&f));
    for table in [
        "product_model_attempts_v2",
        "product_model_grants_v2",
        "product_exec_budget_v1",
        "product_exec_runs_v1",
        "product_exec_stops_v1",
        "product_run_evaluations_v1",
        "product_scope_policy_state_v1",
        "product_scope_grants_v1",
        "product_result_bindings_v1",
    ] {
        assert_eq!(pre_rows[table], post_rows[table], "{table}");
    }
    assert_eq!(
        post_rows["product_approval_result_bindings_v1"].len(),
        pre_rows["product_approval_result_bindings_v1"].len() + 1
    );
    assert!(race == pre || race == post);
    assert_ne!(p["input_sha256"], after["input_sha256"]);
    assert_eq!(p["approval"]["rate"], json!([0, 2]));
    assert_eq!(after["approval"]["rate"], json!([1, 2]));
    assert_eq!(post, checked(&f, &query, 200).0);
    record("L03 pre-decision", &pre);
    record("L03 race", &race);
    record("L03 post-decision", &post);
    let a: String = reader(&f.f.db_path)
        .query_row(
            "SELECT attempt FROM product_model_attempts_v2 WHERE run=?1",
            [key("late")],
            |r| r.get(0),
        )
        .unwrap();
    s.settle_model_exchange("grant-late", &key("late"), "call-0", &a, 77)
        .unwrap();
    let (settled, v) = checked(&f, &query, 200);
    assert_ne!(v["input_sha256"], after["input_sha256"]);
    assert_eq!(v["packs"][0]["known_microusd"], 12575);
    assert_eq!(v["packs"][0]["held_microusd"], 0);
    assert_eq!(settled, checked(&f, &query, 200).0);
    record("L03 settled", &settled);
    for _ in 0..2 {
        rejection(
            &f,
            &query.replace("run_outcomes_cost_v1", "unknown"),
            400,
            "invalid_request",
        );
        for extra in [
            "filter=other",
            "cursor=1",
            "sql=SELECT%201",
            "query_id=run_outcomes_cost_v1",
        ] {
            rejection(&f, &format!("{query}&{extra}"), 400, "invalid_request");
        }
        rejection(&f, &query.replace(SOURCE, "absent"), 404, "unavailable");
    }
    rejection(&f, &query.replace(SOURCE, "%ff"), 400, "invalid_request");
    rejection(&f, &query.replace(SOURCE, "%zz"), 400, "invalid_request");
    let source = hidden(&mut f, "hidden");
    assert_eq!(settled, checked(&f, &query, 200).0);
    let other = query.replace(SOURCE, &source);
    rejection(&f, &other, 404, "unavailable");
    let admin = fs::read_to_string(f.f.root.0.join("admin-verifier")).unwrap();
    for (rev, op) in [(2, ScopeMutation::Grant), (3, ScopeMutation::Revoke)] {
        s.change_product_scope(
            &admin,
            "owner",
            &source,
            ProductCapability::ReadArtifact,
            op,
            rev,
            &format!("visibility-{rev}"),
            Utc::now(),
        )
        .unwrap();
        if rev == 2 {
            let (_, visible) = checked(&f, &other, 200);
            assert_eq!(visible["eligible_runs"], 1);
            assert_eq!(visible["packs"][0]["known_microusd"], 119);
            let fault = Connection::open(&f.f.db_path).unwrap();
            let app = router(&f);
            assert_eq!(
                fault
                    .execute(
                        "UPDATE product_model_attempts_v2 SET actual=-1 WHERE run=?1",
                        [key("hidden")]
                    )
                    .unwrap(),
                1
            );
            assert_eq!(
                checked_on(&f, app.clone(), &other, 409).0,
                br#"{"error":"invalid_evidence"}"#
            );
            assert_eq!(settled, checked_on(&f, app, &query, 200).0);
            fault
                .execute(
                    "UPDATE product_model_attempts_v2 SET actual=119 WHERE run=?1",
                    [key("hidden")],
                )
                .unwrap();
        } else {
            for _ in 0..2 {
                rejection(&f, &other, 404, "unavailable");
            }
        }
        assert_eq!(settled, checked(&f, &query, 200).0);
    }
    // The already-mounted route must reopen its original inode on every GET.
    let app = router(&f);
    let path = &f.f.db_path;
    let moved = path.with_extension("relocated");
    let before = sha(&fs::read(path).unwrap());
    let frozen = manifest(&f);
    fs::rename(path, &moved).unwrap();
    let denied = get(app.clone(), &f.f.owner_bearer, &query);
    assert_eq!(denied, (503, br#"{"error":"store_unavailable"}"#.to_vec()));
    assert!(!path.exists());
    assert_eq!(sha(&fs::read(&moved).unwrap()), before);
    fs::rename(&moved, path).unwrap();
    assert_eq!(frozen, manifest(&f));
    assert_eq!(settled, checked_on(&f, app.clone(), &query, 200).0);

    let outside = uri(&f, f.f.now - Duration::days(2), f.f.now - Duration::days(1));
    let (empty_bytes, empty) = checked_on(&f, app.clone(), &outside, 200);
    assert_eq!(empty["eligible_runs"], 0);
    assert_eq!(empty["packs"], json!([]));
    let fault = Connection::open(path).unwrap();
    assert_eq!(
        fault
            .execute(
                "UPDATE product_transition_receipts_v1 SET expected_predecessor=0
         WHERE order_id='late' AND operation='code-change-reserved' AND expected_predecessor>0",
                []
            )
            .unwrap(),
        1
    );
    assert_eq!(
        checked_on(&f, app.clone(), &query, 409).0,
        br#"{"error":"invalid_evidence"}"#
    );
    assert_eq!(checked_on(&f, app, &outside, 200).0, empty_bytes);
}

fn cap_boundary() {
    use foundry_ledger::PackRegistryConfig;
    let mut f = setup();
    let query = window(&f);
    let mut s = f.f.store();
    reserve(&f, &mut s, "one", &f.task(), 128, &[]);
    uncertain(&f, &mut s, "one");
    let (_, small) = checked(&f, &query, 200);
    // This paid producer sorts first among the 1,001 keys (asserted below).
    let early = "early-94163";
    let source = hidden(&mut f, early);
    let large = query.replace(SOURCE, &source);
    let admin = fs::read_to_string(f.f.root.0.join("admin-verifier")).unwrap();
    s.change_product_scope(
        &admin,
        "owner",
        &source,
        ProductCapability::ReadArtifact,
        ScopeMutation::Grant,
        2,
        "read-large",
        Utc::now(),
    )
    .unwrap();
    let app = router(&f);
    let fixture = Connection::open(&f.f.db_path).unwrap();
    fixture.pragma_update(None, "foreign_keys", true).unwrap();
    f.paid = false;
    for i in 1..=1000 {
        if i % 25 == 1 {
            // A distinct pack per batch keeps fixture writer pin-history checks small.
            (f.f.pack, f.pack) = support::y_pack_with_changed_lenses(
                &f.f.pack,
                &f.f.root.0.join(format!("batch-pack-{i}")),
            );
            s = s.with_product_registry(PackRegistryConfig {
                snapshots: [(f.pack.clone(), f.f.pack.clone())].into_iter().collect(),
            });
            s.change_pack_approval(
                &f.f.owner_session,
                &source,
                &f.pack,
                0,
                true,
                &format!("batch-{i}"),
                Utc::now(),
            )
            .unwrap();
        }
        let order = format!("boundary-{i}");
        admit(&f, &mut s, &order, &f.task());
        s.provision_b3_order(
            &f.f.owner_session,
            &OperatorRecord {
                installation_id: f.f.config.installation_id.clone(),
                database_id: f.f.config.database_id.clone(),
                order_id: order.clone(),
                lifecycle: 1,
                operator_ceiling_microusd: 0,
                max_attempts: 1,
            },
        )
        .unwrap();
        s.reserve_code_change(&f.f.service, &order, &key(&order))
            .unwrap();
        // Cardinality-only fixture. The ordinary engine consumes this triple
        // in the paid oracle. Seed it directly for these zero-cost producers.
        fixture
            .execute("INSERT INTO product_exec_runs_v1 VALUES(?1,1,1)", [&order])
            .unwrap();
        uncertain(&f, &mut s, &order);
        if i % 100 == 0 {
            eprintln!("L02 cardinality populated {i}");
        }
        if i == 999 {
            let (_, v) = checked_on(&f, app.clone(), &large, 200);
            assert_eq!(v["eligible_runs"], 1000);
            assert_eq!(
                v["packs"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .map(|p| p["runs"].as_array().unwrap().len())
                    .sum::<usize>(),
                1000
            );
        }
    }
    let (bytes, _) = checked_on(&f, app.clone(), &large, 422);
    assert_eq!(bytes, br#"{"error":"query_limit"}"#);
    let (count, first): (usize, String) = fixture.query_row(
        "SELECT count(DISTINCT p.operation_key), min(p.operation_key) FROM product_producers_v1 p
         JOIN product_scope_order_provenance_v1 s USING(order_id)
         WHERE s.source_instance_id=?1 AND s.verified=1 AND p.state IN ('uncertain','collected')",
        [&source], |r| Ok((r.get(0)?, r.get(1)?))
    ).unwrap();
    assert_eq!((count, first), (1001, key(early)));
    assert_eq!(
        fixture
            .execute(
                "UPDATE product_model_attempts_v2 SET actual=-1 WHERE run=?1 AND actual=119",
                [key(early)]
            )
            .unwrap(),
        1
    );
    assert_eq!(
        checked_on(&f, app.clone(), &large, 422).0,
        br#"{"error":"query_limit"}"#
    );
    s.change_product_scope(
        &admin,
        "owner",
        &source,
        ProductCapability::ReadArtifact,
        ScopeMutation::Revoke,
        3,
        "revoke-large",
        Utc::now(),
    )
    .unwrap();
    assert_eq!(small, checked_on(&f, app, &query, 200).1);
}
