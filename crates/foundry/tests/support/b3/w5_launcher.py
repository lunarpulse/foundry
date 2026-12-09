"""One W2 real-serve specimen, using only the explicitly owned local W23 witness."""
from contextlib import ExitStack, contextmanager
import hashlib
import http.client
import json
import os
from pathlib import Path
import runpy
import socket
import subprocess
import sys
import threading
import time

root, binary = map(Path, sys.argv[1:3])
order = sys.argv[3]
repo = Path(__file__).resolve().parents[5]
witness = repo / "docs/acceptance/w3/w23cand/model_counters.py"
counters = runpy.run_path(str(witness))
observe = counters["observe"]
observe_product = runpy.run_path(str(Path(__file__).with_name("w5_observe.py")))["observe"]
request = json.loads((root / "request.json").read_bytes())
fixed = Path("/run/foundry/providers/broker.sock")
loss = order == "w5-c"


def record(label, **details):
    value = observe(root)
    sample = {"label": label, "witness": value, "product": observe_product(root, value), **details}
    with (root / (order + "-transport.jsonl")).open("a") as out:
        print(json.dumps(sample), file=out)
    return sample


def unchanged(before, after):
    assert before["witness"]["monotonic_ns"] < after["witness"]["monotonic_ns"]
    assert counters["stable"](before["witness"]) == counters["stable"](after["witness"])
    assert before["product"] == after["product"]


def fresh_denial(port, body, label):
    details = {"order": body["order"], "request_key": body["request_key"]}
    prior = record("before " + label, **details)
    status, response = post(port, body)
    after = record("after " + label, status=status, response=response.decode(), **details)
    assert status == 403, (label, status)
    unchanged(prior, after)


def post(port, body):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=620)
    try:
        headers = {"Content-Type": "application/json",
                   "Authorization": "Bearer " + (root / "owner").read_text(),
                   "x-foundry-service": (root / "service").read_text()}
        conn.request("POST", "/api/product/execution", json.dumps(body), headers)
        response = conn.getresponse()
        return response.status, response.read()
    finally:
        conn.close()


