"""G4 refusal boundary and in-memory comparisons of synthetic public evidence."""
import hashlib
import json
import re
import sys
from dataclasses import dataclass


ROWS = {
    "LV01": "prepare-store", "LV02": "admit-local", "LV03": "issue",
    "LV04": "execute-once", "LV05": "verify-reservations", "LV06": "verify-settlements",
    "LV07": "reopen-accounting", "LV08": "verify-collection", "LV09": "read-evaluation",
    "LV10": "human-decision", "LV11": "read-retrospective", "LV12": "replay-readonly",
    "LV13": "compare-w33", "DQ01": "compare-image", "DQ02": "extract-sealed",
    "DQ03": "compare-controller", "DQ04": "compare-release-sums",
    "DQ05": "compare-signed-object", "DQ06": "verify-broker-contract",
    "DQ07": "compare-render", "DQ08": "record-scope-limits",
}
QUALIFIED = {
    "LV09": ("read-evaluation.no-bearer", "read-evaluation.absent"),
    "LV10": ("human-decision.result", "human-decision.grant", "human-decision.approve"),
    "LV12": ("replay-readonly.restart", "replay-readonly.approval"),
}
COMMON = frozenset("""schema_version campaign pm pd index boot observer_pid observer_start
    subject_pid subject_start tid edge phase syscall fd_identity stimulus_nonce seq previous
    stop_ns deadline_ns""".split())
ACK = COMMON | {"proof"}
EVENT = COMMON | set("""id stimulus cut subject_seq executable_sha256 namespace clock source
                        cursor_start cursor_end loss_start loss_end counter count""".split())
SESSION = ("campaign", "pm", "pd", "index", "boot", "observer_pid", "observer_start")
INTERVAL = ("subject_pid", "subject_start", "tid", "edge", "phase", "syscall", "fd_identity",
            "id", "stimulus", "executable_sha256", "namespace", "source", "counter")
EDGES = frozenset("""tree.birth tree.exec tree.exit prep.arm campaign.bind owner.handoff
    custody.body custody.view cli.before cli.after registry.claim ticket.allocate g1.exec g1.ack
    g1.method g1.outcome ticket.issue ticket.dispatch service.start broker.start client.header
    client.body serve.request launcher.exec listener.reserve broker.accept broker.decode broker.admit
    broker.journal provider.connect provider.fragment provider.status broker.usage broker.reply
    listener.settle listener.deliver stock.peer bridge.reply bridge.ack listener.ack phase.start
    phase.output phase.remove collect.before collect.after owner.display owner.decision replay.read
    ticket.close serve.restart""".split())
# Cumulative event counts from P:39. Liability levels have different delta semantics.
COUNTERS = frozenset("""allocations issued dispatched triples reservations attempts decoded admitted
    journaled releases fragments posts contacts deliveries decisions""".split())
U32 = (1 << 32) - 1
U64 = (1 << 64) - 1
I64 = (1 << 63) - 1


class Refusal(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Refusal(reason)


def check_stimulus(row, stimulus):
    require(type(row) is str and row in ROWS and
            (stimulus == ROWS[row] or stimulus in QUALIFIED.get(row, ())), "stimulus")


def parse(argv):
    require(len(argv) == 5, "argument")
    path, index, action, row, stimulus = argv
    require(path.startswith("/") and path.endswith("/manifest.json") and path != "/manifest.json"
            and "\0" not in path and all(p not in ("", ".", "..") for p in path[1:].split("/")),
            "path")
    try:
        path.encode("utf-8")
    except UnicodeEncodeError:
        raise Refusal("path") from None
    require(re.fullmatch("0|[1-9][0-9]{0,9}", index) and int(index) <= U32, "index")
    require(action in ("arm", "before", "after", "verify"), "action_required")
    check_stimulus(row, stimulus)


def main(argv):
    try:
        parse(argv)
        raise Refusal("reader_required")
    except Refusal as exc:
        print(json.dumps(dict(reason=str(exc), schema_version=1, status="refused"),
                         separators=(",", ":")))
        return 2


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "record_schema")
        obj[key] = value
    return obj


def invalid_number(_):
    raise Refusal("record_schema")


def decode(raw, fields):
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                         parse_float=invalid_number, parse_constant=invalid_number)
    except (ValueError, RecursionError):
        raise Refusal("record_schema") from None
    require(type(obj) is dict and obj.keys() == fields, "record_schema")
    return obj


