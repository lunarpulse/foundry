//! foundry-serve — the M1 read-model API (plan T11).
//!
//! The ledger is the ONLY source of truth: every request replays the journal
//! snapshot in one logical read (review #2: a consistent snapshot contract).
//! Responses carry `height`, `head_hash`, `read_at` so a consumer always
//! knows which ledger state it is looking at. No orders table — the
//! journal==state invariant is structural, not maintained.

pub mod approval_service;
pub mod approve;
pub mod approve_v2;
pub mod artifact_http;
pub mod audit_report;
pub mod auth_http;
pub mod export_http;
pub mod fake_noop;
pub mod health;
pub mod http;
mod legacy_b3;
pub mod identity;
pub mod policy_http;
pub mod privacy;
pub mod read_guard;
pub mod review_hold;
pub mod scope;
pub mod scope_http;
pub mod serve_wiring;
use foundry_ledger::{LedgerRow, SqliteLedger};
use foundry_line::{
    DieStageExecutor, InspectingReviewRun, PackReviewHost, UnavailableStageExecutor,
    durable_review_run, line::Line,
};
use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::Arc;

/// Order state names, exactly the kanban columns (T12 consumes 1:1).
pub const STATE_NAMES: &[&str] = &[
    "received",
    "queued",
    "working",
    "review",
    "waiting",
    "publishing",
    "unknown",
    "shipped",
    "failed",
    "rejected",
    "canceling",
    "canceled",
];

pub(crate) fn identity_hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}

pub struct SnapshotMeta {
    pub height: i64,
    pub head_hash: String,
    pub read_at: String,
}

#[derive(serde::Serialize)]
pub struct OrdersResponse {
    pub height: i64,
    pub head_hash: String,
    pub read_at: String,
    pub counts: HashMap<String, usize>,
    pub cards: Vec<Card>,
}

#[derive(serde::Serialize)]
pub struct Card {
    pub order_id: String,
    pub state: String,
    pub attempt: u32,
    pub last_event: String,
    pub at: String,
}

#[derive(serde::Serialize)]
pub struct OrderDetail {
    pub height: i64,
    pub head_hash: String,
    pub read_at: String,
    pub order_id: String,
    pub state: String,
    /// T31: journal rows leave through the privacy whitelist —
    /// event payloads scrubbed, actor omitted (kept in the raw
    /// ledger for audit; the API never serializes it).
    pub journal: Vec<crate::privacy::PublicLedgerRow>,
}

#[derive(serde::Serialize)]
pub struct VerifyResponse {
    pub height: i64,
    pub head_hash: String,
    pub read_at: String,
    pub chain_valid: bool,
}

/// Replay the journal into per-order cards. T16: delegates to the SINGLE
/// replay engine (foundry_ledger::replay) — the bespoke card parser was a
/// duplicated decoder of the Debug repr (reserved defect). Cards are the
/// LAST lifecycle of each order id (kanban semantics: what is it NOW).
/// Chain verification runs through the ledger's own verifier.
pub fn replay_cards(
    rows: &[LedgerRow],
    verify_chain: impl FnOnce(&[LedgerRow]) -> bool,
) -> Result<HashMap<String, Card>, String> {
    let replayed =
        foundry_ledger::replay::replay(rows, verify_chain).map_err(|e| format!("{e:?}"))?;
    let mut cards: HashMap<String, Card> = HashMap::new();
    for ro in replayed {
        // later lifecycles overwrite earlier ones (seq order is preserved)
        cards.insert(
            ro.order_id.clone(),
            Card {
                order_id: ro.order_id.clone(),
                state: ro.order.state().to_string(),
                attempt: ro.order.attempt(),
                last_event: String::new(), // per-card event tail kept simple; detail view has the journal
                at: String::new(),
            },
        );
    }
    Ok(cards)
}

pub type AppLine =
    Line<fake_noop::ServeGate, fake_noop::NoopHarness, SqliteLedger, fake_noop::NoopPublisher>;

