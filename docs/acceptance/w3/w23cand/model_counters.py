"""Fixture-owned listeners and read-only ledger observations across controller lifetimes."""
from collections import Counter
import contextlib
import hashlib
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
MALFORMED_USAGE = {
    "total-nan": ("total_tokens", float("nan")),
    "prompt-float": ("prompt_tokens", 1.0),
    "prompt-bool": ("prompt_tokens", True),
    "prompt-string": ("prompt_tokens", "1"),
}
ADJUDICATION5_CASES = ("truncated-200", "conflicting-302", "conflicting-403")
CHUNK_CONTROLS = ("chunked-plain", "chunked-ows")
CHUNK_REFUSALS = ("chunked-no-zero", "chunked-bad-size", "chunked-bad-delimiter", "chunked-short-trailer")
INTERIM_CONTROLS = {"interim-103": 103, "interim-100": 100}
BOUNDARY_CASES = ("persistent-length", "no-content-204", "not-modified-304", "reset-content-205")
HEADER_CASES = ("header-stall-200", "header-stall-103-200", "header-conflicting-length", "header-parser-defect")
LINE_CASES = ("first-status-stall", "header-bare-lf", "status-bare-lf", "header-bare-cr")
LENGTH_WIDTHS = {"length-pad-16": 16, "length-pad-4300": 4300,
                 "length-pad-4301": 4301, "length-pad-65519": 65519}
LENGTH_CASES = (*LENGTH_WIDTHS, "length-list", "length-repeated", "length-split-65530",
                "length-conflict", "length-over")
