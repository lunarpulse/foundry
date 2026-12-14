"""B4 G2 public selector. Only main() is a public entry point.

The comparison functions operate on already confined, nonsecret memory.
Their independent inputs have no loader in this slice. No function dispatches.
"""
import hashlib
import json
import re
import sys
from dataclasses import dataclass


ROWS = {
    "prepare-store": "LV01", "admit-local": "LV02", "issue": "LV03",
    "execute-once": "LV04", "verify-reservations": "LV05",
    "verify-settlements": "LV06", "reopen-accounting": "LV07",
    "verify-collection": "LV08", "read-evaluation": "LV09",
    "human-decision": "LV10", "read-retrospective": "LV11",
    "replay-readonly": "LV12", "compare-w33": "LV13",
    "compare-image": "DQ01", "extract-sealed": "DQ02", "compare-controller": "DQ03",
    "compare-release-sums": "DQ04", "compare-signed-object": "DQ05",
    "verify-broker-contract": "DQ06", "compare-render": "DQ07",
    "record-scope-limits": "DQ08",
}
PREPARATION = {"prepare-store", "admit-local"}
CONTROL = PREPARATION | {
    "issue", "execute-once", "reopen-accounting", "read-evaluation",
    "human-decision", "read-retrospective", "replay-readonly",
}
GATES = {
    "reader_required", "owner_acceptance_required", "owner_decision_required",
    "replay_proof_required", "provider_directory_required", "reader_coverage_required",
    "bound_context_required", "accounting_witness_required", "preflight_required",
    "packet_binding", "deadline", "inspection_only",
}
COUNTERS = frozenset(("allocations issued dispatched triples reservations holds attempts "
                      "decoded admitted journaled releases fragments posts contacts deliveries "
                      "decisions known_microusd held_microusd").split())
SCOPES = ("allocation", "cumulative")
U32 = (1 << 32) - 1
I64 = (1 << 63) - 1
DOCUMENT = 1 << 20
PACKET = 4096


class Refusal(ValueError):
    """All sites use a fixed public reason."""


def require(condition, reason):
    if not condition:
        raise Refusal(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def compact(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "record_schema")
        obj[key] = value
    return obj


def invalid_number(_):
    raise Refusal("record_schema")


def record(raw, fields, limit=DOCUMENT):
    require(type(raw) is bytes and 0 < len(raw) <= limit, "record_schema")
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                         parse_float=invalid_number, parse_constant=invalid_number)
    except (ValueError, RecursionError):
        raise Refusal("record_schema") from None
    keys(obj, fields)
    require(type(obj["schema_version"]) is int and obj["schema_version"] == 1,
            "record_schema")
    return obj


def keys(obj, fields):
    require(type(obj) is dict and obj.keys() == set(fields.split()), "record_schema")


def number(value, low=0, high=I64):
    require(type(value) is int and low <= value <= high, "record_schema")
    return value


def digest(value):
    require(type(value) is str and re.fullmatch("[0-9a-f]{64}", value), "digest")
    return value


def literal(path):
    require(type(path) is str and path.startswith("/") and "\0" not in path
            and all(s not in ("", ".", "..") for s in path[1:].split("/")), "path")
    try:
        path.encode("utf-8")
    except UnicodeEncodeError:
        raise Refusal("path") from None
    return path


@dataclass(frozen=True)
class Selector:
    manifest: str
    index: int
    action: str


def parse(argv):
    require(len(argv) >= 3, "action_required")
    require(len(argv) == 3, "argument")
    manifest, index, action = argv
    require(action in ROWS or action == "rehearse", "action_required")
    require(literal(manifest).endswith("/manifest.json") and manifest != "/manifest.json", "path")
    require(type(index) is str and re.fullmatch("0|[1-9][0-9]{0,9}", index)
            and int(index) <= U32, "index")
    return Selector(manifest, int(index), action)


@dataclass(frozen=True)
class Birth:
    boot: str
    pid: int
    start: int

    def validate(self):
        require(type(self.boot) is str and re.fullmatch(
            "[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", self.boot), "channel_peer")
        number(self.pid, 1)
        number(self.start, 1)


@dataclass(frozen=True)
class Entry:
    index: int
    root: str
    db: str
    installation_id: str
    database_id: str
    port: int                 # normalized port of the fixture IPv4 loopback bind
    receipt_issuer: str
    receipt_source: str
    allocation_evidence: str


@dataclass(frozen=True)
class ManifestCheckpoint:
    path: str
    chain: str
    pm: str
    campaign: str
    evidence_root: str
    selected: Entry