@contextmanager
def serve(port):
    environment = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
                       FOUNDRY_PRODUCT_PROFILE="b3", FOUNDRY_B3_ROOT=str(root),
                       FOUNDRY_INSTALLATION_ID="b2-w1-runtime-install",
                       FOUNDRY_DATABASE_ID="b2-w1-runtime-database",
                       FOUNDRY_PRODUCT_ARTIFACT_ROOT=str(root / "artifacts"),
                       FOUNDRY_PRODUCT_SESSION_ROOT=str(root / "sessions"),
                       FOUNDRY_PRODUCT_CLAIM_ROOT=str(root / "claims"),
                       FOUNDRY_SOURCE_COMMIT=subprocess.check_output(
                           ["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip(),
                       FOUNDRY_W3_IMAGE=request["operation"]["image"],
                       FOUNDRY_REVIEW_PACK=str(root / "verify-pack"),
                       FOUNDRY_REPO_PATH=str(root / "repo"), FOUNDRY_PRODUCT_REVIEW_SOURCE="b2-w1-source")
    with (root / (order + "-serve.log")).open("ab") as log:
        proc = subprocess.Popen([binary, "serve", "--product", "--db", root / "product.sqlite",
                                 "--bind", f"127.0.0.1:{port}"], stdout=log, stderr=log, env=environment)
        try:
            for _ in range(200):
                assert proc.poll() is None, "owned server exited before binding"
                try:
                    with socket.create_connection(("127.0.0.1", port), .2):
                        break
                except ConnectionRefusedError:
                    time.sleep(.1)
            else:
                raise TimeoutError("owned server did not bind")
            yield proc
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(5)
                except subprocess.TimeoutExpired:
                    proc.kill()
            proc.wait()


def main():
    # Acquire local transport capability before attempting any shared path.
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    if os.environ.get("B3_W5_OWNED_PROVIDER_DIR") != str(fixed.parent):
        raise RuntimeError("requires the W2 fixture-owned provider directory")
    # Never overwrite or connect to another specimen's socket.
    fixed.symlink_to(root / "broker.sock")
    try:
        case = root / ("w32-slow" if loss else "w32-transport")
        case.mkdir(exist_ok=True)
        if order == "w5-b":
            path = root / "transport-fixture.json"
            transcript = json.loads(path.read_bytes())
            for turn, cost in zip(transcript["turns"], [2483, 2600]):
                turn["response"]["usage"] = dict(input_tokens=cost-2, output_tokens=1)
            path.write_text(json.dumps(transcript))
        with ExitStack() as stack:
            log = stack.enter_context((root / (order + "-witness.log")).open("wb"))
            peer = subprocess.Popen([sys.executable, "-IB", witness, "serve", root, case],
                                    stdin=subprocess.PIPE, stdout=log, stderr=log)
            try:
                for _ in range(200):
                    assert peer.poll() is None, "owned witness exited"
                    if (root / "observe.sock").exists():
                        break
                    time.sleep(.1)
                else:
                    raise TimeoutError("owned witness did not bind")
                before = record("before execution")["witness"]
                with serve(port) as proc:
                    if loss:
                        def pending():
                            try:
                                post(port, request)
                            except (OSError, http.client.HTTPException):
                                pass
                        thread = threading.Thread(target=pending)
                        thread.start()
                        try:
                            for _ in range(1200):
                                at = observe(root)
                                # Wait for this POST's headers, while the slow
                                # body still prevents an actual or delivery.
                                contacts = [c for c in at["broker_audit"]
                                            if c["grant_id"] == request["operation"]["grant"]["grant_id"]]
                                if (at["first_requests"] == 1 and len(contacts) == 1
                                        and contacts[0]["http_status"] == 200
                                        and contacts[0]["actual_microusd"] is None):
                                    break
                                time.sleep(.1)
                            else:
                                raise TimeoutError("no witnessed POST")
                            record("after POST before kill")
                        finally:
                            proc.kill()
                            assert proc.wait() == -9
                            thread.join(10)
                        assert not thread.is_alive()
                    else:
                        status, first = post(port, request)
                        assert status == 200 and json.loads(first)["state"] == "collected"
                        (root / (order + "-response.json")).write_bytes(first)
                        run = json.loads(first)["operation_key"]
                        stage = json.loads((root / "artifacts/w3-producers" / run / "runtime-stage.json").read_bytes())
                        assert stage["image"] == request["operation"]["image"]
                        assert stage["container"] and stage["removed"] and stage["start_requested"]
                        assert stage["image_files_sha256"]["worker.py"] == hashlib.sha256(
                            (repo / "deploy/worker.py").read_bytes()).hexdigest()
                after = record("after execution before restart")
                with serve(port):
                    reopened = record("fresh process before replay")
                    unchanged(after, reopened)
                    status, replay = post(port, request)
                    if loss:
                        assert status == 409 and json.loads(replay)["state"] == "reserved"
                    else:
                        assert (status, replay) == (200, first)
                    recovered = record(
                        "after replay", status=status, state=json.loads(replay)["state"],
                        order=order, request_key=request["request_key"],
                    )
                    unchanged(reopened, recovered)
                    if loss:
                        fresh = dict(request, request_key=request["request_key"] + "-fresh")
                        fresh_denial(port, fresh, "fresh request on reserved C")
                        fresh_order = dict(
                            request, order=order + "-fresh", request_key="issue-w5-c-fresh-order"
                        )
                        fresh_denial(port, fresh_order, "fresh order ID")
                product = after["product"]
                after = after["witness"]
                grant = request["operation"]["grant"]["grant_id"]
                attempts = [a for a in after["ledger"]["attempts"] if a["grant_id"] == grant]
                expected = [None] if loss else ([2453, 2523] if order == "w5-a" else [2483, 2600])
                assert [a["actual"] for a in attempts] == expected
                assert after["first_requests"] - before["first_requests"] == len(expected)
                assert after["broker_requests"] - before["broker_requests"] == len(expected)
                for a in attempts:
                    assert a["delivered"] == int(not loss)
                    assert a["reserved"] == 116384
                    assert after["broker_requests_by_id"][a["request_id"]] == 1
                    joined = [row for row in after["broker_audit"]
                              if all(row[k] == a[k] for k in ("grant_id", "run", "request_id", "attempt"))]
                    assert len(joined) == 1 and joined[0]["possible_dispatch"] == 1
                    if not loss:
                        assert joined[0]["actual_microusd"] == a["actual"]
                if loss:
                    assert [r for r in product["runs"] if r["order_id"] == order] == [
                        {"order_id": order, "attempt": 1, "run_id": 1}
                    ]
                    assert not any(e["order_id"] == order for e in product["evaluations"])
                    assert attempts[0]["state"] == "uncertain"
                    assert after["ledger"]["uncertain_hold"] == 116384
                    print("witness ready", flush=True)
                    assert sys.stdin.buffer.read(1) == b"D", "decision/read checks interrupted"
                    end = record("after human decision and final GET")
                    assert counters["stable"](recovered["witness"]) == counters["stable"](end["witness"])
            finally:
                peer.stdin.close()
                try:
                    peer.wait(8)
                except subprocess.TimeoutExpired:
                    peer.kill()
                    peer.wait()
                for name in ("broker.sock", "observe.sock"):
                    (root / name).unlink(missing_ok=True)
    finally:
        if fixed.is_symlink() and fixed.readlink() == root / "broker.sock":
            fixed.unlink()


if __name__ == "__main__":
    main()
