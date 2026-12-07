//! A collection snapshot belongs to the same transaction as its S1 receipt.
//! Review and human decisions are projected from their own durable records.
use super::*;
use code_change::{ModelGrant, ProducerStatus, TaskReceipt};
use foundry_exec::{HostKey, HostResult};
use serde_json::Value;
use sha2::{Digest, Sha256};

fn invalid() -> ProductError {
    ProductError::Invariant("invalid evaluation evidence")
}

fn require(condition: bool) -> Result<(), ProductError> {
    if condition { Ok(()) } else { Err(invalid()) }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub(super) struct Cost {
    pub(super) call_count: i64,
    pub(super) delivered_count: i64,
    pub(super) known_microusd: i64,
    pub(super) held_microusd: i64,
    pub(super) uncertain_calls: i64,
}

pub(super) fn cost(
    tx: &Transaction<'_>,
    task: &TaskReceipt,
    p: &ProducerStatus,
) -> Result<Cost, ProductError> {
    let policy: Option<(String, i64)> = tx
        .query_row(
            "SELECT g.policy,b.ceiling_microusd FROM product_exec_budget_v1 b
         JOIN product_model_grants_v2 g USING(grant_id,order_id,operation_key)
         WHERE b.order_id=?1 AND g.receipt=?2",
            params![
                task.order_id,
                serde_json::to_string(task).map_err(|_| invalid())?
            ],
            |r| Ok((r.get(0)?, r.get(1)?)),
        )
        .optional()?;
    let (spent, held, calls) = if let Some((policy, cap)) = policy {
        let grant: ModelGrant = serde_json::from_str(&policy).map_err(|_| invalid())?;
        code_change::model::accounting(tx, &grant, &p.operation_key, grant.hold()?, cap)?
            .ok_or_else(invalid)?
    } else {
        let unpaid: bool = tx.query_row(
            "SELECT grant_id IS NULL FROM product_exec_budget_v1 WHERE order_id=?1",
            [&task.order_id],
            |r| r.get(0),
        )?;
        require(unpaid)?;
        (0, 0, 0)
    };
    let (count, delivered, uncertain): (i64, i64, i64) = tx.query_row(
        "SELECT count(*),coalesce(sum(delivered),0),count(*) FILTER (WHERE actual IS NULL)
         FROM product_model_attempts_v2 WHERE run=?1 AND stage='authorized-producer'
         AND worker=?2 AND epoch=?3 AND fence=?4 AND lease=?5",
        params![p.operation_key, p.worker, p.epoch, p.fence, p.deadline],
        |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)),
    )?;
    require(count == i64::from(calls))?;
    let all: i64 = tx.query_row(
        "SELECT count(*) FROM product_model_attempts_v2 WHERE run=?1",
        [&p.operation_key],
        |r| r.get(0),
    )?;
    require(count == all)?;
    Ok(Cost {
        call_count: count,
        delivered_count: delivered,
        known_microusd: spent,
        held_microusd: held,
        uncertain_calls: uncertain,
    })
}

// The hashed B3 collection intent is the independent witness for values that
// can no longer be reconstructed after a delivery or settlement.
#[derive(Serialize, Deserialize)]
struct CollectionEvidence {
    cost: Cost,
    verify_stages: Vec<String>,
}

#[derive(Serialize)]
struct CollectionIntent<'a> {
    #[serde(flatten)]
    producer: &'a ProducerStatus,
    evaluation: &'a CollectionEvidence,
}

pub(in crate::product) fn collection_intent(
    tx: &Transaction<'_>,
    task: &TaskReceipt,
    producer: &ProducerStatus,
    registry: Option<&PackRegistryConfig>,
) -> Result<String, ProductError> {
    let path = registry
        .and_then(|r| r.snapshots.get(&task.pack_digest))
        .ok_or_else(invalid)?;
    let pack = foundry_pack::load_pack(path).map_err(|_| invalid())?;
    require(pack.digest() == task.pack_digest)?;
    // The journal identifies a completed dispatch stage by id. An id reused
    // with different roles cannot independently establish verify evidence.
    let mut roles = std::collections::BTreeMap::new();
    for stage in pack
        .nodes()
        .iter()
        .filter(|n| n.kind == "dispatch")
        .filter_map(|n| n.value.get("stages").and_then(|v| v.as_array()))
        .flatten()
    {
        let id = stage
            .get("id")
            .and_then(|v| v.as_str())
            .ok_or_else(invalid)?;
        let verify = stage.get("role").and_then(|v| v.as_str()) == Some("verify");
        *roles.entry(id).or_insert(true) &= verify;
    }
    let evaluation = CollectionEvidence {
        cost: cost(tx, task, producer)?,
        verify_stages: roles
            .into_iter()
            .filter(|(_, verify)| *verify)
            .map(|(id, _)| id.to_owned())
            .collect(),
    };
    serde_json::to_string(&CollectionIntent {
        producer,
        evaluation: &evaluation,
    })
    .map_err(|_| invalid())
}

