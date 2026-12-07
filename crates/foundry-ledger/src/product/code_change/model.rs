//! Monetary authorization for the first-admission v2 task. An attempt starts
//! uncertain so loss of the process at any later instruction preserves its hold.
use super::*;

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct ModelGrant {
    pub grant_id: String,
    pub provider: String,
    pub model: String,
    pub origin: String,
    pub disclosure: String,
    pub expires_at: DateTime<Utc>,
    pub max_calls: u32,
    pub max_cost_microusd: i64,
    pub max_input_tokens: u32,
    pub max_output_tokens: u32,
    pub input_microusd_per_token: u32,
    pub output_microusd_per_token: u32,
}

pub(in crate::product) const MODEL_SCHEMA: &str = "CREATE TABLE IF NOT EXISTS product_model_grants_v2(
            grant_id TEXT PRIMARY KEY, order_id TEXT UNIQUE NOT NULL REFERENCES product_code_tasks_v1(order_id),
            operation_key TEXT UNIQUE NOT NULL, image TEXT NOT NULL, receipt TEXT NOT NULL, policy TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS product_model_attempts_v2(
            attempt TEXT PRIMARY KEY, grant_id TEXT NOT NULL REFERENCES product_model_grants_v2,
            run TEXT NOT NULL, stage TEXT NOT NULL, worker TEXT NOT NULL, epoch INTEGER NOT NULL, fence INTEGER NOT NULL,
            lease TEXT NOT NULL, request_id TEXT NOT NULL, reserved INTEGER NOT NULL,
            state TEXT NOT NULL, actual INTEGER, delivered INTEGER NOT NULL DEFAULT 0,
            UNIQUE(grant_id,request_id));";

impl ModelGrant {
    pub(in crate::product) fn hold(&self) -> Result<i64, ProductError> {
        let charge = u64::from(self.max_input_tokens) * u64::from(self.input_microusd_per_token);
        let output = u64::from(self.max_output_tokens) * u64::from(self.output_microusd_per_token);
        charge
            .checked_add(output)
            .and_then(|n| i64::try_from(n).ok())
            .ok_or_else(denied)
    }

    pub(super) fn install(
        &self,
        tx: &Transaction<'_>,
        receipt: &TaskReceipt,
        image: &str,
        key: &str,
        now: DateTime<Utc>,
    ) -> Result<(), ProductError> {
        let name = |s: &str| {
            !s.is_empty()
                && s.len() <= 128
                && s.bytes()
                    .all(|c| c.is_ascii_alphanumeric() || b"._-".contains(&c))
        };
        if ![&self.provider, &self.model, &self.grant_id]
            .iter()
            .all(|s| name(s))
            || self.provider == "none"
            || !self.origin.strip_prefix("https://").is_some_and(name)
            || self.disclosure != "admitted-task-checkout-and-tool-results"
            || self.expires_at <= now
            || !(1..=2).contains(&self.max_calls)
            || self.max_input_tokens == 0
            || self.max_output_tokens == 0
            || self.input_microusd_per_token == 0
            || self.output_microusd_per_token == 0
            || self.hold()? > self.max_cost_microusd
            || !image
                .strip_prefix("sha256:")
                .is_some_and(|s| full_hex(s, 64))
        {
            return Err(denied());
        }
        if !b3::version_five(tx)? {
            tx.execute_batch(MODEL_SCHEMA)?;
        }
        tx.execute(
            "INSERT INTO product_model_grants_v2 VALUES(?1,?2,?3,?4,?5,?6)",
            params![
                self.grant_id,
                receipt.order_id,
                key,
                image,
                serde_json::to_string(receipt).map_err(|_| denied())?,
                serde_json::to_string(self).map_err(|_| denied())?
            ],
        )?;
        Ok(())
    }
}

impl ProductStore {
    pub fn reserve_model_producer(
        &mut self,
        service: &ProductServiceContext,
        session: &str,
        receipt: &TaskReceipt,
        image: &str,
        key: &str,
        grant: &ModelGrant,
    ) -> Result<ProductWorkClaim, ProductError> {
        self.reserve_code_change_inner(
            service,
            &receipt.order_id,
            key,
            Some((session, receipt, image, grant)),
        )
    }