def fixture_selection(selector, raw, opened_chain, checkpoint):
    """Closed synthetic projection of C:38-46. Never parse a deployment PM here."""
    require(checkpoint is not None, "bound_context_required")
    require(type(raw) is bytes and len(raw) <= DOCUMENT, "record_schema")
    require(selector.manifest == checkpoint.path and
            digest(opened_chain) == digest(checkpoint.chain) and
            sha(raw) == digest(checkpoint.pm), "pin_changed")
    m = record(raw, "schema_version campaign mode campaign_root evidence_root entries")
    require(type(m["campaign"]) is str and re.fullmatch("[A-Za-z0-9._-]{1,128}", m["campaign"])
            and m["campaign"] == checkpoint.campaign and m["mode"] == "fixture", "packet_binding")
    require(type(m["entries"]) is list and m["entries"], "record_schema")
    campaign_root = literal(m["campaign_root"])
    evidence = literal(m["evidence_root"])
    require(selector.manifest == campaign_root + "/manifest.json" and
            evidence == checkpoint.evidence_root and campaign_root != evidence
            and not campaign_root.startswith(evidence + "/")
            and not evidence.startswith(campaign_root + "/"), "packet_binding")
    entries = {}
    distinct = ("root", "installation_id", "database_id", "port", "receipt_source")
    seen = {field: set() for field in distinct}
    for item in m["entries"]:
        keys(item, "index root db installation_id database_id port receipt_issuer receipt_source "
             "allocation_evidence")
        entry = Entry(**item)
        index = number(entry.index, 0, U32)
        root = literal(entry.root)
        number(entry.port, 1, 65535)
        require(entry.db == root + "/product.sqlite" and
                entry.allocation_evidence == f"{evidence}/allocations/{index}" and
                root != evidence and not root.startswith(evidence + "/")
                and not evidence.startswith(root + "/"), "packet_binding")
        for ident in (entry.installation_id, entry.database_id, entry.receipt_issuer, entry.receipt_source):
            require(type(ident) is str and re.fullmatch("[A-Za-z0-9._-]{1,128}", ident),
                    "record_schema")
        require(index not in entries, "packet_binding")
        for field in distinct:
            value = item[field]
            require(value not in seen[field], "packet_binding")
            seen[field].add(value)
        entries[index] = entry
    number(checkpoint.selected.index, 0, U32)
    number(checkpoint.selected.port, 1, 65535)
    require(selector.index in entries and entries[selector.index] == checkpoint.selected,
            "packet_binding")
    return checkpoint.selected.root


@dataclass(frozen=True)
class Registration:
    """Held independently by the isolated consumer, never populated from argv."""
    checkpoint: ManifestCheckpoint
    caller: Birth
    action: str
    pd: str
    nonce: str
    stimulus_nonce: str
    operands: tuple
    socket: str
    service: Birth


def fixture_request(argv, manifest_bytes, opened_chain, routing_bytes, request_bytes, caller,
                    predecessor_bytes, consumer):
    """Compare an isolated fixture to an existing registration, then consume once.

    A consumer must atomically take precisely the registration it previously
    returned. Only the tests have a consumer. The returned bytes are inert.
    """
    selector = parse(argv)
    require(selector.action not in PREPARATION, "reader_required")
    require(selector.action in CONTROL, "bound_context_required")
    require(consumer is not None, "bound_context_required")
    reg = consumer.pending()
    require(isinstance(reg, Registration), "bound_context_required")
    root = fixture_selection(selector, manifest_bytes, opened_chain, reg.checkpoint)
    routing = record(routing_bytes, "schema_version campaign pd pm index root nonce stimulus_nonce "
                     "socket service_pid service_start", PACKET)
    request = record(request_bytes, "schema_version action campaign pd pm index root nonce "
                     "stimulus_nonce operands", PACKET)
    caller.validate()
    reg.caller.validate()
    reg.service.validate()
    require(caller == reg.caller, "channel_peer")
    require(reg.service.boot == caller.boot and reg.service.pid != caller.pid, "channel_peer")
    require(literal(reg.socket).startswith(root + "/") and reg.socket.endswith("/control.sock"),
            "packet_binding")
    require(selector.action == reg.action and type(reg.operands) is tuple
            and 0 < len(reg.operands) <= 32, "packet_binding")
    require(type(predecessor_bytes) is tuple and len(predecessor_bytes) == len(reg.operands),
            "operand")
    for raw, expected in zip(predecessor_bytes, reg.operands):
        require(type(raw) is bytes and len(raw) <= DOCUMENT and sha(raw) == digest(expected),
                "operand")
    expected = dict(schema_version=1, action=reg.action, campaign=reg.checkpoint.campaign,
                    pd=digest(reg.pd), pm=reg.checkpoint.pm, index=selector.index, root=root,
                    nonce=digest(reg.nonce), stimulus_nonce=digest(reg.stimulus_nonce),
                    operands=list(reg.operands))
    # JSON booleans compare equal to Python integers without this type check.
    number(request["index"], 0, U32)
    require(request == expected, "packet_binding")
    expected_route = {k: v for k, v in expected.items() if k not in ("action", "operands")}
    expected_route.update(socket=reg.socket, service_pid=reg.service.pid,
                          service_start=reg.service.start)
    number(routing["index"], 0, U32)
    number(routing["service_pid"], 1)
    number(routing["service_start"], 1)
    require(routing == expected_route, "packet_binding")
    wire = compact(expected)
    require(len(wire) <= PACKET, "channel_frame")
    require(consumer.take(reg) is True, "bound_context_required")
    return wire


