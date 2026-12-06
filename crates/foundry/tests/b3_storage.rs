#![cfg(all(feature = "product-pack-pins", feature = "p2-test-support", unix))]
#[path = "support/b3/mod.rs"]
mod fixture;

#[path = "support/b2_w1.rs"]
#[allow(dead_code)]
mod support;

use foundry_ledger::{ProductConfig, ProductStore};
use rusqlite::{Connection, OpenFlags};
use sha2::{Digest, Sha256};
use std::{
    fs,
    io::Write,
    os::unix::fs::{MetadataExt, PermissionsExt},
    path::{Path, PathBuf},
    process::{Command, Stdio},
};

fn config() -> ProductConfig {
    ProductConfig {
        installation_id: "private-install".into(),
        database_id: "private-db".into(),
    }
}
fn snapshot(path: &Path) -> Vec<Option<String>> {
    ["", "-journal", "-wal", "-shm"]
        .map(|s| {
            let mut name = path.as_os_str().to_owned();
            name.push(s);
            match fs::read(PathBuf::from(name)) {
                Ok(data) => Some(hex::encode(Sha256::digest(data))),
                Err(e) if e.kind() == std::io::ErrorKind::NotFound => None,
                Err(e) => panic!("{e}"),
            }
        })
        .to_vec()
}

fn bootstrap(bin: &Path, path: &Path, b3: bool) -> Command {
    let mut command = Command::new(bin);
    command
        .env_clear()
        .env("PATH", "/usr/bin:/bin")
        .args(["product-bootstrap", "--db"])
        .arg(path)
        .args([
            "--installation-id",
            "private-install",
            "--database-id",
            "private-db",
        ]);
    if b3 {
        command
            .env("FOUNDRY_PRODUCT_PROFILE", "b3")
            .env("FOUNDRY_B3_ROOT", path.parent().unwrap());
    }
    command
}
fn start(mut command: Command) -> std::process::Child {
    let mut child = command
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    child
        .stdin
        .take()
        .unwrap()
        .write_all(b"fixture-owner\nfixture-only-password\n")
        .unwrap();
    child
}

fn invoke(command: Command) -> std::process::Output {
    start(command).wait_with_output().unwrap()
}

