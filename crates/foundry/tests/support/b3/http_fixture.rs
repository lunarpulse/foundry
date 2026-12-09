// Prepare an unreserved owner-provisioned order for the parent running serve.
// This uses the same CLI, repository and owner channel as the pipe fixture.
fn http_product_fixture() -> Fixture {
    let mut f = Fixture::with_runtime(
        RuntimeFixture::new_b3(),
        Some("git diff --check HEAD^ HEAD\n"),
    );
    f.paid = true;
    fs::create_dir(f.repo.join("src")).unwrap();
    fs::write(f.repo.join("src/lib.rs"), "pub const READY: bool = true;\n").unwrap();
    fs::write(
        f.repo.join("Cargo.toml"),
        "[package]\nname = \"fixture\"\nversion = \"0.1.0\"\nedition = \"2021\"\n",
    )
    .unwrap();
    fs::write(
        f.repo.join("Cargo.lock"),
        "version = 3\n\n[[package]]\nname = \"fixture\"\nversion = \"0.1.0\"\n",
    )
    .unwrap();
    git(&f.repo, &["add", "Cargo.toml", "Cargo.lock", "src/lib.rs"]);
    git(&f.repo, &["commit", "-qm", "Offline fixture crate"]);
    f.base = oid(&f.repo);
    let root = &f.f.root.0;
    for path in [
        f.f.artifact_root(),
        f.f.session_root(),
        f.f.claim_root(),
        root.join("w32-transport"),
    ] {
        fs::create_dir_all(&path).unwrap();
        fs::set_permissions(&path, fs::Permissions::from_mode(0o700)).unwrap();
    }
    let mut transcript: Value = serde_json::from_str(include_str!(
        "../../../../../docs/acceptance/w3/w23cand-host2/transport-fixture.json"
    ))
    .unwrap();
    let turns = transcript["turns"].as_array_mut().unwrap();
    turns[0]["request_contains"] = json!("Add a line");
    turns[0]["response"]["choices"][0]["message"]["tool_calls"][0]["function"]["arguments"] = json!(
        json!({"command":"echo fixture-line >> README && echo fixture-write-complete"}).to_string()
    );
    turns[1]["request_contains"] = json!("fixture-write-complete");
    for (turn, input) in turns.iter_mut().zip([2451, 2521]) {
        turn["response"]["usage"] = json!({"input_tokens":input,"output_tokens":1});
    }
    fs::write(
        root.join("transport-fixture.json"),
        serde_json::to_vec(&transcript).unwrap(),
    )
    .unwrap();
    f
}

fn http_product_request(
    f: &Fixture,
    image: &str,
    order: &str,
    grant_id: &str,
    request_key: &str,
) -> Value {
    f.approved(order);
    let mut store = f.f.store();
    let receipt = store.code_change_for_producer(&f.f.service, order).unwrap();
    store
        .provision_b3_order(
            &f.f.owner_session,
            &OperatorRecord {
                installation_id: f.f.config.installation_id.clone(),
                database_id: f.f.config.database_id.clone(),
                order_id: order.into(),
                lifecycle: receipt.lifecycle,
                operator_ceiling_microusd: 300000,
                max_attempts: 1,
            },
        )
        .unwrap();
    let grant = ModelGrant {
        grant_id: grant_id.into(),
        provider: "fixture".into(),
        model: "fixture-model".into(),
        origin: "https://fixture.invalid".into(),
        disclosure: "admitted-task-checkout-and-tool-results".into(),
        expires_at: Utc::now() + Duration::minutes(30),
        max_calls: 2,
        max_cost_microusd: 250000,
        max_input_tokens: 100000,
        max_output_tokens: 8192,
        input_microusd_per_token: 1,
        output_microusd_per_token: 2,
    };
    json!({"order":order,"lifecycle":receipt.lifecycle,"admission_hash":receipt.admission_hash,
        "connector":"github-primary","repository_id":"repo:1","api_origin":"https://api.github.com",
        "request_key":request_key,"operation":{"action":"produce","task_sha256":receipt.task_sha256,"image":image,"grant":grant}})
}

fn parent_http_fixture(image: &str) {
    let mut f = http_product_fixture();
    let request = http_product_request(&f, image, ORDER, "fixture-grant", "fixture-http");
    let root = &f.f.root.0;
    fs::write(
        root.join("request.json"),
        serde_json::to_vec(&request).unwrap(),
    )
    .unwrap();
    assert_eq!(
        reader(&f.f.db_path)
            .query_row("SELECT count(*) FROM product_exec_runs_v1", [], |r| r
                .get::<_, i64>(0))
            .unwrap(),
        0
    );
    println!(
        "B3_HTTP_ROOT={}",
        f.f.root.arm_failure_preservation().display()
    );
}