#[derive(Debug, PartialEq, Serialize)]
struct Collection {
    operation_key: String,
    order_id: String,
    source_instance_id: String,
    repository_key: String,
    admission_hash: String,
    task_sha256: String,
    pack_digest: String,
    base_commit: String,
    lifecycle: i64,
    admission_seq: i64,
    attempt: i64,
    run_id: i64,
    result_commit: String,
    patch_sha256: String,
    collected_at: String,
    patch_bytes: i64,
    collection_seq: i64,
    collection_hash: String,
}

fn collection(
    tx: &Transaction<'_>,
    order: &str,
    key: &str,
) -> Result<(Collection, TaskReceipt, ProducerStatus, CollectionEvidence), ProductError> {
    let (task, paid) = code_change::evaluation_task(tx, order)?;
    let p = code_change::collected_producer(tx, order)?;
    require(p.operation_key == key && p.lifecycle == task.lifecycle)?;
    super::verify_pinned(tx, &task, key, paid)?;
    let (repository_key, patch_bytes, at, seq, hash, encoded): (
        String,
        i64,
        String,
        i64,
        String,
        String,
    ) = tx.query_row(
        "SELECT i.repository_key,length(p.artifact),e.at,t.seq,t.event_hash,l.intent
         FROM product_producers_v1 p JOIN product_producer_events_v1 e USING(order_id)
         JOIN product_exec_budget_v1 b USING(order_id,operation_key)
         JOIN product_exec_runs_v1 run USING(order_id)
         JOIN product_scope_order_provenance_v1 s USING(order_id,lifecycle)
         JOIN product_scope_source_instances_v1 i USING(source_instance_id)
         JOIN product_transition_receipts_v1 t USING(order_id,lifecycle)
         JOIN ledger l ON l.order_id=t.order_id AND l.seq=t.seq AND l.hash=t.event_hash
         WHERE p.order_id=?1 AND p.operation_key=?2 AND e.state='collected' AND e.at=l.at
         AND b.lifecycle=?3 AND s.verified=1 AND s.source_instance_id=?4
         AND s.admission_seq=?5 AND s.admission_hash=?6 AND run.attempt=1 AND run.run_id=1
         AND t.operation='code-change-collected' AND l.actor='Service/'||p.service
         AND (SELECT count(*) FROM product_transition_receipts_v1 tr WHERE tr.order_id=p.order_id
              AND tr.lifecycle=b.lifecycle AND tr.operation='code-change-collected')=1",
        params![
            order,
            key,
            task.lifecycle,
            task.source,
            task.admission_sequence,
            task.admission_hash
        ],
        |r| {
            Ok((
                r.get(0)?,
                r.get(1)?,
                r.get(2)?,
                r.get(3)?,
                r.get(4)?,
                r.get(5)?,
            ))
        },
    )?;
    let mut sealed = p.clone();
    sealed.state = "sealed".into();
    #[derive(Deserialize)]
    struct Witness {
        evaluation: CollectionEvidence,
    }
    let Witness { evaluation } = serde_json::from_str(&encoded).map_err(|_| invalid())?;
    require(
        serde_json::to_string(&CollectionIntent {
            producer: &sealed,
            evaluation: &evaluation,
        })
        .map_err(|_| invalid())?
            == encoded,
    )?;
    let c = Collection {
        operation_key: key.into(),
        order_id: order.into(),
        source_instance_id: task.source.clone(),
        repository_key,
        admission_hash: task.admission_hash.clone(),
        task_sha256: task.task_sha256.clone(),
        pack_digest: task.pack_digest.clone(),
        base_commit: task.base_commit.clone(),
        lifecycle: task.lifecycle,
        admission_seq: task.admission_sequence,
        attempt: 1,
        run_id: 1,
        result_commit: p.result_commit.clone().ok_or_else(invalid)?,
        patch_sha256: p.artifact_sha256.clone().ok_or_else(invalid)?,
        collected_at: at,
        patch_bytes,
        collection_seq: seq,
        collection_hash: hash,
    };
    Ok((c, task, p, evaluation))
}