def check_reply(raw, action, stimulus_nonce, retained_receipt):
    """Compare with independently retained public receipt octets, never authorize."""
    reply = record(raw, "schema_version action stimulus_nonce status reason proof", PACKET)
    require(action in CONTROL and reply["action"] == action and
            reply["stimulus_nonce"] == digest(stimulus_nonce), "channel_frame")
    if reply["status"] == "refused":
        require(type(reply["reason"]) is str and reply["reason"] in GATES
                and reply["proof"] is None, "channel_frame")
        raise Refusal(reply["reason"])
    require(reply["status"] == "ok" and reply["reason"] is None, "channel_frame")
    require(type(retained_receipt) is bytes and 0 < len(retained_receipt) <= DOCUMENT,
            "reader_coverage_required")
    require(digest(reply["proof"]) == sha(retained_receipt), "packet_binding")


def compare_replay(stored_receipt, original, reopened):
    """C:319-328. The caller retains all six original public output byte strings."""
    require(type(stored_receipt) is bytes and 0 < len(stored_receipt) < DOCUMENT,
            "reader_coverage_required")
    for group in (original, reopened):
        keys(group, "approval evaluation retrospective")
        for raw in group.values():
            require(type(raw) is bytes and 0 < len(raw) <= DOCUMENT, "reader_coverage_required")
    require(original["approval"] == stored_receipt + b"\n" and original == reopened,
            "packet_binding")


@dataclass(frozen=True)
class Cut:
    """Independent per-phase pins for ONE named interval, all hashes over exact bytes."""
    seq: int                  # persistent reader event sequence
    event_sha: str
    reader_totals_sha: str
    custody_totals_sha: str


@dataclass(frozen=True)
class Interval:
    campaign: str
    pm: str
    index: int
    action: str
    stimulus: str             # one PM-enumerated subinterval or the row verb
    stimulus_nonce: str
    before: Cut | None
    after: Cut | None
    allocation_coverage: frozenset
    cumulative_coverage: frozenset


@dataclass(frozen=True)
class CommandObservation:
    """Normalized projection from a separately retained command event, never a wire receipt."""
    pm: str
    index: int
    stimulus: str
    stimulus_nonce: str
    seq: int
    kind: str
    value: int | None


def check_interval(interval):
    require(interval.action in ROWS and type(interval.stimulus) is str
            and len(interval.stimulus) <= 80 and (interval.stimulus == interval.action or
            re.fullmatch(re.escape(interval.action) + r"\.[a-z][a-z0-9.-]*", interval.stimulus)),
            "action")
    digest(interval.pm)
    digest(interval.stimulus_nonce)
    number(interval.index, 0, U32)


def command_outcome(interval, observation):
    check_interval(interval)
    if observation is None:
        return ("unknown", None)
    require(interval.before is not None and interval.after is not None, "reader_coverage_required")
    if interval.action in ("read-evaluation", "human-decision", "replay-readonly"):
        require(interval.stimulus != interval.action, "reader_coverage_required")
    require(digest(observation.pm) == digest(interval.pm)
            and number(observation.index, 0, U32) == number(interval.index, 0, U32)
            and observation.stimulus == interval.stimulus
            and digest(observation.stimulus_nonce) == digest(interval.stimulus_nonce)
            and number(interval.before.seq, 1) < number(observation.seq, 1)
            < number(interval.after.seq, 1), "packet_binding")
    bounds = {"exit": (0, 255), "signal": (1, 64), "http": (100, 599)}
    kind = observation.kind
    require(type(kind) is str, "record_schema")
    if kind in bounds:
        number(observation.value, *bounds[kind])
    else:
        require(kind in ("timeout", "unknown") and observation.value is None, "record_schema")
    return (kind, observation.value)


