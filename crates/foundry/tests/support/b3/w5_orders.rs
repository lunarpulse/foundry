#[path = "../../../src/isolation/paid_exchange.rs"]
mod paid_exchange;
#[path = "../b2_w1.rs"]
mod support;
use chrono::{Duration, Utc};
use foundry_exec::{Attempt, AttemptLedger, Epoch, ExecutionIntent, Generation, OrderId, RunId};
use foundry_ledger::{
    ProductCapability, ProductConfig, ProductDelivery, ProductPollCursor, ProductResultExpectation,
    ProductStore, ScopeMutation,
    product::{b3::OperatorRecord, code_change::ModelGrant},
};
use foundry_watch::model_proxy::{ModelProxy, ProxyRequest};
use rusqlite::{Connection, OpenFlags, params};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    fs,
    io::{BufRead, BufReader, Write},
    os::unix::{fs::PermissionsExt, process::ExitStatusExt},
    path::{Path, PathBuf},
    process::{Command, Stdio},
    sync::Arc,
    time::Instant,
};
use support::RuntimeFixture;
include!("../w2_fixture.rs");
include!("http_fixture.rs");

const ORDER: &str = "w5-a";
const IMAGE: &str = "sha256:a2aa7a524ce8295890acaeaadeb6abc60cee9600cad38d70bac0cc5d7c85a407";

fn helper(name: &str) -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("tests/support/b3")
        .join(name)
}

fn sample(root: &Path, label: &str) -> Value {
    let out = Command::new("python3")
        .arg("-IB")
        .arg(helper("w5_observe.py"))
        .arg(root)
        .arg(label)
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    serde_json::from_slice(&out.stdout).unwrap()
}

fn broker(root: &Path, frame: &Value, cost: u32, cut: &str) -> Option<Vec<u8>> {
    let mut proc = Command::new("python3")
        .env_clear()
        .env("PATH", "/usr/bin:/bin")
        .env("B3_W5_OBSERVE", "1")
        .arg("-IB")
        .arg(helper("broker_fixture.py"))
        .arg(Path::new(env!("CARGO_MANIFEST_DIR")).join("../../deploy/broker.py"))
        .arg(root)
        .arg(frame["policy"].to_string())
        .arg(json!({"input_tokens":cost-2,"output_tokens":1}).to_string())
        .arg(cut)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let body = serde_json::to_vec(frame).unwrap();
    let mut stdin = proc.stdin.take().unwrap();
    stdin.write_all(&(body.len() as u32).to_be_bytes()).unwrap();
    stdin.write_all(&body).unwrap();
    drop(stdin);
    let out = proc.wait_with_output().unwrap();
    if cut == "post" {
        assert!(!out.status.success());
        assert!(String::from_utf8_lossy(&out.stderr).contains("controlled response loss"));
        return None;
    }
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    assert_eq!(
        u32::from_be_bytes(out.stdout[..4].try_into().unwrap()) as usize,
        out.stdout.len() - 4
    );
    Some(out.stdout[4..].to_vec())
}

pub(super) fn interrupted_controller(root: &Path) {
    let _store = ProductStore::open_b3(
        root,
        &root.join("product.sqlite"),
        ProductConfig {
            installation_id: "b2-w1-runtime-install".into(),
            database_id: "b2-w1-runtime-database".into(),
        },
    )
    .unwrap();
    let frame = serde_json::from_slice(&fs::read(root.join("inflight.json")).unwrap()).unwrap();
    assert!(broker(root, &frame, 2439, "post").is_none());
    sample(root, "C POST observed, before controller death");
    // Only the child owning this in-flight forward is terminated.
    Command::new("kill")
        .args(["-KILL", &std::process::id().to_string()])
        .status()
        .unwrap();
    panic!("controller survived SIGKILL");
}