INTEGER_WIDTHS = {f"integer-ignored-{n}": n for n in (4300, 4301, 10000, 65000)}
INTEGER_CASES = (*INTEGER_WIDTHS, "integer-nested", "integer-padded", "integer-billable")
BRIDGE_CASES = ("indexed-thinking-disabled", "thinking-turn2-400")
# Each pair pins the exact fake upstream line and its expected audit value.
STATUS_CASES = {
    "switch-101": ("HTTP/1.1 101 Switching Protocols", 101),
    "status-four-digits": ("HTTP/1.1 2000 OK", "raw:2000"),
    "status-leading-zero": ("HTTP/1.1 0200 OK", "raw:0200"),
    "status-nondigit": ("HTTP/1.1 2_00 OK", "raw:2_00"),
    "status-missing-sp": ("HTTP/1.1\t200 OK", "raw:200"),
}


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
            declared_length = None
            transfer_encoding = None
            persistent = False
            if transcript is not None:
                turn=self.server.contacts-1
                if case=="w32-transport-denied":
                    status=403
                else:
                    observed=json.loads(data)
                    needle = transcript[turn]["request_contains"]
                    role = "user" if turn == 0 else "tool"
                    assert any(m["role"] == role and needle in m["content"] for m in observed["messages"])
                    fixture = transcript[turn]
                    if "expect_disabled" in fixture:
                        if fixture["expect_disabled"]:
                            assert observed["thinking"] == {"type": "disabled"}
                        else:
                            assert "thinking" not in observed
                            if turn:
                                assistant, = [m for m in observed["messages"] if m["role"] == "assistant"]
                                assert "reasoning_content" not in assistant
                    answer = fixture["response_wire"] if "response_wire" in fixture else json.dumps(fixture["response"])
                    declared_length = fixture.get("content_length")
                    transfer_encoding = fixture.get("transfer_encoding")
                    status = fixture.get("status", status)
                    persistent = fixture.get("persistent", False)
                    if "response_head" in fixture:
                        self.close_connection = not persistent
                        self.wfile.write(fixture["response_head"].encode("ascii") + answer.encode())
                        return
                    if "interim_status" in fixture:
                        self.protocol_version = "HTTP/1.1"
                        self.send_response_only(fixture["interim_status"])
                        self.send_header("X-Fixture", "interim")
                        self.end_headers()

            if case == "w32-loss":
                return
            if transfer_encoding is not None or persistent:
                self.protocol_version = "HTTP/1.1"
            self.send_response(status)
            if persistent:
                # BaseHTTPRequestHandler will wait for another request. Only
                # the broker can end this exchange at the length boundary.
                self.send_header("Connection", "keep-alive")
            if location:
                self.send_header("Location", location)
            if transfer_encoding is None:
                self.send_header("Content-Length", str(len(answer.encode()) if declared_length is None else declared_length))
            else:
                self.send_header("Transfer-Encoding", transfer_encoding)
                self.send_header("Connection", "close")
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
    config = {"policy": policy, "path": "/inert", "audit_db": str(audit)}
    if case.startswith("w32-transport"):
        fixture = json.loads((out.parent / "transport-fixture.json").read_bytes())
        transcript = fixture["turns"]
        if "disable_thinking" in fixture:
            config["disable_thinking"] = fixture["disable_thinking"]
    errors = []
    reply = {}
    if case in ("w32-redirect", "w32-transport-denied") or (transcript and "response_wire" in transcript[0]):
        reply["settlement_writes"] = 0
    if transcript and "response_wire" in transcript[0] and "response" in transcript[0]:
        reply["body_sha256"] = []
    release = threading.Event()
    attempted = threading.Event()
    handler_finished = threading.Event()
    handler_finished_ns = None

    with contextlib.ExitStack() as stack:
        target = endpoint(stack, socket.AF_INET, "target")
        redirect = case == "w32-redirect" or (transcript and transcript[0].get("status") == 302)
        first = endpoint(stack, socket.AF_INET, case, "http://127.0.0.1:%d/redirect" % target.server_port
                         if redirect else None, transcript)

        class Broker(CountAccepts, socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
            daemon_threads = True

        class Handler(socketserver.BaseRequestHandler):
            def makefile(self, *args):
                return self.request.makefile(*args)

            def sendall(self, data):
                if "settlement_writes" in reply:
                    reply["settlement_writes"] += 1
                if "body_sha256" in reply:
                    body = json.loads(data[4:])["reply"]["body"].encode()
                    reply["body_sha256"].append(hashlib.sha256(body).hexdigest())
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
                    # Let the fixture's idle peer produce a read timeout while the stock grant is live.
                    timeout = 2 if transcript and transcript[0].get("stall_headers") else 65
                    BROKER["handle"](self, config,
                                     lambda: http.client.HTTPConnection(*first.server_address, timeout=timeout),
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


def openai_fixture(source, destination):
    """Vary only the upstream usage for the stock tool and final turns."""
    transcript = json.loads(source.read_bytes())
    for turn, (prompt, completion) in zip(transcript["turns"], [(2, 7), (1, 0)], strict=True):
        turn["response"]["usage"] = dict(prompt_tokens=prompt, completion_tokens=completion,
                                         total_tokens=prompt + completion,
                                         prompt_tokens_details={"cached_tokens": 1})
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


def integer_fixture(source, destination, case):
    """Keep trusted stock expectations separate from the literal provider entity."""
    transcript = json.loads(source.read_bytes())
    first, final = transcript["turns"]
    first["response_wire"] = json.dumps(first["response"])
    response = final["response"]
    usage = json.dumps(response["usage"])
    if case == "integer-billable":
        replacement = usage.replace('"prompt_tokens": 1', '"prompt_tokens": ' + "7" * 5000)
    elif case == "integer-padded":
        # Only JSON whitespace may pad the integer on the wire.
        replacement = usage.replace('"prompt_tokens": 1', '"prompt_tokens": ' + "1".rjust(5001))
    else:
        if case == "integer-nested":
            reference = '[{"values": [-' + "7" * 5000 + ']}]'
        else:
            reference = "7" * INTEGER_WIDTHS[case]
        replacement = usage[:-1] + ', "reference": ' + reference + '}'
    body = json.dumps(response)
    assert body.count(usage) == 1 and replacement != usage
    final["response_wire"] = body.replace(usage, replacement)
    assert len(final["response_wire"].encode()) <= 65536
    if case == "integer-billable":
        transcript["turns"] = [dict(request_contains=first["request_contains"], response_wire=final["response_wire"])]
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


def bridge_fixture(source, destination, case):
    transcript = json.loads(source.read_bytes())
    first, final = transcript["turns"]
    disabled = case == "indexed-thinking-disabled"
    if disabled:
        transcript["disable_thinking"] = True
    else:
        first["response"]["choices"][0]["message"]["reasoning_content"] = "fixture reasoning"
    # response is the independent index-free control used for the frame digest.
    tool, = first["response"]["choices"][0]["message"]["tool_calls"]
    entity = json.dumps(first["response"])
    original = json.dumps(tool)
    assert entity.count(original) == 1
    first["response_wire"] = entity.replace(original, '{"index":47,' + original[1:])
    first["expect_disabled"] = final["expect_disabled"] = disabled
    if disabled:
        final["response_wire"] = json.dumps(final["response"])
    else:
        del final["response"]
        final["status"] = 400
        final["response_wire"] = json.dumps({"error": {"message":
            "The reasoning_content in the thinking mode must be passed back to the API"}})
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


def malformed_fixture(source, destination, case):
    """Send the adjudicated final reply on the first POST, with one changed value."""
    transcript = json.loads(source.read_bytes())
    first, final = transcript["turns"]
    response = final["response"]
    key, value = MALFORMED_USAGE[case]
    assert response["usage"]["prompt_tokens"] == response["usage"]["total_tokens"] == 1
    assert response["usage"]["completion_tokens"] == 0
    response["usage"][key] = value
    # Keep the fixture file valid JSON. Only the HTTP body contains bare NaN.
    transcript["turns"] = [dict(request_contains=first["request_contains"], response_wire=json.dumps(response))]
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2, allow_nan=False)


def adjudication5_fixture(source, destination, case):
    transcript = json.loads(source.read_bytes())
    first, final = transcript["turns"]
    turn = dict(request_contains=first["request_contains"])
    if case == "truncated-200":
        turn["response_wire"] = json.dumps(final["response"])
        assert len(turn["response_wire"].encode()) == 247
        turn["content_length"] = 248
    else:
        assert case in ("conflicting-302", "conflicting-403")
        turn["status"] = int(case[-3:])
        # Preserve the two conflicting names on the wire. Encoding a dict
        # directly would lose the first reading before the broker sees it.
        final["response"]["usage"] = {"input_tokens": 2, "output_tokens": 1}
        body = json.dumps(final["response"])
        assert body.count('"input_tokens": 2') == 1
        turn["response_wire"] = body.replace('"input_tokens": 2', '"input_tokens": 8, "input_tokens": 2')
    transcript["turns"] = [turn]
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2, allow_nan=False)


