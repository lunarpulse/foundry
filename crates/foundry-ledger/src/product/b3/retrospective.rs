//! One catalog query, over the session, provenance and evidence of a single SQLite snapshot.
use super::*;
use RetrospectiveError as Error;
use chrono::SecondsFormat;
use code_change::ProducerStatus;
use evaluation::Cost;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::sync::Arc;

const MAX_ELIGIBLE: usize = 1000;
const QUERY: &str = "run_outcomes_cost_v1";

struct Reader {
    pin: Identity,
    config: ProductConfig,
    clock: Arc<dyn ProductClock>,
}

impl ProductStore {
    pub fn retrospective_reader(&self) -> Option<Arc<dyn RetrospectiveReader>> {
        Some(Arc::new(Reader {
            pin: self.b3_custody.as_ref()?.identity.clone(),
            config: ProductConfig {
                installation_id: self.installation_id.clone(),
                database_id: self.database_id.clone(),
            },
            clock: self.clock.clone(),
        }))
    }
}

fn storage(_: impl std::fmt::Debug) -> Error {
    Error::Store
}

fn evidence(e: ProductError) -> Error {
    match e {
        ProductError::Database(rusqlite::Error::SqliteFailure(_, ref msg))
            if msg.as_deref() != Some("malformed JSON") =>
        {
            Error::Store
        }
        _ => Error::InvalidEvidence,
    }
}

fn normalized(at: DateTime<Utc>) -> String {
    at.to_rfc3339_opts(SecondsFormat::Nanos, true)
}

