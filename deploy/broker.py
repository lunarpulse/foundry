#!/usr/bin/python3 -I
"""Die operator's Unix-to-TLS broker. Run under the credential custodian UID."""
import datetime
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import sqlite3
from contextlib import closing
import subprocess
import sys
import time
from urllib.parse import urlsplit

SOCKET = "/run/foundry/providers/broker.sock"
FRAME = 256 << 10


def exact(reader, n):
    data = reader.read(n)
    if len(data) != n:
        raise ValueError("incomplete frame")
    return data


def exchange(raw, config, connect, count_input, authorization):
    policy = raw["policy"]
    if policy != config["policy"] or raw["request"]["provider"] != policy["provider"]:
        raise ValueError("broker policy mismatch")
    if datetime.datetime.fromisoformat(policy["expires_at"].replace("Z", "+00:00")).timestamp() <= datetime.datetime.now().timestamp():
        raise ValueError("expired grant")
    body = json.loads(raw["request"]["body"])
    if (set(body) - {"model", "messages", "max_tokens", "tools", "tool_choice"}
            or body["model"] != policy["model"] or not isinstance(body["messages"], list)
            or type(body["max_tokens"]) is not int or not 0 < body["max_tokens"] <= policy["max_output_tokens"]):
        raise ValueError("unsupported billable request")
    data = json.dumps(body, separators=(",", ":")).encode()
    # The custodian pins a model-specific upper-bound counter including chat
    # templates and tool definitions. Missing/unknown pricing or units deny.
    if not 0 < count_input(data) <= policy["max_input_tokens"]:
        raise ValueError("input cap")
    if time.time_ns() // 1_000_000 >= raw["deadline_ms"]:
        raise ValueError("forward expired")
    audit = config["audit_db"]
    # Reopening the broker cannot replay an ambiguous HTTP exchange. The
    # controller owns the budget; only the broker can observe HTTP contact.
    with closing(sqlite3.connect(audit)) as db, db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("""CREATE TABLE IF NOT EXISTS contacts(attempt TEXT PRIMARY KEY,
            request_id TEXT NOT NULL, grant_id TEXT NOT NULL, run TEXT NOT NULL,
            possible_dispatch INTEGER NOT NULL, contacted INTEGER, http_status INTEGER,
            actual_microusd INTEGER)""")
        db.execute("INSERT INTO contacts VALUES(?,?,?,?,1,NULL,NULL,NULL)",
                   (raw["attempt"],raw["request_id"],policy["grant_id"],raw["request"]["run"]))
    conn = connect()
    try:
        conn.request("POST", config["path"], body=data, headers={
            "Authorization": authorization, "Content-Type": "application/json"})
        res = conn.getresponse()
        with closing(sqlite3.connect(audit)) as db, db:
            db.execute("UPDATE contacts SET contacted=1,http_status=? WHERE attempt=?",(res.status,raw["attempt"]))
        answer = res.read(65537)
        if len(answer) > 65536:
            raise ValueError("reply limit")
        # A non-success may still be billable. Only an authoritative usage
        # record under the certified two-unit schedule permits settlement.
        usage = json.loads(answer)["usage"]
        if set(usage) != {"input_tokens", "output_tokens"}:
            raise ValueError("unknown billable units")
        cost = 0
        for axis in ("input", "output"):
            units = usage[axis + "_tokens"]
            if type(units) != int or not 0 <= units <= policy["max_" + axis + "_tokens"]:
                raise ValueError("usage mismatch")
            cost += units * policy[axis + "_microusd_per_token"]
        with closing(sqlite3.connect(audit)) as db, db:
            db.execute("UPDATE contacts SET actual_microusd=? WHERE attempt=?",(cost,raw["attempt"]))
        return {"attempt": raw["attempt"], "request_id": raw["request_id"],
                "actual_microusd": cost, "reply": {"status": res.status,
                "body": answer.decode() if 200 <= res.status < 300 else ""}}
    finally:
        conn.close()


def handle(client, config, connect, count_input, authorization, clamp_deadline=False):
    with client.makefile("rb") as reader:
        n = int.from_bytes(exact(reader, 4), "big")
        if n > FRAME:
            raise ValueError("frame limit")
        request = json.loads(exact(reader, n))
        if clamp_deadline:
            left = request["deadline_ms"] / 1000 - time.time()
            if left <= 0:
                raise ValueError("expired exchange")
            signal.setitimer(signal.ITIMER_REAL, min(left, signal.getitimer(signal.ITIMER_REAL)[0]))
        reply = exchange(request, config, connect, count_input, authorization)
    data = json.dumps(reply).encode()
    client.sendall(len(data).to_bytes(4, "big") + data)


def main(config_path):
    config = json.loads(Path(config_path).read_bytes())
    origin = urlsplit(config["policy"]["origin"])
    if (origin.scheme != "https" or origin.netloc != origin.hostname or origin.path or origin.query
            or origin.fragment or not config["path"].startswith("/") or config["path"].startswith("//")):
        raise ValueError("broker endpoint")
    if not Path(config["audit_db"]).is_absolute():
        raise ValueError("broker audit path")
    # Independent broker-side approval of the exact policy, endpoint, adapter
    # and model counter. No key crosses the controller socket.
    counter = Path(config["token_counter"])
    if not counter.is_absolute() or not os.access(counter, os.X_OK):
        raise ValueError("missing model-specific counter")
    def count(data):
        proc = subprocess.run([counter], input=data, capture_output=True, check=True,
                              env={"PATH": "/usr/bin:/bin"}, timeout=4)
        return int(proc.stdout)

    os.umask(0o117)
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(SOCKET)
        server.listen(4)
        signal.signal(signal.SIGCHLD, signal.SIG_IGN)
        while True:
            client, _ = server.accept()
            if os.fork() == 0:
                server.close()
                signal.signal(signal.SIGCHLD, signal.SIG_DFL)
                signal.setitimer(signal.ITIMER_REAL, 60)
                try:
                    with client:
                        handle(client, config, lambda: http.client.HTTPSConnection(origin.hostname, timeout=60),
                               count, "Bearer " + os.environ["FOUNDRY_PROVIDER_KEY"], clamp_deadline=True)
                finally:
                    os._exit(0)
            client.close()


if __name__ == "__main__":
    main(sys.argv[1])