def chunked_fixture(source, destination, case):
    """Frame the sealed legacy bodies, splitting each after the first 31 bytes."""
    transcript = json.loads(source.read_bytes())
    first, final = transcript["turns"]
    if case in CHUNK_CONTROLS or case in INTERIM_CONTROLS:
        turns = transcript["turns"]
    else:
        assert case in CHUNK_REFUSALS
        turns = [dict(final, request_contains=first["request_contains"])]
    for turn in turns:
        body = json.dumps(turn["response"])
        head, tail = body[:31], body[31:]
        delimiter = "XX" if case == "chunked-bad-delimiter" else "\r\n"
        size = f"{len(tail):X}"
        if case == "chunked-bad-size":
            size = "+" + size
        wire = f"{len(head):X}\r\n{head}{delimiter}{size}\r\n{tail}\r\n"
        if case != "chunked-no-zero":
            wire += "0\r\n" + ("X-Fixture: done\r\n" if case == "chunked-short-trailer" else "\r\n")
        turn["response_wire"] = wire
        turn["transfer_encoding"] = "chunked \t" if case == "chunked-ows" else "chunked"
        if case in INTERIM_CONTROLS:
            turn["interim_status"] = INTERIM_CONTROLS[case]
        if case in CHUNK_REFUSALS:
            del turn["response"]
    transcript["turns"] = turns
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


def boundary_fixture(source, destination, case):
    transcript = json.loads(source.read_bytes())
    if case == "persistent-length":
        for turn in transcript["turns"]:
            turn["response_wire"] = json.dumps(turn["response"])
            size = len(turn["response_wire"].encode())
            turn.update(persistent=True, content_length=f"{size}, {size}")
    else:
        status = {"no-content-204": 204, "not-modified-304": 304, "reset-content-205": 205}[case]
        transcript["turns"] = [dict(request_contains=transcript["turns"][0]["request_contains"],
                                    status=status, transfer_encoding="chunked",
                                    response_wire="7\r\nignored\r\n0\r\n\r\n")]
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


def status_fixture(source, destination, case):
    transcript = json.loads(source.read_bytes())
    first, final = transcript["turns"]
    line, expected = STATUS_CASES[case]
    if expected == 101:
        body = ""
        headers = "Connection: Upgrade\r\nUpgrade: fixture\r\n"
    else:
        body = json.dumps(final["response"])
        headers = f"Content-Length: {len(body.encode())}\r\n"
    transcript["turns"] = [dict(request_contains=first["request_contains"], status=expected, persistent=True,
                                response_head=line + "\r\n" + headers + "\r\n", response_wire=body)]
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