fn pipe_producer(f: &Fixture, request: &Value, costs: &[u32], loss: bool) {
    let order = request["order"].as_str().unwrap();
    let root = &f.f.root.0;
    let op = format!("w3-{}", sha(order.as_bytes()));
    let grant: ModelGrant = serde_json::from_value(request["operation"]["grant"].clone()).unwrap();
    let mut store = f.f.store();
    let task = store.code_change_for_producer(&f.f.service, order).unwrap();
    let before = sample(root, &format!("{order} before producer reservation"));
    let claim = store
        .reserve_model_producer(&f.f.service, &f.f.owner_session, &task, IMAGE, &op, &grant)
        .unwrap();
    sample(root, &format!("{order} producer reserved; before consume"));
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
    store
        .producer_attempt_ledger(&f.f.service, &claim, &intent)
        .unwrap()
        .unwrap()
        .consume(&intent.order, intent.attempt, intent.run)
        .unwrap();
    let consumed = sample(root, &format!("{order} consumed"));
    assert_eq!(
        consumed["runs"].as_array().unwrap().len(),
        before["runs"].as_array().unwrap().len() + 1
    );
    let budget = paid_exchange::Budget {
        active: Arc::new(true.into()),
        db: store.product_database(),
        service: f.f.service.clone(),
        claim: claim.clone(),
        image: IMAGE.into(),
        grant: grant.clone(),
    };
    for (turn, cost) in costs.iter().enumerate() {
        let req = ProxyRequest { run:op.clone(),provider:grant.provider.clone(),
            budget_scope:vec![order.into(),claim.review_binding().fence.to_string(),op.clone()],
            body:json!({"model":grant.model,"messages":[{"role":"user","content":format!("synthetic turn {turn}")}],"max_tokens":1}).to_string()};
        let id = ModelProxy::new(vec![], |_| Ok(())).request_id(&req);
        let prior = sample(root, &format!("{order}/{turn} before reserve"));
        let exchange = budget.reserve(&req, &id).unwrap();
        let until = Instant::now() + std::time::Duration::from_secs(90);
        let mut frame = json!({"request_id":id,"request":req});
        exchange.authorize_frame(&mut frame, until).unwrap();
        let reserved = sample(root, &format!("{order}/{turn} before frame"));
        assert_eq!(reserved["frames"], prior["frames"]);
        let attempt = reserved["attempts"]
            .as_array()
            .unwrap()
            .iter()
            .find(|a| a["attempt"] == frame["attempt"])
            .unwrap();
        assert_eq!(attempt["reserved"], 116384);
        assert!(attempt["actual"].is_null());
        let identity = json!([grant.grant_id, op, id, frame["attempt"]]);
        if loss {
            fs::write(root.join("inflight.json"), frame.to_string()).unwrap();
            let status = Command::new(std::env::current_exe().unwrap())
                .args(["pipe_product_orders", "--exact"])
                .env("B3_W5_FORWARD", root)
                .status()
                .unwrap();
            assert_eq!(status.signal(), Some(9));
            let dead = sample(root, "C killed, before restart");
            let output = f.cli(
                "product-producer",
                &[
                    "--action",
                    "status",
                    "--service-file",
                    root.join("service").to_str().unwrap(),
                    "--connector",
                    "github-primary",
                    "--repository-id",
                    "repo:1",
                    "--order",
                    order,
                    "--request-key",
                    &op,
                ],
            );
            assert!(
                output.status.success(),
                "{}",
                String::from_utf8_lossy(&output.stderr)
            );
            let recovered: Value = serde_json::from_slice(&output.stdout).unwrap();
            assert_eq!(recovered["operation_key"], op);
            assert_eq!(recovered["state"], "reserved");
            assert_eq!(dead, sample(root, "C fresh CLI recovery"));
            let mut fresh = req.clone();
            fresh.body = json!({"model":grant.model,"messages":[],"max_tokens":1}).to_string();
            let fresh_id = ModelProxy::new(vec![], |_| Ok(())).request_id(&fresh);
            assert_ne!(id, fresh_id);
            for (label, retry, key) in [("same", &req, &id), ("fresh", &fresh, &fresh_id)] {
                assert!(budget.reserve(retry, key).is_err());
                assert_eq!(dead, sample(root, &format!("C {label} request denied")));
            }
            assert_eq!(dead["attempts"], reserved["attempts"]);
            assert_eq!(dead["deliveries"], reserved["deliveries"]);
            assert_eq!(dead["evaluations"], reserved["evaluations"]);
            assert_eq!(dead["posts"].as_array().unwrap().last(), Some(&identity));
            assert_eq!(dead["frames"].as_array().unwrap().last(), Some(&identity));
            assert!(
                dead["contacts"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .any(|a| a["attempt"] == frame["attempt"] && a["actual_microusd"].is_null())
            );
            store
                .mark_code_change_uncertain(&f.f.service, order, &op)
                .unwrap();
            sample(root, "C marked uncertain");
            return;
        }
        let reply = broker(root, &frame, *cost, "ok").unwrap();
        let sent = sample(root, &format!("{order}/{turn} broker replied"));
        for field in ["frames", "posts"] {
            let items = sent[field].as_array().unwrap();
            assert_eq!(items.len(), prior[field].as_array().unwrap().len() + 1);
            assert_eq!(items.last(), Some(&identity));
        }
        let contacts = sent["contacts"].as_array().unwrap();
        assert_eq!(
            contacts.len(),
            prior["contacts"].as_array().unwrap().len() + 1
        );
        let contact = contacts
            .iter()
            .find(|c| c["attempt"] == frame["attempt"])
            .unwrap();
        assert_eq!(
            json!([
                contact["grant_id"],
                contact["run"],
                contact["request_id"],
                contact["attempt"]
            ]),
            identity
        );
        assert_eq!(contact["actual_microusd"], *cost);
        assert_eq!(contact["contacted"], 1);
        assert_eq!(
            exchange.accept_reply(&reply, 65536, until).unwrap()["status"],
            200
        );
        let settled = sample(root, &format!("{order}/{turn} settled, before ACK"));
        assert_eq!(settled["deliveries"], prior["deliveries"]);
        assert!(
            settled["attempts"]
                .as_array()
                .unwrap()
                .iter()
                .any(|a| a["attempt"] == frame["attempt"] && a["actual"] == *cost)
        );
        exchange.acknowledge(&json!({"received":id})).unwrap();
        let delivered = sample(root, &format!("{order}/{turn} acknowledged"));
        assert!(
            delivered["deliveries"]
                .as_array()
                .unwrap()
                .iter()
                .any(|a| a["attempt"] == frame["attempt"])
        );
    }
    store
        .seal_code_change(&f.f.service, order, &op, &f.repo, &f.head)
        .unwrap();
    sample(root, &format!("{order} sealed"));
    let (intent, claim, binding) = store.collect_code_change(&f.f.service, order, &op).unwrap();
    sample(root, &format!("{order} collected"));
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
    host.try_dispatch_selected_product_work(&intent, &claim, binding, &op)
        .unwrap();
    sample(root, &format!("{order} inspected"));
    let (host_key, result) = store
        .collected_host_result(&f.f.service, order, &op)
        .unwrap()
        .unwrap();
    store
        .configure_product_artifact_root(f.f.artifact_root())
        .unwrap();
    store
        .finalize_product_review_result(
            &f.f.service,
            &ProductResultExpectation {
                host_key,
                host_result_digest: foundry_ledger::product_host_result_digest(&result).unwrap(),
            },
        )
        .unwrap();
    sample(root, &format!("{order} finalized"));
}

fn retrospective(f: &Fixture) -> Vec<u8> {
    let repository:String=reader(&f.f.db_path).query_row("SELECT repository_key FROM product_scope_source_instances_v1 WHERE source_instance_id=?1",[SOURCE],|r| r.get(0)).unwrap();
    let from = (f.f.now - Duration::hours(1)).to_rfc3339_opts(chrono::SecondsFormat::Nanos, true);
    let to = (f.f.now + Duration::hours(1)).to_rfc3339_opts(chrono::SecondsFormat::Nanos, true);
    let req = axum::http::Request::get(format!(
        "/b3/retrospective?query_id=run_outcomes_cost_v1&source_instance_id={SOURCE}&repository_key={repository}&from={from}&to={to}"
    ))
    .header("Authorization", format!("Bearer {}", f.f.owner_bearer))
    .body(axum::body::Body::empty())
    .unwrap();
    product_request(f, req)
}

pub(super) fn run_orders(host: bool) {
    let mut f = if host {
        http_product_fixture()
    } else {
        Fixture::with_runtime(RuntimeFixture::new_b3(), None)
    };
    f.paid = true;
    let root = f.f.root.arm_failure_preservation();
    let tmp_mode = fs::metadata(root.parent().unwrap())
        .unwrap()
        .permissions()
        .mode()
        & 0o777;
    let root_mode = fs::metadata(&root).unwrap().permissions().mode() & 0o777;
    fs::write(
        root.join("scratch-modes.txt"),
        format!("TMPDIR {tmp_mode:04o}\nfixture {root_mode:04o}\n"),
    )
    .unwrap();
    assert_eq!((tmp_mode, root_mode), (0o700, 0o700));
    scope(
        &f.f,
        "owner",
        ProductCapability::ReadArtifact,
        ScopeMutation::Grant,
        "w5-read",
    );
    scope(
        &f.f,
        "owner",
        ProductCapability::ApproveOrder,
        ScopeMutation::Grant,
        "w5-decide",
    );
    for (order, costs) in [
        (ORDER, &[2453, 2523][..]),
        ("w5-b", &[2483, 2600]),
        ("w5-c", &[2439]),
    ] {
        sample(&root, &format!("{order} before authorized admission"));
        let request = http_product_request(
            &f,
            IMAGE,
            order,
            &format!("grant-{order}"),
            &format!("issue-{order}"),
        );
        sample(&root, &format!("{order} authorized, before execution"));
        if host {
            fs::write(root.join("request.json"), request.to_string()).unwrap();
            let log = root.join(format!("{order}-launcher.log"));
            let mut launcher = Command::new("python3")
                .arg("-IB")
                .arg(helper("w5_launcher.py"))
                .arg(&root)
                .arg(env!("CARGO_BIN_EXE_foundry"))
                .arg(order)
                .stdin(Stdio::piped())
                .stdout(Stdio::piped())
                .stderr(fs::File::create(&log).unwrap())
                .spawn()
                .unwrap();
            let mut ready = String::new();
            if order == "w5-c" {
                BufReader::new(launcher.stdout.take().unwrap())
                    .read_line(&mut ready)
                    .unwrap();
                if ready == "witness ready\n" {
                    check_decision_and_reads(&f, &root, host);
                    launcher.stdin.take().unwrap().write_all(b"D").unwrap();
                }
            }
            let status = launcher.wait().unwrap();
            assert!(
                status.success(),
                "{order}: {}",
                fs::read_to_string(log).unwrap()
            );
            if order == "w5-c" {
                assert_eq!(ready, "witness ready\n");
            }
        } else {
            pipe_producer(&f, &request, costs, order == "w5-c");
        }
    }
    if !host {
        check_decision_and_reads(&f, &root, host);
    }
    fs::write(
        root.join("boundary.txt"),
        if host {
            "real isolated launcher"
        } else {
            "pipe development control"
        },
    )
    .unwrap();
}

fn check_decision_and_reads(f: &Fixture, root: &Path, host: bool) {
    let baseline = sample(root, "before retrospective");
    if host {
        // This is the same C witness that observed the positive POST before SIGKILL.
        assert_eq!(baseline["frames"], 1);
        assert_eq!(baseline["posts"], 1);
        assert!(baseline["transport_identity"]["pid"].is_number());
    }
    let before: Value = serde_json::from_slice(&retrospective(f)).unwrap();
    assert_eq!(baseline, sample(root, "after retrospective"));
    assert_eq!(before["approval"]["rate"], json!([0, 2]));
    let p = &before["packs"][0];
    assert_eq!(p["known_microusd"], 10059);
    assert_eq!(p["delivered_count"], 4);
    assert_eq!(p["evaluated"], 2);
    assert_eq!(p["reproduction"][0]["patches"][0]["distinct_producers"], 2);
    if host {
        assert_eq!(before["eligible_runs"], 2);
        assert_eq!(before["excluded_active"], 1);
        assert_eq!(p["held_microusd"], 0);
    } else {
        assert_eq!(p["held_microusd"], 116384);
    }
    for (order, cost) in [(ORDER, 4976), ("w5-b", 5083)] {
        let evaluation = baseline["evaluations"]
            .as_array()
            .unwrap()
            .iter()
            .find(|e| e["order_id"] == order)
            .unwrap();
        let run = p["runs"]
            .as_array()
            .unwrap()
            .iter()
            .find(|r| r["operation_key"] == evaluation["operation_key"])
            .unwrap();
        assert_eq!(evaluation["known_microusd"], cost);
        assert_eq!(run["collection_snapshot"]["known_microusd"], cost);
    }
    let db = reader(&f.f.db_path);
    let (tuple, head): (String, String) = db
        .query_row(
            "SELECT r.tuple_digest,e.result_commit FROM product_result_bindings_v1 r
         JOIN product_run_evaluations_v1 e USING(order_id) WHERE r.order_id=?1",
            [ORDER],
            |r| Ok((r.get(0)?, r.get(1)?)),
        )
        .unwrap();
    let token = "d".repeat(64);
    f.f.store()
        .issue_approval_grant(
            &f.f.owner_session,
            "w5-human",
            &sha(token.as_bytes()),
            ORDER,
            Utc::now(),
        )
        .unwrap();
    let granted = sample(root, "approval grant issued, before decision");
    let decision = json!({
        "grant_id": "w5-human", "grant_token": token, "expected_source_revision": 1,
        "expected_attempt": 1, "run_id": 1, "generation": 0, "artifact_digest": head,
        "tuple_digest": tuple, "intent": "approve inspected patch"
    });
    let req = axum::http::Request::post(format!("/api/product/orders/{ORDER}/approve"))
        .header("Authorization", format!("Bearer {}", f.f.owner_bearer))
        .header("idempotency-key", "w5-decision")
        .header("content-type", "application/json")
        .body(axum::body::Body::from(decision.to_string()))
        .unwrap();
    fs::write(root.join("decision.json"), product_request(f, req)).unwrap();
    let decided = sample(root, "human decision committed");
    assert_eq!(decided["decisions"].as_array().unwrap().len(), 1);
    assert_eq!(decided["decisions"][0]["tuple_digest"], tuple);
    assert_eq!(baseline, granted);
    for (key, prior) in granted.as_object().unwrap() {
        if key != "decisions" && key != "outcomes" {
            assert_eq!(prior, &decided[key], "{key} changed across approval");
        }
    }
    let after = retrospective(f);
    assert_eq!(decided, sample(root, "after post-decision retrospective"));
    let report: Value = serde_json::from_slice(&after).unwrap();
    assert_eq!(report["approval"]["rate"], json!([1, 2]));
    assert_ne!(report["input_sha256"], before["input_sha256"]);
    assert_eq!(retrospective(f), after);
    assert_eq!(decided, sample(root, "retrospective reopened"));
    fs::write(root.join("retrospective.json"), after).unwrap();
}

fn product_request(f: &Fixture, req: axum::http::Request<axum::body::Body>) -> Vec<u8> {
    let read = req.method() == axum::http::Method::GET;
    tokio::runtime::Builder::new_current_thread()
        .build()
        .unwrap()
        .block_on(async {
            use axum::ServiceExt;
            async fn send<S: ServiceExt<axum::http::Request<axum::body::Body>>>(
                mut app: S,
                req: axum::http::Request<axum::body::Body>,
            ) -> S::Response
            where
                S::Error: std::fmt::Debug,
            {
                futures::future::poll_fn(|cx| app.poll_ready(cx))
                    .await
                    .unwrap();
                app.call(req).await.unwrap()
            }
            let app = foundry_serve::http::product_router(
                foundry_serve::auth_http::ProductHttpState::new(f.f.store()),
            );
            let res = send(app, req).await;
            assert_eq!(res.status(), 200);
            if read {
                assert_eq!(res.headers()["cache-control"], "no-store");
            }
            axum::body::to_bytes(res.into_body(), 1 << 20)
                .await
                .unwrap()
                .to_vec()
        })
}