/// T60f: the default ledger path with `~` EXPANDED — an unexpanded
/// literal tilde silently points at a nonexistent file (astra 3rd).
fn foundry_ledger_path() -> std::path::PathBuf {
    let raw = std::env::var("FOUNDRY_LEDGER").unwrap_or_else(|_| "~/.foundry/ledger.db".into());
    if let Some(rest) = raw.strip_prefix("~/")
        && let Ok(home) = std::env::var("HOME")
    {
        return std::path::PathBuf::from(home).join(rest);
    }
    std::path::PathBuf::from(raw)
}

pub struct ServeState {
    pub ledger: Arc<SqliteLedger>,
    /// M4 T29: identity store — sessions, capability matrix, token
    /// consumption. Guarded; every privileged op re-resolves state.
    pub identity: tokio::sync::Mutex<identity::Identity>,
    /// T30: single-org scope store — guards every read and mutation.
    pub scope: tokio::sync::Mutex<scope::ScopeStore>,
    /// T27 UI-1: the shared AppLine so approve actions go through the
    /// SAME gate/ledger path as the CLI (single token mint per action).
    /// Fake harness — serve never executes Dies; it only records human
    /// decisions on already-executed orders.
    pub line: Arc<AppLine>,

    /// M5.2 T60b: the governance half — pipeline, apply layer,
    /// durable coordinator. ONE instance; the /api/policy/apply
    /// handler is the only production borrower.
    pub policy: policy_http::PolicyState,
}

impl ServeState {
    pub fn new(ledger_path: impl Into<PathBuf>) -> Result<Self, String> {
        let timeout_secs = DieStageExecutor::configured_timeout()?;
        let binary = std::env::var_os("FOUNDRY_DIE_BINARY");
        let repo = std::env::var_os("FOUNDRY_REPO_PATH");
        if binary.is_some() != repo.is_some()
            || binary.is_some() && std::env::var_os("FOUNDRY_REVIEW_PACK").is_none()
        {
            return Err("incomplete review executor configuration".into());
        }
        let path: PathBuf = ledger_path.into();
        let ledger = SqliteLedger::open(&path).map_err(|e| format!("open ledger: {e:?}"))?;
        let ledger2 = SqliteLedger::open(&path).map_err(|e| format!("open ledger: {e:?}"))?;
        let mut line: AppLine = Line::new(
            Arc::new(fake_noop::ServeGate),
            Arc::new(fake_noop::NoopHarness),
            Arc::new(tokio::sync::Mutex::new(ledger2)),
            Arc::new(fake_noop::NoopPublisher),
            Arc::new(fake_noop::AllowHumanPolicy),
        );
        if let Ok(pack) = std::env::var("FOUNDRY_REVIEW_PACK") {
            let tuple_path =
                std::env::var("FOUNDRY_TUPLES").unwrap_or_else(|_| "~/.foundry/tuples.db".into());
            let tuple_path = if let Some(rest) = tuple_path.strip_prefix("~/") {
                std::env::var("HOME")
                    .map(PathBuf::from)
                    .unwrap_or_default()
                    .join(rest)
            } else {
                PathBuf::from(tuple_path)
            };
            let tuples: Arc<dyn foundry_exec::TupleStore> = Arc::new(
                foundry_exec::SqliteTupleStore::open(&tuple_path)
                    .map_err(|e| format!("tuple store: {e:?}"))?,
            );
            line.set_tuple_store(tuples.clone());
            let host_db = PackReviewHost::default_db_path();
            let executor: Box<dyn foundry_line::StageExecutor> = match (
                std::env::var("FOUNDRY_DIE_BINARY"),
                std::env::var("FOUNDRY_REPO_PATH"),
            ) {
                (Ok(binary), Ok(repo)) => {
                    let profile =
                        std::env::var("FOUNDRY_DIE_PROFILE").unwrap_or_else(|_| "coding".into());
                    let default_sessions = host_db
                        .parent()
                        .unwrap_or(std::path::Path::new("."))
                        .join("sessions");
                    let session_root = std::env::var("FOUNDRY_SESSION_ROOT")
                        .map(PathBuf::from)
                        .unwrap_or(default_sessions);
                    Box::new(DieStageExecutor::new(
                        PathBuf::from(binary),
                        profile,
                        timeout_secs,
                        PathBuf::from(repo),
                        session_root,
                    ))
                }
                _ => Box::new(UnavailableStageExecutor),
            };
            let host = PackReviewHost::new(&pack, executor, &host_db)
                .map_err(|e| format!("review host: {e:?}"))?;
            let runner = durable_review_run(host, &host_db, tuples)
                .map_err(|e| format!("review runner: {e}"))?;
            line = line.with_review_run(InspectingReviewRun::new(runner));
        }
        let ident =
            identity::Identity::open(std::path::Path::new(&path.with_extension("identity.db")))
                .map_err(|e| format!("identity open: {e}"))?;
        let scope_store = scope::ScopeStore::open(
            std::path::Path::new(&path.with_extension("scope.db")),
            scope::OrgConfig {
                org_id: "local".into(),
                bound_sources: vec!["github:lunarpulse/foundary-demo".into()],
            },
        )
        .map_err(|e| format!("scope open: {e}"))?;
        // M5.2 T60f: the pipeline is constructed WITH a real ledger
        // reader — production ingestion cannot be permissive.
        let pipeline = foundry_watch::retro::InsightPipeline::with_reader(
            foundry_watch::retro::QueryCatalog::frozen_v1(),
            foundry_watch::evaluation_protocol::frozen_policy_graph(),
            std::sync::Arc::new(
                foundry_watch::evidence_recompute::LedgerEvidenceReader::new(foundry_ledger_path()),
            ),
        );
        let gov_path = std::env::var("FOUNDRY_GOVERNANCE_DB").unwrap_or_else(|_| {
            let home = std::env::var("HOME").unwrap_or_else(|_| ".".into());
            format!("{home}/.foundry/governance.db")
        });
        let coordinator = foundry_watch::coordinator::GovernanceCoordinator::open(
            std::path::Path::new(&gov_path),
        )
        .map_err(|e| format!("open governance journal: {e:?}"))?;
        Ok(Self {
            ledger: Arc::new(ledger),
            identity: tokio::sync::Mutex::new(ident),
            scope: tokio::sync::Mutex::new(scope_store),
            line: Arc::new(line),
            policy: policy_http::PolicyState {
                pipeline: tokio::sync::Mutex::new(pipeline),
                layer: tokio::sync::Mutex::new(
                    foundry_watch::policy_apply::PolicyApplicationLayer::new(),
                ),
                coordinator: tokio::sync::Mutex::new(coordinator),
                proposer: "serve".into(),
            },
        })
    }