def totals(raw, expected_sha, interval, phase):
    require(type(raw) is bytes and len(raw) <= DOCUMENT and raw.endswith(b"\n")
            and b"\n" not in raw[:-1] and b"\r" not in raw, "torn_journal")
    require(sha(raw) == digest(expected_sha), "pin_changed")
    obj = record(raw, "schema_version seq previous prefix_len campaign data")
    seq = number(obj["seq"], 1)
    length = number(obj["prefix_len"])
    prev = digest(obj["previous"])
    require((seq == 1) == (length == 0) == (prev == sha(b"")), "journal_link")
    data = obj["data"]
    keys(data, "index phase stimulus_nonce registry_prefix ticket_prefix allocation cumulative")
    require(obj["campaign"] == interval.campaign and data["phase"] == phase
            and number(data["index"], 0, U32) == interval.index
            and data["stimulus_nonce"] == interval.stimulus_nonce, "packet_binding")
    for field in ("registry_prefix", "ticket_prefix"):
        digest(data[field])
    for scope in SCOPES:
        counts = data[scope]
        require(type(counts) is dict and counts.keys() == COUNTERS, "record_schema")
        for count in counts.values():
            if count is not None:
                number(count)
    return data


@dataclass(frozen=True)
class Sample:
    receipt: bytes
    event: bytes
    reader_totals: bytes | None
    custody_totals: bytes | None


def checked_sample(interval, phase, sample):
    require(phase in ("before", "after"), "action")
    cut = interval.before if phase == "before" else interval.after
    require(cut is not None, "reader_coverage_required")
    require(sample is not None and type(sample.event) is bytes and
            0 < len(sample.event) <= DOCUMENT and sample.event.endswith(b"\n")
            and b"\n" not in sample.event[:-1] and b"\r" not in sample.event,
            "reader_coverage_required")
    receipt = record(sample.receipt, "schema_version action id stimulus pm index "
                     "stimulus_nonce seq proof", PACKET)
    # None of the receipt's allowed values contain literal whitespace.
    require(sample.receipt.endswith(b"\n") and not re.search(rb"\s", sample.receipt[:-1]),
            "channel_frame")
    require(number(receipt["seq"], 1) == cut.seq and receipt["action"] == phase
            and receipt["id"] == ROWS[interval.action] and receipt["stimulus"] == interval.stimulus
            and receipt["pm"] == interval.pm and number(receipt["index"], 0, U32) == interval.index
            and receipt["stimulus_nonce"] == interval.stimulus_nonce
            and digest(receipt["proof"]) == sha(sample.event) == digest(cut.event_sha),
            "packet_binding")
    reader = (None if sample.reader_totals is None else
              totals(sample.reader_totals, cut.reader_totals_sha, interval, phase))
    custody = (None if sample.custody_totals is None else
               totals(sample.custody_totals, cut.custody_totals_sha, interval, phase))
    if reader is None or custody is None:
        return None
    require(all(reader[k] == custody[k] for k in ("registry_prefix", "ticket_prefix")),
            "stale_prefix")
    for scope in SCOPES:
        for field, observed in reader[scope].items():
            other = custody[scope][field]
            if observed is None or other is None:
                reader[scope][field] = None
            else:
                require(observed == other, "packet_binding")
    return reader


def counter_deltas(interval, before, after):
    """Interval carries the independent reader's interval-wide field coverage by scope.

    Null denotes unknown, including a missing cut. Contradictory measurements
    refuse. Liability levels may fall. No result represents a row verdict.
    """
    check_interval(interval)
    for cut in (interval.before, interval.after):
        if cut is not None:
            number(cut.seq, 1)
            digest(cut.event_sha)
    if interval.before is not None and interval.after is not None:
        require(interval.before.seq < interval.after.seq and
                interval.before.event_sha != interval.after.event_sha, "journal_link")
    start = checked_sample(interval, "before", before) if before is not None else None
    end = checked_sample(interval, "after", after) if after is not None else None
    result = {}
    for scope, fields in zip(SCOPES, (interval.allocation_coverage, interval.cumulative_coverage)):
        require(type(fields) is frozenset and fields <= COUNTERS, "record_schema")
        result[scope] = dict.fromkeys(sorted(COUNTERS))
        for field in fields:
            if start is not None and end is not None:
                a, b = start[scope][field], end[scope][field]
                if a is not None and b is not None:
                    result[scope][field] = b - a
    return result


def main(argv):
    try:
        selector = parse(argv)
        # No trusted enrollment or reader exists. Never even open argv[0].
        if selector.action in PREPARATION:
            raise Refusal("reader_required")
        raise Refusal("bound_context_required")
    except Refusal as error:
        print(compact(dict(schema_version=1, status="refused", reason=str(error))).decode())
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