// Disposable SQLite specimens exercise the frozen constraints directly.
fn constraints(root: &Path) {
    let path = root.join("constraints.sqlite");
    drop(ProductStore::create_b3(root, &path, config()).unwrap());
    let db = Connection::open(&path).unwrap();
    db.pragma_update(None, "foreign_keys", true).unwrap();
    for order in ["a", "b", "c"] {
        db.execute(
            "INSERT INTO product_code_tasks_v1 VALUES(?1,1,'fixture',?1,x'00','{}')",
            [order],
        )
        .unwrap();
    }
    db.execute(
        "INSERT INTO product_model_grants_v2 VALUES('grant','a','op-a','fixture','{}','{}')",
        [],
    )
    .unwrap();
    db.execute_batch(
        "INSERT INTO product_exec_budget_v1 VALUES('a',1,'op-a','grant',100,100,1);
        INSERT INTO product_exec_budget_v1 VALUES('b',1,'op-b',NULL,0,0,1);
        INSERT INTO product_exec_runs_v1 VALUES('a',1,1),('b',1,1);
        INSERT INTO product_exec_stops_v1 VALUES('a','call_limit',NULL);",
    )
    .unwrap();
    fn immutable(db: &Connection, sql: &str, params: impl rusqlite::Params) {
        let error = db.execute(sql, params).unwrap_err();
        assert_eq!(
            error.sqlite_error().unwrap().extended_code,
            rusqlite::ffi::SQLITE_CONSTRAINT_TRIGGER,
            "{sql}: {error}"
        );
        assert!(
            error.to_string().contains("immutable B3 row"),
            "{sql}: {error}"
        );
    }
    for collision in [
        "INSERT OR REPLACE INTO product_exec_budget_v1 VALUES('a',1,'other',NULL,0,0,1)",
        "INSERT OR REPLACE INTO product_exec_budget_v1 VALUES('c',1,'op-b',NULL,0,0,1)",
        "INSERT OR REPLACE INTO product_exec_budget_v1 VALUES('c',1,'other','grant',100,100,1)",
        "INSERT OR REPLACE INTO product_exec_runs_v1 VALUES('a',1,1)",
        "INSERT OR REPLACE INTO product_exec_stops_v1 VALUES('a','run_limit',NULL)",
    ] {
        for sql in [
            collision.to_string(),
            collision.replace("INSERT OR REPLACE", "INSERT"),
        ] {
            immutable(&db, &sql, []);
        }
    }
    for stmt in [
        "INSERT INTO product_exec_budget_v1 VALUES('missing',1,'missing',NULL,0,0,1)",
        "INSERT INTO product_exec_runs_v1 VALUES('absent',1,1)",
        "UPDATE product_exec_budget_v1 SET ceiling_microusd=0",
        "UPDATE product_exec_runs_v1 SET attempt=3",
        "UPDATE product_exec_stops_v1 SET reason='run_limit'",
        "DELETE FROM product_exec_stops_v1",
        "DELETE FROM product_exec_runs_v1",
        "DELETE FROM product_exec_budget_v1",
        "INSERT INTO product_scope_operations_v1 VALUES('caller','b3-operator'||char(0)||'forged','forged','{}')",
    ] {
        assert!(db.execute(stmt, []).is_err(), "{stmt}");
    }
    let eval = "INSERT OR REPLACE INTO product_run_evaluations_v1 VALUES(?1,?2,'src','repo','ad','task','pack','base',1,1,1,1,'result','patch','utc',1,1,'hash',0,0,0,0,0)";
    db.execute(eval, ["op-a", "a"]).unwrap();
    for sql in [
        eval.to_string(),
        eval.replace("INSERT OR REPLACE", "INSERT"),
    ] {
        immutable(&db, &sql, ["op-a", "b"]);
        immutable(&db, &sql, ["op-b", "a"]);
    }
    assert_eq!(
        db.query_row(
            "SELECT operation_key,order_id FROM product_run_evaluations_v1",
            [],
            |r| Ok((r.get::<_, String>(0)?, r.get::<_, String>(1)?))
        )
        .unwrap(),
        ("op-a".into(), "a".into())
    );
    let fk = db.execute(eval, ["op-b", "missing"]).unwrap_err();
    assert_eq!(
        fk.sqlite_error().unwrap().extended_code,
        rusqlite::ffi::SQLITE_CONSTRAINT_FOREIGNKEY
    );
    assert!(
        db.execute(
            "UPDATE product_run_evaluations_v1 SET delivered_count=1",
            []
        )
        .is_err()
    );
    assert!(
        db.execute("DELETE FROM product_run_evaluations_v1", [])
            .is_err()
    );
    // In a clean specimen both independent FKs can hold while the orders differ.
    db.execute(
        "INSERT INTO product_exec_budget_v1 VALUES('c',1,'op-c',NULL,0,0,1)",
        [],
    )
    .unwrap();
    db.execute("INSERT INTO product_exec_runs_v1 VALUES('c',1,1)", [])
        .unwrap();
    db.execute(eval, ["op-c", "b"]).unwrap();
    drop(db);
    let before = snapshot(&path);
    assert!(ProductStore::open_b3(root, &path, config()).is_err());
    assert_eq!(snapshot(&path), before);
}

