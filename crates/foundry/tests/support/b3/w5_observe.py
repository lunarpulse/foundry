"""Read independent W5 observations from the private W2 fixture."""
import json
import os
from pathlib import Path
import runpy
import sqlite3
import sys
import time

KEY = "grant_id,run,request_id,attempt"


def rows(db, query):
    return [dict(row) for row in db.execute(query)]


def observe(root, witness=None):
    path = root / "product.sqlite"
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        result = {"inode": [path.stat().st_dev, path.stat().st_ino]}
        for name, query in {
            "budgets": "SELECT * FROM product_exec_budget_v1 ORDER BY order_id",
            "runs": "SELECT * FROM product_exec_runs_v1 ORDER BY order_id",
            "stops": "SELECT * FROM product_exec_stops_v1 ORDER BY order_id",
            "attempts": f"SELECT {KEY},worker,epoch,fence,reserved,actual,state FROM product_model_attempts_v2 ORDER BY attempt",
            "deliveries": f"SELECT {KEY},delivered FROM product_model_attempts_v2 WHERE delivered=1 ORDER BY attempt",
            "producers": "SELECT order_id,operation_key,state,artifact_sha256,result_commit FROM product_producers_v1 ORDER BY order_id",
            "producer_events": "SELECT * FROM product_producer_events_v1 ORDER BY order_id,at",
            "evaluations": "SELECT * FROM product_run_evaluations_v1 ORDER BY order_id",
            "collection_receipts": "SELECT seq,event_hash,order_id,lifecycle FROM product_transition_receipts_v1 WHERE operation='code-change-collected' ORDER BY seq",
            "outcomes": "SELECT operation_id,seq,event_hash,receipt_json FROM product_outcomes_v1 ORDER BY operation_id",
            "results": "SELECT order_id,result_id,tuple_digest,receipt_json FROM product_result_bindings_v1 ORDER BY order_id",
            "decisions": "SELECT * FROM product_approval_result_bindings_v1 ORDER BY operation_id",
        }.items():
            result[name] = rows(db, query)
        for ev in result["evaluations"]:
            receipt, = [r for r in result["collection_receipts"] if r["seq"] == ev["collection_seq"]]
            assert (receipt["order_id"], receipt["lifecycle"], receipt["event_hash"]) == (
                ev["order_id"], ev["lifecycle"], ev["collection_hash"])
        for decision in result["decisions"]:
            outcome, = [r for r in result["outcomes"] if r["operation_id"] == decision["operation_id"]]
            receipt = json.loads(outcome["receipt_json"])
            assert receipt["tuple_digest"] == decision["tuple_digest"]
            assert (receipt["sequence"], receipt["event_hash"]) == (outcome["seq"], outcome["event_hash"])
    host_fixture = (root / "transport-fixture.json").is_file()
    audit = root / ("broker-audit.sqlite" if host_fixture else "contacts.sqlite")
    result["contacts"] = []
    if audit.exists():
        with sqlite3.connect(audit.as_uri() + "?mode=ro", uri=True) as db:
            db.row_factory = sqlite3.Row
            result["contacts"] = rows(db, "SELECT * FROM contacts ORDER BY attempt")
    if host_fixture:
        if witness is None and (root / "observe.sock").exists():
            source = Path(__file__).resolve().parents[5] / "docs/acceptance/w3/w23cand/model_counters.py"
            witness = runpy.run_path(str(source))["observe"](root)
        if witness is not None:
            assert result["inode"] == witness["identity"]["db_inode"]
            result.update(
                transport_identity=witness["identity"],
                frames=witness["broker_requests"],
                frames_by_id=witness["broker_requests_by_id"],
                posts=witness["first_requests"],
                broker_accepts=witness["broker_accepts"],
                upstream_accepts=witness["first"],
                redirect_accepts=witness["redirect_target"],
                redirect_posts=witness["redirect_requests"],
            )
    else:
        for name in ("frames", "posts"):
            file = root / (name + ".jsonl")
            result[name] = [json.loads(line) for line in file.read_text().splitlines()] if file.exists() else []
    return result


if __name__ == "__main__":
    root = Path(sys.argv[1])
    record = observe(root)
    with (root / "w5-observations.jsonl").open("a") as out:
        print(json.dumps(dict(label=sys.argv[2], observer=os.getpid(), monotonic_ns=time.monotonic_ns(), sample=record)), file=out)
    print(json.dumps(record))