    pub fn reserve_model_attempt(
        &mut self,
        service: &ProductServiceContext,
        claim: &ProductWorkClaim,
        run: &str,
        stage: &str,
        image: &str,
        grant: &ModelGrant,
        request_id: &str,
    ) -> Result<String, ProductError> {
        let tx = self
            .conn
            .transaction_with_behavior(TransactionBehavior::Immediate)?;
        let now = self.clock.now();
        let p = status_in(&tx, service, claim.order_id(), run, now)?;
        if stage != "authorized-producer"
            || p.state != "reserved"
            || claim_in(&tx, service, &p, now)? != *claim
            || now >= grant.expires_at
        {
            return Err(denied());
        }
        let policy = serde_json::to_string(grant).map_err(|_| denied())?;
        let valid:bool=tx.query_row("SELECT EXISTS(SELECT 1 FROM product_model_grants_v2 WHERE grant_id=?1 AND order_id=?2 AND operation_key=?3 AND image=?4 AND policy=?5)",
            params![grant.grant_id,claim.order_id(),run,image,policy],|r|r.get(0))?;
        if !valid {
            return Err(denied());
        }
        let hold;
        if self.b3_custody.is_some() {
            let order = claim.order_id();
            let (receipt, _) = load_task(&tx, order)?;
            b3::verify_pinned(&tx, &receipt, run, true)?;
            require_consumed(&tx, order, run)?;
            let duplicate: bool = tx.query_row("SELECT EXISTS(SELECT 1 FROM product_model_attempts_v2 WHERE grant_id=?1 AND request_id=?2)",
                params![grant.grant_id,request_id],|r|r.get(0))?;
            if duplicate {
                return Err(denied());
            }
            b3::check_stop(&tx, order)?;
            let cap: i64 = tx.query_row(
                "SELECT ceiling_microusd FROM product_exec_budget_v1 WHERE order_id=?1",
                [order],
                |r| r.get(0),
            )?;
            hold = match grant.hold() {
                Ok(amount) if amount > 0 && amount <= grant.max_cost_microusd => amount,
                _ => return b3::stop(tx, order, "invalid_accounting", Some(request_id)),
            };
            let projection = accounting(&tx, grant, run, hold, cap)?;
            let Some((spent, held, slots)) = projection else {
                return b3::stop(tx, order, "invalid_accounting", Some(request_id));
            };
            if held != 0 {
                return Err(denied());
            }
            let budget = foundry_exec::Budget {
                reserved_nano: ((cap - held) as u128) * 1000,
                settled_nano: (spent as u128) * 1000,
                carried_nano: 0,
            };
            let reason = if slots >= grant.max_calls {
                Some("call_limit")
            } else if matches!(
                foundry_exec::budget::reserve(&budget, (hold as u128) * 1000),
                foundry_exec::ReservationOutcome::Exhausted
            ) {
                Some("money_limit")
            } else {
                None
            };
            if let Some(reason) = reason {
                return b3::stop(tx, order, reason, Some(request_id));
            }
        } else {
            hold = grant.hold()?;
            let (calls,used):(u32,i64)=tx.query_row("SELECT COUNT(*),COALESCE(SUM(COALESCE(actual,reserved)),0) FROM product_model_attempts_v2 WHERE grant_id=?1",[&grant.grant_id],|r|Ok((r.get(0)?,r.get(1)?)))?;

            if !valid || calls >= grant.max_calls || used > grant.max_cost_microusd - hold {
                return Err(denied());
            }
        }
        let attempt: String =
            tx.query_row("SELECT lower(hex(randomblob(16)))", [], |r| r.get(0))?;
        tx.execute("INSERT INTO product_model_attempts_v2(attempt,grant_id,run,stage,worker,epoch,fence,lease,request_id,reserved,state)
            VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,'uncertain')",params![attempt,grant.grant_id,run,stage,p.worker,p.epoch,p.fence,p.deadline,request_id,hold])?;
        tx.commit()?;
        Ok(attempt)
    }

    pub fn settle_model_attempt(&mut self, attempt: &str, cost: i64) -> Result<(), ProductError> {
        if self.b3_custody.is_some() {
            return Err(denied());
        }
        if self.conn.execute("UPDATE product_model_attempts_v2 SET state='settled',actual=?2 WHERE attempt=?1 AND state='uncertain' AND ?2 BETWEEN 0 AND reserved",params![attempt,cost])? != 1 {return Err(denied())}
        Ok(())
    }

    pub fn record_model_delivery(&mut self, attempt: &str) -> Result<(), ProductError> {
        if self.b3_custody.is_some() {
            return Err(denied());
        }
        if self.conn.execute("UPDATE product_model_attempts_v2 SET delivered=1 WHERE attempt=?1 AND state='settled' AND delivered=0",[attempt])? != 1 {return Err(denied())}
        Ok(())
    }
}

