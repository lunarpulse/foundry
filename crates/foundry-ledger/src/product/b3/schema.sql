CREATE TABLE product_exec_budget_v1 (
    order_id TEXT NOT NULL PRIMARY KEY REFERENCES product_code_tasks_v1(order_id),
    lifecycle INTEGER NOT NULL CHECK (lifecycle > 0),
    operation_key TEXT NOT NULL UNIQUE,
    grant_id TEXT UNIQUE REFERENCES product_model_grants_v2(grant_id),
    operator_ceiling_microusd INTEGER NOT NULL CHECK (operator_ceiling_microusd >= 0),
    ceiling_microusd INTEGER NOT NULL CHECK (ceiling_microusd BETWEEN 0 AND operator_ceiling_microusd),
    max_attempts INTEGER NOT NULL CHECK (max_attempts BETWEEN 1 AND 4294967295),
    CHECK (grant_id IS NOT NULL OR ceiling_microusd = 0)
) STRICT, WITHOUT ROWID;

CREATE TABLE product_exec_runs_v1 (
    order_id TEXT NOT NULL REFERENCES product_exec_budget_v1(order_id),
    attempt INTEGER NOT NULL CHECK (attempt >= 0),
    run_id INTEGER NOT NULL CHECK (run_id >= 0),
    PRIMARY KEY (order_id, attempt, run_id)
) STRICT, WITHOUT ROWID;

CREATE TABLE product_exec_stops_v1 (
    order_id TEXT NOT NULL PRIMARY KEY REFERENCES product_exec_budget_v1(order_id),
    reason TEXT NOT NULL CHECK (reason IN (
        'money_limit', 'run_limit', 'call_limit', 'settlement_conflict', 'invalid_accounting'
    )),
    request_id TEXT
) STRICT, WITHOUT ROWID;

CREATE TABLE product_run_evaluations_v1 (
    operation_key TEXT NOT NULL PRIMARY KEY REFERENCES product_exec_budget_v1(operation_key),
    order_id TEXT NOT NULL,
    source_instance_id TEXT NOT NULL,
    repository_key TEXT NOT NULL,
    admission_hash TEXT NOT NULL,
    task_sha256 TEXT NOT NULL,
    pack_digest TEXT NOT NULL,
    base_commit TEXT NOT NULL,
    lifecycle INTEGER NOT NULL,
    admission_seq INTEGER NOT NULL,
    attempt INTEGER NOT NULL,
    run_id INTEGER NOT NULL,
    result_commit TEXT NOT NULL,
    patch_sha256 TEXT NOT NULL,
    collected_at TEXT NOT NULL,
    patch_bytes INTEGER NOT NULL,
    collection_seq INTEGER NOT NULL,
    collection_hash TEXT NOT NULL,
    call_count INTEGER NOT NULL,
    delivered_count INTEGER NOT NULL,
    known_microusd INTEGER NOT NULL,
    held_microusd INTEGER NOT NULL,
    uncertain_calls INTEGER NOT NULL,
    UNIQUE (order_id, lifecycle),
    FOREIGN KEY (order_id, attempt, run_id)
        REFERENCES product_exec_runs_v1(order_id, attempt, run_id)
) STRICT, WITHOUT ROWID;

CREATE TRIGGER product_exec_budget_v1_no_replace BEFORE INSERT ON product_exec_budget_v1
WHEN EXISTS (SELECT 1 FROM product_exec_budget_v1 AS e
             WHERE e.order_id = NEW.order_id OR e.operation_key = NEW.operation_key OR e.grant_id = NEW.grant_id)
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
CREATE TRIGGER product_exec_budget_v1_no_update BEFORE UPDATE ON product_exec_budget_v1
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
CREATE TRIGGER product_exec_budget_v1_no_delete BEFORE DELETE ON product_exec_budget_v1
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;

CREATE TRIGGER product_exec_runs_v1_no_replace BEFORE INSERT ON product_exec_runs_v1
WHEN EXISTS (SELECT 1 FROM product_exec_runs_v1 AS e
             WHERE e.order_id = NEW.order_id AND e.attempt = NEW.attempt AND e.run_id = NEW.run_id)
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
CREATE TRIGGER product_exec_runs_v1_no_update BEFORE UPDATE ON product_exec_runs_v1
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
CREATE TRIGGER product_exec_runs_v1_no_delete BEFORE DELETE ON product_exec_runs_v1
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;

CREATE TRIGGER product_exec_stops_v1_no_replace BEFORE INSERT ON product_exec_stops_v1
WHEN EXISTS (SELECT 1 FROM product_exec_stops_v1 AS e
             WHERE e.order_id = NEW.order_id)
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
CREATE TRIGGER product_exec_stops_v1_no_update BEFORE UPDATE ON product_exec_stops_v1
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
CREATE TRIGGER product_exec_stops_v1_no_delete BEFORE DELETE ON product_exec_stops_v1
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;

CREATE TRIGGER product_run_evaluations_v1_no_replace BEFORE INSERT ON product_run_evaluations_v1
WHEN EXISTS (SELECT 1 FROM product_run_evaluations_v1 AS e
             WHERE e.operation_key = NEW.operation_key OR (e.order_id = NEW.order_id AND e.lifecycle = NEW.lifecycle))
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
CREATE TRIGGER product_run_evaluations_v1_no_update BEFORE UPDATE ON product_run_evaluations_v1
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
CREATE TRIGGER product_run_evaluations_v1_no_delete BEFORE DELETE ON product_run_evaluations_v1
BEGIN SELECT RAISE(ABORT, 'immutable B3 row'); END;
