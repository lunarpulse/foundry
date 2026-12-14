"""B4 G2 public selector and offline preparation receipts. Only main() is a public entry point.

The comparison functions operate on already confined, nonsecret memory.
Their independent inputs have no loader in this slice. The public selector never dispatches.
"""
import argparse
import ast
import errno
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from contextlib import ExitStack, contextmanager, suppress
from pathlib import Path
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


def operand_path(value):
    # Preserve all ancestor lookups. Normalizing ".." could hide a symlink.
    path = Path(value)
    require(value and ".." not in path.parts, "path")
    return path.absolute()


DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


@contextmanager
def directory_fd(path, *, start=None, chain=None):
    fd = os.open("/", DIR_FLAGS) if start is None else os.dup(start)
    parts = path.parts[1:] if start is None else path.parts
    try:
        if chain is not None:
            chain.append(os.fstat(fd))
        for part in parts:
            child = os.open(part, DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
            if chain is not None:
                chain.append(os.fstat(fd))
        yield fd
    finally:
        os.close(fd)


@contextmanager
def regular_file(path, *, start=None):
    with directory_fd(path.parent, start=start) as parent:
        entry = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        require(stat.S_ISREG(entry.st_mode), "regular_file")
        try:
            fd = os.open(path.name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=parent)
        except OSError as error:
            if error.errno in (errno.ENOENT, errno.ELOOP):
                raise Refusal("file_changed") from None
            raise
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(fd)
            require(os.path.samestat(entry, info), "file_changed")
            require(stat.S_ISREG(info.st_mode), "regular_file")
            yield stream, info


def byte_pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def object_id(value):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{40}", value), "object_id")
    return value


class ExpectationError(Refusal):
    def __init__(self, field, reason):
        super().__init__(reason)
        self.field = field


@contextmanager
def schema_field(field):
    try:
        yield
    except ExpectationError:
        raise
    except (ValueError, RecursionError) as error:
        reason = str(error) if isinstance(error, Refusal) else "record_schema"
        raise ExpectationError(field, reason) from None


def expect_keys(obj, fields, section):
    with schema_field(section):
        require(type(obj) is dict, "record_schema")
        if "_comment" in obj:
            notes = obj.pop("_comment")
            with schema_field("_comment"):
                require(isinstance(notes, dict) and all(isinstance(v, str) for v in notes.values()),
                        "expect_comment")
        for key in fields.split():
            with schema_field(key):
                require(key in obj, "record_schema")
        keys(obj, fields)


def validate_expectation(e):
    expect_keys(e, "pack objects base members package lock", "expectation")
    for field in ("pack", "lock"):
        pin = e[field]
        expect_keys(pin, "bytes sha256", field)
        with schema_field(field + ".bytes"):
            number(pin["bytes"], int(field == "pack"))
        with schema_field(field + ".sha256"):
            digest(pin["sha256"])
            if pin["bytes"] == 0:
                require(pin["sha256"] == sha(b""), "lock")
    obj = e["objects"]
    expect_keys(obj, "count types", "objects")
    with schema_field("objects.count"):
        count = number(obj["count"], 1)
    with schema_field("objects.types"):
        require(isinstance(obj["types"], list) and count == len(obj["types"]), "object_count")
    inventory = {}
    for item in obj["types"]:
        expect_keys(item, "type sha1", "objects.types")
        with schema_field("sha1"):
            oid = object_id(item["sha1"])
            require(oid not in inventory, "duplicate_object")
        with schema_field("type"):
            require(item["type"] in ("commit", "tree", "blob", "tag"), "object_type")
        inventory[oid] = item["type"]
    with schema_field("base"):
        require(inventory.get(object_id(e["base"])) == "commit", "base_commit")
    with schema_field("members"):
        require(isinstance(e["members"], list), "members")
    paths = set()
    required = {"Cargo.toml", "Cargo.lock"}
    for item in e["members"]:
        expect_keys(item, "path mode blob_sha1", "members")
        path = item["path"]
        with schema_field("path"):
            require(isinstance(path, str) and "\0" not in path and
                    all(p not in ("", ".", "..") for p in path.split("/")), "member_path")
            path.encode("utf-8")
            require(path not in paths, "duplicate_member")
            paths.add(path)
        with schema_field("mode"):
            if path in required:
                require(item["mode"] == "100644", "members")
            require(item["mode"] in ("100644", "100755", "120000"), "member_mode")
        with schema_field("blob_sha1"):
            require(inventory.get(object_id(item["blob_sha1"])) == "blob", "member_blob")
    with schema_field("members"):
        require(required <= paths, "package_members")
        for path in paths:
            require(not any(str(parent) in paths for parent in Path(path).parents), "member_path")
    with schema_field("objects.types"):
        require("tree" in inventory.values(), "object_tree")
    package = e["package"]
    expect_keys(package, "name version dependencies", "package")
    with schema_field("package.name"):
        name = package["name"]
        require(isinstance(name, str) and re.fullmatch(r"[\w-]+", name), "package_field")
    with schema_field("package.version"):
        version = package["version"]
        semver = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"
        identifier = r"[0-9A-Za-z-]+"
        suffix = rf"{identifier}(?:\.{identifier})*"
        require(isinstance(version, str) and re.fullmatch(rf"{semver}(?:-{suffix})?(?:\+{suffix})?", version),
                "package_field")
    with schema_field("package.dependencies"):
        number(package["dependencies"], 0, 0)


def git_environment(repo, empty):
    config = {"init.templateDir": str(empty), "core.hooksPath": str(empty), "gc.auto": "0"}
    env = dict(PATH=os.defpath, LC_ALL="C", HOME=str(empty), XDG_CONFIG_HOME=str(empty),
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_ATTR_NOSYSTEM="1",
               GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0",
               GIT_CEILING_DIRECTORIES=str(repo.parent), GC_AUTOMATIC="0",
               GIT_CONFIG_COUNT=str(len(config)))
    for i, (key, value) in enumerate(config.items()):
        env[f"GIT_CONFIG_KEY_{i}"] = key
        env[f"GIT_CONFIG_VALUE_{i}"] = value
    return env


def hashed_fields(obj, fields):
    public = dict(obj)
    for field in fields:
        value = public.pop(field)
        if isinstance(value, str):
            public[field + "_sha256"] = sha(value.encode("utf-8"))
    return public


def measure_package(raw):
    import tomllib

    try:
        tables = tomllib.loads(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        raise Refusal("record_schema") from None
    require(tables.get("workspace", {}) == {}, "package_workspace")
    package = tables.get("package")
    require(isinstance(package, dict) and "workspace" not in package, "package_workspace")
    targets = tables.get("target", {})
    require(isinstance(targets, dict), "package_table")
    count = 0
    for scope in (tables, *targets.values()):
        require(isinstance(scope, dict), "package_table")
        for key in ("dependencies", "dev-dependencies", "build-dependencies",
                    "dev_dependencies", "build_dependencies"):
            dependencies = scope.get(key, {})
            require(isinstance(dependencies, dict), "package_dependencies")
            count += len(dependencies)
    return dict(name=package.get("name"), version=package.get("version"), dependencies=count)


def tree_members(output):
    members = []
    for line in output.splitlines():
        metadata, path = line.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        require(kind == "blob", "tree_type")
        if path.startswith(b'"'):
            # Git's default core.quotePath emits ASCII C-quoted octets.
            path = ast.literal_eval("b" + path.decode("ascii"))
        members.append(dict(path=path.decode("utf-8"), mode=mode, blob_sha1=object_id(oid)))
    return members


class Destination:
    def __init__(self, repo, stack):
        self.path = repo
        self.chain = []
        self.parent = stack.enter_context(directory_fd(repo.parent, chain=self.chain))
        self.fd = None
        self.verified = False
        self.policy(self.chain)

    @staticmethod
    def policy(chain):
        require(all(not s.st_mode & 0o022 or s.st_mode & stat.S_ISVTX for s in chain),
                "ancestor_mode")
        require(chain[-1].st_uid == os.getuid(), "repo_parent_owner")

    def confirm(self, leaf_fd=None):
        if leaf_fd is None:
            leaf_fd = self.fd
        current = []
        try:
            with directory_fd(self.path.parent, chain=current) as parent:
                require(all(os.path.samestat(a, b) for a, b in zip(self.chain, current, strict=True)),
                        "destination_changed")
                self.policy(current)
                if leaf_fd is not None:
                    entry = os.stat(self.path.name, dir_fd=parent, follow_symlinks=False)
                    require(os.path.samestat(entry, os.fstat(leaf_fd)) and
                            entry.st_uid == os.getuid() and stat.S_IMODE(entry.st_mode) == 0o700,
                            "destination_changed")
        except Refusal:
            self.verified = False
            raise
        except OSError:
            self.verified = False
            raise Refusal("destination_changed") from None

    def create(self, stack):
        self.confirm()
        try:
            os.mkdir(self.path.name, 0o700, dir_fd=self.parent)
        except FileExistsError:
            raise Refusal("repo_exists") from None
        with ExitStack() as acquisition:
            try:
                before = os.stat(self.path.name, dir_fd=self.parent, follow_symlinks=False)
                fd = os.open(self.path.name, DIR_FLAGS | os.O_CLOEXEC, dir_fd=self.parent)
                acquisition.callback(os.close, fd)
                held = os.fstat(fd)
                named = os.stat(self.path.name, dir_fd=self.parent, follow_symlinks=False)
                require(os.path.samestat(before, held) and os.path.samestat(held, named)
                        and held.st_uid == os.getuid() and stat.S_IMODE(held.st_mode) == 0o700,
                        "destination_changed")
                self.confirm(fd)
                os.fchmod(fd, 0o700)
            except OSError:
                raise Refusal("destination_changed") from None
            stack.enter_context(acquisition.pop_all())
            self.fd = fd
            self.verified = True

    def receipt(self, data):
        index = 0
        while True:
            self.confirm()
            name = f"refused-{index}.json" if index else "refused.json"
            try:
                fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
                             0o600, dir_fd=self.fd)
            except FileExistsError:
                index += 1
                continue
            data["receipt"] = dict(name=name, collision=bool(index))
            rollback_fd = None
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as out:
                    payload = json.dumps(data, sort_keys=True) + "\n"
                    self.confirm()
                    rollback_fd = os.dup(fd)
                    out.write(payload)
            except (Refusal, OSError):
                data["receipt_reserved"] = data.pop("receipt")
                if rollback_fd is not None:
                    os.ftruncate(rollback_fd, 0)
                raise
            finally:
                if rollback_fd is not None:
                    # Closing the writer publishes the receipt. Releasing this
                    # rollback descriptor cannot revise that outcome.
                    with suppress(OSError):
                        os.close(rollback_fd)
            return


class RepoReceipt:
    def __init__(self, args):
        self.args = args
        self.data = dict(inputs=vars(args), expect=None, measured={}, checks={}, steps=[],
                         reasons=[], result="refused")
        self.destination = None

    def checking(self, name):
        self.current = name
        self.data["checks"][name] = False

    def checked(self, condition=True):
        require(condition, self.current)
        self.data["checks"][self.current] = True

    def git(self, name, role, argv, raw=b"", *, cwd=None):
        self.checking(name)
        self.destination.confirm()
        step = dict(name=name, role=role, argv=argv, exit=None, stdout_bytes=0, stderr_bytes=0)
        self.data["steps"].append(step)
        try:
            run = subprocess.run(argv, cwd=cwd or self.repo, env=self.env, input=raw, capture_output=True)
            step.update(exit=run.returncode, stdout_bytes=len(run.stdout), stderr_bytes=len(run.stderr),
                        stdout_sha256=sha(run.stdout), stderr_sha256=sha(run.stderr))
        finally:
            self.destination.confirm()
        require(run.returncode == 0, name)
        if name == "version":
            numbers = rb"[0-9]{1,3}(?:\.[0-9]{1,3}){0,2}"
            suffix = rb"(?:(?:\.(?=[A-Za-z])|[ +(-])[ -~]{1,31})?"
            pattern = rb"git version " + numbers + suffix + rb"\n"
            require(len(run.stdout) <= 64 and re.fullmatch(pattern, run.stdout), "version")
            step["version"] = self.data["measured"]["git_version"] = run.stdout[:-1].decode("ascii")
        elif name == "checkout":
            match = re.search(rb"^HEAD is now at ([0-9a-f]{40})(?: |$)", run.stderr, re.MULTILINE)
            if match:
                step["commit"] = match[1].decode()
        self.checked()
        return run

    def verify(self, stack):
        measured = self.data["measured"]
        self.checking("expectation")
        repo, pack, expect = (Path(literal(value)) for value in
                              (self.args.repo, self.args.pack, self.args.expect))
        self.repo = repo
        with regular_file(expect) as (stream, _), schema_field("expectation"):
            e = json.loads(stream.read().decode("utf-8"), object_pairs_hook=unique,
                           parse_constant=invalid_number, parse_float=invalid_number)
            validate_expectation(e)
        public = self.data["expect"] = dict(
            e, members=[hashed_fields(m, ("path",)) for m in e["members"]],
            package=hashed_fields(e["package"], ("name", "version")))
        self.checked()
        self.checking("repo_path")
        measured["repo"] = str(repo)
        dest = self.destination = Destination(repo, stack)
        measured["repo_ancestors"] = [
            dict(st_dev=s.st_dev, st_ino=s.st_ino, st_uid=s.st_uid, st_mode=s.st_mode)
            for s in dest.chain]
        measured["repo_parent_uid"] = dest.chain[-1].st_uid
        try:
            os.stat(repo.name, dir_fd=dest.parent, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            raise Refusal("repo_exists")
        self.checked()
        self.checking("pack_file")
        with regular_file(pack) as (stream, info):
            measured["pack_uid"] = info.st_uid
            require(info.st_uid == os.getuid(), "pack_owner")
            measured["pack_stat_bytes"] = info.st_size
            self.checked()
            self.checking("pack_bytes")
            require(info.st_size == e["pack"]["bytes"], "pack_bytes")
            raw = stream.read()
        measured["pack"] = byte_pin(raw)
        measured["input_sha256"] = measured["pack"]["sha256"]
        for field in ("bytes", "sha256"):
            self.checking("pack_" + field)
            self.checked(measured["pack"][field] == e["pack"][field])
        git_dir = repo / ".git"
        self.env = git_environment(repo, git_dir / "b4-empty")
        self.git("version", "verifier", ["git", "--version"], cwd=repo.parent)
        self.checking("repo_create")
        dest.create(stack)
        measured["repo_mode"] = stat.S_IMODE(os.fstat(dest.fd).st_mode)
        self.checked(measured["repo_mode"] == 0o700)
        self.checking("git_environment")
        dest.confirm()
        os.mkdir(".git", 0o700, dir_fd=dest.fd)
        with directory_fd(Path(".git"), start=dest.fd) as git_fd:
            dest.confirm()
            os.mkdir("b4-empty", 0o700, dir_fd=git_fd)
        self.checked()
        git = ["git", "-C", str(repo)]
        self.git("init", "frozen", ["git", "init", str(repo)])
        indexed = self.git("index-pack", "frozen", git + ["index-pack", "--stdin", "--strict"], raw)
        self.checking("pack_name")
        match = re.fullmatch(rb"pack\t([0-9a-f]{40})\n", indexed.stdout)
        self.checked(match)
        name = measured["pack_name"] = match[1].decode()
        self.data["steps"][-1]["pack_name"] = name
        stem = git_dir / "objects" / "pack" / ("pack-" + name)
        self.checking("installed_pack")
        dest.confirm()
        with regular_file(stem.with_suffix(".pack").relative_to(repo), start=dest.fd) as (stream, _):
            installed = stream.read()
        measured["installed_pack"] = byte_pin(installed)
        measured["installed_sha256"] = measured["installed_pack"]["sha256"]
        self.data["checks"]["installed_pack"] = measured["installed_pack"] == measured["pack"]
        self.checking("installed_bytes")
        self.checked(installed == raw)
        output = self.git("verify-pack", "verifier", git + ["verify-pack", "-v", str(stem.with_suffix(".idx"))])
        self.checking("objects")
        objects = []
        for line in output.stdout.splitlines():
            if re.match(rb"[0-9a-f]{40} ", line):
                row = re.match(rb"([0-9a-f]{40}) (commit|tree|blob|tag) +", line)
                require(row, "objects")
                objects.append(dict(type=row[2].decode(), sha1=row[1].decode()))
        self.data["steps"][-1]["object_count"] = len(objects)
        measured["objects"] = dict(count=len(objects), types=objects)
        def pairs(items):
            return {(o["type"], o["sha1"]) for o in items}
        self.checked(len(objects) == e["objects"]["count"] and pairs(objects) == pairs(e["objects"]["types"]))
        base = e["base"]
        self.git("checkout", "frozen", git + ["checkout", "--detach", base])
        head = self.git("rev-parse", "verifier", git + ["rev-parse", "HEAD"])
        self.checking("head")
        match = re.fullmatch(rb"([0-9a-f]{40})\n", head.stdout)
        require(match, "head")
        measured["head"] = self.data["steps"][-1]["head"] = match[1].decode()
        self.checked(measured["head"] == base)
        status = self.git("status", "verifier", git + ["status", "--porcelain=v1", "--untracked-files=all"])
        self.checking("clean")
        self.checked(not status.stdout and not status.stderr)
        fsck = self.git("fsck", "frozen", git + ["fsck", "--strict"])
        self.checking("fsck_empty")
        self.checked(not fsck.stdout and not fsck.stderr)
        tree = self.git("ls-tree", "frozen", git + ["ls-tree", "-r", "--full-tree", base])
        self.checking("members")
        members = tree_members(tree.stdout)
        actual = {m["path"]: (m["mode"], m["blob_sha1"]) for m in members}
        expected = {m["path"]: (m["mode"], m["blob_sha1"]) for m in e["members"]}
        self.checked(len(members) == len(expected) and actual == expected)
        public["members"] = e["members"]
        measured["members"] = members
        self.checking("package")
        dest.confirm()
        with regular_file(Path("Cargo.toml"), start=dest.fd) as (stream, _):
            package = measure_package(stream.read())
        measured["package"] = hashed_fields(package, ("name", "version"))
        self.checked(all(package[k] == e["package"][k] for k in package))
        public["package"] = e["package"]
        measured["package"] = package
        self.checking("lock")
        dest.confirm()
        with regular_file(Path("Cargo.lock"), start=dest.fd) as (stream, _):
            lock = measured["lock"] = byte_pin(stream.read())
        self.checked(all(lock[k] == e["lock"][k] for k in lock))
        dest.confirm()
        self.data["result"] = "verified"

    def run(self):
        with ExitStack() as stack:
            try:
                self.verify(stack)
            except ExpectationError as error:
                # Report only a schema-owned field name and its fixed reason.
                self.data = dict(result="refused", field=error.field, reasons=[str(error)])
            except (OSError, ValueError, RecursionError, SyntaxError) as error:
                reasons = self.data["reasons"]
                reasons.append(str(error) if isinstance(error, Refusal) else self.current)
                if isinstance(error, OSError):
                    self.data["errno"] = error.errno
                if self.destination is not None and self.destination.verified:
                    try:
                        self.destination.receipt(self.data)
                    except Refusal as changed:
                        if str(changed) not in reasons:
                            reasons.append(str(changed))
                    except OSError:
                        reasons.append("receipt_failed")
            print(json.dumps(self.data, sort_keys=True))
        return 0 if self.data["result"] == "verified" else 3


def describe_executable(args):
    receipt = dict(source_commit=args.source_commit, expect_sha256=args.expect_sha256, matches=False)
    try:
        path = operand_path(args.path)
        receipt["path"] = str(path)
        with regular_file(path) as (stream, info):
            checksum = hashlib.file_digest(stream, "sha256").hexdigest()
            after = os.fstat(stream.fileno())
            require((after.st_ctime_ns, after.st_size) == (info.st_ctime_ns, info.st_size),
                    "executable_changed")
            receipt.update(st_dev=info.st_dev, st_ino=info.st_ino, size=info.st_size,
                           mode=stat.S_IMODE(info.st_mode), st_mode=info.st_mode, uid=info.st_uid, sha256=checksum,
                           matches=checksum == args.expect_sha256)
        if not receipt["matches"]:
            receipt["reason"] = "sha256"
    except (OSError, Refusal):
        receipt["reason"] = "executable_file"
    print(json.dumps(receipt, sort_keys=True))
    return 0 if receipt["matches"] else 3


def offline_command(argv):
    parser = argparse.ArgumentParser(prog="lane.py " + argv[0], allow_abbrev=False, add_help=False)
    if argv[0] == "verify-task-repo":
        for flag in ("--repo", "--pack", "--expect"):
            parser.add_argument(flag, required=True)
        return RepoReceipt(parser.parse_args(argv[1:])).run()
    for flag in ("--path", "--source-commit", "--expect-sha256"):
        parser.add_argument(flag, required=True)
    args = parser.parse_args(argv[1:])
    if not re.fullmatch("[0-9a-fA-F]{40}", args.source_commit):
        parser.error("--source-commit requires 40 hexadecimal digits")
    if not re.fullmatch("[0-9a-f]{64}", args.expect_sha256):
        parser.error("--expect-sha256 requires 64 lowercase hexadecimal digits")
    return describe_executable(args)


def main(argv):
    if argv[:1] in (["verify-task-repo"], ["describe-executable"]):
        return offline_command(argv)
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
