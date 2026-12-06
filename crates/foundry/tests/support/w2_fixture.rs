const SOURCE: &str = "b2-w1-source";
const SERVICE: &str = "b2-w1-service";
fn sha(b: &[u8]) -> String {
    hex::encode(Sha256::digest(b))
}
fn reader(path: &Path) -> Connection {
    Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY).unwrap()
}
fn git(repo: &Path, args: &[&str]) -> Vec<u8> {
    let out = Command::new("/usr/bin/git")
        .current_dir(repo)
        .env_clear()
        .env("PATH", "/usr/bin:/bin")
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .env("GIT_CONFIG_GLOBAL", "/dev/null")
        .env("GIT_ALLOW_PROTOCOL", "file")
        .args(args)
        .output()
        .unwrap();
    assert!(out.status.success(), "git {args:?}");
    out.stdout
}
fn oid(repo: &Path) -> String {
    String::from_utf8(git(repo, &["rev-parse", "HEAD"]))
        .unwrap()
        .trim()
        .into()
}

struct Fixture {
    f: RuntimeFixture,
    repo: PathBuf,
    base: String,
    head: String,
    pack: String,
    paid: bool,
}
impl Fixture {
    fn new() -> Self {
        Self::with_lens(None)
    }
    fn with_lens(lens: Option<&str>) -> Self {
        Self::with_runtime(RuntimeFixture::new(&[]), lens)
    }