def header_fixture(source, destination, case):
    transcript = json.loads(source.read_bytes())
    first, final = transcript["turns"]
    turn = dict(request_contains=first["request_contains"], response_head="HTTP/1.1 200 OK\r\n", response_wire="")
    if case in ("header-stall-200", "header-stall-103-200"):
        if case == "header-stall-103-200":
            turn["response_head"] = "HTTP/1.1 103 Early Hints\r\n\r\n" + turn["response_head"]
        turn.update(persistent=True, stall_headers=True)
    else:
        turn["response_wire"] = json.dumps(final["response"])
        length = len(turn["response_wire"].encode())
        field = f"Content-Length: {length + 1}" if case == "header-conflicting-length" else "Missing colon"
        turn["response_head"] += f"Content-Length: {length}\r\n{field}\r\n\r\n"
    transcript["turns"] = [turn]
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


def line_fixture(source, destination, case):
    transcript = json.loads(source.read_bytes())
    first, final = transcript["turns"]
    turn = dict(request_contains=first["request_contains"])
    if case == "first-status-stall":
        turn.update(status=None, response_head="HTTP/1", response_wire="", persistent=True, stall_headers=True)
    else:
        body = json.dumps(final["response"])
        status_end = "\n" if case == "status-bare-lf" else "\r\n"
        field_end = {"header-bare-lf": "\n", "header-bare-cr": "\r", "status-bare-lf": "\r\n"}[case]
        head = f"HTTP/1.1 200 OK{status_end}Content-Length: {len(body.encode())}\r\nX-Fixture: final{field_end}\r\n"
        turn.update(status="raw:200" if case == "status-bare-lf" else 200, response_head=head, response_wire=body)
    transcript["turns"] = [turn]
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


def length_fixture(source, destination, case):
    transcript = json.loads(source.read_bytes())
    if case in ("length-conflict", "length-over"):
        first, final = transcript["turns"]
        transcript["turns"] = [dict(request_contains=first["request_contains"],
                                    response_wire=json.dumps(final["response"]))]
    for turn in transcript["turns"]:
        if "response" in turn:
            turn["response_wire"] = json.dumps(turn["response"])
        size = len(turn["response_wire"].encode())
        if case in LENGTH_WIDTHS:
            space = "" if case == "length-pad-65519" else " "
            field = "Content-Length:" + space + str(size).zfill(LENGTH_WIDTHS[case])
        elif case == "length-list":
            field = f"Content-Length: {size}, 0{size}"
        elif case == "length-over":
            field = "Content-Length: 00065537"
        elif case == "length-split-65530":
            # 65,530 decimal digits across two legal fields for the same length.
            field = f"Content-Length: {str(size).zfill(32764)}\r\nContent-Length: {str(size).zfill(32766)}"
        else:
            repeated = size + 1 if case == "length-conflict" else size
            field = f"Content-Length: {size}\r\nContent-Length: 0{repeated}"
        turn.update(response_head=f"HTTP/1.1 200 OK\r\n{field}\r\n\r\n", persistent=True)
    with destination.open("x") as stream:
        json.dump(transcript, stream, indent=2)


if __name__ == "__main__":
    mode, root, out = sys.argv[1:]
    if mode == "serve":
        serve(Path(root), Path(out))
    elif mode == "openai-fixture":
        openai_fixture(Path(root), Path(out))
    elif mode in MALFORMED_USAGE:
        malformed_fixture(Path(root), Path(out), mode)
    elif mode in ADJUDICATION5_CASES:
        adjudication5_fixture(Path(root), Path(out), mode)
    elif mode in CHUNK_CONTROLS + CHUNK_REFUSALS or mode in INTERIM_CONTROLS:
        chunked_fixture(Path(root), Path(out), mode)
    elif mode in STATUS_CASES:
        status_fixture(Path(root), Path(out), mode)
    elif mode in HEADER_CASES:
        header_fixture(Path(root), Path(out), mode)
    elif mode in LINE_CASES:
        line_fixture(Path(root), Path(out), mode)
    elif mode in LENGTH_CASES:
        length_fixture(Path(root), Path(out), mode)
    elif mode in INTEGER_CASES:
        integer_fixture(Path(root), Path(out), mode)
    elif mode in BRIDGE_CASES:
        bridge_fixture(Path(root), Path(out), mode)
    elif mode in BOUNDARY_CASES:
        boundary_fixture(Path(root), Path(out), mode)
    else:
        assert mode in ("before-restart", "after-restart")
        restart_snapshot(mode, Path(root), Path(out))