pub(in crate::product) fn require_consumed(
    tx: &Transaction<'_>,
    order: &str,
    operation: &str,
) -> Result<(), ProductError> {
    let matches:bool = tx.query_row("SELECT EXISTS(SELECT 1 FROM product_exec_budget_v1 b JOIN product_exec_runs_v1 r USING(order_id)
        WHERE b.order_id=?1 AND b.operation_key=?2 AND r.attempt=1 AND r.run_id=1)",params![order,operation],|r|r.get(0))?;
    if !matches {
        return Err(denied());
    }
    Ok(())
}

pub(in crate::product) fn accounting(
    tx: &Transaction<'_>,
    grant: &ModelGrant,
    run: &str,
    hold: i64,
    cap: i64,
) -> Result<Option<(i64, i64, u32)>, ProductError> {
    let mut stmt = tx.prepare("SELECT run,state,reserved,actual,delivered,grant_id,
        typeof(run)='text' AND typeof(state)='text' AND typeof(reserved)='integer' AND typeof(actual) IN ('integer','null') AND typeof(delivered)='integer' AND typeof(grant_id)='text' FROM product_model_attempts_v2 WHERE grant_id=?1 OR run=?2")?;
    let mut rows = stmt.query(params![grant.grant_id, run])?;
    let (mut spent, mut held, mut slots) = (0i64, 0i64, 0u32);
    while let Some(row) = rows.next()? {
        if !row.get::<_, bool>(6)? {
            return Ok(None);
        }
        if row.get::<_, String>(5)? != grant.grant_id
            || row.get::<_, String>(0)? != run
            || row.get::<_, i64>(2)? != hold
            || slots >= grant.max_calls
        {
            return Ok(None);
        }
        match (
            row.get::<_, String>(1)?.as_str(),
            row.get::<_, Option<i64>>(3)?,
            row.get::<_, i64>(4)?,
        ) {
            ("uncertain", None, 0) if held == 0 => held = hold,
            ("settled", Some(cost), 0 | 1) if (0..=hold).contains(&cost) => {
                let Some(sum) = spent.checked_add(cost) else {
                    return Ok(None);
                };
                spent = sum;
            }
            _ => return Ok(None),
        }
        slots += 1;
    }
    Ok(spent
        .checked_add(held)
        .filter(|sum| *sum <= cap)
        .map(|_| (spent, held, slots)))
}

impl ProductStore {
    /// The controller presents the locally pinned grant/run and the matched
    /// request/attempt from its synchronous broker exchange. Incurred spend
    /// survives expiry and loss of the producer claim.
    pub fn settle_model_exchange(
        &mut self,
        grant: &str,
        run: &str,
        request: &str,
        attempt: &str,
        cost: i64,
    ) -> Result<(), ProductError> {
        if self.b3_custody.is_none() {
            return self.settle_model_attempt(attempt, cost);
        }
        let tx = self
            .conn
            .transaction_with_behavior(TransactionBehavior::Immediate)?;
        let (order, state, reserved, actual): (String, String, i64, Option<i64>) = tx.query_row(
            "SELECT b.order_id,a.state,a.reserved,a.actual FROM product_model_attempts_v2 a
             JOIN product_exec_budget_v1 b ON b.grant_id=a.grant_id AND b.operation_key=a.run
             WHERE a.grant_id=?1 AND a.run=?2 AND a.request_id=?3 AND a.attempt=?4",
            params![grant, run, request, attempt],
            |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?, r.get(3)?)),
        )?;
        if !(0..=reserved).contains(&cost) {
            return Err(denied());
        }
        require_consumed(&tx, &order, run)?;
        match (state.as_str(), actual) {
            ("settled", Some(original)) if original == cost => return Ok(()),
            ("settled", Some(original)) if (0..=reserved).contains(&original) => {
                return b3::stop(tx, &order, "settlement_conflict", Some(request));
            }
            ("uncertain", None) => (),
            _ => return b3::stop(tx, &order, "invalid_accounting", Some(request)),
        }
        if tx.execute("UPDATE product_model_attempts_v2 SET state='settled',actual=?5
            WHERE grant_id=?1 AND run=?2 AND request_id=?3 AND attempt=?4 AND state='uncertain' AND actual IS NULL",
            params![grant,run,request,attempt,cost])? != 1 {return Err(denied());}
        tx.commit()?;
        Ok(())
    }

    pub fn record_model_exchange_delivery(
        &mut self,
        grant: &str,
        run: &str,
        request: &str,
        attempt: &str,
    ) -> Result<(), ProductError> {
        if self.b3_custody.is_none() {
            return self.record_model_delivery(attempt);
        }
        let n = self.conn.execute("UPDATE product_model_attempts_v2 SET delivered=1 WHERE grant_id=?1 AND run=?2 AND request_id=?3 AND attempt=?4 AND state='settled' AND actual BETWEEN 0 AND reserved AND delivered=0",
            params![grant,run,request,attempt])?;
        if n != 1 {
            return Err(denied());
        }
        Ok(())
    }
}