#[test]
fn c01_storage() {
    let root = fixture::root();
    let current = Path::new(env!("CARGO_BIN_EXE_foundry"));
    let archive = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../target/w31/debug/foundry")
        .canonicalize()
        .unwrap();
    let hash = hex::encode(Sha256::digest(fs::read(&archive).unwrap()));
    assert_eq!(
        hash,
        "965777c209e770f980659192d67e33bfd718f05b3fdd59686505a78d250576fe"
    );
    let old = root.join("old.sqlite");
    assert!(invoke(bootstrap(&archive, &old, false)).status.success());
    let old_handle = ProductStore::create_product_pin_store(&old, &config()).unwrap();
    let old_image = snapshot(&old);
    // Block an actual archived writer at its first write transaction while its
    // SQLite handle points at the legacy inode. Release it after v5 creation.
    let archive_lock = Connection::open(&old).unwrap();
    archive_lock.execute_batch("BEGIN IMMEDIATE").unwrap();
    let mut held_archive = start(bootstrap(&archive, &old, false));
    let fds = PathBuf::from(format!("/proc/{}/fd", held_archive.id()));
    let has_old_fd = || {
        fs::read_dir(&fds)
            .unwrap()
            .flatten()
            .any(|fd| fs::read_link(fd.path()).ok().as_ref() == Some(&old))
    };
    let until = std::time::Instant::now() + std::time::Duration::from_secs(5);
    while !has_old_fd() {
        assert!(held_archive.try_wait().unwrap().is_none() && std::time::Instant::now() < until);
        std::thread::sleep(std::time::Duration::from_millis(5));
    }
    let private = root.join("private-v5");
    fs::create_dir(&private).unwrap();
    fs::set_permissions(&private, fs::Permissions::from_mode(0o700)).unwrap();
    let path = private.join("product.sqlite");
    assert!(ProductStore::open_b3(&private, &path, config()).is_err());
    assert!(!path.exists());
    let first = invoke(bootstrap(current, &path, true));
    assert!(
        first.status.success(),
        "{}",
        String::from_utf8_lossy(&first.stderr)
    );
    assert!(has_old_fd());
    archive_lock.execute_batch("ROLLBACK").unwrap();
    let retry = held_archive.wait_with_output().unwrap();
    assert_eq!(retry.status.code(), Some(1));
    assert!(String::from_utf8_lossy(&retry.stderr).contains("Owner initialization rejected"));
    let image = snapshot(&path);
    // All binaries have the same uid on this host. Remove traversal on the
    // disposable v5 root for this archive invocation, then restore custody.
    fs::set_permissions(&private, fs::Permissions::from_mode(0o600)).unwrap();
    let denied = fs::metadata(&path).unwrap_err().kind();
    let refusal = invoke(bootstrap(&archive, &path, false));
    fs::set_permissions(&private, fs::Permissions::from_mode(0o700)).unwrap();
    assert_eq!(denied, std::io::ErrorKind::PermissionDenied);
    assert_eq!(refusal.status.code(), Some(1));
    assert!(String::from_utf8_lossy(&refusal.stderr).contains("contract/configuration rejected"));
    assert_eq!(snapshot(&path), image);
    assert!(ProductStore::create_b3(&private, &path, config()).is_err());
    assert!(ProductStore::open_b3(&root, &old, config()).is_err());
    assert_eq!(old_image, snapshot(&old));
    drop(old_handle);
    let accessible = root.join("archive-copy.sqlite");
    fs::copy(&path, &accessible).unwrap();
    let refusal = invoke(bootstrap(&archive, &accessible, false));
    assert_eq!(refusal.status.code(), Some(1));
    assert!(
        String::from_utf8_lossy(&refusal.stderr)
            .contains("product database contract/configuration rejected")
    );
    assert_eq!(snapshot(&accessible), image);
    assert!(ProductStore::open(&path, config()).is_err());
    assert!(ProductStore::create_product_pin_store(&path, &config()).is_err());
    drop(ProductStore::open_b3(&private, &path, config()).unwrap());
    assert_eq!(snapshot(&path), image);
    let mut wrong = config();
    wrong.database_id.push('x');
    assert!(ProductStore::open_b3(&private, &path, wrong).is_err());
    let observer = Connection::open_with_flags(&path, OpenFlags::SQLITE_OPEN_READ_ONLY).unwrap();
    assert_eq!(
        observer
            .query_row("SELECT schema_version FROM product_meta_v1", [], |r| r
                .get::<_, i64>(0))
            .unwrap(),
        5
    );
    assert_eq!(
        observer
            .query_row("SELECT count(*) FROM product_exec_budget_v1", [], |r| r
                .get::<_, i64>(0))
            .unwrap(),
        0
    );
    drop(observer);
    let alias = private.join("alias");
    std::os::unix::fs::symlink(&path, &alias).unwrap();
    assert!(ProductStore::open_b3(&private, &alias, config()).is_err());
    fs::set_permissions(&path, fs::Permissions::from_mode(0o644)).unwrap();
    assert!(ProductStore::open_b3(&private, &path, config()).is_err());
    fs::set_permissions(&path, fs::Permissions::from_mode(0o600)).unwrap();
    let db = Connection::open(&path).unwrap();
    db.execute("DROP TABLE product_exec_stops_v1", []).unwrap();
    drop(db);
    let damaged = snapshot(&path);
    let refused = invoke(bootstrap(current, &path, true));
    assert!(String::from_utf8_lossy(&refused.stderr).contains("contract/configuration rejected"));
    assert_eq!(refused.status.code(), Some(1));
    assert!(ProductStore::open_b3(&private, &path, config()).is_err());
    assert_eq!(snapshot(&path), damaged);
    let library = fixture::cut_library(&root);
    for (phase, exit) in [("db-sync", 81), ("unlink", 82)] {
        let db = root.join(format!("bootstrap-{phase}.sqlite"));
        let mut cmd = bootstrap(current, &db, true);
        fixture::cut(&mut cmd, &library, &db, phase);
        assert_eq!(invoke(cmd).status.code(), Some(exit));
        let inode = fs::metadata(&db).unwrap().ino();
        let identity = fs::read(db.with_extension("sqlite.b3-identity")).unwrap();
        let retry = invoke(bootstrap(current, &db, true));
        assert_eq!(
            retry.status.success(),
            phase == "unlink",
            "{}",
            String::from_utf8_lossy(&retry.stderr)
        );
        assert_eq!(fs::metadata(&db).unwrap().ino(), inode);
        assert_eq!(
            fs::read(db.with_extension("sqlite.b3-identity")).unwrap(),
            identity
        );
        let sql = Connection::open_with_flags(&db, OpenFlags::SQLITE_OPEN_READ_ONLY).unwrap();
        if phase == "unlink" {
            assert_eq!(sql.query_row("SELECT schema_version,(SELECT count(*) FROM product_accounts_v1),(SELECT count(*) FROM product_exec_budget_v1) FROM product_meta_v1", [], |r| Ok((r.get::<_,i64>(0)?,r.get::<_,i64>(1)?,r.get::<_,i64>(2)?))).unwrap(),(5,1,0));
        } else {
            assert!(
                String::from_utf8_lossy(&retry.stderr).contains("contract/configuration rejected")
            );
            assert_eq!(
                sql.query_row("SELECT count(*) FROM sqlite_schema", [], |r| r
                    .get::<_, i64>(0))
                    .unwrap(),
                0
            );
        }
        drop(sql);
        let before = snapshot(&db);
        assert_eq!(
            ProductStore::open_b3(&root, &db, config()).is_ok(),
            phase == "unlink"
        );
        assert_eq!(snapshot(&db), before);
    }
    let v3 = PathBuf::from(std::env::var_os("W1_V3_PREIMAGE").unwrap());
    let v3image = snapshot(&v3);
    let v3config = ProductConfig {
        installation_id: "w1-genuine-v3-install".into(),
        database_id: "w1-genuine-v3-database".into(),
    };
    assert!(ProductStore::open_b3(v3.parent().unwrap(), &v3, v3config.clone()).is_err());
    assert_eq!(v3image, snapshot(&v3));
    // A genuine old file naturally lacks a custody record. Also feed its
    // bytes through an already pinned inode to reach the format validator.
    for (source, cfg, name) in [(&old, config(), "v4"), (&v3, v3config.clone(), "v3")] {
        let copy = root.join(format!("pinned-{name}.sqlite"));
        drop(ProductStore::create_b3(&root, &copy, cfg.clone()).unwrap());
        let ino = fs::metadata(&copy).unwrap().ino();
        fs::write(&copy, fs::read(source).unwrap()).unwrap();
        assert_eq!(fs::metadata(&copy).unwrap().ino(), ino);
        let before = snapshot(&copy);
        assert!(matches!(
            ProductStore::open_b3(&root, &copy, cfg),
            Err(foundry_ledger::ProductError::ContractMismatch)
        ));
        assert_eq!(snapshot(&copy), before);
    }
    legacy_gets(Some((&v3, v3config)));
    legacy_gets(None);
    assert_eq!(v3image, snapshot(&v3));
    for (name, mutation) in [
        (
            "partial",
            "DROP TABLE product_run_evaluations_v1; DROP TABLE product_exec_stops_v1",
        ),
        (
            "wrong-install",
            "UPDATE product_meta_v1 SET installation_id='elsewhere'",
        ),
        (
            "wrong-database",
            "UPDATE product_meta_v1 SET database_id='elsewhere'",
        ),
        ("future", "UPDATE product_meta_v1 SET schema_version=6"),
        ("legacy", "UPDATE product_meta_v1 SET schema_version=4"),
        ("fixture", "CREATE TABLE product_w1_isolated_marker_v1(v)"),
        ("migration", "CREATE TABLE product_pack_migration_v1(v)"),
        (
            "weak-trigger",
            "DROP TRIGGER product_exec_budget_v1_no_delete",
        ),
        ("lost-parent", "DROP TABLE product_model_attempts_v2"),
        (
            "cutoff",
            "UPDATE product_result_meta_v1 SET legacy_approval_cutoff_seq=1",
        ),
    ] {
        let db = root.join(format!("{name}.sqlite"));
        drop(ProductStore::create_b3(&root, &db, config()).unwrap());
        let raw = Connection::open(&db).unwrap();
        if name == "cutoff" {
            raw.execute_batch("DROP TRIGGER product_result_meta_no_update")
                .unwrap();
        }
        raw.execute_batch(mutation).unwrap();
        drop(raw);
        let before = snapshot(&db);
        assert!(
            ProductStore::open_b3(&root, &db, config()).is_err(),
            "{name}"
        );
        let refused = invoke(bootstrap(current, &db, true));
        assert_eq!(refused.status.code(), Some(1), "{name}");
        assert!(
            String::from_utf8_lossy(&refused.stderr).contains("contract/configuration rejected")
        );
        assert!(ProductStore::validate_b3_read_only(&root, &db, &config()).is_err());
        assert_eq!(snapshot(&db), before);
    }
    constraints(&root);
    println!(
        "archive={} sha256={hash} legacy={old_image:?} fresh={image:?} evidence={}",
        archive.display(),
        root.display()
    );
}