def integer(value, low=0, high=I64):
    require(type(value) is int and low <= value <= high, "record_schema")
    return value


def token(value, pattern):
    require(type(value) is str and re.fullmatch(pattern, value), "record_schema")


def digest(value):
    token(value, "[0-9a-f]{64}")


def check_stop(obj):
    integer(obj["schema_version"], 1, 1)
    token(obj["campaign"], "[a-zA-Z0-9._-]{1,128}")
    for field in ("pm", "stimulus_nonce", "previous"):
        digest(obj[field])
    if obj["pd"] is not None:
        digest(obj["pd"])
    token(obj["boot"], "[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")
    integer(obj["index"], 0, U32)
    for field in ("observer_pid", "subject_pid", "tid"):
        integer(obj[field], 1, (1 << 31) - 1)
    require(obj["observer_pid"] != obj["subject_pid"], "channel_peer")
    for field in ("observer_start", "subject_start", "seq"):
        integer(obj[field], 1)
    require(type(obj["edge"]) is str and obj["edge"] in EDGES, "record_schema")
    if obj["phase"] in ("entry", "exit"):
        integer(obj["syscall"], 0, (1 << 31) - 1)
    else:
        require(obj["phase"] in ("birth", "user-return") and obj["syscall"] is None,
                "record_schema")
    fd = obj["fd_identity"]
    if fd is not None:
        require(type(fd) is dict and fd.keys() in ({"dev", "ino"}, {"netns", "cookie"}),
                "record_schema")
        for value in fd.values():
            integer(value, 0, U64)
    require(integer(obj["stop_ns"]) < integer(obj["deadline_ns"]), "deadline")


@dataclass(frozen=True)
class SourceSeal:
    """Fixture dependency from the independent source at a durable cut, outside the record."""
    proof: str
    source: str
    cursor_start: int
    cursor_end: int
    loss_start: int
    loss_end: int
    counter: str
    count: int
    from_ns: int
    through_ns: int
    fsynced_ns: int


@dataclass(frozen=True)
class Observation:
    nonce: str
    cut: str
    seq: int
    proof: str
    source: str
    cursor_end: int
    loss_end: int
    counter: str
    count: int
    delta: int | None


@dataclass(frozen=True)
class Reading:
    prefix: tuple
    reason: str | None

    def delta(self, nonce):
        for cut in self.prefix:
            if cut.nonce == nonce and cut.cut == "after":
                return cut.delta
        return None


def check_source(obj, raw, seal, cursors):
    require(isinstance(seal, SourceSeal), "reader_coverage_required")
    digest(seal.proof)
    require(sha(raw) == seal.proof, "pin_changed")
    token(obj["source"], "[a-zA-Z0-9._-]{1,128}")
    require(obj["source"] == seal.source, "reader_coverage_required")
    require(type(obj["counter"]) is str and obj["counter"] in COUNTERS, "record_schema")
    require(obj["counter"] == seal.counter, "reader_coverage_required")
    for key in ("cursor_start", "cursor_end", "loss_start", "loss_end", "count"):
        require(integer(obj[key]) == integer(getattr(seal, key)), "reader_coverage_required")
    require(seal.cursor_start <= seal.cursor_end and seal.loss_start == seal.loss_end,
            "reader_coverage_required")
    require(integer(seal.from_ns) <= integer(seal.through_ns) == obj["stop_ns"],
            "reader_coverage_required")
    if seal.source in cursors:
        require(cursors[seal.source] == (seal.cursor_start, seal.loss_start, seal.from_ns),
                "reader_coverage_required")
    require(obj["stop_ns"] <= integer(seal.fsynced_ns), "deadline")