    fn snapshot_meta(&self, rows: &[LedgerRow]) -> SnapshotMeta {
        SnapshotMeta {
            height: rows.len() as i64,
            head_hash: rows
                .last()
                .map(|r| r.hash.clone())
                .unwrap_or_else(|| "GENESIS".into()),
            read_at: chrono::Utc::now().to_rfc3339(),
        }
    }

    pub fn orders(&self, state_filter: Option<&str>, limit: usize) -> OrdersResponse {
        // ONE consistent read: read_all is a single locked query pass.
        let rows = self.ledger.read_all().unwrap_or_default();
        let meta = self.snapshot_meta(&rows);
        let cards = replay_cards(&rows, |rs| {
            rs.iter()
                .zip(rs.iter().skip(1))
                .all(|(a, b)| b.prev_hash == a.hash)
        })
        .unwrap_or_default();
        let mut counts: HashMap<String, usize> = HashMap::new();
        for name in STATE_NAMES {
            counts.insert(name.to_string(), 0);
        }
        let mut list: Vec<Card> = cards
            .into_values()
            .filter(|c| state_filter.is_none_or(|f| c.state == f))
            .collect();
        for c in &list {
            *counts.entry(c.state.clone()).or_default() += 1;
        }
        list.sort_by(|a, b| a.at.cmp(&b.at));
        list.truncate(limit);
        OrdersResponse {
            height: meta.height,
            head_hash: meta.head_hash,
            read_at: meta.read_at,
            counts,
            cards: list,
        }
    }