pub(in crate::product) fn insert(
    tx: &Transaction<'_>,
    order: &str,
    key: &str,
) -> Result<(), ProductError> {
    let (c, _, _, evaluation) = collection(tx, order, key)?;
    let s = evaluation.cost;
    tx.execute("INSERT INTO product_run_evaluations_v1
        (operation_key,order_id,source_instance_id,repository_key,admission_hash,task_sha256,pack_digest,base_commit,
         lifecycle,admission_seq,attempt,run_id,result_commit,patch_sha256,collected_at,patch_bytes,collection_seq,collection_hash,
         call_count,delivered_count,known_microusd,held_microusd,uncertain_calls)
        VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,?11,?12,?13,?14,?15,?16,?17,?18,?19,?20,?21,?22,?23)",
        params![c.operation_key,c.order_id,c.source_instance_id,c.repository_key,c.admission_hash,c.task_sha256,c.pack_digest,c.base_commit,
        c.lifecycle,c.admission_seq,c.attempt,c.run_id,c.result_commit,c.patch_sha256,c.collected_at,c.patch_bytes,c.collection_seq,c.collection_hash,
        s.call_count,s.delivered_count,s.known_microusd,s.held_microusd,s.uncertain_calls])?;
    Ok(())
}

fn stored(
    tx: &Transaction<'_>,
    order: &str,
    key: &str,
) -> Result<(Collection, Cost), ProductError> {
    tx.query_row(
        "SELECT * FROM product_run_evaluations_v1 WHERE order_id=?1 AND operation_key=?2",
        params![order, key],
        |r| {
            Ok((
                Collection {
                    operation_key: r.get("operation_key")?,
                    order_id: r.get("order_id")?,
                    source_instance_id: r.get("source_instance_id")?,
                    repository_key: r.get("repository_key")?,
                    admission_hash: r.get("admission_hash")?,
                    task_sha256: r.get("task_sha256")?,
                    pack_digest: r.get("pack_digest")?,
                    base_commit: r.get("base_commit")?,
                    lifecycle: r.get("lifecycle")?,
                    admission_seq: r.get("admission_seq")?,
                    attempt: r.get("attempt")?,
                    run_id: r.get("run_id")?,
                    result_commit: r.get("result_commit")?,
                    patch_sha256: r.get("patch_sha256")?,
                    collected_at: r.get("collected_at")?,
                    patch_bytes: r.get("patch_bytes")?,
                    collection_seq: r.get("collection_seq")?,
                    collection_hash: r.get("collection_hash")?,
                },
                Cost {
                    call_count: r.get("call_count")?,
                    delivered_count: r.get("delivered_count")?,
                    known_microusd: r.get("known_microusd")?,
                    held_microusd: r.get("held_microusd")?,
                    uncertain_calls: r.get("uncertain_calls")?,
                },
            ))
        },
    )
    .optional()?
    .ok_or_else(invalid)
}

fn verified_snapshot(
    tx: &Transaction<'_>,
    order: &str,
    key: &str,
) -> Result<(Collection, CollectionEvidence), ProductError> {
    let (expected, task, producer, evaluation) = collection(tx, order, key)?;
    let (c, s) = stored(tx, order, key)?;
    require(c == expected && s == evaluation.cost)?;
    // No new call can start after sealing. A late settlement or delivery can
    // advance live accounting without altering the collection-time values.
    let live = cost(tx, &task, &producer)?;
    require(
        s.call_count == live.call_count
            && (0..=live.delivered_count).contains(&s.delivered_count)
            && (0..=live.known_microusd).contains(&s.known_microusd)
            && (live.uncertain_calls..=1).contains(&s.uncertain_calls)
            && s.uncertain_calls <= s.call_count - s.delivered_count
            && s.held_microusd >= live.held_microusd
            && (s.held_microusd == 0) == (s.uncertain_calls == 0)
            && (s.uncertain_calls != live.uncertain_calls
                || (s.known_microusd == live.known_microusd
                    && s.held_microusd == live.held_microusd)),
    )?;
    if s.uncertain_calls > live.uncertain_calls {
        let settled: bool = tx.query_row(
            "SELECT EXISTS(SELECT 1 FROM product_model_attempts_v2
            WHERE run=?1 AND state='settled' AND reserved=?2 AND actual=?3)",
            params![key, s.held_microusd, live.known_microusd - s.known_microusd],
            |r| r.get(0),
        )?;
        require(settled)?;
    }
    Ok((c, evaluation))
}

