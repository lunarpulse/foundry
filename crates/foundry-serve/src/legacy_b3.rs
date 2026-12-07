//! B3 GETs, including the opaque authorization responses on legacy stores.
use crate::auth_http::{ProductHttpState, bearer_digest};
use axum::{
    Json, Router,
    extract::{Path, Query, State},
    http::{HeaderMap, StatusCode, header},
    response::{IntoResponse, Response},
    routing::get,
};
use foundry_ledger::{ProductError, product::LegacyB3Read};
use std::sync::Arc;

pub(crate) fn router(state: Arc<ProductHttpState>) -> Router {
    Router::new()
        .route(
            "/b3/orders/{order}/runs/{operation}/evaluation",
            get(evaluation),
        )
        .route("/b3/retrospective", get(retrospective))
        .with_state(state)
}

pub(crate) fn evaluation_router(state: Arc<ProductHttpState>) -> Router {
    Router::new()
        .route(
            "/b3/orders/{order}/runs/{operation}/evaluation",
            get(read_evaluation),
        )
        .with_state(state)
}

fn error(status: StatusCode, code: &str) -> Response {
    (
        status,
        [(header::CACHE_CONTROL, "no-store")],
        Json(serde_json::json!({"error":code})),
    )
        .into_response()
}

fn digest(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}

async fn unavailable(
    state: &ProductHttpState,
    headers: HeaderMap,
    target: LegacyB3Read<'_>,
    interval_too_long: bool,
) -> Response {
    let Some(session) = bearer_digest(&headers) else {
        return error(StatusCode::UNAUTHORIZED, "unauthenticated");
    };
    match state
        .store
        .lock()
        .await
        .legacy_b3_read_access(&session, target)
    {
        Ok(true) if interval_too_long => error(StatusCode::UNPROCESSABLE_ENTITY, "query_limit"),
        Ok(false) => error(StatusCode::NOT_FOUND, "unavailable"),
        Err(ProductError::Invariant(_)) => error(StatusCode::UNAUTHORIZED, "unauthenticated"),
        Ok(true) | Err(_) => error(StatusCode::SERVICE_UNAVAILABLE, "store_unavailable"),
    }
}

async fn evaluation(
    State(state): State<Arc<ProductHttpState>>,
    headers: HeaderMap,
    Path((order, key)): Path<(String, String)>,
    uri: axum::http::Uri,
    body: axum::body::Bytes,
) -> Response {
    if !valid_request(&order, &key, &uri) || !body.is_empty() {
        return error(StatusCode::BAD_REQUEST, "invalid_request");
    }
    unavailable(&state, headers, LegacyB3Read::Order(&order), false).await
}

fn valid_request(order: &str, key: &str, uri: &axum::http::Uri) -> bool {
    !order.is_empty()
        && order.len() <= 256
        && !order.contains(['/', '\\'])
        && !order.chars().any(char::is_control)
        && key.strip_prefix("w3-").is_some_and(digest)
        && uri.query().is_none()
}

async fn read_evaluation(
    State(state): State<Arc<ProductHttpState>>,
    headers: HeaderMap,
    path: Result<Path<(String, String)>, axum::extract::rejection::PathRejection>,
    uri: axum::http::Uri,
    body: Result<axum::body::Bytes, axum::extract::rejection::BytesRejection>,
) -> Response {
    let Ok(Path((order, key))) = path else {
        return error(StatusCode::BAD_REQUEST, "invalid_request");
    };
    if !valid_request(&order, &key, &uri) || !body.is_ok_and(|b| b.is_empty()) {
        return error(StatusCode::BAD_REQUEST, "invalid_request");
    }
    use foundry_ledger::product::EvaluationRead;
    let Some(session) = bearer_digest(&headers) else {
        return error(StatusCode::UNAUTHORIZED, "unauthenticated");
    };
    match state
        .store
        .lock()
        .await
        .read_b3_evaluation(&session, &order, &key)
    {
        Ok(EvaluationRead::Record(value)) => {
            ([(header::CACHE_CONTROL, "no-store")], Json(value)).into_response()
        }
        Ok(EvaluationRead::Unauthenticated) => error(StatusCode::UNAUTHORIZED, "unauthenticated"),
        Ok(EvaluationRead::Unavailable) => error(StatusCode::NOT_FOUND, "unavailable"),
        Ok(EvaluationRead::Uncollected) => error(StatusCode::CONFLICT, "evaluation_unavailable"),
        Ok(EvaluationRead::InvalidEvidence) => error(StatusCode::CONFLICT, "invalid_evidence"),
        Err(_) => error(StatusCode::SERVICE_UNAVAILABLE, "store_unavailable"),
    }
}

#[derive(serde::Deserialize)]
#[serde(deny_unknown_fields)]
struct Filters {
    query_id: String,
    source_instance_id: String,
    repository_key: String,
    from: String,
    to: String,
    pack_digest: Option<String>,
}

fn utc(value: &str) -> Option<chrono::DateTime<chrono::FixedOffset>> {
    let time = value
        .strip_suffix('Z')
        .or_else(|| value.strip_suffix("+00:00"))?;
    if time
        .split_once('.')
        .is_some_and(|(_, fraction)| fraction.len() > 9)
    {
        return None;
    }
    let parsed = chrono::DateTime::parse_from_rfc3339(value).ok()?;
    (parsed.timestamp_subsec_nanos() < 1_000_000_000).then_some(parsed)
}

async fn retrospective(
    State(state): State<Arc<ProductHttpState>>,
    headers: HeaderMap,
    uri: axum::http::Uri,
    body: axum::body::Bytes,
) -> Response {
    let Ok(Query(q)) = Query::<Filters>::try_from_uri(&uri) else {
        return error(StatusCode::BAD_REQUEST, "invalid_request");
    };
    let Some((from, to)) = utc(&q.from).zip(utc(&q.to)) else {
        return error(StatusCode::BAD_REQUEST, "invalid_request");
    };
    if !body.is_empty()
        || q.query_id != "run_outcomes_cost_v1"
        || q.source_instance_id.is_empty()
        || q.source_instance_id.len() > 256
        || q.source_instance_id.chars().any(char::is_control)
        || !digest(&q.repository_key)
        || q.pack_digest.as_deref().is_some_and(|v| !digest(v))
        || to <= from
    {
        return error(StatusCode::BAD_REQUEST, "invalid_request");
    }
    unavailable(
        &state,
        headers,
        LegacyB3Read::Repository(&q.source_instance_id, &q.repository_key),
        to - from > chrono::Duration::days(31),
    )
    .await
}
