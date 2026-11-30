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

impl ModelGrant {
    fn hold(&self) -> Result<i64, ProductError> {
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
        tx.execute_batch("CREATE TABLE IF NOT EXISTS product_model_grants_v2(
            grant_id TEXT PRIMARY KEY, order_id TEXT UNIQUE NOT NULL REFERENCES product_code_tasks_v1(order_id),
            operation_key TEXT UNIQUE NOT NULL, image TEXT NOT NULL, receipt TEXT NOT NULL, policy TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS product_model_attempts_v2(
            attempt TEXT PRIMARY KEY, grant_id TEXT NOT NULL REFERENCES product_model_grants_v2,
            run TEXT NOT NULL, stage TEXT NOT NULL, worker TEXT NOT NULL, epoch INTEGER NOT NULL, fence INTEGER NOT NULL,
            lease TEXT NOT NULL, request_id TEXT NOT NULL, reserved INTEGER NOT NULL,
            state TEXT NOT NULL, actual INTEGER, delivered INTEGER NOT NULL DEFAULT 0,
            UNIQUE(grant_id,request_id));")?;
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
        let (calls,used):(u32,i64)=tx.query_row("SELECT COUNT(*),COALESCE(SUM(COALESCE(actual,reserved)),0) FROM product_model_attempts_v2 WHERE grant_id=?1",[&grant.grant_id],|r|Ok((r.get(0)?,r.get(1)?)))?;
        let hold = grant.hold()?;
        if !valid || calls >= grant.max_calls || used > grant.max_cost_microusd - hold {
            return Err(denied());
        }
        let attempt: String =
            tx.query_row("SELECT lower(hex(randomblob(16)))", [], |r| r.get(0))?;
        tx.execute("INSERT INTO product_model_attempts_v2(attempt,grant_id,run,stage,worker,epoch,fence,lease,request_id,reserved,state)
            VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,'uncertain')",params![attempt,grant.grant_id,run,stage,p.worker,p.epoch,p.fence,p.deadline,request_id,hold])?;
        tx.commit()?;
        Ok(attempt)
    }

    pub fn settle_model_attempt(&mut self, attempt: &str, cost: i64) -> Result<(), ProductError> {
        if self.conn.execute("UPDATE product_model_attempts_v2 SET state='settled',actual=?2 WHERE attempt=?1 AND state='uncertain' AND ?2 BETWEEN 0 AND reserved",params![attempt,cost])? != 1 {return Err(denied())}
        Ok(())
    }

    pub fn record_model_delivery(&mut self, attempt: &str) -> Result<(), ProductError> {
        if self.conn.execute("UPDATE product_model_attempts_v2 SET delivered=1 WHERE attempt=?1 AND state='settled' AND delivered=0",[attempt])? != 1 {return Err(denied())}
        Ok(())
    }
}