pub(in crate::product) fn snapshot(
    tx: &Transaction<'_>,
    order: &str,
    key: &str,
) -> Result<(), ProductError> {
    verified_snapshot(tx, order, key).map(|_| ())
}

// Read only this authorized order's S1 rows. Recompute each row hash and
// check the immutable per-order predecessor receipt across its lifecycle.
pub(super) fn scoped_state(
    tx: &Transaction<'_>,
    order: &str,
) -> Result<(i64, u32, String), ProductError> {
    let mut q=tx.prepare("SELECT l.seq,l.order_id,l.from_state,l.to_state,l.event,l.actor,l.intent,l.at,l.prev_hash,l.hash,l.event_json,
               t.expected_predecessor,t.lifecycle
        FROM ledger l LEFT JOIN product_transition_receipts_v1 t ON t.seq=l.seq AND t.order_id=l.order_id AND t.event_hash=l.hash
        WHERE l.order_id=?1 ORDER BY l.seq")?;
    let mut rows = q.query([order])?;
    let mut domain = crate::replay::GroupedOrderVerifier::new();
    let (mut seq, mut lifecycle, mut state) = (0, 0u32, String::new());
    while let Some(row) = rows.next()? {
        let event = ledger_row_from_sql(row)?;
        if event.from_state == "received" {
            lifecycle = lifecycle.checked_add(1).ok_or_else(invalid)?;
            seq = 0;
        }
        require(
            row.get::<_, i64>(11)? == seq
                && row.get::<_, i64>(12)? == i64::from(lifecycle)
                && crate::sqlite::expected_row_hash(&event, &event.prev_hash) == event.hash,
        )?;
        domain.push(&event).map_err(|_| invalid())?;
        seq = event.seq;
        state = event.to_state;
    }
    Ok((seq, lifecycle.checked_sub(1).ok_or_else(invalid)?, state))
}

pub(super) fn inconsistent_uncollected(
    tx: &Transaction<'_>,
    order: &str,
    key: &str,
    lifecycle: i64,
) -> Result<bool, ProductError> {
    Ok(tx.query_row("SELECT EXISTS(SELECT 1 FROM product_run_evaluations_v1 WHERE order_id=?1 OR operation_key=?2)
            OR EXISTS(SELECT 1 FROM product_transition_receipts_v1 WHERE order_id=?1 AND operation IN ('code-change-collected','code-change-review','human-approval'))
            OR EXISTS(SELECT 1 FROM product_review_host_accept_v1 WHERE order_id=?1)
            OR EXISTS(SELECT 1 FROM product_result_bindings_v1 WHERE order_id=?1)
            OR NOT EXISTS(SELECT 1 FROM product_exec_budget_v1 WHERE order_id=?1 AND operation_key=?2 AND lifecycle=?3)",params![order,key,lifecycle],|r|r.get(0))?)
}

impl ProductStore {
    pub fn read_b3_evaluation(
        &self,
        session: &str,
        order: &str,
        key: &str,
    ) -> Result<EvaluationRead, ProductError> {
        let custody = self
            .b3_custody
            .as_ref()
            .ok_or(ProductError::ContractMismatch)?;
        let config = ProductConfig {
            installation_id: self.installation_id.clone(),
            database_id: self.database_id.clone(),
        };
        custody.check(&config)?;
        let mut conn = super::readonly(&self.path)?;
        let tx = conn.transaction()?;
        super::validate(&tx, &config, false)?;
        custody.check(&config)?;
        super::check_file(&tx, true)?;
        require(scope_enforced_in(&tx)?)?;
        let actor = match resolve_session_in(&tx, session, self.clock.now()) {
            Ok(a) => a,
            Err(ProductError::Invariant(_)) => return Ok(EvaluationRead::Unauthenticated),
            Err(e) => return Err(e),
        };
        let scope = match scoped_order_with_verifier(
            &tx,
            &actor,
            order,
            ProductCapability::ReadArtifact,
            scoped_state,
        ) {
            Ok(s) => s,
            Err(ProductError::Invariant(_)) => return Ok(EvaluationRead::Unavailable),
            Err(e) => return Err(e),
        };
        let state: Option<String> = tx
            .query_row(
                "SELECT state FROM product_producers_v1 WHERE order_id=?1 AND operation_key=?2",
                params![order, key],
                |r| r.get(0),
            )
            .optional()?;
        let Some(state) = state else {
            return Ok(EvaluationRead::Unavailable);
        };
        if state != "collected" {
            let has = inconsistent_uncollected(&tx, order, key, scope.lifecycle)?;
            return Ok(if has {
                EvaluationRead::InvalidEvidence
            } else {
                EvaluationRead::Uncollected
            });
        }
        match project(&tx, &scope, key) {
            Ok(v) => Ok(EvaluationRead::Record(v)),
            Err(ProductError::Database(rusqlite::Error::SqliteFailure(_, Some(ref message))))
                if message == "malformed JSON" =>
            {
                Ok(EvaluationRead::InvalidEvidence)
            }
            Err(ProductError::Database(e @ rusqlite::Error::SqliteFailure(_, _))) => Err(e.into()),
            Err(_) => Ok(EvaluationRead::InvalidEvidence),
        }
    }
}

#[derive(Default, Serialize)]
struct Projection {
    version: i32,
    review_state: &'static str,
    exit_code: Option<i32>,
    has_findings: Option<bool>,
    result_id: Option<String>,
    binding_digest: Option<String>,
    tuple_digest: Option<String>,
    generation: Option<i64>,
    final_artifact_id: Option<String>,
    decision_state: &'static str,
    approval_operation_id: Option<String>,
    approval_seq: Option<i64>,
    approval_receipt_sha256: Option<String>,
}

pub(super) fn project(
    tx: &Transaction<'_>,
    scope: &ScopedOrderView,
    key: &str,
) -> Result<Value, ProductError> {
    let (c, evaluation) = verified_snapshot(tx, &scope.order_id, key)?;
    require(
        c.repository_key == scope.repository_key
            && c.source_instance_id == scope.source_instance_id
            && c.lifecycle == scope.lifecycle
            && c.admission_seq == scope.admission_sequence,
    )?;
    let mut projection = Projection {
        version: 1,
        review_state: "pending",
        decision_state: "unavailable",
        ..Default::default()
    };
    let host = review(tx, &c, &evaluation.verify_stages, &mut projection)?;
    let mut results =
        tx.prepare("SELECT result_id FROM product_result_bindings_v1 WHERE order_id=?1")?;
    let ids = results
        .query_map([&c.order_id], |r| r.get::<_, String>(0))?
        .collect::<Result<Vec<_>, _>>()?;
    require(ids.len() <= 1)?;
    if let Some(id) = ids.first() {
        require(projection.review_state == "passed")?;
        let digest = result::product_host_result_digest(&host.ok_or_else(invalid)?)
            .map_err(|_| invalid())?;
        let root = artifact_root(tx)?;
        let info = ProductStore::read_scoped_result_in(tx, scope, &c.order_id, id, Some(&root))
            .map_err(|_| invalid())?;
        let bound:bool=tx.query_row("SELECT EXISTS(SELECT 1 FROM product_result_bindings_v1 b JOIN product_meta_v1 m
            WHERE b.result_id=?1 AND json_extract(b.payload_json,'$.installation_id')=m.installation_id
            AND json_extract(b.payload_json,'$.database_id')=m.database_id AND json_extract(b.payload_json,'$.repository_key')=?2
            AND json_extract(b.payload_json,'$.admission_hash')=?3 AND json_extract(b.payload_json,'$.admission_seq')=?4
            AND json_extract(b.payload_json,'$.binary_provenance.pack_digest')=?5)",
            params![id,c.repository_key,c.admission_hash,c.admission_seq,c.pack_digest],|r|r.get(0))?;
        require(bound && info.host_result_digest == digest)?;
        require(
            info.order_id == c.order_id
                && info.lifecycle == c.lifecycle
                && info.attempt == c.attempt
                && info.run_id == c.run_id
                && info.activation == 1
                && info.generation == 0
                && info.base_commit == c.base_commit
                && info.result_commit == c.result_commit,
        )?;
        projection.decision_state = "pending_human";
        projection.result_id = Some(info.result_id);
        projection.binding_digest = Some(info.binding_digest);
        projection.tuple_digest = Some(info.tuple_digest);
        projection.generation = Some(info.generation);
        projection.final_artifact_id = Some(info.final_artifact_id);
    } else {
        let tuple: bool = tx.query_row(
            "SELECT EXISTS(SELECT 1 FROM artifact_tuples WHERE order_id=?1)",
            [&c.order_id],
            |r| r.get(0),
        )?;
        require(!tuple)?;
    }
    decision(tx, &c, &mut projection)?;
    #[derive(Serialize)]
    struct Record {
        #[serde(flatten)]
        collection: Collection,
        #[serde(flatten)]
        cost: Cost,
        #[serde(flatten)]
        projection: Projection,
    }
    serde_json::to_value(Record {
        collection: c,
        cost: evaluation.cost,
        projection,
    })
    .map_err(|_| invalid())
}

fn review(
    tx: &Transaction<'_>,
    c: &Collection,
    verify_stages: &[String],
    out: &mut Projection,
) -> Result<Option<HostResult>, ProductError> {
    let order = &c.order_id;
    let any: bool = tx.query_row(
        "SELECT EXISTS(SELECT 1 FROM product_review_runs_v1 WHERE order_id=?1)
        OR EXISTS(SELECT 1 FROM product_review_host_accept_v1 WHERE order_id=?1)
        OR EXISTS(SELECT 1 FROM product_review_active_v1 WHERE order_id=?1)
        OR EXISTS(SELECT 1 FROM product_review_authority_v1 WHERE order_id=?1)
        OR EXISTS(SELECT 1 FROM product_review_work_bindings_v1 WHERE order_id=?1)
        OR EXISTS(SELECT 1 FROM product_review_host_results_v1 WHERE order_id=?1)
        OR EXISTS(SELECT 1 FROM product_w1_lifecycle_pins_v1 WHERE order_id=?1)",
        [order],
        |r| r.get(0),
    )?;
    if !any {
        return Ok(None);
    }
    let journal = format!("{order}:1:1:1");
    let host_key = serde_json::to_string(&HostKey {
        order: order.clone(),
        attempt: 1,
        run: 1,
        activation: 1,
    })
    .map_err(|_| invalid())?;
    let (status,run_result,host_result,encoded,fence):(String,Option<String>,Option<String>,String,i64)=tx.query_row(
        "SELECT r.status,r.result_json,h.result_json,b.intent_json,p.fence
         FROM product_review_runs_v1 r JOIN product_review_authority_v1 a ON a.order_id=r.order_id
          AND a.journal_run=r.run_id AND a.lifecycle=r.product_lifecycle AND a.attempt=r.attempt
         JOIN product_review_host_accept_v1 k ON k.order_id=a.order_id AND k.attempt=a.attempt
          AND k.run_id=a.run_id AND k.activation=a.activation
         JOIN product_review_bindings_v1 b ON b.key_json=a.key_json
         JOIN product_review_active_v1 active ON active.order_id=r.order_id AND active.key_json=b.key_json
          AND active.journal_run=r.run_id AND active.epoch=a.host_epoch
         JOIN product_review_work_bindings_v1 w ON w.order_id=r.order_id AND w.run_id=r.run_id
          AND w.attempt=r.attempt AND w.lifecycle=a.lifecycle
         JOIN product_code_tasks_v1 t ON t.order_id=w.order_id AND t.lifecycle=w.lifecycle
         JOIN product_producers_v1 p ON p.order_id=r.order_id AND p.fence=a.host_epoch
          AND w.claim_epoch=p.epoch AND w.claim_fence=p.fence AND w.worker_id=p.worker
          AND a.service_id=p.service AND a.service_revision=p.service_revision AND a.credential_revision=p.credential_revision
         JOIN product_w1_lifecycle_pins_v1 pin ON pin.order_id=p.order_id AND pin.lifecycle=a.lifecycle
          AND pin.pack_digest=r.pack_digest AND pin.source_instance_id=a.source_instance_id
          AND pin.request_key=p.operation_key AND pin.service_id=p.service AND pin.claim_epoch=p.epoch AND pin.claim_fence=p.fence
          AND pin.admission_seq=r.admission_seq AND pin.admission_hash=r.admission_hash AND pin.payload_digest=w.payload_digest
         LEFT JOIN product_review_host_results_v1 h ON h.order_id=k.order_id AND h.attempt=k.attempt AND h.run_id=k.run_id AND h.activation=k.activation
         WHERE r.order_id=?1 AND r.run_id=?2 AND a.key_json=?3 AND k.attempt=1 AND k.run_id=1 AND k.activation=1
          AND r.base_commit=?4 AND r.result_commit=?5 AND r.pack_digest=?6 AND r.admission_seq=?7 AND r.admission_hash=?8
          AND r.product_lifecycle=?9 AND a.source_instance_id=?10 AND p.operation_key=?11
          AND w.delivery_id=json_extract(t.receipt,'$.delivery_id') AND w.source_revision=json_extract(t.receipt,'$.source_revision')
          AND (h.result_json IS NULL OR json_extract(r.provenance_json,'$.pack_digest')=r.pack_digest)
          AND pin.selection_revision=json_extract(t.receipt,'$.selection_revision')
          AND pin.referenced_approval_revision=json_extract(t.receipt,'$.approval_revision')
          AND pin.installation_id=json_extract(t.receipt,'$.installation') AND pin.database_id=json_extract(t.receipt,'$.database')",
        params![order,journal,host_key,c.base_commit,c.result_commit,c.pack_digest,c.admission_seq,c.admission_hash,c.lifecycle,c.source_instance_id,c.operation_key],
        |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?)))?;
    let intent: foundry_exec::ExecutionIntent =
        serde_json::from_str(&encoded).map_err(|_| invalid())?;
    require(
        intent.order.0 == *order
            && intent.attempt.0 == 1
            && intent.run.0 == 1
            && intent.activation == 1
            && intent.generation.0 == 0
            && i64::try_from(intent.epoch.0).ok() == Some(fence)
            && intent.recorded_at
                == c.collected_at
                    .parse::<DateTime<Utc>>()
                    .map_err(|_| invalid())?
            && intent.external_ref
                == format!("review:{order}:1:{}..{}", c.base_commit, c.result_commit),
    )?;
    require(run_result == host_result)?;
    let Some(bytes) = host_result else {
        return Ok(None);
    };
    let host: HostResult = serde_json::from_str(&bytes).map_err(|_| invalid())?;
    require(host.base_commit == c.base_commit && host.result_commit == c.result_commit)?;
    out.review_state = match (status.as_str(), host.held.is_some(), host.exit_code) {
        ("passed" | "resolved", false, 0) => "passed",
        ("resolved", false, 1) => "failed",
        ("failed", false, n) if n != 0 => "failed",
        ("held", true, n) if n != 0 => "held",
        _ => return Err(invalid()),
    };
    out.exit_code = Some(host.exit_code);
    out.has_findings = findings(tx, c, &journal, verify_stages)?;
    Ok(Some(host))
}

