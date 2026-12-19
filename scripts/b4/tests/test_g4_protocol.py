"""Pure replay of synthetic public operands for the G4 preparation protocol."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest


DIRECTORY = Path(__file__).resolve().parents[1] / "g4"
SPEC = importlib.util.spec_from_file_location("prep_types", DIRECTORY / "prep_types.py")
p = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(p)


def h(raw):
    return hashlib.sha256(raw).hexdigest()


def label(name):
    return h(("synthetic " + name).encode())


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf8")


def ref(value):
    return h(compact(value))


def cursor(source, seq=0, length=0, previous=h(b""), loss=0):
    return dict(source=source, seq=seq, length=length, previous=previous, loss=loss)


BOOT = "11111111-1111-1111-1111-111111111111"
MANIFEST = b'{"schema_version":1,"entries":[{"index":7}]}\n'


def birth(pid):
    return dict(boot=BOOT, pidns=1, tgid=pid, tid=pid, start=pid + 10,
                handle=label(f"handle {pid}"), image=label(f"image {pid}"))


def binding():
    return dict(schema_version=1, campaign="synthetic", pm=h(MANIFEST),
                manifest_identity=dict(dev=1, ino=2, mount=3, uid=1000, mode=384, nlink=1,
                                       ancestors=label("pm chain")),
                manifest_version=1, index=7, entry=h(b'{"index":7}'), root="/synthetic/r",
                ancestors=label("root chain"), boot=BOOT, controller=birth(11), reader=birth(12),
                holder=birth(13), cursor=cursor(label("reader source")), db="/synthetic/r/product.sqlite",
                installation_id="synthetic-I", database_id="synthetic-D", bind="127.0.0.1:12345",
                receipt_issuer="synthetic-issuer", receipt_source="synthetic-source",
                a_e="/synthetic/e/allocations/7", pd=None, allocation=None)


class Replay:
    """Build a fresh prefix at each cut. Positions come from the independent specimen bytes."""

    def __init__(self):
        b = self.b = binding()
        self.bref = h(compact(b) + b"\n")
        self.sources = {k: label(k + " source") for k in ("reader", "holder", "custody", "controller")}
        self.births = {ref(birth(i)): birth(i) for i in range(11, 48)}
        self.base = dict(local_b=b, peer_b=copy.deepcopy(b), custody_birth=birth(14),
                         births=self.births, sources=self.sources, ticket_namespace=h(b""))
        self.state = p.State()
        self.cuts = {}
        self.positions = {}
        self.tids = {}
        self.seq = 0
        self.golden = {}
        self.advance_all()

    def advance(self, label_, event, **extra):
        ctx = self.base | extra
        self.cuts[label_] = self.state, event, ctx
        nxt, refusal = p.transition(self.state, event, ctx)
        if refusal:
            raise AssertionError((label_, refusal, self.state.phase))
        self.state = nxt

    def record(self, tag, action, writer="reader", subject=13, **fields):
        reader_birth = birth({"reader": 12, "holder": 13, "custody": 14, "controller": 11}[writer])
        pos = self.positions.get(writer, cursor(self.sources[writer]))
        k = (writer, subject)
        self.tids[k] = self.tids.get(k, 0) + 1
        self.seq += 1
        obj = dict(schema_version=1, tag=tag, b=self.bref, pd=fields.pop("pd", None),
                   allocation=None, writer=writer, writer_birth=ref(reader_birth),
                   subject=ref(birth(subject)), tid=subject, tid_seq=self.tids[k],
                   seq=self.seq, cursor=pos, action=action, id=self.row,
                   stimulus=self.verb, stimulus_nonce=self.nonce, **fields)
        raw = compact(obj) + b"\n"
        self.positions[writer] = cursor(pos["source"], pos["seq"] + 1, pos["length"] + len(raw), h(raw))
        self.golden.setdefault(tag, raw)
        return raw

    def pair(self, event, first, receipt=b""):
        start = self.seq * 10
        second = self.record("consume", json.loads(first)["action"], "holder", target=h(first),
                             challenge=label("pair"), consumed_ns=start + 1)
        self.advance(event, event, originals=(first, second), challenge=label("pair"),
                     start_ns=start, deadline_ns=start + 5, manifest=MANIFEST,
                     indices=(7,), entry_bounds=(MANIFEST.index(b'{"index"'), MANIFEST.index(b']')),
                     receipt=receipt)

    def request(self):
        route = dict(campaign="synthetic", pd=None, pm=h(MANIFEST), index=7, root="/synthetic/r",
                     nonce=label("campaign nonce"), stimulus_nonce=self.nonce)
        q = dict(schema_version=1, action=self.verb, **route, operands=[label("prior")])
        c = dict(schema_version=1, **route, socket="/synthetic/r/ipc/control.sock",
                 service_pid=14, service_start=24, allocation=None, b=self.bref)
        reg = dict(slot=6, seals=15, role="thin-client", caller=birth(15), service=birth(14),
                   phase=str(self.state.phase), action=self.verb, operands=q["operands"],
                   socket=c["socket"], b=self.bref)
        self.advance(self.verb, "request", descriptor=reg, registration=copy.deepcopy(reg), request=compact(q), context=compact(c),
                     registered_request=q, registered_context=c)
        self.golden.setdefault("request", compact(q))
        self.golden.setdefault("context", compact(c))

    def interval(self, step, action, subject):
        start = self.seq * 10
        item = dict(step=step, step_nonce=label(self.row + step + action))
        stop = dict(edge="cli.after" if action == "after" else "cli.before", phase="entry",
                    syscall=3, fd_identity=None)
        times = dict(stop_ns=start, deadline_ns=start + 8)
        held = self.record("held", action, subject=subject, **item, **stop, **times,
                           challenge=label(self.row + step + " challenge"), fd_slot=None, metadata=None)
        r = json.loads(held)
        cut = self.row + "-" + step + "-" + action
        self.advance(cut + "-held", "held", record=held, registered_stop=r, now_ns=start)
        ack = compact(dict(schema_version=1, campaign="synthetic", pm=h(MANIFEST), pd=None,
                           index=7, boot=BOOT, observer_pid=12, observer_start=22, subject_pid=subject,
                           subject_start=subject + 10, tid=subject, **stop, stimulus_nonce=self.nonce,
                           seq=r["seq"], previous=r["cursor"]["previous"], proof=h(held), **times))
        self.golden.setdefault("ack", ack)
        consume = self.record("consume", action, "holder", subject, target=h(held),
                              challenge=r["challenge"], consumed_ns=start + 1)
        self.advance(cut + "-consume", "consume", record=consume, registered_stop=r,
                     ack=ack, now_ns=start + 1)
        resume = self.record("resume", action, subject=subject, **item, target=h(held),
                             consumption=h(consume), resume_ns=start + 2, result=0, errno=0)
        self.advance(cut + "-resume", "resume", record=resume, now_ns=start + 2)
        result = self.record("result", action, subject=subject, **item, target=h(resume), result=0)
        self.advance(cut + "-result", "result", record=result)
        if step != "row":
            exit_raw = self.record("exit", action, subject=subject, **item, target=h(result),
                                   outcome="exited", status=0)
            self.advance(cut + "-exit", "exit", record=exit_raw, result_original=result,
                         step_owner=ref(birth(subject)))

    def advance_all(self):
        self.golden["binding"] = compact(self.b) + b"\n"
        for row, verb in (("LV01", "prepare-store"), ("LV02", "admit-local")):
            self.row, self.verb, self.nonce = row, verb, label(row + " nonce")
            if row == "LV01":
                first = self.record("genesis", "arm", edge="prep.arm")
                self.pair("checkpoint", first)
            self.request()
            self.interval("row", "before", 13)
            for i, step in enumerate(p.STEPS[row]):
                self.interval(step, "before", i + (16 if row == "LV01" else 32))
            self.interval("row", "after", 13)
            receipt = (row + " synthetic verified effects\n").encode()
            seal = self.record("seal", "verify", receipt=h(receipt),
                               prefix=self.positions["reader"]["previous"])
            self.pair("verify-store" if row == "LV01" else "seal-admission", seal, receipt)
        proposal, acceptance = b"synthetic proposal\n", b"synthetic acceptance\n"
        mapping = [dict(index=7, status="eligible", operands=label("named public operands"))]
        decision = dict(seal=h(seal), receipt=h(receipt), proposal=h(proposal),
                        acceptance=h(acceptance), account="synthetic-owner", actor="synthetic-actor",
                        channel="synthetic-channel", message="synthetic-message", utc_ns=111,
                        registry=label("registry"), mapping=ref(mapping),
                        predecessor="GENESIS", maximum=1)
        originals = dict(seal=seal, receipt=receipt, proposal=proposal, acceptance=acceptance,
                         mapping_rows=mapping,
                         affirmative={k: decision[k] for k in
                                      ("account", "actor", "channel", "message", "utc_ns", "proposal")},
                         expected=dict(campaign="synthetic", pm=h(MANIFEST), **decision))
        first = self.record("bind", "verify", pd=h(proposal), **decision, target=self.state.tip)
        second = self.record("bind", "verify", "custody", pd=h(proposal), **decision, target=h(first))
        self.advance("bind", "campaign.bind", originals=(first, second), reader_originals=originals,
                     custody_originals=copy.deepcopy(originals), reader_reopen=second, custody_reopen=first)
        self.advance("inspect", "inspect-bound", pd=h(proposal), allocation=None, claim=None, ticket=None)
        loss = self.record("loss", "verify", "holder", target=self.state.tip,
                           last_covered=self.positions["reader"], unknown_from=self.positions["reader"]["length"],
                           detected_ns=self.seq * 10, pending=None, loss_count=1, reason="reader-death")
        self.golden["loss"] = loss
        self.golden["reply"] = compact(dict(schema_version=1, action="prepare-store",
                                            stimulus_nonce=label("LV01 nonce"), status="ok",
                                            reason=None, proof=h(b"synthetic public receipt\n")))
        self.golden["refusal"] = b'{"schema_version":1,"status":"refused","reason":"reader_required"}\n'
        self.golden["success"] = compact(dict(schema_version=1, action="arm", id="LV01",
                                              stimulus="prepare-store", pm=h(MANIFEST), index=7,
                                              stimulus_nonce=label("LV01 nonce"), seq=1,
                                              proof=h(self.golden["genesis"]))) + b"\n"


# Independent normative wire literals, including delimiters.
GOLDEN = {
    "binding": (
        b'{"schema_version":1,"campaign":"synthetic","pm":"11111111111111111111111111111111111111111111111'
        b'11111111111111111","manifest_identity":{"dev":1,"ino":1,"mount":1,"uid":1000,"mode":384,"nlink":'
        b'1,"ancestors":"1111111111111111111111111111111111111111111111111111111111111111"},"manifest_vers'
        b'ion":1,"index":1,"entry":"1111111111111111111111111111111111111111111111111111111111111111","roo'
        b't":"/synthetic/r","ancestors":"1111111111111111111111111111111111111111111111111111111111111111"'
        b',"boot":"11111111-1111-1111-1111-111111111111","controller":{"boot":"11111111-1111-1111-1111-111'
        b'111111111","pidns":1,"tgid":1,"tid":1,"start":1,"handle":"11111111111111111111111111111111111111'
        b'11111111111111111111111111","image":"11111111111111111111111111111111111111111111111111111111111'
        b'11111"},"reader":{"boot":"11111111-1111-1111-1111-111111111111","pidns":1,"tgid":2,"tid":2,"star'
        b't":2,"handle":"2222222222222222222222222222222222222222222222222222222222222222","image":"111111'
        b'1111111111111111111111111111111111111111111111111111111111"},"holder":{"boot":"11111111-1111-111'
        b'1-1111-111111111111","pidns":1,"tgid":3,"tid":3,"start":3,"handle":"3333333333333333333333333333'
        b'333333333333333333333333333333333333","image":"1111111111111111111111111111111111111111111111111'
        b'111111111111111"},"cursor":{"source":"1111111111111111111111111111111111111111111111111111111111'
        b'111111","seq":0,"length":0,"previous":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7'
        b'852b855","loss":0},"db":"/synthetic/r/product.sqlite","installation_id":"synthetic-i","database_'
        b'id":"synthetic-d","bind":"127.0.0.1:12345","receipt_issuer":"synthetic-owner","receipt_source":"'
        b'synthetic-receipt","a_e":"/synthetic/e/allocations/1","pd":null,"allocation":null}\n'
    ),
    "request": (
        b'{"schema_version":1,"action":"prepare-store","campaign":"synthetic","pd":null,"pm":"111111111111'
        b'1111111111111111111111111111111111111111111111111111","index":1,"root":"/synthetic/r","nonce":"1'
        b'111111111111111111111111111111111111111111111111111111111111111","stimulus_nonce":"2222222222222'
        b'222222222222222222222222222222222222222222222222222","operands":["111111111111111111111111111111'
        b'1111111111111111111111111111111111"]}'
    ),
    "context": (
        b'{"schema_version":1,"campaign":"synthetic","pd":null,"pm":"1111111111111111111111111111111111111'
        b'111111111111111111111111111","index":1,"root":"/synthetic/r","nonce":"11111111111111111111111111'
        b'11111111111111111111111111111111111111","stimulus_nonce":"22222222222222222222222222222222222222'
        b'22222222222222222222222222","socket":"/synthetic/r/ipc/control.sock","service_pid":4,"service_st'
        b'art":4,"allocation":null,"b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c298049b01"}'
    ),
    "reply": (
        b'{"schema_version":1,"action":"prepare-store","stimulus_nonce":"222222222222222222222222222222222'
        b'2222222222222222222222222222222","status":"ok","reason":null,"proof":"11111111111111111111111111'
        b'11111111111111111111111111111111111111"}'
    ),
    "genesis": (
        b'{"schema_version":1,"tag":"genesis","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c'
        b'298049b01","pd":null,"allocation":null,"writer":"reader","writer_birth":"cf8b8de2d98d617d3723be6'
        b'0739af0598361d998ec4b450ac17ac92765ce3984","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c5'
        b'1f60a0532f3a19becdf52e","tid":3,"tid_seq":1,"seq":1,"cursor":{"source":"111111111111111111111111'
        b'1111111111111111111111111111111111111111","seq":0,"length":0,"previous":"e3b0c44298fc1c149afbf4c'
        b'8996fb92427ae41e4649b934ca495991b7852b855","loss":0},"action":"arm","id":"LV01","stimulus":"prep'
        b'are-store","stimulus_nonce":"2222222222222222222222222222222222222222222222222222222222222222","'
        b'edge":"prep.arm"}\n'
    ),
    "held": (
        b'{"schema_version":1,"tag":"held","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c298'
        b'049b01","pd":null,"allocation":null,"writer":"reader","writer_birth":"cf8b8de2d98d617d3723be6073'
        b'9af0598361d998ec4b450ac17ac92765ce3984","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c51f6'
        b'0a0532f3a19becdf52e","tid":3,"tid_seq":1,"seq":1,"cursor":{"source":"111111111111111111111111111'
        b'1111111111111111111111111111111111111","seq":1,"length":1,"previous":"11111111111111111111111111'
        b'11111111111111111111111111111111111111","loss":0},"action":"before","id":"LV01","stimulus":"prep'
        b'are-store","stimulus_nonce":"2222222222222222222222222222222222222222222222222222222222222222","'
        b'step":"row","step_nonce":"3333333333333333333333333333333333333333333333333333333333333333","edg'
        b'e":"cli.before","phase":"entry","syscall":3,"fd_identity":null,"stop_ns":1,"deadline_ns":10,"cha'
        b'llenge":"1111111111111111111111111111111111111111111111111111111111111111","fd_slot":null,"metad'
        b'ata":null}\n'
    ),
    "consume": (
        b'{"schema_version":1,"tag":"consume","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c'
        b'298049b01","pd":null,"allocation":null,"writer":"holder","writer_birth":"cf9d5cdad4d2e9e397cd81c'
        b'9beb1735d93ab1199c51f60a0532f3a19becdf52e","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c5'
        b'1f60a0532f3a19becdf52e","tid":3,"tid_seq":1,"seq":1,"cursor":{"source":"111111111111111111111111'
        b'1111111111111111111111111111111111111111","seq":1,"length":1,"previous":"11111111111111111111111'
        b'11111111111111111111111111111111111111111","loss":0},"action":"before","id":"LV01","stimulus":"p'
        b'repare-store","stimulus_nonce":"2222222222222222222222222222222222222222222222222222222222222222'
        b'","target":"366e15d28f54ca0f885131fa6e4913add1c40f1c45862e9b7e2070a6e78768e1","challenge":"11111'
        b'11111111111111111111111111111111111111111111111111111111111","consumed_ns":2}\n'
    ),
    "resume": (
        b'{"schema_version":1,"tag":"resume","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c2'
        b'98049b01","pd":null,"allocation":null,"writer":"reader","writer_birth":"cf8b8de2d98d617d3723be60'
        b'739af0598361d998ec4b450ac17ac92765ce3984","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c51'
        b'f60a0532f3a19becdf52e","tid":3,"tid_seq":1,"seq":1,"cursor":{"source":"1111111111111111111111111'
        b'111111111111111111111111111111111111111","seq":1,"length":1,"previous":"111111111111111111111111'
        b'1111111111111111111111111111111111111111","loss":0},"action":"before","id":"LV01","stimulus":"pr'
        b'epare-store","stimulus_nonce":"2222222222222222222222222222222222222222222222222222222222222222"'
        b',"step":"row","step_nonce":"3333333333333333333333333333333333333333333333333333333333333333","t'
        b'arget":"366e15d28f54ca0f885131fa6e4913add1c40f1c45862e9b7e2070a6e78768e1","consumption":"1111111'
        b'111111111111111111111111111111111111111111111111111111111","resume_ns":3,"result":0,"errno":0}\n'
    ),
    "result": (
        b'{"schema_version":1,"tag":"result","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c2'
        b'98049b01","pd":null,"allocation":null,"writer":"reader","writer_birth":"cf8b8de2d98d617d3723be60'
        b'739af0598361d998ec4b450ac17ac92765ce3984","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c51'
        b'f60a0532f3a19becdf52e","tid":3,"tid_seq":1,"seq":1,"cursor":{"source":"1111111111111111111111111'
        b'111111111111111111111111111111111111111","seq":1,"length":1,"previous":"111111111111111111111111'
        b'1111111111111111111111111111111111111111","loss":0},"action":"before","id":"LV01","stimulus":"pr'
        b'epare-store","stimulus_nonce":"2222222222222222222222222222222222222222222222222222222222222222"'
        b',"step":"row","step_nonce":"3333333333333333333333333333333333333333333333333333333333333333","t'
        b'arget":"1111111111111111111111111111111111111111111111111111111111111111","result":0}\n'
    ),
    "exit": (
        b'{"schema_version":1,"tag":"exit","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c298'
        b'049b01","pd":null,"allocation":null,"writer":"reader","writer_birth":"cf8b8de2d98d617d3723be6073'
        b'9af0598361d998ec4b450ac17ac92765ce3984","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c51f6'
        b'0a0532f3a19becdf52e","tid":3,"tid_seq":1,"seq":1,"cursor":{"source":"111111111111111111111111111'
        b'1111111111111111111111111111111111111","seq":1,"length":1,"previous":"11111111111111111111111111'
        b'11111111111111111111111111111111111111","loss":0},"action":"before","id":"LV01","stimulus":"prep'
        b'are-store","stimulus_nonce":"2222222222222222222222222222222222222222222222222222222222222222","'
        b'step":"row","step_nonce":"3333333333333333333333333333333333333333333333333333333333333333","tar'
        b'get":"1111111111111111111111111111111111111111111111111111111111111111","outcome":"exited","stat'
        b'us":0}\n'
    ),
    "loss": (
        b'{"schema_version":1,"tag":"loss","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c298'
        b'049b01","pd":null,"allocation":null,"writer":"holder","writer_birth":"cf9d5cdad4d2e9e397cd81c9be'
        b'b1735d93ab1199c51f60a0532f3a19becdf52e","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c51f6'
        b'0a0532f3a19becdf52e","tid":3,"tid_seq":1,"seq":1,"cursor":{"source":"111111111111111111111111111'
        b'1111111111111111111111111111111111111","seq":1,"length":1,"previous":"11111111111111111111111111'
        b'11111111111111111111111111111111111111","loss":0},"action":"before","id":"LV01","stimulus":"prep'
        b'are-store","stimulus_nonce":"2222222222222222222222222222222222222222222222222222222222222222","'
        b'target":"1111111111111111111111111111111111111111111111111111111111111111","last_covered":{"sour'
        b'ce":"2222222222222222222222222222222222222222222222222222222222222222","seq":1,"length":1,"previ'
        b'ous":"1111111111111111111111111111111111111111111111111111111111111111","loss":0},"unknown_from"'
        b':1,"detected_ns":10,"pending":null,"loss_count":1,"reason":"reader-death"}\n'
    ),
    "seal": (
        b'{"schema_version":1,"tag":"seal","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c298'
        b'049b01","pd":null,"allocation":null,"writer":"reader","writer_birth":"cf8b8de2d98d617d3723be6073'
        b'9af0598361d998ec4b450ac17ac92765ce3984","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c51f6'
        b'0a0532f3a19becdf52e","tid":3,"tid_seq":1,"seq":1,"cursor":{"source":"111111111111111111111111111'
        b'1111111111111111111111111111111111111","seq":1,"length":1,"previous":"11111111111111111111111111'
        b'11111111111111111111111111111111111111","loss":0},"action":"verify","id":"LV01","stimulus":"prep'
        b'are-store","stimulus_nonce":"2222222222222222222222222222222222222222222222222222222222222222","'
        b'receipt":"1111111111111111111111111111111111111111111111111111111111111111","prefix":"1111111111'
        b'111111111111111111111111111111111111111111111111111111"}\n'
    ),
    "bind": (
        b'{"schema_version":1,"tag":"bind","b":"2b80e324aea557f6cda7e2141445ee5d7fbd34f95a2edd1e328e91c298'
        b'049b01","pd":"1111111111111111111111111111111111111111111111111111111111111111","allocation":nul'
        b'l,"writer":"reader","writer_birth":"cf8b8de2d98d617d3723be60739af0598361d998ec4b450ac17ac92765ce'
        b'3984","subject":"cf9d5cdad4d2e9e397cd81c9beb1735d93ab1199c51f60a0532f3a19becdf52e","tid":3,"tid_'
        b'seq":1,"seq":1,"cursor":{"source":"1111111111111111111111111111111111111111111111111111111111111'
        b'111","seq":1,"length":1,"previous":"111111111111111111111111111111111111111111111111111111111111'
        b'1111","loss":0},"action":"verify","id":"LV02","stimulus":"admit-local","stimulus_nonce":"2222222'
        b'222222222222222222222222222222222222222222222222222222222","seal":"11111111111111111111111111111'
        b'11111111111111111111111111111111111","receipt":"111111111111111111111111111111111111111111111111'
        b'1111111111111111","proposal":"1111111111111111111111111111111111111111111111111111111111111111",'
        b'"acceptance":"1111111111111111111111111111111111111111111111111111111111111111","account":"synth'
        b'etic-owner","actor":"synthetic-actor","channel":"synthetic-channel","message":"synthetic-decisio'
        b'n","utc_ns":1,"registry":"1111111111111111111111111111111111111111111111111111111111111111","map'
        b'ping":"1111111111111111111111111111111111111111111111111111111111111111","predecessor":"GENESIS"'
        b',"maximum":1,"target":"1111111111111111111111111111111111111111111111111111111111111111"}\n'
    ),
    "ack": (
        b'{"schema_version":1,"campaign":"synthetic","pm":"11111111111111111111111111111111111111111111111'
        b'11111111111111111","pd":null,"index":1,"boot":"11111111-1111-1111-1111-111111111111","observer_p'
        b'id":2,"observer_start":2,"subject_pid":3,"subject_start":3,"tid":3,"edge":"cli.before","phase":"'
        b'entry","syscall":3,"fd_identity":null,"stimulus_nonce":"2222222222222222222222222222222222222222'
        b'222222222222222222222222","seq":1,"previous":"11111111111111111111111111111111111111111111111111'
        b'11111111111111","proof":"40a5540d3a145eb555b0b50d19368f2fe213a633577b7ccb420bfb2f6cf88bd7","stop'
        b'_ns":1,"deadline_ns":10}'
    ),
    "success": (
        b'{"schema_version":1,"action":"before","id":"LV01","stimulus":"prepare-store","pm":"1111111111111'
        b'111111111111111111111111111111111111111111111111111","index":1,"stimulus_nonce":"222222222222222'
        b'2222222222222222222222222222222222222222222222222","seq":1,"proof":"40a5540d3a145eb555b0b50d1936'
        b'8f2fe213a633577b7ccb420bfb2f6cf88bd7"}\n'
    ),
    "refusal": (
        b'{"schema_version":1,"status":"refused","reason":"reader_required"}\n'
    ),
}


def patched(value, path, replacement):
    """Replace one field in an independent copy, preserving its framing."""
    if not path:
        return replacement
    if type(value) is bytes:
        ending = b"\n" if value.endswith(b"\n") else b""
        return compact(patched(json.loads(value), path, replacement)) + ending
    if type(value) is tuple:
        items = list(value)
        i = int(path[0])
        items[i] = patched(items[i], path[1:], replacement)
        return tuple(items)
    result = value.copy()
    result[path[0]] = patched(value.get(path[0]), path[1:], replacement)
    return result


def synthetic_inventory():
    peer = dict(birth=birth(14), uid=1000, gid=1000)
    return {
        "launch": dict(argv_pin=label("argv"), environment_pin=label("empty environment"),
                       image=label("launcher"), terminal_fds=0, private_inputs=0),
        "reader-registration": dict(birth=birth(12), origin="controller-observed"),
        "helper-registration": dict(birth=birth(15), origin="reader-before-permit"),
        "permit": dict(parked=label("parked helper"), interrupted=label("matching stop")),
        "create": dict(helper_count=0), "restart": dict(reader_losses=0),
        "exec": dict(checkpoint_count=0),
        "select": dict(root="/synthetic/r/ipc", uid=1000, mode=0o700,
                       path="/synthetic/r/ipc/control.sock", transport="unix-seqpacket",
                       namespace="existing", action="private-control"),
        "inode": dict(dev=1, ino=11, uid=1000, mode=0o600),
        "peer": dict(**peer, connection="post-birth", passcred="enabled-before-first"),
        "message": dict(**peer, ancillary="credentials-only"),
        "teardown": dict(open_fds=0, pathname="absent"),
    }


class ProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.replay = Replay()
        cls.vectors = DIRECTORY / "vectors"

    def outcome(self, operation):
        try:
            operation()
        except p.Refusal as exc:
            return exc.reason.value
        return "accept"

    def replay_vector(self, v):
        s, event, ctx = self.replay.cuts[v["at"]]
        s = self.replay.cuts[v.get("state_at", v["at"])][0]
        if "path" in v:
            value = v["value"]
            if value == "@future":
                value = h(b"synthetic proposal\n")
            elif value == "@used":
                value = label("LV01 nonce")
            elif value == "@bytes":
                value = b"changed synthetic original\n"
            ctx = patched(ctx, v["path"].split("/"), value)
            if v.get("also_register"):
                for key in ("context", "registered_request", "registered_context"):
                    ctx = patched(ctx, [key, "stimulus_nonce"], value)
            if v.get("also_stop"):
                ctx = patched(ctx, ["registered_stop", "stop_ns"], value)
        nxt, why = p.transition(s, v.get("event", event), ctx)
        self.assertEqual(s.phase, nxt.phase)
        if why == "inspection_only":
            self.assertTrue(nxt.inspection_only)
            self.assertEqual(nxt.tip, h(ctx["originals"][0]))
            self.assertIsNone(nxt.pd)
            self.assertEqual(p.transition(nxt, event, self.replay.cuts["bind"][2]), (nxt, why))
        else:
            self.assertEqual(nxt, s)
        return why.value if why else "accept"

    def wire_vector(self, path, kind, v):
        if "wire" in v:
            raw = v["wire"].encode()
        else:
            if "base" in v:
                base = json.loads(path.with_name(v["base"] + ".json").read_bytes())["message"]
                msg = patched(base, v["path"].split("/"), v["value"])
            else:
                msg = v["message"]
            raw = compact(msg) + (b"\n" if kind in p.LINE else b"")
        return self.outcome(lambda: p.decode(kind, raw))

    def test_all_vectors_and_checksum_inventory(self):
        sums = []
        ids = set()
        wrong_versions = set()
        for path in sorted(self.vectors.glob("*/*.json")):
            name = path.relative_to(self.vectors).as_posix()
            with self.subTest(vector=name):
                data = path.read_bytes()
                sums.append(f"{h(data)}  {name}\n")
                v = json.loads(data)
                kind = path.parent.name
                if path.stem[0].isupper():
                    self.assertNotEqual(v["expect"], "accept")
                    ids.add(path.stem)
                elif path.stem.startswith("001-"):
                    self.assertEqual(v["expect"], "accept")
                if kind == "transition":
                    observed = self.replay_vector(v)
                elif kind in ("bootstrap", "facility"):
                    reference = synthetic_inventory()[v["stage"]]
                    actual = patched(reference, v["path"].split("/"), v["value"])
                    check = p.check_facility if kind == "facility" else p.check_bootstrap
                    observed = self.outcome(lambda: check(v["stage"], actual, reference))
                else:
                    observed = self.wire_vector(path, kind, v)
                self.assertEqual(observed, v["expect"])
                if path.stem.endswith("-wrong-version"):
                    wrong_versions.add(name)
                    self.assertEqual(v, dict(base="001-preparation", path="schema_version",
                                             value=2, expect="channel_frame"))
        self.assertEqual(wrong_versions, {"request/006-wrong-version.json",
                                          "genesis/002-wrong-version.json",
                                          "success/002-wrong-version.json"})
        self.assertEqual(ids, {f"{prefix}{i:02}" for prefix, n in
                               (("PD", 13), ("F", 10), ("D", 14), ("O", 10), ("A", 11), ("S", 13))
                               for i in range(1, n+1)})
        self.assertEqual("".join(sums).encode(), (self.vectors / "SHA256SUMS").read_bytes())

    def test_golden_types_and_noncanonical_wires(self):
        self.assertEqual(GOLDEN.keys(), self.replay.golden.keys())
        for kind, raw in GOLDEN.items():
            with self.subTest(kind=kind):
                obj = json.loads((self.vectors / kind / "001-preparation.json").read_bytes())["message"]
                self.assertEqual(p.encode(kind, dict(reversed(obj.items()))), raw)
                decoded = p.decode(kind, raw)
                self.assertEqual(decoded, obj)
                self.assertEqual(decoded["schema_version"], 1)
                self.assertEqual(p.encode(kind, decoded), raw)
                self.assertEqual(p.decode(kind, self.replay.golden[kind]), json.loads(self.replay.golden[kind]))
                for bad in (raw[:-1], b" " + raw, raw + b"\n", raw + b" " * 16384):
                    self.assertEqual(self.outcome(lambda: p.decode(kind, bad)), "channel_frame")
                self.assertEqual(self.outcome(lambda: p.decode(kind, raw, truncated=True)), "channel_frame")

    def test_positive_chronology_and_one_way_bind(self):
        scenario = self.replay
        self.assertEqual([scenario.cuts[k][0].phase for k in
                          ("checkpoint", "verify-store", "seal-admission", "bind", "inspect")],
                         list(p.Phase))
        self.assertEqual(scenario.state.pd, h(b"synthetic proposal\n"))
        self.assertEqual(scenario.state.used, (label("LV01 nonce"), label("LV02 nonce")))
        for at, (s, event, ctx) in scenario.cuts.items():
            with self.subTest(at=at):
                _, why = p.transition(s, event, ctx)
                self.assertIsNone(why)
        for stage, actual in synthetic_inventory().items():
            check = p.check_facility if stage in ("select", "inode", "peer", "message", "teardown") else p.check_bootstrap
            self.assertEqual(check(stage, actual, copy.deepcopy(actual)), actual)

    def test_loss_latches_at_each_release_boundary(self):
        for cut in ("consume", "resume", "result"):
            s, event, ctx = self.replay.cuts["LV01-row-before-" + cut]
            lost, why = p.transition(s, "loss", {})
            self.assertEqual(why, "inspection_only")
            self.assertEqual(lost.tip, s.tip)
            self.assertEqual(p.transition(lost, event, ctx), (lost, why))

    def test_bound_context_and_ordered_public_operands(self):
        s, event, ctx = self.replay.cuts["prepare-store"]
        for field in ("pm", "entry", "ancestors", "receipt_source", "installation_id"):
            other = patched(ctx, ["peer_b", field], label("different"))
            self.assertEqual(p.transition(s, event, other), (s, p.Reason.BINDING))
        operands = [p.operand_digest("digest", label("predecessor")), p.operand_digest("scalar", 11),
                    p.operand_digest("reference", "synthetic-reference")]
        altered = patched(ctx, ["registered_request", "operands"], operands)
        altered = patched(altered, ["request", "operands"], operands[::-1])
        self.assertEqual(p.transition(s, event, altered), (s, p.Reason.CONTEXT))
        self.assertEqual(self.outcome(lambda: p.operand_digest("scalar", False)), "channel_frame")
        for indices in ((7, 7), (True, 7), (6,)):
            s, event, ctx = self.replay.cuts["checkpoint"]
            self.assertIsNotNone(p.transition(s, event, ctx | {"indices": indices})[1])

    def test_independent_receipt_and_packet(self):
        g = self.replay.golden
        p.check_reply(g["reply"], g["request"], b"synthetic public receipt\n",
                      self.replay.b, self.replay.base["peer_b"])
        self.assertEqual(self.outcome(lambda: p.check_reply(g["reply"], g["request"], b"other",
                                                            self.replay.b, self.replay.base["peer_b"])), "packet_binding")
        for tag, cut in (("genesis", "checkpoint"), ("held", "LV01-row-before-held"),
                         ("result", "LV01-row-after-result"), ("seal", "verify-store")):
            ctx = self.replay.cuts[cut][2]
            record = ctx["originals"][0] if "originals" in ctx else ctx["record"]
            b = self.replay.b
            wire = p.public_packet(tag, record, b)
            packet = json.loads(wire)
            self.assertEqual(packet.pop("proof"), h(record))
            self.assertNotEqual(h(record), h(record[:-1]))
            self.assertEqual(p.check_packet(wire, 0, tag, record, b, packet, self.replay.base["peer_b"])["proof"], h(record))
            self.assertEqual(self.outcome(lambda: p.public_packet(tag, record[:-1], b)), "channel_frame")
            for field, value in (("seq", packet["seq"] + 1), ("index", 9)):
                self.assertEqual(self.outcome(lambda: p.check_packet(
                    wire, 0, tag, record, b, packet | {field: value}, self.replay.base["peer_b"])), "packet_binding")
            self.assertEqual(self.outcome(lambda: p.check_packet(
                g["refusal"], 2, tag, record, b, packet, self.replay.base["peer_b"])), "reader_required")

    def test_closed_reader_fields(self):
        for kind in (*p.EXTRA, "ack"):
            for field in ("credential_fd", "source_bytes", "output", "body", "auth_sha256",
                          "path", "env", "argv", "error"):
                obj = json.loads(GOLDEN[kind]) | {field: "synthetic"}
                self.assertEqual(self.outcome(lambda: p.encode(kind, obj)), "channel_frame")

    def test_pure_module(self):
        tree = ast.parse((DIRECTORY / "prep_types.py").read_bytes())
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                imports.add(node.module)
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", getattr(node.func, "attr", ""))
                self.assertNotIn(name, {"open", "socket", "subprocess", "exec", "eval", "__import__",
                                        "input", "print", "system", "popen", "read", "write"})
        self.assertEqual(imports, {"hashlib", "json", "re", "dataclasses", "enum"})

    def test_optional_lv02_arm_is_confirmation_only(self):
        s, _, ctx = self.replay.cuts["admit-local"]
        # Use the same registered row birth and source position as the next reader record.
        next_held = self.replay.cuts["LV02-row-before-held"][2]["registered_stop"]
        held = dict(next_held, action="arm", edge="prep.arm", stimulus_nonce=label("arm LV02"))
        raw = compact(held) + b"\n"
        args = ctx | dict(record=raw, registered_stop=held, now_ns=held["stop_ns"])
        confirmed, reason = p.transition(s, "confirm-arm", args)
        self.assertIsNone(reason)
        self.assertEqual(confirmed.phase, p.Phase.STORE)
        self.assertIsNone(confirmed.active)
        self.assertIsNone(confirmed.pending)
        self.assertEqual(json.loads(p.public_packet("held", raw, self.replay.b))["action"], "arm")
        self.assertIsNotNone(p.transition(confirmed, "confirm-arm", args)[1])

    def test_sealed_context_and_original_entry_bounds(self):
        s, event, ctx = self.replay.cuts["prepare-store"]
        for name, value in (("slot", True), ("seals", 7), ("role", "holder"),
                            ("caller/boot", "22222222-2222-2222-2222-222222222222")):
            other = patched(ctx, ["descriptor", *name.split("/")], value)
            self.assertIsNotNone(p.transition(s, event, other)[1])
        s, event, ctx = self.replay.cuts["checkpoint"]
        for changes in ({"entry_bounds": (0, 5)}, {"manifest": MANIFEST.rstrip()},
                        {"ticket_namespace": label("preexisting ticket")}):
            self.assertEqual(p.transition(s, event, ctx | changes), (s, p.Reason.BINDING))
        s, event, ctx = self.replay.cuts["bind"]
        changed = ctx | {"custody_birth": birth(15)}
        self.assertEqual(p.transition(s, event, changed), (s, p.Reason.BINDING))

    def test_registry_covers_each_ordinal_once(self):
        expected = {"P1", "P2"} | {
            f"{group}{i:02}" for group, count in
            (("PD", 13), ("F", 10), ("C", 12), ("D", 14), ("O", 10), ("L", 12), ("B", 10),
             ("LV01-", 5), ("LV02-", 5), ("A", 11), ("S", 13)) for i in range(1, count+1)}
        section = (DIRECTORY / "protocol.md").read_text().split("| ID | Cut / check |")[1]
        ids = [line.split("|")[1].strip() for line in section.split("## §J")[0].splitlines()
               if line.startswith("| ") and line.count("|") == 5]
        self.assertCountEqual(ids, expected)
        self.assertEqual(len(ids), 117)

    def test_surviving_writer_retains_loss_at_actual_pending_cut(self):
        s, _, ctx = self.replay.cuts["LV01-row-before-consume"]
        obj = json.loads(ctx["record"])
        for key in ("target", "challenge", "consumed_ns"):
            del obj[key]
        position = dict(s.sources)[self.replay.sources["reader"]]
        last = cursor(self.replay.sources["reader"], *position[2:])
        obj.update(tag="loss", target=s.tip, last_covered=last, unknown_from=last["length"],
                   detected_ns=s.last_ns, pending=h(s.pending), loss_count=1, reason="reader-death")
        raw = p.encode("loss", obj)
        stopped, why = p.transition(s, "loss", ctx | {"record": raw})
        self.assertEqual(why, "inspection_only")
        self.assertEqual(stopped.tip, h(raw))
        self.assertEqual(stopped.seq, s.seq + 1)
        other = p.encode("loss", obj | {"pending": None})
        self.assertEqual(p.transition(s, "loss", ctx | {"record": other})[0].tip, s.tip)

    def test_private_endpoints_and_each_credential_envelope(self):
        facts = synthetic_inventory()
        for name in ("control.sock", "reader-ack.sock"):
            endpoint = facts["select"] | {"path": "/synthetic/r/ipc/" + name}
            p.check_facility("select", endpoint, endpoint.copy())
        for peer in (birth(12), birth(13)):
            for stage in ("peer", "message"):
                expected = facts[stage] | {"birth": peer}
                p.check_facility(stage, expected, copy.deepcopy(expected))
            for ancillary in ("missing", "credentials-and-rights"):
                changed = expected | {"ancillary": ancillary}
                self.assertEqual(self.outcome(lambda: p.check_facility("message", changed, expected)),
                                 "channel_frame")