/// A bound run ledger can reopen only the original B3 identity and validate
/// the live producer claim. An engine caller cannot choose another order.
pub struct ProducerAttemptLedger {
    db: b3::ProductDatabase,
    root: PathBuf,
    path: PathBuf,
    config: ProductConfig,
    service: ProductServiceContext,
    claim: ProductWorkClaim,
    operation: String,
}

impl ProductStore {
    pub fn producer_attempt_ledger(
        &self,
        service: &ProductServiceContext,
        claim: &ProductWorkClaim,
        intent: &foundry_exec::ExecutionIntent,
    ) -> Result<Option<ProducerAttemptLedger>, ProductError> {
        let Some(custody) = &self.b3_custody else {
            return Ok(None);
        };
        if intent.order.0 != claim.order_id()
            || intent.attempt.0 != 1
            || intent.run.0 != 1
            || intent.activation != 1
            || intent.generation.0 != 0
            || i64::try_from(intent.epoch.0).ok() != Some(claim.fence)
        {
            return Err(denied());
        }
        Ok(Some(ProducerAttemptLedger {
            db: self.product_database(),
            root: custody.root().to_owned(),
            path: self.path.clone(),
            config: ProductConfig {
                installation_id: self.installation_id.clone(),
                database_id: self.database_id.clone(),
            },
            service: service.clone(),
            claim: claim.clone(),
            operation: intent.external_ref.clone(),
        }))
    }
}

impl ProducerAttemptLedger {
    fn consume_in(&self, order: &str, attempt: u64, run: u64) -> Result<(), ProductError> {
        if order != self.claim.order_id() || attempt != 1 {
            return Err(denied());
        }
        let run = i64::try_from(run).map_err(|_| denied())?;
        let mut store = self.db.open()?;
        let tx = store
            .conn
            .transaction_with_behavior(TransactionBehavior::Immediate)?;
        let now = store.clock.now();
        let status = status_in(&tx, &self.service, order, &self.operation, now)?;
        if status.state != "reserved" || claim_in(&tx, &self.service, &status, now)? != self.claim {
            return Err(denied());
        }
        let (r, t) = load_task(&tx, order)?;
        b3::verify_pinned(&tx, &r, &self.operation, t.kind == "code-change-v2")?;
        let (count,exists):(u32,bool) = tx.query_row("SELECT COUNT(*),COALESCE(MAX(run_id=?2),0) FROM product_exec_runs_v1 WHERE order_id=?1 AND attempt=1",
            params![order,run],|r|Ok((r.get(0)?,r.get(1)?)))?;
        if exists {
            return Ok(());
        }
        b3::check_stop(&tx, order)?;
        if count >= 1 {
            return b3::stop(tx, order, "run_limit", None);
        }
        if run != 1 {
            return Err(denied());
        }
        tx.execute(
            "INSERT INTO product_exec_runs_v1(order_id,attempt,run_id) VALUES(?1,1,?2)",
            params![order, run],
        )?;
        tx.commit()?;
        Ok(())
    }
}

impl foundry_exec::AttemptLedger for ProducerAttemptLedger {
    fn consume(
        &self,
        order: &foundry_exec::OrderId,
        attempt: foundry_exec::Attempt,
        run: foundry_exec::RunId,
    ) -> Result<(), foundry_exec::PortError> {
        self.consume_in(&order.0, attempt.0, run.0)
            .map_err(|e| match e {
                ProductError::Invariant("run_limit") => {
                    foundry_exec::PortError::AttemptBudgetExhausted { max_attempts: 1 }
                }
                other => foundry_exec::PortError::Store(other.to_string()),
            })
    }
    fn consumed(&self, order: &foundry_exec::OrderId) -> Result<u32, foundry_exec::PortError> {
        if order.0 != self.claim.order_id() {
            return Err(foundry_exec::PortError::Store(
                "producer order mismatch".into(),
            ));
        }
        b3::read(&self.root, &self.path, &self.config, |tx| {
            status_in(tx, &self.service, &order.0, &self.operation, Utc::now())?;
            Ok(tx.query_row(
                "SELECT COUNT(*) FROM product_exec_runs_v1 WHERE order_id=?1",
                [&order.0],
                |r| r.get(0),
            )?)
        })
        .map_err(|e| foundry_exec::PortError::Store(e.to_string()))
    }
}
