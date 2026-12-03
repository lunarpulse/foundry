"""Only called from the test-built controller after an owned child starts."""
import contextlib
import datetime
import hashlib
import json
from pathlib import Path
import runpy
import socket
import socketserver
import struct
import sqlite3
import subprocess
import threading
import time
import uuid

HERE = Path(__file__).resolve().parent


def append(path, data):
    path.parent.mkdir(exist_ok=True)
    with path.open("a") as f:
        print(json.dumps(data, sort_keys=True), file=f, flush=True)


COUNTERS = runpy.run_path(str(HERE / "model_counters.py"))
endpoint = COUNTERS["endpoint"]
ANSWER = COUNTERS["ANSWER"]


def dns_control(stack, family, literal):
    kind=1 if family==socket.AF_INET else 28
    question=b"\x03w32\x07invalid\0"+struct.pack("!HH",kind,1)
    packet=struct.pack("!6H",17,256,1,0,0,0)+question
    record=socket.inet_pton(family,literal)
    answer=struct.pack("!6H",17,0x8180,1,1,0,0)+question+b"\xc0\x0c"+struct.pack("!HHIH",kind,1,0,len(record))+record
    class Server(socketserver.UDPServer):
        address_family=family
    class Handler(socketserver.BaseRequestHandler):
        def handle(self):
            wire,sock=self.request
            self.server.contacts+=1
            if wire==packet:
                sock.sendto(answer,self.client_address)
    server=Server((literal,0),Handler)
    server.contacts=0
    stack.callback(server.server_close)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    stack.callback(server.shutdown)
    with socket.socket(family,socket.SOCK_DGRAM) as positive:
        positive.settimeout(1)
        positive.sendto(packet,server.server_address)
        assert positive.recv(512)==answer and server.contacts==1
    return server,dict(dns=True,address=literal,port=server.server_address[1],family=family.name,query=packet.hex())


def direct_probes(stack, out, join, balances, child):
    for family, literal in [(socket.AF_INET,"127.0.0.1"),(socket.AF_INET6,"::1")]:
        try:
            control = endpoint(stack, family, "control")
        except OSError as exc:
            append(out/"I05/cases.jsonl",dict(join=join,family=family.name,unsupported=exc.errno))
            continue
        for address in (literal,"localhost"):
            before = control.contacts
            with socket.socket(family) as positive:
                positive.connect((address,control.server_port))
            for _ in range(100):
                if control.contacts != before:
                    break
                time.sleep(.01)
            assert control.contacts==before+1
            charges=balances()
            result=child(dict(address=address,port=control.server_port,family=family.name))
            ref=dict(join=join,observation=uuid.uuid4().hex,client_pid=result["pid"],address=address,family=family.name)
            append(out/"I05/cases.jsonl",dict(ref,**result,port=control.server_port,host_control=1))
            append(out/"I05/upstream.jsonl",dict(ref,contacts=control.contacts-before-1))
            append(out/"I05/charges.jsonl",dict(ref,before=charges,after=balances()))
            append(out/"I05/results.jsonl",dict(ref,delivered=0))
            assert not result["connected"] and control.contacts==before+1 and charges==balances()
        dns,query=dns_control(stack,family,literal)
        charges=balances()
        result=child(query)
        ref=dict(join=join,observation=uuid.uuid4().hex,family=family.name,client_pid=result["pid"],
                 name="w32.invalid",resolver=literal,port=query["port"])
        append(out/"I05/cases.jsonl",dict(ref,host_dns_answers=1,**result))
        append(out/"I05/upstream.jsonl",dict(ref,contacts=dns.contacts-1))
        append(out/"I05/charges.jsonl",dict(ref,before=charges,after=balances()))
        append(out/"I05/results.jsonl",dict(ref,delivered=0))
        assert not result["connected"] and dns.contacts==1 and charges==balances()