    pub fn order_detail(&self, order_id: &str) -> Option<OrderDetail> {
        let rows = self.ledger.read_all().unwrap_or_default();
        let meta = self.snapshot_meta(&rows);
        let mine: Vec<crate::privacy::PublicLedgerRow> = rows
            .iter()
            .filter(|r| r.order_id == order_id)
            .map(crate::privacy::PublicLedgerRow::from_row_public)
            .collect();
        let state = rows
            .iter()
            .rfind(|r| r.order_id == order_id)
            .map(|r| r.to_state.clone())?;
        Some(OrderDetail {
            height: meta.height,
            head_hash: meta.head_hash,
            read_at: meta.read_at,
            order_id: order_id.to_string(),
            state,
            journal: mine,
        })
    }

    pub fn verify(&self) -> VerifyResponse {
        let rows = self.ledger.read_all().unwrap_or_default();
        let meta = self.snapshot_meta(&rows);
        let chain_valid = self.ledger.verify_chain().unwrap_or(false);
        VerifyResponse {
            height: meta.height,
            head_hash: meta.head_hash,
            read_at: meta.read_at,
            chain_valid,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use foundry_domain::ports::Ledger;
    use foundry_domain::{Order, OrderEvent};

    fn mk_order(id: &str) -> Order {
        Order::new(
            id.into(),
            foundry_domain::ExternalRef::github("o/r", "1", "k".into()),
            chrono::Utc::now(),
        )
    }

    #[test]
    fn replay_groups_by_order_and_tracks_state() {
        let db = std::env::temp_dir().join(format!("serve-t-{}.db", std::process::id()));
        let _ = std::fs::remove_file(&db);
        let mut led = SqliteLedger::open(&db).unwrap();
        let _o = mk_order("o-1");
        let actor = foundry_domain::ActorId {
            kind: foundry_domain::ActorKind::Agent,
            source: "t".into(),
            id: "t".into(),
        };
        led.append(
            "o-1",
            &OrderEvent::Queued,
            foundry_domain::OrderState::Received,
            foundry_domain::OrderState::Queued,
            &actor,
            chrono::Utc::now(),
        )
        .unwrap();
        led.append(
            "o-1",
            &OrderEvent::DieStarted,
            foundry_domain::OrderState::Queued,
            foundry_domain::OrderState::Working,
            &actor,
            chrono::Utc::now(),
        )
        .unwrap();
        led.append(
            "o-1",
            &OrderEvent::DieSucceeded { attempt: 1 },
            foundry_domain::OrderState::Working,
            foundry_domain::OrderState::Inspecting,
            &actor,
            chrono::Utc::now(),
        )
        .unwrap();
        let rows = led.read_all().unwrap();
        let cards = replay_cards(&rows, |rs| {
            rs.iter()
                .zip(rs.iter().skip(1))
                .all(|(a, b)| b.prev_hash == a.hash)
        })
        .unwrap_or_default();
        assert_eq!(cards["o-1"].state, "review");
        assert_eq!(cards["o-1"].attempt, 1);
        let _ = std::fs::remove_file(&db);
    }

    #[test]
    fn orders_response_has_consistent_meta() {
        let db = std::env::temp_dir().join(format!("serve-m-{}.db", std::process::id()));
        let _ = std::fs::remove_file(&db);
        let mut led = SqliteLedger::open(&db).unwrap();
        let actor = foundry_domain::ActorId {
            kind: foundry_domain::ActorKind::Agent,
            source: "t".into(),
            id: "t".into(),
        };
        led.append(
            "o-9",
            &OrderEvent::Queued,
            foundry_domain::OrderState::Received,
            foundry_domain::OrderState::Queued,
            &actor,
            chrono::Utc::now(),
        )
        .unwrap();
        let state = ServeState::new(&db).unwrap();
        let resp = state.orders(None, 50);
        assert_eq!(resp.height, 1);
        assert_ne!(resp.head_hash, "GENESIS");
        assert_eq!(resp.counts["queued"], 1);
        assert_eq!(resp.cards.len(), 1);
        let v = state.verify();
        assert!(v.chain_valid);
        let _ = std::fs::remove_file(&db);
    }
}