def read_journal(history, seals):
    """Inspect one fixture session from genesis. Keep the last verified prefix on failure.

    Each scoped source supplies its own cursor ranges and per-thread cumulative event
    samples. One before/after pair uses the same stop identity and one registered nonce.
    The ordered seals are a separate input, with no implementation or loader in the CLI.
    """
    prefix = []
    pending = {}
    used = set()
    subject_sequences = {}
    cursors = {}
    last_counts = {}
    session = None
    last_fsync = 0
    late_seal = False
    previous = sha(b"")
    try:
        require(type(seals) is tuple and seals, "reader_coverage_required")
        require(type(history) is bytes and len(history) <= 16 << 20, "record_schema")
        offset = 0
        for seq, seal in enumerate(seals, 1):
            end = history.find(b"\n", offset, offset + (1 << 20))
            require(end >= 0, "journal_gap")
            raw = history[offset:end + 1]
            require(b"\r" not in raw, "record_schema")
            obj = decode(raw, EVENT)
            check_stop(obj)
            require(obj["clock"] == "CLOCK_MONOTONIC", "record_schema")
            digest(obj["executable_sha256"])
            integer(obj["namespace"], 0, U64)
            check_stimulus(obj["id"], obj["stimulus"])
            require((obj["pd"] is None) == (obj["id"] in ("LV01", "LV02")), "packet_binding")
            require(obj["seq"] == seq and obj["previous"] == previous, "journal_link")
            binding = tuple(obj[key] for key in SESSION)
            require(session is None or session == binding, "packet_binding")
            subject = (obj["subject_pid"], obj["subject_start"], obj["tid"])
            require(integer(obj["subject_seq"], 1) == subject_sequences.get(subject, 0) + 1,
                    "journal_link")
            check_source(obj, raw, seal, cursors)
            require(last_fsync <= obj["stop_ns"], "deadline")
            late_seal |= seal.fsynced_ns >= obj["deadline_ns"]
            count_key = (subject, seal.source, seal.counter)
            if count_key in last_counts:
                last_count, last_cursor = last_counts[count_key]
                require(0 <= seal.count - last_count <= seal.cursor_end - last_cursor,
                        "reader_coverage_required")
            nonce = obj["stimulus_nonce"]
            identity = tuple(obj[key] for key in INTERVAL)
            delta = None
            if obj["cut"] == "before":
                require(nonce not in used and subject not in pending, "packet_binding")
                used.add(nonce)
                pending[subject] = (nonce, identity, seal.count)
            else:
                require(obj["cut"] == "after" and subject in pending, "packet_binding")
                registered, before, count = pending.pop(subject)
                require(registered == nonce and before == identity, "packet_binding")
                delta = seal.count - count
            prefix.append(Observation(nonce, obj["cut"], seq, seal.proof, seal.source,
                                      seal.cursor_end, seal.loss_end, seal.counter, seal.count, delta))
            session = binding
            previous = seal.proof
            subject_sequences[subject] = obj["subject_seq"]
            cursors[seal.source] = (seal.cursor_end, seal.loss_end, seal.through_ns)
            last_counts[count_key] = (seal.count, seal.cursor_end)
            last_fsync = seal.fsynced_ns
            offset = end + 1
        require(offset == len(history) and not pending, "reader_coverage_required")
        # A durably retained late sample still describes its covered interval.
        require(not late_seal, "deadline")
    except Refusal as exc:
        return Reading(tuple(prefix), str(exc))
    return Reading(tuple(prefix), None)


def packet(raw):
    require(type(raw) is bytes and 0 < len(raw) <= 4096 and not re.search(rb"\s", raw),
            "channel_frame")
    obj = decode(raw, ACK)
    check_stop(obj)
    digest(obj["proof"])
    return obj


@dataclass(frozen=True)
class ExpectedReceipt:
    """One independently registered stopped tuple and synthetic receiver clock readings."""
    binding: bytes
    received_ns: int
    checked_ns: int


def check_candidate(raw, history, seals, receiver):
    """Compare retained bytes and consume one isolated test slot. Return no packet."""
    require(receiver is not None, "reader_required")
    outstanding = receiver.pending()
    require(type(outstanding) is tuple and len(outstanding) == 1, "channel_peer")
    expected = outstanding[0]
    require(isinstance(expected, ExpectedReceipt), "channel_peer")
    candidate = packet(raw)
    require(candidate == packet(expected.binding), "packet_binding")
    reading = read_journal(history, seals)
    if reading.reason is not None:
        raise Refusal(reading.reason)
    final = reading.prefix[-1]
    require(final.cut == "after" and candidate["proof"] == final.proof, "packet_binding")
    event = decode(history[history.rfind(b"\n", 0, -1) + 1:], EVENT)
    require(all(candidate[key] == event[key] for key in COMMON), "packet_binding")
    require(seals[-1].fsynced_ns <= integer(expected.received_ns)
            <= integer(expected.checked_ns) < candidate["deadline_ns"], "deadline")
    require(receiver.take(expected) is True, "channel_peer")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