fn legacy_gets(preimage: Option<(&Path, ProductConfig)>) {
    use axum::{body::Body, http::Request};
    use foundry_ledger::{ProductCapability, ScopeMutation};
    let fixture = support::RuntimeFixture::with_preimage(&["legacy-order"], preimage);
    let mut store = fixture.store();
    let now = chrono::Utc::now();
    let phc =
        foundry_ledger::product_identity::ProductPasswordKdf::hash("fixture-granter-password")
            .unwrap();
    store
        .create_account(&fixture.owner_session, "granter", "owner", &phc, now)
        .unwrap();
    let admin = store
        .login("granter", "fixture-granter-password", now)
        .unwrap();
    let view = store
        .read_scoped_order(&fixture.owner_session, "legacy-order", now)
        .unwrap();
    store
        .change_product_scope(
            admin.digest(),
            "owner",
            &view.source_instance_id,
            ProductCapability::ReadArtifact,
            ScopeMutation::Grant,
            view.scope_revision,
            "fixture-read",
            now,
        )
        .unwrap();
    let state = foundry_serve::auth_http::ProductHttpState::new(store);
    let router = foundry_serve::http::product_router(state);
    let eval = format!(
        "/b3/orders/legacy-order/runs/w3-{}/evaluation",
        "0".repeat(64)
    );
    let retro = format!(
        "/b3/retrospective?query_id=run_outcomes_cost_v1&source_instance_id={}&repository_key={}&from=2026-12-01T00:00:00Z&to=2026-12-02T00:00:00Z",
        view.source_instance_id, view.repository_key
    );
    async fn get<S: axum::ServiceExt<Request<Body>>>(
        mut service: S,
        request: Request<Body>,
    ) -> S::Response
    where
        S::Error: std::fmt::Debug,
    {
        futures::future::poll_fn(|cx| service.poll_ready(cx))
            .await
            .unwrap();
        service.call(request).await.unwrap()
    }
    let before = snapshot(&fixture.db_path);
    let rt = tokio::runtime::Builder::new_current_thread()
        .build()
        .unwrap();
    for uri in [eval, retro] {
        for (bearer, status, code) in [
            (fixture.owner_bearer.as_str(), 503, "store_unavailable"),
            (admin.bearer(), 404, "unavailable"),
            ("invalid", 401, "unauthenticated"),
        ] {
            let req = Request::get(&uri)
                .header("Authorization", format!("Bearer {bearer}"))
                .body(Body::empty())
                .unwrap();
            let response = rt.block_on(get(router.clone(), req));
            assert_eq!(response.status().as_u16(), status, "{uri}");
            let body = rt
                .block_on(axum::body::to_bytes(response.into_body(), 512))
                .unwrap();
            assert_eq!(body.as_ref(), format!(r#"{{"error":"{code}"}}"#).as_bytes());
            assert_eq!(snapshot(&fixture.db_path), before);
        }
    }
}