fn artifact_root(tx: &Transaction<'_>) -> Result<File, ProductError> {
    let (path,device,inode):(String,i64,i64)=tx.query_row("SELECT root_path,device,inode FROM product_artifact_root_v1 JOIN product_artifact_root_identity_v1 USING(singleton) WHERE singleton=1",[],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?)))?;
    let root = super::super::review::pin_artifact_root(Path::new(&path))?;
    require(super::super::review::artifact_root_identity(&root)? == (device, inode))?;
    Ok(root)
}

fn findings(
    tx: &Transaction<'_>,
    c: &Collection,
    journal: &str,
    verify_stages: &[String],
) -> Result<Option<bool>, ProductError> {
    let mut q=tx.prepare("SELECT s.output_json,a.artifact_sha256,a.relative_path,
        NOT EXISTS(SELECT 1 FROM product_result_bindings_v1 b WHERE b.order_id=s.order_id) OR
        EXISTS(SELECT 1 FROM product_result_bindings_v1 b,json_each(b.payload_json,'$.artifacts') artifact
            WHERE b.order_id=s.order_id AND json_extract(artifact.value,'$.artifact_id')=a.artifact_id
              AND json_extract(artifact.value,'$.output_json')=s.output_json), s.stage_id
        FROM product_review_stages_v1 s
        LEFT JOIN product_artifacts_v1 a ON a.order_id=s.order_id AND a.run_id=s.run_id
         AND a.stage_sequence=s.sequence AND a.stage_id=s.stage_id AND a.lifecycle=?3 AND a.attempt=1
         AND a.generation=0 AND a.admission_hash=?4 AND a.source_instance_id=?5 AND a.repository_key=?6
        WHERE s.order_id=?1 AND s.run_id=?2 AND s.status='complete' ORDER BY s.sequence")?;
    let mut rows = q.query(params![
        c.order_id,
        journal,
        c.lifecycle,
        c.admission_hash,
        c.source_instance_id,
        c.repository_key
    ])?;
    let mut found = None;
    while let Some(r) = rows.next()? {
        let v: Value = serde_json::from_str(&r.get::<_, String>(0)?).map_err(|_| invalid())?;
        require(r.get::<_, bool>(3)?)?;
        let stage_id: String = r.get(4)?;
        if v["role"] != "verify" || !verify_stages.contains(&stage_id) {
            continue;
        }
        let hash: String = r.get(1)?;
        require(
            v["sha256"] == hash
                && v["inspected_commit"] == c.result_commit
                && v["deferred"] == false,
        )?;
        let relative: String = r.get(2)?;
        super::super::review::read_confined_artifact(&artifact_root(tx)?, &relative, &hash)?;
        let flag = v["findings"].as_bool().ok_or_else(invalid)?;
        found = Some(found.unwrap_or(false) || flag);
    }
    Ok(found)
}

fn decision(
    tx: &Transaction<'_>,
    c: &Collection,
    out: &mut Projection,
) -> Result<(), ProductError> {
    // Start from every independently attributable decision anchor. An inner
    // join alone would hide a missing outcome or binding as pending_human.
    let counts:(i64,i64,i64,i64)=tx.query_row(
        "SELECT (SELECT count(*) FROM product_transition_receipts_v1 WHERE order_id=?1 AND operation='human-approval'),
         (SELECT count(*) FROM product_operations_v1 WHERE order_id=?1 AND phase='completed'),
         (SELECT count(*) FROM product_approval_result_bindings_v1 b WHERE b.result_id=?2 OR b.operation_id IN
              (SELECT operation_id FROM product_operations_v1 WHERE order_id=?1)),
         (SELECT count(*) FROM product_outcomes_v1 o WHERE o.seq IN
            (SELECT seq FROM product_transition_receipts_v1 WHERE order_id=?1 AND operation='human-approval')
            OR o.operation_id IN (SELECT operation_id FROM product_operations_v1 WHERE order_id=?1))",
        params![c.order_id,out.result_id],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?)))?;
    if counts == (0, 0, 0, 0) {
        return Ok(());
    }
    require(counts == (1, 1, 1, 1) && out.result_id.is_some())?;
    let (bytes,id,seq,hash,actor,key,install,revision):(String,String,i64,String,String,String,String,i64)=tx.query_row(
        "SELECT o.receipt_json,b.operation_id,t.seq,t.event_hash,p.actor_id,p.request_key,m.installation_id,
                json_extract(task.receipt,'$.source_revision')
         FROM product_approval_result_bindings_v1 b JOIN product_outcomes_v1 o USING(operation_id)
         JOIN product_operations_v1 p USING(operation_id)
         JOIN product_transition_receipts_v1 t ON t.seq=o.seq AND t.event_hash=o.event_hash AND t.order_id=p.order_id
         JOIN ledger l ON l.seq=t.seq AND l.hash=t.event_hash AND l.order_id=t.order_id AND l.actor='Human/'||p.actor_id
         JOIN product_grants_v1 g ON g.grant_id=p.grant_id AND g.order_id=p.order_id AND g.actor_id=p.actor_id
         JOIN product_token_consumptions_v1 tc ON tc.operation_id=p.operation_id AND tc.seq=t.seq AND tc.token_digest=g.token_digest
         JOIN product_code_tasks_v1 task ON task.order_id=p.order_id AND task.lifecycle=t.lifecycle
         JOIN product_meta_v1 m ON m.singleton=1
         WHERE p.order_id=?1 AND t.lifecycle=?2 AND b.result_id=?3 AND b.binding_digest=?4 AND b.tuple_digest=?5
           AND g.state='consumed' AND p.phase='completed' AND t.operation='human-approval' AND l.to_state='publishing'",
        params![c.order_id,c.lifecycle,out.result_id,out.binding_digest,out.tuple_digest],
        |r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?,r.get(5)?,r.get(6)?,r.get(7)?)))?;
    let receipt: ProductApprovalReceipt = serde_json::from_str(&bytes).map_err(|_| invalid())?;
    require(
        serde_json::to_string(&receipt).map_err(|_| invalid())? == bytes
            && operation_id(&install, &actor, &key) == id
            && receipt.operation_id == id
            && receipt.actor_id == actor
            && receipt.sequence == seq
            && receipt.event_hash == hash
            && receipt.source_revision == revision
            && receipt.order_id == c.order_id
            && receipt.lifecycle == c.lifecycle
            && receipt.attempt == c.attempt
            && receipt.run_id == c.run_id
            && receipt.artifact_digest == c.result_commit
            && Some(receipt.generation) == out.generation
            && Some(&receipt.tuple_digest) == out.tuple_digest.as_ref(),
    )?;
    out.decision_state = "approved";
    out.approval_operation_id = Some(id);
    out.approval_seq = Some(seq);
    out.approval_receipt_sha256 = Some(hex::encode(Sha256::digest(bytes.as_bytes())));
    Ok(())
}
