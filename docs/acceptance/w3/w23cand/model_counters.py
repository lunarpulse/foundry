"""Fixture-owned listeners and read-only ledger observations across controller lifetimes."""
from collections import Counter
import contextlib
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import runpy
import select
import socket
import socketserver
import sqlite3
import sys
import threading
import time
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ANSWER = json.dumps({"usage": {"input_tokens": 2, "output_tokens": 1}, "text": "fixture"})
BROKER = runpy.run_path(str(HERE.parents[3] / "deploy/broker.py"))
DENIAL_WINDOWS = {
    "w32-cost": ("cost-exhausted-with-one-slot",),
    "w32-redirect": ("original-authority-after-revoke", "original-authority-after-grant"),
    "w32-slow": ("same-body-after-loss",),
}
CONTACT_COUNTS = ("broker_accepts", "broker_requests", "first", "first_requests",
                  "redirect_target", "redirect_requests")


def contact_delta(before, after, keys=CONTACT_COUNTS):
    assert before["identity"] == after["identity"]
    assert before["monotonic_ns"] < after["monotonic_ns"]
    return {key: after[key] - before[key] for key in keys}


class CountAccepts:
    """Count at accept, before parsing. Drain queued accepts at each observation."""
    def __init__(self, *args):
        self.contacts = 0
        self.requests = 0
        self.lock = threading.RLock()
        super().__init__(*args)
        self.socket.setblocking(False)

    def _handle_request_noblock(self):
        with self.lock:
            super()._handle_request_noblock()

    def get_request(self):
        conn, addr = super().get_request()
        self.contacts += 1
        conn.setblocking(True)
        return conn, addr

    def note_request(self):
        with self.lock:
            self.requests += 1

    def counts(self):
        with self.lock:
            while select.select([self.socket], [], [], 0)[0]:
                self._handle_request_noblock()
            return self.contacts, self.requests


def start(stack, server):
    stack.callback(server.server_close)
    thread = threading.Thread(target=server.serve_forever, args=(.05,), daemon=True)
    thread.start()
    stack.callback(thread.join)
    stack.callback(server.shutdown)
    return server


def endpoint(stack, family, case, location=None, transcript=None):
    class Server(CountAccepts, ThreadingHTTPServer):
        address_family = family
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def parse_request(self):
            parsed = super().parse_request()
            if parsed:
                self.server.note_request()
            return parsed

        def do_POST(self):
            data=self.rfile.read(int(self.headers["Content-Length"]))
            if case == "w32-race":
                label = json.loads(data)["messages"][0]["content"]
                assert label in ("race-a", "race-b")
                self.server.race_posts.append(label)
            answer=ANSWER
            status=302 if location else 200
            if transcript is not None:
                turn=self.server.contacts-1
                if case=="w32-transport-denied":
                    status=403
                else:
                    observed=json.loads(data)
                    needle = transcript[turn]["request_contains"]
                    role = "user" if turn == 0 else "tool"
                    assert any(m["role"] == role and needle in m["content"] for m in observed["messages"])
                    answer=json.dumps(transcript[turn]["response"])

            if case == "w32-loss":
                return
            self.send_response(status)
            if location:
                self.send_header("Location", location)
            self.send_header("Content-Length", str(len(answer.encode())))
            self.end_headers()
            if case == "w32-slow":
                for byte in ANSWER[:13].encode():
                    self.wfile.write(bytes([byte]))
                    self.wfile.flush()
                    time.sleep(5)
                return
            self.wfile.write(answer.encode())
    server = Server(("::1" if family == socket.AF_INET6 else "127.0.0.1", 0), Handler)
    server.race_posts = []
    return start(stack, server)


def rows(path, query):
    with contextlib.closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(query)]


def ledger(path):
    attempts = rows(path, """SELECT attempt, grant_id, run, request_id, stage, worker,
        epoch, fence, reserved, actual, state, delivered FROM product_model_attempts_v2 ORDER BY rowid""")
    return dict(attempts=attempts, reservations=len(attempts),
                reserved=sum(r["reserved"] for r in attempts),
                charged=sum(r["actual"] for r in attempts if r["actual"] is not None),
                uncertain_hold=sum(r["reserved"] for r in attempts if r["state"] == "uncertain"),
                delivered=sum(r["delivered"] for r in attempts))