impl RetrospectiveReader for Reader {
    fn report(
        &self,
        session: &str,
        source: &str,
        repository: &str,
        from: DateTime<Utc>,
        to: DateTime<Utc>,
        pack: Option<&str>,
    ) -> Result<Vec<u8>, Error> {
        let custody =
            Custody::existing(&self.pin.root, &self.pin.path, &self.config).map_err(storage)?;
        if custody.identity != self.pin {
            return Err(Error::Store);
        }
        let mut conn = readonly(&self.pin.path).map_err(storage)?;
        let tx = conn.transaction().map_err(storage)?;
        // Structural inventory and singleton identity only. Order data validation
        // belongs below the capability check, including on an empty window.
        validate(&tx, &self.config, false).map_err(storage)?;
        custody.check(&self.config).map_err(storage)?;
        check_file(&tx, true).map_err(storage)?;
        custody.validate_artifact_binding(&tx).map_err(storage)?;
        if !scope_enforced_in(&tx).map_err(storage)? {
            return Err(Error::Store);
        }
        let actor = resolve_session_in(&tx, session, self.clock.now()).map_err(|e| match e {
            ProductError::Invariant(_) => Error::Unauthenticated,
            _ => Error::Store,
        })?;
        let cap = ProductCapability::ReadArtifact;
        let permitted:bool = tx.query_row("SELECT EXISTS(
            SELECT 1 FROM product_scope_grants_v1 g JOIN product_scope_source_instances_v1 i USING(source_instance_id)
            JOIN product_scope_subject_revisions_v1 r USING(subject_id,source_instance_id)
            WHERE g.subject_id=?1 AND g.capability=?2 AND g.enabled=1 AND i.source_instance_id=?3 AND i.repository_key=?4)",
            params![actor.actor_id,cap.as_str(),source,repository], |r|r.get(0)).map_err(storage)?;
        if !permitted || !cap.allowed_for_role(&actor.role) {
            return Err(Error::Unavailable);
        }
        if to <= from {
            return Err(Error::InvalidRequest);
        }
        if to - from > chrono::Duration::days(31) {
            return Err(Error::Limit);
        }
        let filters = json!({"source_instance_id":source,"repository_key":repository,
            "from":normalized(from),"to":normalized(to),"pack_digest":pack});
        let mut report = Report::default();
        let mut members = Vec::new();
        // One row per producer. Never start from evaluations or from model calls.
        let mut q = tx
            .prepare(
                "SELECT p.order_id FROM product_producers_v1 p
            JOIN product_orders_v1 o USING(order_id)
            JOIN product_scope_order_provenance_v1 s USING(order_id,lifecycle)
            WHERE s.source_instance_id=?1 AND s.verified=1 ORDER BY p.operation_key",
            )
            .map_err(storage)?;
        let orders = q
            .query_map([source], |r| r.get::<_, String>(0))
            .map_err(storage)?;
        for order in orders {
            let order = order.map_err(storage)?;
            let scope = order_scope_binding(&tx, &actor, &order, cap).map_err(|e| match e {
                ProductError::Invariant(_) => Error::Unavailable,
                _ => evidence(e),
            })?;
            if scope.source_instance_id != source || scope.repository_key != repository {
                return Err(Error::Unavailable);
            }
            // Authenticate the membership clock against the same order's hashed
            // reservation receipt, including the operation and claim it names.
            let reservation = tx
                .query_row(
                    "SELECT l.seq,l.order_id,l.from_state,l.to_state,l.event,l.actor,l.intent,l.at,l.prev_hash,l.hash,l.event_json
                 FROM product_producer_events_v1 e
                 JOIN product_producers_v1 p USING(order_id)
                 JOIN product_transition_receipts_v1 t ON t.order_id=p.order_id AND t.lifecycle=?2
                 JOIN ledger l ON l.seq=t.seq AND l.order_id=t.order_id AND l.hash=t.event_hash
                 WHERE e.order_id=?1 AND e.state='reserved' AND t.operation='code-change-reserved'
                   AND e.at=l.at AND l.actor='Service/'||p.service
                   AND json_extract(l.intent,'$.operation_key')=p.operation_key
                   AND json_extract(l.intent,'$.worker')=p.worker
                   AND json_extract(l.intent,'$.epoch')=p.epoch
                   AND json_extract(l.intent,'$.fence')=p.fence
                   AND json_extract(l.intent,'$.deadline')=p.deadline",
                    params![order, scope.lifecycle],
                    ledger_row_from_sql,
                )
                .map_err(|e| evidence(e.into()))?;
            if crate::sqlite::expected_row_hash(&reservation, &reservation.prev_hash)
                != reservation.hash
            {
                return Err(Error::InvalidEvidence);
            }
            let at: DateTime<Utc> = reservation.at.parse().map_err(|_| Error::InvalidEvidence)?;
            if at < from || at >= to {
                continue;
            }
            let (task, paid) = code_change::evaluation_task(&tx, &order).map_err(evidence)?;
            if task.lifecycle != scope.lifecycle
                || task.source != source
                || task.admission_sequence != scope.admission_sequence
            {
                return Err(Error::InvalidEvidence);
            }
            if pack.is_some_and(|digest| digest != task.pack_digest) {
                continue;
            }
            let p=tx.query_row("SELECT p.order_id,t.lifecycle,p.operation_key,p.state,p.worker,p.epoch,p.fence,p.deadline,p.result_commit,p.artifact_sha256
            FROM product_producers_v1 p JOIN product_code_tasks_v1 t USING(order_id) JOIN product_producer_events_v1 e
            ON e.order_id=p.order_id AND e.state=p.state WHERE p.order_id=?1",[&order],ProducerStatus::from_row).map_err(|e|evidence(e.into()))?;
            match p.state.as_str() {
                "reserved" | "sealed" => report.excluded += 1,
                "collected" | "uncertain" => {
                    report.eligible += 1;
                    if report.eligible > MAX_ELIGIBLE {
                        return Err(Error::Limit);
                    }
                }
                _ => return Err(Error::InvalidEvidence),
            }
            members.push((scope, task, paid, at, p));
        }
        drop(q);
        // The cap is a property of the complete authorized membership. Interpret
        // accounting and outcome evidence only after this census has succeeded.
        for (binding, task, paid, at, producer) in members {
            let scope = binding
                .verify(&tx, evaluation::scoped_state)
                .map_err(evidence)?;
            report.add(&tx, &scope, &task, paid, at, &producer)?;
        }
        let result = report.finish(filters, &self.config)?;
        tx.commit().map_err(storage)?;
        Ok(result)
    }
}

#[derive(Default)]
struct Report {
    inputs: Vec<Value>,
    packs: BTreeMap<String, Pack>,
    eligible: usize,
    excluded: usize,
}