    fn with_runtime(mut f: RuntimeFixture, lens: Option<&str>) -> Self {
        let repo = f.root.0.join("repo");
        fs::create_dir(&repo).unwrap();
        git(&repo, &["init", "-q"]);
        git(&repo, &["config", "user.name", "Test"]);
        git(&repo, &["config", "user.email", "local@example.invalid"]);
        fs::write(repo.join("README"), "first\n").unwrap();
        git(&repo, &["add", "README"]);
        git(&repo, &["commit", "-qm", "base"]);
        let base = oid(&repo);
        fs::write(repo.join("README"), "first\nsecond\n").unwrap();
        git(&repo, &["add", "README"]);
        git(&repo, &["commit", "-qm", "candidate"]);
        let head = oid(&repo);
        f.pack = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../skills/fixture-min/v1")
            .canonicalize()
            .unwrap();
        let verify_pack = f.root.0.join("verify-pack");
        fs::create_dir(&verify_pack).unwrap();
        for name in ["manifest.toml", "lens-a.md", "policy.toml"] {
            fs::copy(f.pack.join(name), verify_pack.join(name)).unwrap();
        }
        if let Some(content) = lens {
            fs::write(verify_pack.join("lens-a.md"), content).unwrap();
        }
        let policy = verify_pack.join("policy.toml");
        fs::write(
            &policy,
            fs::read_to_string(&policy)
                .unwrap()
                .replace("role = \"lens\"", "role = \"verify\""),
        )
        .unwrap();
        f.pack = verify_pack;
        let pack = support::refresh_fixture_manifest(&f.pack);
        let mut bootstrap = f.store();
        let phc =
            foundry_ledger::product_identity::ProductPasswordKdf::hash("fixture-admin-password")
                .unwrap();
        bootstrap
            .create_account(&f.owner_session, "scope-admin", "owner", &phc, Utc::now())
            .unwrap();
        let admin = bootstrap
            .login("scope-admin", "fixture-admin-password", Utc::now())
            .unwrap();
        fs::write(f.root.0.join("admin-verifier"), admin.digest()).unwrap();
        scope(
            &f,
            "owner",
            ProductCapability::AuthorizeTask,
            ScopeMutation::Grant,
            "task-authority",
        );
        f.store()
            .change_pack_approval(
                &f.owner_session,
                SOURCE,
                &pack,
                0,
                true,
                "offline-pack",
                Utc::now(),
            )
            .unwrap();
        for (file, bytes) in [("owner", &f.owner_bearer), ("service", &f.service_token)] {
            let path = f.root.0.join(file);
            fs::write(&path, bytes).unwrap();
            fs::set_permissions(path, fs::Permissions::from_mode(0o600)).unwrap();
        }
        Self {
            f,
            repo,
            base,
            head,
            pack,
            paid: false,
        }
    }
    fn task(&self) -> String {
        if self.paid {
            return format!(
                r#"{{"kind":"code-change-v2","request":"Add a line","acceptance":["README updated"],"base_commit":"{}","pack_digest":"{}","allowed_paths":["README"],"checks":[{{"argv":["git","diff","--check"],"timeout_secs":30}}],"total_timeout_secs":600,"max_model_calls":2,"max_fix_generations":0}}"#,
                self.base, self.pack
            );
        }
        // Canonical struct field order, independently spelled out by the reader.
        format!(
            r#"{{"kind":"code-change-v1","request":"Add a line","acceptance":["README updated"],"base_commit":"{}","pack_digest":"{}","allowed_paths":["README"],"checks":[{{"argv":["git","diff","--check"],"timeout_secs":5}}],"total_timeout_secs":120,"model":"none","max_model_calls":0,"max_cost_microusd":0,"max_fix_generations":0}}"#,
            self.base, self.pack
        )
    }
    fn cli(&self, cmd: &str, args: &[&str]) -> std::process::Output {
        self.cli_command(cmd, args).output().unwrap()
    }
    fn cli_command(&self, cmd: &str, args: &[&str]) -> Command {
        let mut command = Command::new(env!("CARGO_BIN_EXE_foundry"));
        command
            .env_clear()
            .env("PATH", "/usr/bin:/bin")
            .env("HOME", &self.f.root.0)
            .env("TMPDIR", &self.f.root.0)
            .args([
                cmd,
                "--db",
                self.f.db_path.to_str().unwrap(),
                "--installation-id",
                &self.f.config.installation_id,
                "--database-id",
                &self.f.config.database_id,
            ])
            .args(args);
        if self.f.b3 {
            command
                .env("FOUNDRY_PRODUCT_PROFILE", "b3")
                .env("FOUNDRY_B3_ROOT", &self.f.root.0);
        }
        command
    }
    fn delivery(&self, issue: &str, title: &str, body: &str) -> ProductDelivery {
        let payload = json!({"issue_number":17,"title":title,"body":body}).to_string();
        let updated = self.f.now.to_rfc3339();
        let version = foundry_ledger::product::delivery_version_digest(
            issue,
            &updated,
            "github-issue",
            &payload,
        );
        ProductDelivery {
            delivery_id: foundry_ledger::product::github_delivery_id(
                &self.f.config.installation_id,
                "github-primary",
                "https://api.github.com",
                "repo:1",
                issue,
                &version,
            ),
            connector_id: "github-primary".into(),
            repository_id: "repo:1".into(),
            issue_id: issue.into(),
            observed_updated_at: updated,
            version_digest: version,
            task_kind: "github-issue".into(),
            payload,
        }
    }
    fn persist(&self, items: &[ProductDelivery]) {
        let cursor = ProductPollCursor {
            connector_id: "github-primary".into(),
            query_fingerprint: "offline".into(),
            sweep_id: "offline".into(),
            next_page: 1,
            page_ceiling: 1,
            updated_at: self.f.now.to_rfc3339(),
        };
        self.f
            .store()
            .persist_intake_page_for_service(&self.f.service, &cursor, items, &[], Utc::now())
            .unwrap();
    }
    fn intake(&self, order: &str, d: &ProductDelivery) -> Value {
        let path = self.f.root.0.join("input");
        fs::write(&path, &d.payload).unwrap();
        let out = self.cli(
            "product-intake",
            &[
                "--connector",
                "github-primary",
                "--repository-id",
                "repo:1",
                "--service-file",
                self.f.root.0.join("service").to_str().unwrap(),
                "--order",
                order,
                "--issue-id",
                &d.issue_id,
                "--issue-snapshot",
                path.to_str().unwrap(),
                "--observed-updated-at",
                &d.observed_updated_at,
            ],
        );
        assert!(
            out.status.success(),
            "{}",
            String::from_utf8_lossy(&out.stderr)
        );
        serde_json::from_slice(&out.stdout).unwrap()
    }
    fn select(&self, order: &str) {
        self.f
            .store()
            .select_order_pack(
                &self.f.owner_session,
                order,
                1,
                SOURCE,
                &self.pack,
                0,
                &format!("select-{order}"),
                Utc::now(),
            )
            .unwrap();
    }
    fn authorize(&self, order: &str, admission: &str) -> std::process::Output {
        self.authorize_digest(order, admission, &sha(self.task().as_bytes()))
    }
    fn authorize_digest(&self, order: &str, admission: &str, digest: &str) -> std::process::Output {
        self.cli(
            "product-task",
            &[
                "--session-file",
                self.f.root.0.join("owner").to_str().unwrap(),
                "--order",
                order,
                "--lifecycle",
                "1",
                "--admission-hash",
                admission,
                "--task-sha256",
                digest,
                "--request-key",
                &format!("owner-{order}"),
            ],
        )
    }
    fn approved(&self, order: &str) {
        let admission = self.intake(order, &self.delivery(order, "first", &self.task()));
        self.select(order);
        let out = self.authorize(order, admission["admission_hash"].as_str().unwrap());
        assert!(
            out.status.success(),
            "{}",
            String::from_utf8_lossy(&out.stderr)
        );
    }
}
fn scope(f: &RuntimeFixture, actor: &str, cap: ProductCapability, op: ScopeMutation, key: &str) {
    let revision:i64=reader(&f.db_path).query_row("SELECT coalesce((SELECT revision FROM product_scope_subject_revisions_v1 WHERE subject_id=?1 AND source_instance_id=?2),0)",params![actor,SOURCE],|r|r.get(0)).unwrap();
    f.store()
        .change_product_scope(
            &fs::read_to_string(f.root.0.join("admin-verifier")).unwrap(),
            actor,
            SOURCE,
            cap,
            op,
            revision,
            key,
            Utc::now(),
        )
        .unwrap();
}

struct Inspect(PathBuf);
impl foundry_line::StageExecutor for Inspect {
    fn offline_inspector(&self) -> bool {
        true
    }
    fn execute(
        &mut self,
        stage: &foundry_line::StageTask,
    ) -> Result<foundry_line::StageOutput, String> {
        assert!(matches!(stage.role.as_str(), "verify" | "lens"));
        let bytes = git(
            &self.0,
            &["show", &format!("{}:README", stage.artifact_commit)],
        );
        if bytes != b"first\nsecond\n" {
            return Err("unexpected Git blob".into());
        }
        let path = stage.workdir.join("inspection.json");
        fs::write(
            &path,
            json!({"commit":stage.artifact_commit,"blob_sha256":sha(&bytes)}).to_string(),
        )
        .unwrap();
        Ok(foundry_line::StageOutput {
            log_path: path.display().to_string(),
            inspected_commit: Some(stage.artifact_commit.clone()),
            ..Default::default()
        })
    }
}