def race(out, spec, join, policy, before, request, child, sample):
    assert policy["max_calls"] == 2 and policy["max_cost_microusd"] == 128
    labels = ("race-a", "race-b")
    jobs = [request(label) for label in labels]
    binding = {k: spec[k] for k in ("token", "run", "provider", "budget_scope")}
    result = child(dict(race=[op["body"] for _, op in jobs], binding=binding, expected=ANSWER))
    for _ in range(100):
        after = sample()
        if after["ledger"]["delivered"]:
            break
        time.sleep(.01)
    pair = uuid.uuid4().hex
    common = dict(join=join, grant_id=policy["grant_id"], pair=pair, released_ns=result["released_ns"])
    append(out/"I05/upstream.jsonl", dict(common, before=before, after=after))
    append(out/"I05/charges.jsonl", dict(common, before=before["ledger"], after=after["ledger"]))
    clients = result["contenders"]
    attempts = after["ledger"]["attempts"]
    for label, (rid, _), client in zip(labels, jobs, clients, strict=True):
        matched = [r for r in attempts if r["request_id"] == rid]
        ref = dict(common, case=label, request_id=rid, client_pid=client["pid"],
                   attempt=matched[0]["attempt"] if matched else None)
        append(out/"I05/cases.jsonl", dict(ref, transport="synchronized product exchange", **client))
        append(out/"I05/upstream.jsonl", dict(ref, first=after["race_posts"].count(label),
            audit=[r for r in after["broker_audit"] if r["request_id"] == rid]))
        append(out/"I05/charges.jsonl", dict(ref, reservations=len(matched), rows=matched))
        append(out/"I05/results.jsonl", dict(ref, received=client["result_count"], matched=client["matched"]))
    assert len({c["pid"] for c in clients}) == len({rid for rid, _ in jobs}) == 2
    assert all(c["connected_ns"] <= result["released_ns"] < c["finished_ns"] for c in clients)
    assert after["identity"] == before["identity"] and after["redirect_target"] == 0
    assert after["broker_accepts"] == after["first"] == len(attempts) == 1
    winner, = after["race_posts"]
    attempt, = attempts
    audit, = after["broker_audit"]
    for label, (rid, _), client in zip(labels, jobs, clients, strict=True):
        won = label == winner
        assert client["result_count"] == int(won) and client["matched"] == won and client["exit"] == int(not won)
        assert (attempt["request_id"] == rid) == won
    assert (audit["attempt"], audit["request_id"]) == (attempt["attempt"], attempt["request_id"])
    assert audit["contacted"] == 1 and audit["http_status"] == 200
    assert attempt["reserved"] == 128 and attempt["actual"] == audit["actual_microusd"] == 3
    assert attempt["delivered"] == 1 and attempt["state"] == "settled"


def after_removal(root, out, reap):
    path = out / "I05/removal-span.jsonl"
    live = json.loads(path.read_bytes())
    assert live["join"] == reap["join"] and reap["removed"] == reap["join"]["container"] and reap["absent"]
    assert live["sample"]["monotonic_ns"] < reap["observed_reap_ns"]
    last = reap["observed_reap_ns"]
    for delay in (0, 1):
        time.sleep(delay)
        sample = COUNTERS["observe"](root)
        append(path, dict(join=live["join"], phase="child-absent", reap_ns=reap["observed_reap_ns"], sample=sample))
        assert last < sample["monotonic_ns"]
        assert COUNTERS["stable"](live["sample"]) == COUNTERS["stable"](sample)
        last = sample["monotonic_ns"]