#[derive(Default, Serialize)]
struct Pack {
    // Wire fields in canonical UTF-8 key order. Direct serialization keeps
    // integer money exact up to MAX_ELIGIBLE * i64::MAX (< 2^73).
    approval: Value,
    approved: usize,
    call_count: i64,
    collected: usize,
    decision_unavailable: usize,
    delivered_count: i64,
    evaluated: usize,
    final_cost_microusd: Option<i128>,
    held_microusd: i128,
    known_microusd: i128,
    missing_evaluations: usize,
    pack_digest: String,
    pending_human: usize,
    reproduction: Vec<Value>,
    review_failed: usize,
    review_held: usize,
    review_pending: usize,
    review_unavailable: usize,
    runs: Vec<Value>,
    total_runs: usize,
    unavailable_comparability: usize,
    uncertain: usize,
    uncertain_calls: i64,
    #[serde(skip)]
    cohorts: BTreeMap<(String, String), BTreeMap<String, usize>>,
}

fn approval(approved: usize, pending: usize) -> Value {
    let denominator = approved + pending;
    json!({"numerator":approved,"denominator":denominator,
        "rate":(denominator!=0).then_some([approved,denominator])})
}

#[derive(Serialize)]
struct AttemptInput {
    grant_id: String,
    run: String,
    request_id: String,
    attempt: String,
    reserved: i64,
    state: String,
    actual: Option<i64>,
    held_microusd: i64,
    delivered: i64,
}

fn attempts(tx: &Transaction<'_>, key: &str) -> Result<Vec<AttemptInput>, ProductError> {
    let mut q = tx.prepare(
        "SELECT grant_id,run,request_id,attempt,reserved,state,actual,delivered
         FROM product_model_attempts_v2 WHERE run=?1 ORDER BY grant_id,run,request_id,attempt",
    )?;
    let rows = q.query_map([key], |r| {
        let reserved = r.get(4)?;
        let actual: Option<i64> = r.get(6)?;
        Ok(AttemptInput {
            grant_id: r.get(0)?,
            run: r.get(1)?,
            request_id: r.get(2)?,
            attempt: r.get(3)?,
            reserved,
            state: r.get(5)?,
            actual,
            held_microusd: if actual.is_none() { reserved } else { 0 },
            delivered: r.get(7)?,
        })
    })?;
    Ok(rows.collect::<Result<_, _>>()?)
}

impl Report {
    fn add(
        &mut self,
        tx: &Transaction<'_>,
        scope: &ScopedOrderView,
        task: &code_change::TaskReceipt,
        paid: bool,
        at: DateTime<Utc>,
        p: &ProducerStatus,
    ) -> Result<(), Error> {
        let order = &scope.order_id;
        verify_pinned(tx, task, &p.operation_key, paid).map_err(evidence)?;
        let mut input = json!({"order_id":order,"operation_key":p.operation_key,"lifecycle":scope.lifecycle,
            "reserved_at":normalized(at),"producer_state":p.state,"pack_digest":task.pack_digest});
        if matches!(p.state.as_str(), "reserved" | "sealed") {
            input["eligibility"] = json!("excluded_active");
            self.inputs.push(input);
            return Ok(());
        }
        code_change::model::require_consumed(tx, order, &p.operation_key).map_err(evidence)?;
        let cost = evaluation::cost(tx, task, p).map_err(evidence)?;
        let rows = attempts(tx, &p.operation_key).map_err(evidence)?;
        let eval = match p.state.as_str() {
            "collected" => {
                Some(evaluation::project(tx, scope, &p.operation_key).map_err(evidence)?)
            }
            "uncertain"
                if !evaluation::inconsistent_uncollected(
                    tx,
                    order,
                    &p.operation_key,
                    scope.lifecycle,
                )
                .map_err(evidence)? =>
            {
                None
            }
            _ => return Err(Error::InvalidEvidence),
        };
        let pack = self
            .packs
            .entry(task.pack_digest.clone())
            .or_insert_with(|| Pack {
                pack_digest: task.pack_digest.clone(),
                ..Pack::default()
            });
        pack.add(p, &cost, eval.as_ref())?;
        input["eligibility"] = json!("eligible");
        input["task_sha256"] = json!(task.task_sha256);
        input["base_commit"] = json!(task.base_commit);
        input["attempts"] = json!(rows);
        input["evaluation"] = json!(eval);
        self.inputs.push(input);
        Ok(())
    }