def observe(root, command="snapshot"):
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(8)
        client.connect(str(root / "observe.sock"))
        client.sendall((command + "\n").encode())
        with client.makefile("rb") as stream:
            return json.load(stream)


def serve(root, out):
    case = out.name
    policy = json.loads((root / "request.json").read_bytes())["operation"].get("grant")
    audit = root / "broker-audit.sqlite"
    database = root / "product.sqlite"
    transcript = None
    if case.startswith("w32-transport"):
        transcript = json.loads((out.parent / "transport-fixture.json").read_bytes())["turns"]
    errors = []
    reply = {}
    release = threading.Event()
    attempted = threading.Event()
    handler_finished = threading.Event()
    handler_finished_ns = None

    with contextlib.ExitStack() as stack:
        target = endpoint(stack, socket.AF_INET, "target")
        first = endpoint(stack, socket.AF_INET, case, "http://127.0.0.1:%d/redirect" % target.server_port
                         if case == "w32-redirect" else None, transcript)

        class Broker(CountAccepts, socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
            daemon_threads = True

        class Handler(socketserver.BaseRequestHandler):
            def makefile(self, *args):
                return self.request.makefile(*args)

            def sendall(self, data):
                # Delay the genuine, already computed broker reply only in this control.
                if case != "w32-expiry":
                    return self.request.sendall(data)
                frame = json.loads(data[4:])
                reply.update(attempt=frame["attempt"], request_id=frame["request_id"],
                             prepared_ns=time.time_ns())
                if not release.wait(135):
                    raise TimeoutError("witness did not release the reply")
                reply["send_ns"] = time.time_ns()
                try:
                    self.request.sendall(data)
                    reply["sent"] = True
                except OSError as exc:
                    reply["send_errno"] = exc.errno
                finally:
                    attempted.set()

            def handle(self):
                nonlocal handler_finished_ns
                try:
                    BROKER["handle"](self, {"policy": policy, "path": "/inert", "audit_db": str(audit)},
                                     lambda: http.client.HTTPConnection(*first.server_address, timeout=65),
                                     lambda _: 2, "Bearer fixture-only")
                except (OSError, KeyError, ValueError, TypeError, http.client.HTTPException) as exc:
                    errors.append(type(exc).__name__)
                finally:
                    handler_finished_ns = time.monotonic_ns()
                    handler_finished.set()

        # The deployed handler decodes one frame and then calls exchange. Count
        # that boundary in the fixture's private module, before policy or audit.
        exchange = BROKER["exchange"]
        broker_requests_by_id = Counter()

        def counted_exchange(frame, *args, **kwargs):
            rid = frame.get("request_id") if isinstance(frame, dict) else None
            if not isinstance(rid, str) or not re.fullmatch(r"px-[0-9a-f]{16}", rid):
                rid = "unidentified"
            with broker.lock:
                broker.requests += 1
                broker_requests_by_id[rid] += 1
            return exchange(frame, *args, **kwargs)

        stack.enter_context(patch.dict(BROKER["handle"].__globals__, exchange=counted_exchange))
        broker = Broker(str(root / "broker.sock"), Handler)
        start(stack, broker)
        def identity():
            def inode(path):
                st = path.stat()
                return [st.st_dev, st.st_ino]
            return dict(pid=os.getpid(), broker=broker.server_address, broker_inode=inode(root / "broker.sock"),
                        listener_inodes=[os.fstat(s.fileno()).st_ino for s in (broker, first, target)],
                        first=first.server_address, redirect_target=target.server_address,
                        db=str(database), db_inode=inode(database))

        class Observer(socketserver.StreamRequestHandler):
            def handle(self):
                command = self.rfile.readline(32)
                if command == b"release\n":
                    release.set()
                    assert attempted.wait(4)
                else:
                    assert command == b"snapshot\n"
                with broker.lock:
                    accepts, frames = broker.counts()
                    by_id = broker_requests_by_id.copy()
                approved, approved_requests = first.counts()
                redirected, redirect_requests = target.counts()
                value = dict(identity=identity(), broker_accepts=accepts, broker_requests=frames,
                             broker_requests_by_id=by_id,
                             first=approved, first_requests=approved_requests,
                             redirect_target=redirected, redirect_requests=redirect_requests, ledger=ledger(database),
                             broker_audit=rows(audit, "SELECT * FROM contacts ORDER BY rowid") if audit.exists() else [],
                             race_posts=list(first.race_posts), reply=dict(reply), broker_errors=list(errors),
                             wall_ns=time.time_ns(), monotonic_ns=time.monotonic_ns())
                self.wfile.write(json.dumps(value).encode())

        start(stack, socketserver.UnixStreamServer(str(root / "observe.sock"), Observer))
        print("ready", flush=True)
        sys.stdin.buffer.read(1)  # lifetime owned by the outer fixture, including restart
        if (out / "observed.json").exists():
            path = out / "I05/removal-span.jsonl"
            last = json.loads(path.read_text().splitlines()[-1])
            if case in DENIAL_WINDOWS:
                # Each of these cases admits exactly one frame. The slow
                # HTTP response can still be unwinding after the child exits.
                assert handler_finished.wait(70), "billable broker handler did not finish"
            final = observe(root)
            with path.open("a") as log:
                print(json.dumps(dict(join=last["join"], phase="controller-finished", sample=final)), file=log)
            if case in DENIAL_WINDOWS:
                finish_denial_span(out, last["join"], final, handler_finished_ns)
            assert last["phase"] == "child-absent" and stable(last["sample"]) == stable(final)


def finish_denial_span(out, join, final, handler_finished_ns):
    """Cover gaps between requests, both authority changes, removal and controller exit."""
    directory = out / "I05"
    first, *denials = map(json.loads, (directory / "upstream.jsonl").read_text().splitlines())
    assert first["case"] == "first"
    assert tuple(row["case"] for row in denials) == DENIAL_WINDOWS[out.name]
    # The redirect reachability control opens exactly one TCP connection and
    # sends no HTTP request. All other listener counters start at zero.
    for key in CONTACT_COUNTS:
        assert first["before"][key] == int(key == "redirect_target" and out.name == "w32-redirect")
    baseline = first["after"]
    delta = contact_delta(baseline, final)
    report = dict(join=join, grant_id=first["grant_id"], first_observation=first["observation"],
                  broker_handler_finished_ns=handler_finished_ns,
                  denial_observations=[row["observation"] for row in denials],
                  before=baseline, after=final, added=delta)
    with (directory / "denial-span.json").open("x") as stream:
        json.dump(report, stream, sort_keys=True)
    assert first["join"] == join
    assert first["before"]["monotonic_ns"] < handler_finished_ns <= final["monotonic_ns"]
    end = baseline["monotonic_ns"]
    seen_requests = {first["request_id"]}
    for row in denials:
        assert row["join"] == join and row["grant_id"] == first["grant_id"]
        if out.name == "w32-slow":
            assert row["request_id"] == first["request_id"]
        else:
            assert row["request_id"] not in seen_requests
            seen_requests.add(row["request_id"])
        assert end < row["before"]["monotonic_ns"] < row["after"]["monotonic_ns"]
        assert stable(baseline) == stable(row["before"]) == stable(row["after"])
        end = row["after"]["monotonic_ns"]
    assert end < final["monotonic_ns"] and not any(delta.values())
    assert stable(baseline) == stable(final)


def restart_snapshot(phase, root, out):
    join = json.loads((out / "I06/reap.json").read_bytes())["join"]
    value = observe(root)
    last = json.loads((out / "I05/removal-span.jsonl").read_text().splitlines()[-1])
    path = out / "I05/restart-span.jsonl"
    if phase == "after-restart":
        before = json.loads(path.read_bytes())["sample"]
    with path.open("a") as log:
        print(json.dumps(dict(join=join, phase=phase, sample=value)), file=log)
    assert last["phase"] == "child-absent" and last["join"] == join
    assert stable(last["sample"]) == stable(value)
    if phase == "after-restart":
        assert before["monotonic_ns"] < value["monotonic_ns"]
        assert stable(before) == stable(value)


def stable(sample):
    return {k: v for k, v in sample.items() if k not in ("monotonic_ns", "wall_ns", "broker_errors")}


if __name__ == "__main__":
    mode, root, out = sys.argv[1:]
    if mode == "serve":
        serve(Path(root), Path(out))
    else:
        assert mode in ("before-restart", "after-restart")
        restart_snapshot(mode, Path(root), Path(out))
