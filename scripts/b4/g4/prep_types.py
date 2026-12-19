"""G4 preparation protocol v1. All evidence inputs are caller-retained public data."""

import hashlib
import json
import re
from dataclasses import dataclass, replace
from enum import StrEnum


class Reason(StrEnum):
    FRAME = "channel_frame"
    BINDING = "packet_binding"
    CONTEXT = "bound_context_required"
    PD = "packet_required"
    COVERAGE = "reader_coverage_required"
    READER = "reader_required"
    DECISION = "owner_acceptance_required"
    DEADLINE = "deadline"
    INSPECTION = "inspection_only"
    OWNER = "owner_decision_required"
    REPLAY = "replay_proof_required"
    DIRECTORY = "provider_directory_required"
    ACCOUNTING = "accounting_witness_required"
    PREFLIGHT = "preflight_required"


GATES = tuple(r.value for r in Reason if r not in (Reason.FRAME, Reason.PD))


class Refusal(ValueError):
    """A closed local diagnostic. Only GATES crosses the service reply ABI."""

    def __init__(self, reason):
        self.reason = Reason(reason)
        super().__init__(self.reason.value)


def _need(condition, reason=Reason.FRAME):
    if not condition:
        raise Refusal(reason)


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


EMPTY = _sha(b"")
U32 = 2**32 - 1
U64 = 2**64 - 1
CONTROL_CAP = 4096
FRAME_CAP = 16384
ROWS = {"LV01": "prepare-store", "LV02": "admit-local"}
ACTIONS = ("arm", "before", "after", "verify")
EDGES = ("prep.arm", "tree.birth", "tree.exec", "tree.exit", "custody.view",
         "cli.before", "cli.after", "campaign.bind")
STEPS = {"LV01": ("bootstrap", "login", "scope", "configure", "credential", "query"),
         "LV02": ("intake", "approve-pack", "select-pack", "task", "init", "index-pack",
                  "checkout", "fsck", "ls-tree", "version", "verify-pack", "rev-parse", "status")}


def _number(value, low=0, high=U64):
    _need(type(value) is int and low <= value <= high)
    return value


def _text(value, pattern):
    _need(type(value) is str and re.fullmatch(pattern, value, re.ASCII)
          and value != "null" and set(value.replace("-", "")) != {"0"})
    return value


def _digest(value):
    return _text(value, "[0-9a-f]{64}")


def _id(value):
    return _text(value, "[A-Za-z0-9._-]{1,128}")


def _path(value):
    _need(type(value) is str and value.startswith("/") and len(value.encode("utf8")) <= 1024
          and all(p not in ("", ".", "..") for p in value[1:].split("/"))
          and all(ord(c) >= 32 and ord(c) != 127 for c in value))
    return value


def _choice(*values):
    def check(value):
        _need(type(value) is str and value in values)
        return value
    return check


def _null(value):
    _need(value is None, Reason.BINDING)
    return None


def _keys(value, names):
    _need(type(value) is dict and value.keys() == set(names))


def _object(schema, value):
    _keys(value, schema)
    return {key: check(value[key]) for key, check in schema.items()}


def _compact(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=False, ensure_ascii=False,
                      allow_nan=False).encode("utf8")


def _pairs(items):
    result = {}
    for key, value in items:
        _need(key not in result)
        result[key] = value
    return result


def _wire_int(value):
    _need(len(value) <= 21)
    return int(value)


def _invalid(_):
    raise Refusal(Reason.FRAME)


def _positive(value):
    return _number(value, 1)


def _pid(value):
    return _number(value, 1, 2**31 - 1)