    fn finish(self, filters: Value, config: &ProductConfig) -> Result<Vec<u8>, Error> {
        let mut operands = json!({"query_id":QUERY,"version":1,"installation_id":config.installation_id,
            "database_id":config.database_id,"filters":filters,"inputs":self.inputs});
        operands.sort_all_objects();
        let hash = hex::encode(Sha256::digest(
            serde_json::to_vec(&operands).map_err(storage)?,
        ));
        let approved = self.packs.values().map(|p| p.approved).sum();
        let pending = self.packs.values().map(|p| p.pending_human).sum();
        #[derive(Serialize)]
        struct Response {
            approval: Value,
            eligible_runs: usize,
            excluded_active: usize,
            filters: Value,
            input_sha256: String,
            packs: Vec<Pack>,
            query_id: &'static str,
            units: &'static str,
            version: u8,
        }
        serde_json::to_vec(&Response {
            approval: approval(approved, pending),
            eligible_runs: self.eligible,
            excluded_active: self.excluded,
            filters,
            input_sha256: hash,
            packs: self.packs.into_values().map(Pack::finish).collect(),
            query_id: QUERY,
            units: "µUSD",
            version: 1,
        })
        .map_err(storage)
    }
}

impl Pack {
    fn add(&mut self, p: &ProducerStatus, c: &Cost, eval: Option<&Value>) -> Result<(), Error> {
        self.total_runs += 1;
        self.call_count += c.call_count;
        self.delivered_count += c.delivered_count;
        self.uncertain_calls += c.uncertain_calls;
        self.known_microusd += i128::from(c.known_microusd);
        self.held_microusd += i128::from(c.held_microusd);
        let snapshot = if let Some(e) = eval {
            self.collected += 1;
            self.evaluated += 1;
            match e["decision_state"].as_str() {
                Some("approved") => self.approved += 1,
                Some("pending_human") => self.pending_human += 1,
                Some("unavailable") => self.decision_unavailable += 1,
                _ => return Err(Error::InvalidEvidence),
            }
            match e["review_state"].as_str() {
                Some("held") => self.review_held += 1,
                Some("failed") => self.review_failed += 1,
                Some("pending") => self.review_pending += 1,
                Some("passed") => {}
                _ => return Err(Error::InvalidEvidence),
            }
            let field = |name: &str| {
                e[name]
                    .as_str()
                    .map(str::to_owned)
                    .ok_or(Error::InvalidEvidence)
            };
            *self
                .cohorts
                .entry((field("task_sha256")?, field("base_commit")?))
                .or_default()
                .entry(field("patch_sha256")?)
                .or_default() += 1;
            Some(
                json!({"collected_at":e["collected_at"],"call_count":e["call_count"],"delivered_count":e["delivered_count"],
                "known_microusd":e["known_microusd"],"held_microusd":e["held_microusd"],"uncertain_calls":e["uncertain_calls"]}),
            )
        } else {
            self.uncertain += 1;
            self.missing_evaluations += 1;
            self.unavailable_comparability += 1;
            self.review_unavailable += 1;
            self.decision_unavailable += 1;
            None
        };
        let mut run = serde_json::to_value(c).map_err(storage)?;
        run["operation_key"] = json!(p.operation_key);
        run["producer_state"] = json!(p.state);
        run["collection_snapshot"] = json!(snapshot);
        self.runs.push(run);
        Ok(())
    }

    fn finish(mut self) -> Self {
        self.approval = approval(self.approved, self.pending_human);
        self.final_cost_microusd = (self.uncertain_calls == 0).then_some(self.known_microusd);
        for ((task, base), counts) in std::mem::take(&mut self.cohorts) {
            let n: usize = counts.values().sum();
            let patches: Vec<_> = counts
                .into_iter()
                .map(|(patch, count)| json!({"patch_sha256":patch,"distinct_producers":count}))
                .collect();
            self.reproduction.push(json!({"task_sha256":task,"base_commit":base,"pack_digest":self.pack_digest,"evaluated_runs":n,"patches":patches}));
        }
        self
    }
}
