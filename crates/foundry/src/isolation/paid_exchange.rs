//! Controller-owned stages of one synchronous broker exchange. Socket I/O
//! occurs between reservation and settlement, and between reply and receipt.
use chrono::Utc;
use foundry_ledger::{
    ProductServiceContext, ProductWorkClaim,
    product::{b3::ProductDatabase, code_change::ModelGrant},
};
use foundry_watch::model_proxy::ProxyRequest;
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    io,
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
    },
    time::Instant,
};

#[derive(Clone)]
pub struct Budget {
    pub active: Arc<AtomicBool>,
    pub db: ProductDatabase,
    pub service: ProductServiceContext,
    pub claim: ProductWorkClaim,
    pub image: String,
    pub grant: ModelGrant,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct BrokerReply {
    attempt: String,
    request_id: String,
    actual_microusd: i64,
    reply: ProviderReply,
}
#[derive(Deserialize, serde::Serialize)]
#[serde(deny_unknown_fields)]
struct ProviderReply {
    status: u16,
    body: String,
}

fn denied() -> io::Error {
    io::Error::other("proxy operation rejected")
}

pub struct PaidExchange {
    budget: Budget,
    run: String,
    request_id: String,
    attempt: String,
}

impl Budget {
    pub fn reserve(&self, req: &ProxyRequest, id: &str) -> io::Result<PaidExchange> {
        let binding = self.claim.review_binding();
        if !self.active.load(Ordering::Acquire)
            || req.provider != self.grant.provider
            || req.budget_scope
                != [
                    binding.order_id.clone(),
                    binding.fence.to_string(),
                    req.run.clone(),
                ]
        {
            return Err(denied());
        }
        let body: Value = serde_json::from_str(&req.body)?;
        if body["model"].as_str() != Some(&self.grant.model)
            || !body["max_tokens"]
                .as_u64()
                .is_some_and(|n| n > 0 && n <= u64::from(self.grant.max_output_tokens))
        {
            return Err(denied());
        }
        let attempt = self
            .db
            .open()
            .map_err(|_| denied())?
            .reserve_model_attempt(
                &self.service,
                &self.claim,
                &req.run,
                "authorized-producer",
                &self.image,
                &self.grant,
                id,
            )
            .map_err(|_| denied())?;
        Ok(PaidExchange {
            budget: self.clone(),
            run: req.run.clone(),
            request_id: id.to_owned(),
            attempt,
        })
    }
}

impl PaidExchange {
    fn live(&self) -> io::Result<()> {
        let b = &self.budget;
        if !b.active.load(Ordering::Acquire) || Utc::now() >= b.grant.expires_at {
            return Err(denied());
        }
        b.db.open()
            .map_err(|_| denied())?
            .reserved_code_change_task(&b.service, &b.claim, &self.run)
            .map_err(|_| denied())?;
        Ok(())
    }

    pub fn authorize_frame(&self, frame: &mut Value, until: Instant) -> io::Result<()> {
        self.live()?;
        let left = until
            .checked_duration_since(Instant::now())
            .ok_or_else(denied)?;
        frame["attempt"] = json!(self.attempt);
        frame["policy"] = json!(self.budget.grant);
        frame["deadline_ms"] = json!(Utc::now().timestamp_millis() + left.as_millis() as i64);
        Ok(())
    }

    pub fn accept_reply(&self, raw: &[u8], limit: usize, until: Instant) -> io::Result<Value> {
        let reply: BrokerReply = serde_json::from_slice(raw)?;
        if reply.attempt != self.attempt || reply.request_id != self.request_id {
            return Err(denied());
        }
        let b = &self.budget;
        let mut store = b.db.open().map_err(|_| denied())?;
        if store.is_b3()
            && (!(200..300).contains(&reply.reply.status) || reply.reply.body.len() > limit)
        {
            return Err(denied());
        }
        store
            .settle_model_exchange(
                &b.grant.grant_id,
                &self.run,
                &self.request_id,
                &self.attempt,
                reply.actual_microusd,
            )
            .map_err(|_| denied())?;
        self.live()?;
        if Instant::now() >= until {
            return Err(denied());
        }
        Ok(serde_json::to_value(reply.reply)?)
    }

    pub fn acknowledge(&self, receipt: &Value) -> io::Result<()> {
        if receipt != &json!({"received":self.request_id}) {
            return Err(denied());
        }
        let b = &self.budget;
        b.db.open()
            .map_err(|_| denied())?
            .record_model_exchange_delivery(
                &b.grant.grant_id,
                &self.run,
                &self.request_id,
                &self.attempt,
            )
            .map_err(|_| denied())
    }
}