def _boot(value):
    return _text(value, "[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


def _birth(value):
    return _object(dict(boot=_boot, pidns=_positive, tgid=_pid, tid=_pid, start=_positive,
                        handle=_digest, image=_digest), value)


def _cursor(value):
    c = _object(dict(source=_digest, seq=_number, length=_number, previous=_digest,
                     loss=_number), value)
    if c["seq"] == 0:
        _need(c["length"] == c["loss"] == 0 and c["previous"] == EMPTY, Reason.COVERAGE)
    else:
        _need(c["length"] > 0 and c["previous"] != EMPTY, Reason.COVERAGE)
    return c


def _file(value):
    return _object(dict(dev=_number, ino=_positive, mount=_positive, uid=_number,
                        mode=lambda n: _number(n, 0, 0o7777), nlink=lambda n: _number(n, 1, 1),
                        ancestors=_digest), value)


def _bind_address(value):
    _text(value, r"127\.0\.0\.1:[1-9][0-9]{0,4}")
    port = int(value.split(":")[1])
    _need(port <= 65535 and port != 17723, Reason.BINDING)
    return value


V = dict(schema_version=lambda n: _number(n, 1, 1))
INDEX = lambda n: _number(n, 0, U32)
B_SCHEMA = dict(V, campaign=_id, pm=_digest, manifest_identity=_file,
                manifest_version=lambda n: _number(n, 1, 1), index=INDEX, entry=_digest,
                root=_path, ancestors=_digest, boot=_boot, controller=_birth, reader=_birth,
                holder=_birth, cursor=_cursor, db=_path, installation_id=_id, database_id=_id,
                bind=_bind_address, receipt_issuer=_id, receipt_source=_id, a_e=_path,
                pd=_null, allocation=_null)


def _binding(value):
    b = _object(B_SCHEMA, value)
    births = [b[k] for k in ("controller", "reader", "holder")]
    _need(all(x["boot"] == b["boot"] and x["tid"] == x["tgid"] for x in births)
          and len({(x["pidns"], x["tgid"]) for x in births}) == 3
          and len({x["handle"] for x in births}) == 3, Reason.BINDING)
    _need(b["cursor"]["seq"] == 0, Reason.COVERAGE)
    suffix = "/allocations/" + str(b["index"])
    evidence = b["a_e"][:-len(suffix)]
    _need(b["db"] == b["root"] + "/product.sqlite" and b["a_e"].endswith(suffix)
          and evidence and evidence != b["root"] and not evidence.startswith(b["root"] + "/")
          and not b["root"].startswith(evidence + "/"), Reason.BINDING)
    return b


def _operands(value):
    _need(type(value) is list and 1 <= len(value) <= 32)
    return [_digest(item) for item in value]


def operand_digest(kind, value):
    """§C. Resolve a public predecessor to its ordered P:71 wire digest."""
    if kind == "digest":
        return _digest(value)
    if kind == "scalar":
        _number(value)
    elif kind == "reference":
        _id(value)
    else:
        raise Refusal(Reason.FRAME)
    return _sha(_compact([kind, value]))


ROUTE = dict(campaign=_id, pd=_null, pm=_digest, index=INDEX, root=_path,
             nonce=_digest, stimulus_nonce=_digest)
REQUEST = dict(V, action=_choice(*ROWS.values()), **ROUTE, operands=_operands)
CONTEXT = dict(V, **ROUTE, socket=_path, service_pid=_pid, service_start=_positive,
               allocation=_null, b=_digest)


def _request(value):
    _keys(value, REQUEST)
    _need(type(value["action"]) is str)
    if value["action"] not in ROWS.values() and value["pd"] is None:
        raise Refusal(Reason.PD)
    request = _object(REQUEST, value)
    _need(request["nonce"] != request["stimulus_nonce"], Reason.BINDING)
    return request


def _reply(value):
    _need(type(value) is dict)
    ok = type(value.get("status")) is str and value["status"] == "ok"
    return _object(dict(V, action=_choice(*ROWS.values()), stimulus_nonce=_digest,
                        status=_choice("ok", "refused"), reason=_null if ok else _choice(*GATES),
                        proof=_digest if ok else _null), value)


def _fd(value):
    if value is None:
        return None
    _need(type(value) is dict)
    if "dev" in value:
        return _object(dict(dev=_number, ino=_positive), value)
    return _object(dict(netns=_positive, cookie=_positive), value)


def _metadata(value):
    if value is None:
        return None
    return _object(dict(type=_choice("regular", "directory", "pipe", "socket", "memfd", "pidfd"),
                        dev=_number, ino=_positive, mount=_positive, mode=lambda n: _number(n, 0, 0o7777),
                        uid=_number, nlink=_number, flags=_number, lease=_choice("none", "read"),
                        seals=lambda n: _number(n, 0, 15)), value)


def _syscall(value):
    return None if value is None else _number(value, 0, 2**31 - 1)


STOP = dict(edge=_choice(*EDGES), phase=_choice("entry", "exit", "birth", "user-return"),
            syscall=_syscall, fd_identity=_fd)
TIMES = dict(stop_ns=_number, deadline_ns=_positive)
ACK = dict(V, campaign=_id, pm=_digest, pd=_null, index=INDEX, boot=_boot, observer_pid=_pid,
           observer_start=_positive, subject_pid=_pid, subject_start=_positive, tid=_pid,
           **STOP, stimulus_nonce=_digest, seq=_positive, previous=_digest, proof=_digest, **TIMES)

ROW = dict(action=_choice(*ACTIONS), id=_choice(*ROWS), stimulus=_choice(*ROWS.values()))
COMMON = dict(V, tag=None, b=_digest, pd=_null, allocation=_null, writer=None,
              writer_birth=_digest, subject=_digest, tid=_pid, tid_seq=_positive,
              seq=_positive, cursor=_cursor, **ROW, stimulus_nonce=_digest)
STEP = dict(step=_choice("row", *STEPS["LV01"], *STEPS["LV02"]), step_nonce=_digest)
DECISION = dict(seal=_digest, receipt=_digest, proposal=_digest, acceptance=_digest,
                account=_id, actor=_id, channel=_id, message=_id, utc_ns=_positive,
                registry=_digest, mapping=_digest, predecessor=lambda x: x if
                type(x) is str and x == "GENESIS" else _digest(x), maximum=_positive)
EXTRA = {
    "genesis": dict(edge=_choice("prep.arm")),
    "held": dict(**STEP, **STOP, **TIMES, challenge=_digest,
                 fd_slot=lambda n: None if n is None else _number(n, 0, 2**31-1), metadata=_metadata),
    "consume": dict(target=_digest, challenge=_digest, consumed_ns=_positive),
    "resume": dict(**STEP, target=_digest, consumption=_digest, resume_ns=_positive,
                   result=lambda n: _number(n, -1, 0), errno=lambda n: _number(n, 0, 4095)),
    "result": dict(**STEP, target=_digest, result=lambda n: _number(n, -2**63, 2**63-1)),
    "exit": dict(**STEP, target=_digest, outcome=_choice("exited", "signaled"), status=_number),
    "loss": dict(target=_digest, last_covered=_cursor, unknown_from=_number, detected_ns=_number,
                 pending=lambda x: None if x is None else _digest(x), loss_count=_positive,
                 reason=_choice("reader-death", "holder-death",
                 "lease-break", "tracer-loss", "cursor-gap", "ack-loss")),
    "seal": dict(receipt=_digest, prefix=_digest),
    "bind": dict(**DECISION, target=_digest),
}
WRITERS = {t: ("reader",) for t in EXTRA}
WRITERS.update(consume=("holder",), loss=("reader", "holder", "controller"),
               bind=("reader", "custody"))


def _row_check(v):
    _need(ROWS[v["id"]] == v["stimulus"], Reason.BINDING)


def _stop_check(v):
    _need(v["stop_ns"] < v["deadline_ns"], Reason.DEADLINE)
    _need((v["syscall"] is not None) == (v["phase"] in ("entry", "exit")))


def _record(tag, value):
    schema = dict(COMMON, tag=_choice(tag), writer=_choice(*WRITERS[tag]))
    if tag == "bind":
        schema["pd"] = _digest
    v = _object(schema | EXTRA[tag], value)
    _row_check(v)
    if "step" in v:
        _need(v["step"] == "row" or v["step"] in STEPS[v["id"]], Reason.BINDING)
    if tag == "held":
        _stop_check(v)
        _need((v["fd_slot"] is None) == (v["metadata"] is None))
        if v["metadata"] is not None:
            _need(v["fd_identity"] == {k: v["metadata"][k] for k in ("dev", "ino")})
        if v["action"] == "arm":
            _need(v["id"] == "LV02" and v["step"] == "row" and v["edge"] == "prep.arm")
        _need(v["edge"] != "campaign.bind", Reason.BINDING)
    if tag == "genesis":
        _need(v["id"] == "LV01" and v["action"] == "arm" and v["cursor"]["seq"] == 0
              and v["seq"] == v["tid_seq"] == 1)
    if tag == "resume":
        _need((v["result"] == 0) == (v["errno"] == 0))
    if tag == "exit":
        _number(v["status"], int(v["outcome"] == "signaled"),
                64 if v["outcome"] == "signaled" else 255)
    if tag == "loss":
        _need(v["unknown_from"] == v["last_covered"]["length"]
              and v["loss_count"] == v["last_covered"]["loss"] + 1)
        _need((v["reason"], v["writer"]) not in (("reader-death", "reader"),
                                                 ("holder-death", "holder")))
    if tag == "seal":
        _need(v["action"] == "verify" and v["prefix"] == v["cursor"]["previous"])
    if tag == "bind":
        _need(v["pd"] == v["proposal"] and v["id"] == "LV02" and v["action"] == "verify")
    return v


SUCCESS = dict(V, **ROW, pm=_digest, index=INDEX, stimulus_nonce=_digest, seq=_positive,
               proof=_digest)
REFUSED = dict(V, status=_choice("refused"), reason=_choice(*(r.value for r in Reason)))
LINE = frozenset((*EXTRA, "binding", "success", "refusal"))


def _checked(kind, value):
    if kind in EXTRA:
        return _record(kind, value)
    if kind == "binding":
        return _binding(value)
    if kind == "request":
        return _request(value)
    if kind == "reply":
        return _reply(value)
    if kind == "context":
        ctx = _object(CONTEXT, value)
        _need(ctx["socket"].startswith(ctx["root"] + "/") and ctx["socket"].endswith("/control.sock")
              and len(ctx["socket"].encode("utf8")) < 108, Reason.CONTEXT)
        return ctx
    if kind == "ack":
        v = _object(ACK, value)
        _stop_check(v)
        _need(v["edge"] != "campaign.bind", Reason.BINDING)
        return v
    if kind == "success":
        v = _object(SUCCESS, value)
        _row_check(v)
        return v
    if kind == "refusal":
        return _object(REFUSED, value)
    raise Refusal(Reason.FRAME)


def _cap(kind):
    return FRAME_CAP if kind in EXTRA or kind == "binding" else CONTROL_CAP


def encode(kind, value):
    """§§B–F. Validate an object and emit its unique bytes in schema order."""
    try:
        raw = _compact(_checked(kind, value)) + (b"\n" if kind in LINE else b"")
    except UnicodeError:
        raise Refusal(Reason.FRAME) from None
    _need(len(raw) <= _cap(kind))
    return raw


def decode(kind, raw, *, truncated=False):
    """§§B–F. Accept one complete bounded canonical frame of the designated type."""
    _need(truncated is False and type(raw) is bytes and 0 < len(raw) <= _cap(kind))
    try:
        value = json.loads(raw.decode("utf8"), object_pairs_hook=_pairs, parse_int=_wire_int,
                           parse_float=_invalid, parse_constant=_invalid)
        _need(encode(kind, value) == raw)
    except Refusal:
        raise
    except (ValueError, RecursionError, UnicodeError):
        raise Refusal(Reason.FRAME) from None
    return value


def match_binding(local, remote):
    """§B. Compare both independently resolved B originals, returning their byte reference."""
    left = encode("binding", local)
    _need(left == encode("binding", remote), Reason.BINDING)
    return _sha(left)


def check_registration(request, context, local_b, peer_b, registered_request, registered_context):
    """§C. Match both complete B resolutions, fd 6 routing and the independent registration."""
    b = match_binding(local_b, peer_b)
    req = decode("request", request)
    ctx = decode("context", context)
    _need(request == encode("request", registered_request)
          and context == encode("context", registered_context), Reason.CONTEXT)
    _need(ctx["b"] == b and all(req[k] == ctx[k] for k in ROUTE)
          and all(req[k] == local_b[k] for k in ("campaign", "pm", "pd", "index", "root")),
          Reason.BINDING)
    return req


def check_context(raw, binding, independent, descriptor, registration):
    """§C. Compare the fd 6 installation and independently registered role, route and births."""
    ctx = decode("context", raw)
    ref = match_binding(binding, independent)
    schema = dict(slot=lambda n: _number(n, 6, 6), seals=lambda n: _number(n, 15, 15),
                  role=_choice("thin-client"), caller=_birth, service=_birth,
                  phase=_choice("checkpointed", "LV01 verified"), action=_choice(*ROWS.values()),
                  operands=_operands, socket=_path, b=_digest)
    actual = _object(schema, descriptor)
    _need(actual == _object(schema, registration) and actual["b"] == ctx["b"] == ref,
          Reason.CONTEXT)
    _need(all(ctx[k] == binding[k] for k in ("campaign", "pm", "pd", "index", "root")), Reason.CONTEXT)
    service, caller = actual["service"], actual["caller"]
    _need(service["boot"] == caller["boot"] == binding["boot"]
          and (service["pidns"], service["tgid"]) != (caller["pidns"], caller["tgid"])
          and (service["tgid"], service["start"]) == (ctx["service_pid"], ctx["service_start"])
          and ctx["socket"] == actual["socket"]
          and ctx["socket"].startswith(binding["root"] + "/")
          and ctx["socket"].endswith("/control.sock")
          and (actual["action"] == "prepare-store") == (actual["phase"] == "checkpointed"),
          Reason.CONTEXT)
    return actual


def check_reply(raw, request, receipt, local_b, peer_b):
    """§C. Validate the correlated reply against independently retained public receipt bytes."""
    match_binding(local_b, peer_b)
    r = decode("reply", raw)
    q = decode("request", request)
    _need(all(q[k] == local_b[k] for k in ("campaign", "pm", "index", "root", "pd")),
          Reason.BINDING)
    _need(all(r[k] == q[k] for k in ("action", "stimulus_nonce")), Reason.BINDING)
    if r["status"] == "refused":
        raise Refusal(r["reason"])
    _need(type(receipt) is bytes and 0 < len(receipt) <= 1048576, Reason.COVERAGE)
    _need(r["proof"] == _sha(receipt), Reason.BINDING)
    return r


def check_ack(raw, held_raw, binding, subject, expected):
    """§E. Resolve the ACK to the independent held record, live birth and expected tuple."""
    held = decode("held", held_raw)
    b = _binding(binding)
    birth = _birth(subject)
    ack = decode("ack", raw)
    _need(held["b"] == _sha(encode("binding", b)) and birth["boot"] == b["boot"]
          and held["writer_birth"] == _sha(_compact(b["reader"]))
          and held["subject"] == _sha(_compact(birth)) and held["tid"] == birth["tid"],
          Reason.BINDING)
    actual = dict(schema_version=1, **{k: b[k] for k in ("campaign", "pm", "pd", "index", "boot")},
                  observer_pid=b["reader"]["tgid"], observer_start=b["reader"]["start"],
                  subject_pid=birth["tgid"], subject_start=birth["start"], tid=birth["tid"],
                  **{k: held[k] for k in (*STOP, "stimulus_nonce", "seq", *TIMES)},
                  previous=held["cursor"]["previous"], proof=_sha(held_raw))
    _need(raw == encode("ack", actual) and held_raw == encode("held", expected), Reason.BINDING)
    return ack


def public_packet(kind, record, binding):
    """§F. Encode success from the exact LF-terminated independent reader record and B."""
    tags = {"arm": ("genesis", "held"), "before": ("held",), "after": ("result",),
            "verify": ("seal",)}
    b = _binding(binding)
    _need(kind in EXTRA)
    r = decode(kind, record)
    _need(kind in tags[r["action"]] and r["writer"] == "reader"
          and r["writer_birth"] == _sha(_compact(b["reader"]))
          and r["b"] == _sha(encode("binding", b)), Reason.BINDING)
    if kind in ("held", "result"):
        _need(r["step"] == "row", Reason.BINDING)
    return encode("success", dict(schema_version=1, **{k: r[k] for k in ROW},
                  pm=b["pm"], index=b["index"], stimulus_nonce=r["stimulus_nonce"],
                  seq=r["seq"], proof=_sha(record)))


def check_packet(raw, status, kind, record, binding, expected, peer_b):
    """§F. Compare exit, fresh registered public fields and proof resolved in the reader journal."""
    _number(status, 0, 255)
    if status == 2:
        raise Refusal(decode("refusal", raw)["reason"])
    _need(status == 0)
    match_binding(binding, peer_b)
    p = decode("success", raw)
    _keys(expected, set(SUCCESS) - {"proof"})
    _need(raw == encode("success", dict(expected, proof=p["proof"]))
          and raw == public_packet(kind, record, binding), Reason.BINDING)
    return p


class Phase(StrEnum):
    CLEAN = "clean"
    CHECKPOINT = "checkpointed"
    STORE = "LV01 verified"
    SEALED = "LV02 sealed"
    BOUND = "acceptance bound"


ARROWS = {
    "checkpoint": (Phase.CLEAN, Phase.CHECKPOINT, "genesis", "consume"),
    "verify-store": (Phase.CHECKPOINT, Phase.STORE, "seal", "consume"),
    "seal-admission": (Phase.STORE, Phase.SEALED, "seal", "consume"),
    "campaign.bind": (Phase.SEALED, Phase.BOUND, "bind", "bind"),
}


@dataclass(frozen=True)
class State:
    """§D. Private replay accumulator over independent originals, never a wire credential."""
    phase: Phase = Phase.CLEAN
    inspection_only: bool = False
    binding: str | None = None
    indices: tuple = ()
    service: str | None = None
    campaign_nonce: str | None = None
    tip: str = EMPTY
    seq: int = 0
    # Each source owns one writer/birth and its own length, sequence, hash and loss.
    sources: tuple = ()
    tids: tuple = ()
    last_ns: int = 0
    used: tuple = ()
    active: str | None = None
    completed: tuple = ()
    pending: bytes | None = None
    row_subject: str | None = None
    consumption: str | None = None
    consumed_ns: int = 0
    awaiting_exit: tuple = ()
    tombstones: tuple = ()
    resumed: str | None = None
    seal: str | None = None
    receipt: str | None = None
    pd: str | None = None


def _ingest(s, kind, raw, b, ctx):
    r = decode(kind, raw)
    writer = r["writer"]
    birth = _birth(ctx["custody_birth"]) if writer == "custody" else b[writer]
    if writer == "custody":
        _need(_sha(_compact(birth)) == s.service, Reason.BINDING)
        _need(all((birth["pidns"], birth["tgid"]) != (b[k]["pidns"], b[k]["tgid"])
                  for k in ("reader", "controller", "holder")), Reason.BINDING)
    _need(birth["boot"] == b["boot"] and r["writer_birth"] == _sha(_compact(birth))
          and r["b"] == s.binding, Reason.BINDING)
    _need(r["seq"] == s.seq + 1, Reason.COVERAGE)
    c = r["cursor"]
    sources = dict(s.sources)
    source = c["source"]
    # Registrations include independent source identity for each writer.
    _need(source == _digest(ctx["sources"][writer]), Reason.COVERAGE)
    first = (writer, r["writer_birth"], 0, 0, EMPTY, 0)
    position = (writer, r["writer_birth"], c["seq"], c["length"], c["previous"], c["loss"])
    _need(sources.get(source, first) == position and (c["seq"] or
          all(old[0] != writer for old in sources.values())), Reason.COVERAGE)
    if writer == "reader":
        _need(source == b["cursor"]["source"], Reason.COVERAGE)
    subjects = dict(s.tids)
    key = writer, r["subject"], r["tid"]
    registered = _birth(ctx["births"][r["subject"]])
    _need(registered["boot"] == b["boot"] and registered["tid"] == r["tid"]
          and r["subject"] == _sha(_compact(registered)), Reason.BINDING)
    _need(r["tid_seq"] == subjects.get(key, 0) + 1, Reason.COVERAGE)
    subjects[key] = r["tid_seq"]
    proof = _sha(raw)
    sources[source] = (writer, r["writer_birth"], c["seq"] + 1, c["length"] + len(raw),
                       proof, c["loss"])
    return replace(s, tip=proof, seq=r["seq"], sources=tuple(sources.items()),
                   tids=tuple(subjects.items())), r


def _consume(record, target, challenge, start, deadline):
    _need(record["target"] == target and record["challenge"] == challenge, Reason.BINDING)
    _need(start <= record["consumed_ns"] < deadline, Reason.DEADLINE)


def _same_row(a, b):
    return all(a[k] == b[k] for k in ("id", "stimulus", "stimulus_nonce", "subject", "tid"))


def _decision(record, originals, b, s):
    # Original-channel facts are supplied by a separately trusted verifier for each principal.
    _keys(originals, ("seal", "receipt", "proposal", "acceptance", "affirmative", "expected", "mapping_rows"))
    for k in ("seal", "receipt", "proposal", "acceptance"):
        raw = originals[k]
        _need(type(raw) is bytes and raw and _sha(raw) == record[k], Reason.DECISION)
    _need(record["seal"] == s.seal and record["receipt"] == s.receipt, Reason.DECISION)
    auth = originals["affirmative"]
    fields = ("account", "actor", "channel", "message", "utc_ns", "proposal")
    _need(type(auth) is dict and auth.keys() == set(fields), Reason.DECISION)
    for k in fields:
        _need(DECISION[k](auth[k]) == record[k], Reason.DECISION)
    rows = originals["mapping_rows"]
    _need(type(rows) is list and len(rows) == len(s.indices), Reason.DECISION)
    mapping_schema = dict(index=INDEX, status=_choice("eligible", "withdrawn"), operands=_digest)
    projection = [_object(mapping_schema, row) for row in rows]
    _need(tuple(row["index"] for row in projection) == s.indices
          and _sha(_compact(projection)) == record["mapping"], Reason.DECISION)
    selected = next(row for row in projection if row["index"] == b["index"])
    _need(selected["status"] == "eligible", Reason.DECISION)
    expected = originals["expected"]
    schema = dict(campaign=_id, pm=_digest, **DECISION)
    projection = _object(schema, expected)
    _need(projection["campaign"] == b["campaign"] and projection["pm"] == b["pm"]
          and all(projection[k] == record[k] for k in DECISION), Reason.DECISION)


def _pair(s, event, ctx, b):
    initial, final, first, second = ARROWS[event]
    _need(s.phase == initial, Reason.BINDING)
    _need(s.pending is None and not s.awaiting_exit, Reason.COVERAGE)
    raws = ctx["originals"]
    _need(type(raws) is tuple and len(raws) == 2, Reason.COVERAGE)
    before = s
    s, a = _ingest(s, first, raws[0], b, ctx)
    if event == "campaign.bind":
        _need(a["writer"] == "reader" and a["target"] == before.tip, Reason.BINDING)
        if raws[1] is None:
            # Preserve even the unmatched durable append and prohibit completion on retry.
            return replace(s, inspection_only=True), Reason.INSPECTION
        _decision(a, ctx["reader_originals"], b, s)
    elif event == "checkpoint":
        _need(a["cursor"] == b["cursor"] and a["subject"] == _sha(_compact(b["holder"])),
              Reason.BINDING)
    else:
        row = "LV01" if event == "verify-store" else "LV02"
        _need(a["id"] == row and a["stimulus_nonce"] == s.active
              and a["subject"] == s.row_subject and "after" in s.completed and all(k in s.completed for k in STEPS[row]),
              Reason.COVERAGE)
        receipt = ctx["receipt"]
        _need(type(receipt) is bytes and receipt and _sha(receipt) == a["receipt"], Reason.BINDING)
    s, z = _ingest(s, second, raws[1], b, ctx)
    _need(_same_row(a, z) and z["action"] == a["action"] and z["target"] == _sha(raws[0]),
          Reason.BINDING)
    if event == "campaign.bind":
        _need(z["writer"] == "custody" and all(a[k] == z[k] for k in DECISION), Reason.DECISION)
        _decision(z, ctx["custody_originals"], b, s)
        _need(type(ctx["reader_reopen"]) is bytes and type(ctx["custody_reopen"]) is bytes
              and ctx["reader_reopen"] == raws[1] and ctx["custody_reopen"] == raws[0],
              Reason.DECISION)
        return replace(s, phase=final, pd=a["pd"]), None
    _need(_number(ctx["start_ns"]) >= s.last_ns, Reason.COVERAGE)
    _consume(z, _sha(raws[0]), _digest(ctx["challenge"]), _number(ctx["start_ns"]),
             _positive(ctx["deadline_ns"]))
    return replace(s, phase=final, active=None, completed=(), row_subject=None, last_ns=z["consumed_ns"],
                   seal=_sha(raws[0]) if event == "seal-admission" else s.seal,
                   receipt=a.get("receipt", s.receipt)), None


def _at_stop(s, event, ctx, b):
    _need(s.active is not None, Reason.BINDING)
    raw = ctx["record"]
    if event == "resume":
        _need(s.consumption is not None, Reason.COVERAGE)
    if event == "held":
        _need(s.pending is None, Reason.COVERAGE)
    if event == "consume":
        _need(s.consumption is None, Reason.BINDING)
    advanced, r = _ingest(s, event, raw, b, ctx)
    row = "LV01" if s.phase == Phase.CHECKPOINT else "LV02"
    _need(r["id"] == row and r["stimulus_nonce"] == s.active, Reason.BINDING)
    if event == "exit":
        pending = dict(s.awaiting_exit)
        prior = decode("result", ctx["result_original"])
        _need(r["target"] == pending.get(r["subject"]) == _sha(ctx["result_original"])
              and _same_row(r, prior) and all(r[k] == prior[k] for k in ("action", *STEP)),
              Reason.COVERAGE)
        _need(s.pending is None or decode("held", s.pending)["subject"] != r["subject"],
              Reason.COVERAGE)
        del pending[r["subject"]]
        owner = _digest(ctx["step_owner"])
        _need(owner in ctx["births"], Reason.BINDING)
        completed = (*s.completed, r["step"]) if r["subject"] == owner else s.completed
        return replace(advanced, awaiting_exit=tuple(pending.items()), completed=completed,
                       tombstones=(*s.tombstones, r["subject"]),
                       inspection_only=r["outcome"] != "exited" or r["status"] != 0)
    if event == "held":
        _need(r["subject"] not in s.tombstones, Reason.COVERAGE)
        _need("after" not in s.completed, Reason.COVERAGE)
        _need(raw == encode("held", ctx["registered_stop"]), Reason.BINDING)
        _need(s.last_ns <= r["stop_ns"] <= _number(ctx["now_ns"]), Reason.COVERAGE)
        _need(ctx["now_ns"] < r["deadline_ns"], Reason.DEADLINE)
        _need(r["action"] != "arm", Reason.BINDING)
        if r["step"] == "row":
            _need(r["action"] in ("before", "after")
                  and (r["action"] == "before") == (not s.completed), Reason.BINDING)
            if r["action"] == "after":
                _need(not s.awaiting_exit and set(STEPS[row]).issubset(s.completed), Reason.COVERAGE)
        else:
            _need("before" in s.completed and r["step"] not in s.completed, Reason.BINDING)
            # The F and Git subsequences are independently ordered. Their interleaving is pinned.
            steps = STEPS[row]
            order = steps if row == "LV01" else (steps[:4] if r["step"] in steps[:4] else steps[4:9])
            if r["step"] in order:
                _need(set(order[:order.index(r["step"])]).issubset(s.completed), Reason.BINDING)
        if r["step"] == "row" and s.row_subject is not None:
            _need(r["subject"] == s.row_subject, Reason.BINDING)
        subject = r["subject"] if r["step"] == "row" else s.row_subject
        return replace(advanced, pending=raw, last_ns=r["stop_ns"], row_subject=subject)
    _need(s.pending is not None, Reason.COVERAGE)
    held = decode("held", s.pending)
    _need(_same_row(r, held) and r["action"] == held["action"], Reason.BINDING)
    if event == "consume":
        check_ack(ctx["ack"], s.pending, b, ctx["births"][r["subject"]], ctx["registered_stop"])
        _consume(r, _sha(s.pending), held["challenge"], held["stop_ns"], held["deadline_ns"])
        _need(r["consumed_ns"] <= _number(ctx["now_ns"]) < held["deadline_ns"], Reason.DEADLINE)
        return replace(advanced, consumption=advanced.tip, consumed_ns=r["consumed_ns"],
                       last_ns=r["consumed_ns"])
    _need(r["step"] == held["step"] and r["step_nonce"] == held["step_nonce"], Reason.BINDING)
    if event == "resume":
        _need(s.consumption is not None and s.resumed is None, Reason.COVERAGE)
        _need(r["target"] == _sha(s.pending) and r["consumption"] == s.consumption, Reason.BINDING)
        _need(s.consumed_ns <= r["resume_ns"] <= _number(ctx["now_ns"]) < held["deadline_ns"],
              Reason.DEADLINE)
        return replace(advanced, resumed=advanced.tip, last_ns=r["resume_ns"],
                       inspection_only=r["result"] != 0)
    _need(s.resumed is not None and r["target"] == s.resumed, Reason.COVERAGE)
    advanced = replace(advanced, pending=None, consumption=None, consumed_ns=0, resumed=None)
    if held["step"] == "row":
        return replace(advanced, completed=(*s.completed, held["action"]))
    # Another TID may stop before this subject exits. Keep each independent result link.
    pending = dict(s.awaiting_exit)
    pending[r["subject"]] = advanced.tip
    return replace(advanced, awaiting_exit=tuple(pending.items()))


def transition(state, event, context):
    """§D. Replay a trusted evidence cut, returning its immutable successor and closed refusal."""
    try:
        _need(type(state) is State and type(event) is str and type(context) is dict)
        if state.inspection_only:
            return state, Reason.INSPECTION
        if event == "loss":
            # Veto is unconditional. A survivor may additionally supply its own complete original.
            stopped = replace(state, inspection_only=True)
            if "record" in context and state.pd is None:
                try:
                    b = context["local_b"]
                    _need(match_binding(b, context["peer_b"]) == state.binding, Reason.BINDING)
                    saved, loss = _ingest(stopped, "loss", context["record"], b, context)
                    last = loss["last_covered"]
                    pos = dict(state.sources).get(last["source"])
                    _need(pos is not None and pos[2:] == tuple(last[k] for k in
                          ("seq", "length", "previous", "loss")), Reason.COVERAGE)
                    _need(loss["target"] == state.tip and loss["detected_ns"] >= state.last_ns
                          and loss["pending"] == (_sha(state.pending) if state.pending else None),
                          Reason.COVERAGE)
                    stopped = saved
                except (Refusal, KeyError, TypeError, UnicodeError):
                    pass  # Keep the last validated prefix even when the loss record is unusable.
            return stopped, Reason.INSPECTION
        b = context["local_b"]
        ref = match_binding(b, context["peer_b"])
        if state.phase == Phase.CLEAN:
            _need(event == "checkpoint", Reason.BINDING)
        if event == "checkpoint":
            _need(state.phase == Phase.CLEAN, Reason.BINDING)
            indices = context["indices"]
            _need(type(indices) is tuple and all(INDEX(i) == i for i in indices)
                  and len(indices) == len(set(indices)) and b["index"] in indices, Reason.BINDING)
            manifest = context["manifest"]
            _need(type(manifest) is bytes and _sha(manifest) == b["pm"], Reason.BINDING)
            # Offsets and enumerated indices come from the independent full PM parser.
            bounds = context["entry_bounds"]
            _need(type(bounds) is tuple and len(bounds) == 2)
            lo, hi = bounds
            _number(lo, 0, len(manifest))
            _number(hi, lo + 1, len(manifest))
            _need(_sha(manifest[lo:hi]) == b["entry"], Reason.BINDING)
            _need(_digest(context["ticket_namespace"]) == EMPTY, Reason.BINDING)
            return _pair(replace(state, binding=ref, indices=tuple(sorted(indices))), event, context, b)
        _need(state.binding == ref, Reason.BINDING)
        if event in ARROWS:
            return _pair(state, event, context, b)
        if event == "confirm-arm":
            _need(state.phase == Phase.STORE and state.active is None, Reason.BINDING)
            raw = context["record"]
            advanced, held = _ingest(state, "held", raw, b, context)
            _need(held["action"] == "arm" and held["stimulus_nonce"] not in state.used
                  and raw == encode("held", context["registered_stop"]), Reason.BINDING)
            _need(held["stop_ns"] <= _number(context["now_ns"]) < held["deadline_ns"],
                  Reason.DEADLINE)
            return replace(advanced, used=(*state.used, held["stimulus_nonce"])), None
        if event == "inspect-bound":
            _need(state.phase == Phase.BOUND and _digest(context["pd"]) == state.pd
                  and _digest(context["ticket_namespace"]) == EMPTY
                  and all(context[k] is None for k in ("allocation", "claim", "ticket")),
                  Reason.BINDING)
            return state, None
        if event == "request":
            req = check_registration(context["request"], context["context"], b, context["peer_b"],
                                     context["registered_request"], context["registered_context"])
            descriptor = check_context(context["context"], b, context["peer_b"],
                                       context["descriptor"], context["registration"])
            _need(descriptor["phase"] == state.phase and descriptor["action"] == req["action"]
                  and descriptor["operands"] == req["operands"], Reason.BINDING)
            phase = Phase.CHECKPOINT if req["action"] == "prepare-store" else Phase.STORE
            nonce = req["stimulus_nonce"]
            _need(state.phase == phase and state.active is None and nonce not in state.used,
                  Reason.BINDING)
            service = _sha(_compact(descriptor["service"]))
            _need(service == _sha(_compact(_birth(context["custody_birth"])))
                  and state.service in (None, service)
                  and state.campaign_nonce in (None, req["nonce"]), Reason.BINDING)
            return replace(state, active=nonce, used=(*state.used, nonce), service=service,
                           campaign_nonce=req["nonce"]), None
        _need(event in ("held", "consume", "resume", "result", "exit"), Reason.BINDING)
        s = _at_stop(state, event, context, b)
        return s, Reason.INSPECTION if s.inspection_only else None
    except Refusal as exc:
        return state, exc.reason
    except (KeyError, TypeError, UnicodeError):
        return state, Reason.FRAME


def check_bootstrap(stage, observed, registered):
    """§§A/I. Compare synthetic public inventory facts at the four bootstrap cuts."""
    schema = {
        "launch": dict(argv_pin=_digest, environment_pin=_digest, image=_digest,
                       terminal_fds=_number, private_inputs=_number),
        "reader-registration": dict(birth=_birth, origin=_choice("controller-observed")),
        "helper-registration": dict(birth=_birth, origin=_choice("reader-before-permit")),
        "permit": dict(parked=_digest, interrupted=_digest),
        "create": dict(helper_count=lambda n: _number(n, 0, 0)),
        "restart": dict(reader_losses=lambda n: _number(n, 0, 0)),
        "exec": dict(checkpoint_count=lambda n: _number(n, 0, 0)),
    }
    _need(type(stage) is str and stage in schema)
    actual = _object(schema[stage], observed)
    _need(actual == _object(schema[stage], registered), Reason.BINDING)
    if stage == "launch":
        _need(actual["terminal_fds"] == actual["private_inputs"] == 0, Reason.BINDING)
    return actual


def check_facility(stage, observed, registered):
    """§G. Compare public facility observations at selection, admission and final teardown."""
    schema = {
        "select": dict(root=_path, uid=lambda n: _number(n, 1000, 1000),
                       mode=lambda n: _number(n, 0o700, 0o700), path=_path,
                       transport=_choice("unix-seqpacket"), namespace=_choice("existing"),
                       action=_choice("private-control")),
        "inode": dict(dev=_number, ino=_positive, uid=lambda n: _number(n, 1000, 1000),
                      mode=lambda n: _number(n, 0o600, 0o600)),
        "peer": dict(birth=_birth, uid=lambda n: _number(n, 1000, 1000), gid=_number,
                     connection=_choice("post-birth"), passcred=_choice("enabled-before-first")),
        "message": dict(birth=_birth, uid=lambda n: _number(n, 1000, 1000), gid=_number,
                        ancillary=_choice("credentials-only")),
        "teardown": dict(open_fds=lambda n: _number(n, 0, 0), pathname=_choice("absent")),
    }
    _need(type(stage) is str and stage in schema)
    actual = _object(schema[stage], observed)
    if stage == "select":
        _need(actual["path"].startswith(actual["root"] + "/")
              and actual["path"] != "/run/foundry/providers/broker.sock"
              and len(actual["path"].encode("utf8")) < 108, Reason.BINDING)
    _need(actual == _object(schema[stage], registered), Reason.BINDING)
    return actual