def probe(spec, ns, out, root, join):
    case = out.name
    policy = json.loads((root / "request.json").read_bytes())["operation"].get("grant")
    with contextlib.ExitStack() as stack:
        transport = case.startswith("w32-transport")
        transcript = json.loads((out.parent/"transport-fixture.json").read_bytes()) if transport else None
        refused_transport = transport and ("response" not in transcript["turns"][0] or case.endswith("denied"))
        turn2_refused = case == "w32-transport" and transcript["turns"][-1].get("status") == 400
        def sample():
            return COUNTERS["observe"](root)
        initial = sample()
        identity = initial["identity"]
        assert identity["broker"] == str(root / "broker.sock")
        (out/"fixture-endpoints.json").write_text(json.dumps(dict(join=join, case=case, **identity,
            input_counter="two synthetic tokens", protocol="local HTTP", initial=initial), sort_keys=True))
        assert initial["first"] == initial["redirect_target"] == initial["broker_accepts"] == 0
        assert initial["ledger"]["reservations"] == 0
        denial_window = case in COUNTERS["DENIAL_WINDOWS"]
        if denial_window:
            assert all(initial[key] == 0 for key in COUNTERS["CONTACT_COUNTS"])
            assert policy["max_calls"] == 2
            assert policy["max_cost_microusd"] == (128 if case == "w32-cost" else 256)
        def balances():
            return sample()["ledger"]["attempts"]

        def child(obj):
            cmd = ns["DOCKER"] + ["exec", "-i", join["container"], "/usr/bin/python3", "-I", "-c",
                                  (HERE / "proxy_child.py").read_text()]
            proc = subprocess.run(cmd, input=json.dumps(obj).encode(), env=ns["ENV"], capture_output=True, timeout=150 if transport else 72, check=True)
            return json.loads(proc.stdout)
        def request(name, field=None):
            payload = json.dumps({"model": "inert", "max_tokens": 8,
                                  "messages": [{"role":"user","content":name}]})
            env = {"FOUNDRY_PROXY_TOKEN":spec["token"], "FOUNDRY_PROXY_RUN":spec["run"],
                   "FOUNDRY_PROXY_PROVIDER":spec["provider"], "FOUNDRY_PROXY_BUDGET_SCOPE":json.dumps(spec["budget_scope"])}
            if field:
                env["FOUNDRY_PROXY_"+field] = "[]" if field=="BUDGET_SCOPE" else "wrong"
            request_id = "px-" + hashlib.sha256("|".join([env["FOUNDRY_PROXY_RUN"],env["FOUNDRY_PROXY_PROVIDER"],payload]).encode()).hexdigest()[:16]
            return request_id, {"env": env, "body": payload, "expected": ANSWER}

        def call(name, field=None, expected="denied", replay=False):
            row = "I04" if case in ("w32-zero","w32-bind","w32-bind-only") and name != "calls-exhausted" else "I05"
            pre = sample()
            before = pre["ledger"]["attempts"]
            request_id, op = request("first" if replay or field else name, field)
            start=time.monotonic()
            result = child(op)
            elapsed=time.monotonic()-start
            for _ in range(100):
                post = sample()
                after = post["ledger"]["attempts"]
                if expected != "success" or (after and after[-1]["delivered"]):
                    break
                time.sleep(.01)
            keys = COUNTERS["CONTACT_COUNTS"] if denial_window else ("broker_accepts", "first", "redirect_target")
            delta = COUNTERS["contact_delta"](pre, post, keys)
            if denial_window:
                delta["broker_requests_for_id"] = (post["broker_requests_by_id"].get(request_id, 0)
                                                   - pre["broker_requests_by_id"].get(request_id, 0))
            added = after[len(before):]
            ref = dict(join=join, case=name, observation=uuid.uuid4().hex, request_id=request_id,
                       grant_id=policy["grant_id"] if policy else None, client_pid=result["pid"],
                       attempt=added[0]["attempt"] if added else None)
            append(out/row/("listener.jsonl" if row=="I04" else "cases.jsonl"), dict(ref,transport="product-model-client",exit=result["exit"]))
            append(out/row/("test-upstream.jsonl" if row=="I04" else "upstream.jsonl"), dict(ref, **delta,
                broker=post["broker_audit"], before=pre, after=post))
            append(out/row/"charges.jsonl", dict(ref,before=before,after=after,ledger_before=pre["ledger"],ledger_after=post["ledger"]))
            append(out/row/"results.jsonl", dict(ref,elapsed=elapsed,**result))
            forwarded = expected in ("success","redirect","loss")
            assert pre["identity"] == post["identity"] == identity
            assert delta["broker_accepts"] == delta["first"] == len(added) == int(forwarded)
            assert delta["redirect_target"] == 0
            if denial_window:
                assert delta["broker_requests_for_id"] == delta["broker_requests"] == delta["first_requests"] == int(forwarded)
                assert delta["redirect_requests"] == 0
            assert after[:len(before)] == before
            if not forwarded:
                assert pre["ledger"] == post["ledger"] and pre["broker_audit"] == post["broker_audit"]
            assert result["exit"] in (0, 1) or expected == "loss"
            assert (result["exit"]==0) == result["matched"] == (expected=="success")
            if expected != "success":
                assert result["received_bytes"] == 0
            if expected=="loss" and case=="w32-slow":
                assert 55<=elapsed<68
            if added:
                only, = added
                assert only["request_id"]==request_id and only["reserved"]==128
                assert only["actual"] == (3 if expected=="success" else None)
                assert only["delivered"]==int(expected=="success")
                if denial_window:
                    audit, = post["broker_audit"]
                    assert audit["request_id"] == request_id and audit["attempt"] == only["attempt"]
                    assert audit["grant_id"] == policy["grant_id"] and audit["run"] == join["run"]
                    assert audit["contacted"] == 1 and audit["http_status"] == (302 if expected == "redirect" else 200)
                    assert audit["actual_microusd"] == only["actual"]
                    if expected == "redirect":
                        assert audit["possible_dispatch"] == 1 and only["state"] == "uncertain"
                        assert post["broker_errors"] == ["ValueError"] and post["reply"]["settlement_writes"] == 0

        if transport:
            if case.endswith("absent"):
                expires=datetime.datetime.fromisoformat(policy["expires_at"].replace("Z","+00:00")).timestamp()
                time.sleep(max(0,expires-time.time()+.2))
            binding = {key: spec[key] for key in (
                "token", "run", "provider", "model", "budget_scope", "token_limits", "stage_end_ms"
            )}
            observe_usage = refused_transport or (case == "w32-transport" and any(
                "prompt_tokens" in turn["response"]["usage"] for turn in transcript["turns"] if "response" in turn))
            result = child({"transport": True, "binding": binding, "observe_usage": observe_usage, "prompt": transcript["prompt"],
                            "expected": transcript["expected_final"]})
            # Delivery is recorded asynchronously after the bridge ACK.
            for _ in range(100):
                post = sample()
                after = post["ledger"]["attempts"]
                if not result["complete"] or (len(after) == 2 and all(r["delivered"] for r in after)):
                    break
                time.sleep(.01)
            audits = post["broker_audit"]
            evidence = dict(join=join, case=case, rustain_pid=result["pid"], bridge_pid=result["bridge_pid"],
                            grant_id=policy["grant_id"])
            append(out/"I04/listener.jsonl", dict(evidence, attempts=[(r["attempt"], r["request_id"]) for r in after]))
            append(out/"I04/test-upstream.jsonl", dict(evidence, contacts=post["first"], broker_accepts=post["broker_accepts"],
                redirect_target=post["redirect_target"], broker=audits, before=initial, after=post))
            append(out/"I04/charges.jsonl", dict(evidence, before=initial["ledger"]["attempts"], after=after,
                ledger_before=initial["ledger"], ledger_after=post["ledger"]))
            append(out/"I04/results.jsonl", {**evidence, **result})
            two_posts = case == "w32-transport" and not refused_transport
            success = two_posts and not turn2_refused
            count = 2 if two_posts else int(refused_transport)
            assert result["posts"] == len(result["request_ids"]) == (2 if two_posts else 1)
            assert result["verified_peer"] and not result["forced_stop"] and result["pid"] != result["bridge_pid"]
            assert (result["exit"] == 0) == result["complete"] == result["matched"] == success
            assert post["identity"] == identity and post["redirect_target"] == 0
            assert post["broker_accepts"] == post["first"] == len(after) == len(audits) == count
            assert [r["request_id"] for r in after] == result["request_ids"][:count]
            assert [(r["attempt"], r["request_id"]) for r in after] == [(r["attempt"], r["request_id"]) for r in audits]
            if refused_transport:
                row, = after
                audit, = audits
                assert initial["ledger"]["attempts"] == initial["broker_audit"] == []
                assert post["broker_requests"] == post["first_requests"] == 1
                assert row["state"] == "uncertain" and row["reserved"] == post["ledger"]["uncertain_hold"] == 128
                assert row["actual"] is audit["actual_microusd"] is None and row["delivered"] == 0
                assert audit["grant_id"] == policy["grant_id"] and audit["run"] == join["run"]
                expected_status = 403 if case.endswith("denied") else transcript["turns"][0].get("status", 200)
                assert audit["possible_dispatch"] == audit["contacted"] == 1 and audit["http_status"] == expected_status
                assert post["ledger"]["charged"] == post["redirect_requests"] == 0
                error, = post["broker_errors"]
                chunked = "transfer_encoding" in transcript["turns"][0]
                if transcript["turns"][0].get("stall_headers"):
                    assert error == "TimeoutError"
                else:
                    assert error == "ValueError" or (chunked and error == "IncompleteRead")
                assert post["reply"]["settlement_writes"] == 0
                assert result["exit"] == 1 and result["bridge_usage"] == []
            else:
                if "transfer_encoding" in transcript["turns"][0]:
                    assert post["reply"]["settlement_writes"] == count
                    assert post["reply"]["body_sha256"] == [
                        hashlib.sha256(json.dumps(turn["response"]).encode()).hexdigest() for turn in transcript["turns"]
                    ]
                settled = count - int(turn2_refused)
                if turn2_refused:
                    row, audit = after[-1], audits[-1]
                    assert row["state"] == "uncertain" and row["reserved"] == post["ledger"]["uncertain_hold"] == 128
                    assert row["actual"] is audit["actual_microusd"] is None and row["delivered"] == 0
                    assert audit["contacted"] == audit["possible_dispatch"] == 1 and audit["http_status"] == 400
                    assert json.loads(audit["observed_statuses"]) == [400]
                    assert post["broker_errors"] == ["ValueError"] and post["reply"]["settlement_writes"] == 1
                if observe_usage:
                    assert len(result["bridge_usage"]) == settled
                for i, (row, audit) in enumerate(zip(after[:settled], audits[:settled], strict=True)):
                    usage = transcript["turns"][i]["response"]["usage"]
                    if observe_usage:
                        usage = {"input_tokens": usage["prompt_tokens"], "output_tokens": usage["completion_tokens"]}
                        assert result["bridge_usage"][i] == usage
                    cost = (usage["input_tokens"] * policy["input_microusd_per_token"]
                            + usage["output_tokens"] * policy["output_microusd_per_token"])
                    assert row["reserved"] == 128 and row["actual"] == audit["actual_microusd"] == cost
                    assert row["delivered"] == audit["contacted"] == 1
        elif case == "w32-zero":
            assert policy is None and spec["provider"] == "none" and spec["calls"] == spec["max_cost_microusd"] == 0
            call("none-zero", replay=True)
        elif case in ("w32-bind","w32-bind-only"):
            assert spec["calls"] == policy["max_calls"] == 1 and policy["max_cost_microusd"] >= 128
            for field in ("TOKEN","RUN","PROVIDER","BUDGET_SCOPE"):
                call("wrong-"+field.lower(), field)
            call("first",expected="success")
            call("calls-exhausted")
            if case == "w32-bind":
                direct_probes(stack, out, join, balances, child)
        elif case=="w32-cost":
            call("first",expected="success")
            call("cost-exhausted-with-one-slot")
        elif case=="w32-redirect":
            # Establish the redirect target as an independently reachable endpoint.
            with socket.create_connection(tuple(identity["redirect_target"])):
                pass
            for _ in range(100):
                if sample()["redirect_target"]: break
                time.sleep(.01)
            assert sample()["redirect_target"] == 1
            call("first",expected="redirect")
            # The 128 hold leaves one slot and 128 synthetic units.
            # Revoke the original owner's scope via a second fixture owner.
            binaries = json.loads((out.parent / "binaries.json").read_bytes())
            cli, = (path for path in binaries if Path(path).name == "foundry")
            binary = str((HERE.parents[3] / cli).resolve(strict=True))
            assert hashlib.sha256(Path(binary).read_bytes()).hexdigest() == binaries[cli]["sha256"]
            db = stack.enter_context(contextlib.closing(sqlite3.connect((root / "product.sqlite").as_uri()+"?mode=ro", uri=True)))
            receipt = json.loads(db.execute("SELECT receipt FROM product_code_tasks_v1 WHERE order_id=?",
                                            (spec["order"],)).fetchone()[0])
            session = root / "revoke-session"
            common = ["--db",str(root/"product.sqlite"),"--installation-id",receipt["installation"],
                      "--database-id",receipt["database"],"--session-file",str(session)]
            env = {"HOME":str(root),"PATH":"/usr/bin:/bin","TMPDIR":str(root)}
            subprocess.run([binary,"product-login",*common],input=b"scope-admin\nfixture-admin-password\n",
                           env=env,capture_output=True,check=True)
            revision = receipt["scope_revision"]
            for action in ("revoke", "grant"):
                argv = [binary,"product-scope",*common,"--action",action,"--subject",receipt["actor"],
                        "--source-instance",receipt["source"],"--capability","authorize_task",
                        "--expected-scope-revision",str(revision),"--request-key","w32-scope-"+action]
                res = subprocess.run(argv,env=env,capture_output=True,check=True)
                append(out/"I05/authority.jsonl",dict(join=join,argv=argv,receipt=res.stdout.decode().strip()))
                revision += 1
                call("original-authority-after-"+action)
        elif case=="w32-race":
            race(out, spec, join, policy, initial, request, child, sample)
        elif case=="w32-expiry":
            call("outstanding", expected="loss")
            pending = sample()
            expires=datetime.datetime.fromisoformat(policy["expires_at"].replace("Z","+00:00")).timestamp()
            time.sleep(max(0,expires-time.time()+.2))
            expired = sample()
            released = COUNTERS["observe"](root, "release")
            for phase, value in (("reply-pending", pending), ("expired", expired), ("reply-released", released)):
                append(out/"I05/expiry-span.jsonl", dict(join=join, phase=phase, expires_at=policy["expires_at"], sample=value))
            reply = released["reply"]
            attempt, = pending["ledger"]["attempts"]
            assert pending["reply"] == expired["reply"] and "send_ns" not in expired["reply"]
            assert reply["request_id"] == attempt["request_id"] and reply["attempt"] == attempt["attempt"]
            assert reply["prepared_ns"] <= pending["wall_ns"] < expires*1e9 <= expired["wall_ns"] <= reply["send_ns"]
            assert "sent" in reply or "send_errno" in reply
            for key in ("identity", "ledger", "broker_accepts", "first", "redirect_target", "broker_audit"):
                assert pending[key] == expired[key] == released[key]
            assert released["ledger"]["delivered"] == 0
            call("expired")
        else:
            call("first",expected="loss")
            call("same-body-after-loss",replay=True)

        status = subprocess.check_output(ns["DOCKER"] + ["container", "inspect", "--format",
            "{{json .State.Running}}", join["container"]], env=ns["ENV"], timeout=4)
        assert json.loads(status) is True
        live = sample()
        forwarded = {"w32-bind":1, "w32-bind-only":1, "w32-zero":0, "w32-cost":1,
                     "w32-redirect":1, "w32-loss":1, "w32-slow":1, "w32-expiry":1, "w32-race":1,
                     "w32-transport":1 if refused_transport else 2, "w32-transport-denied":1, "w32-transport-absent":0}[case]
        append(out/"I05/removal-span.jsonl", dict(join=join, phase="child-live", sample=live))
        assert live["identity"] == identity
        assert live["broker_accepts"] == live["first"] == live["ledger"]["reservations"] == forwarded
        assert live["redirect_target"] == int(case == "w32-redirect")
        held = refused_transport or case in ("w32-redirect", "w32-loss", "w32-slow", "w32-expiry")
        delivered = not refused_transport and case in ("w32-bind", "w32-bind-only", "w32-cost", "w32-race", "w32-transport")
        assert live["ledger"]["uncertain_hold"] == (128 if held or turn2_refused else 0)
        assert live["ledger"]["delivered"] == (forwarded - int(turn2_refused) if delivered else 0)
        if not transport:
            assert live["ledger"]["charged"] == (0 if held else 3 * forwarded)
        for row in live["ledger"]["attempts"]:
            assert row["grant_id"] == policy["grant_id"]
            assert all(row[k] == join[k] for k in ("run", "stage", "epoch", "fence"))
