"""Foundry D3(a) journal and offline comparison routines (Linux amd64)."""
import collections
from contextvars import ContextVar
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys


DOMAIN = "b4.d3a.fixture.v3"
DESIGN_SHA256 = "c7be474bd89dbfb4e6f13d739359e78874cbf7f07d0008f942ec2ad28af79cb9"
REVIEW_SHA256 = "886f0fa8baaf992185a9c2992d1e8dc0dff0c94e7c4bfb8965a47a5ebc5fe56f"
PARKED_FRAME_CAP = 16384
PARKED_VARIANTS = ("parked_frame_size", "parked_frame_torn", "parked_frame_encode", "parked_frame_short_write")
ROW_LIMIT = 1 << 20
STREAM_MAX = 16 << 20
CHUNK_MAX = 262144
U64_MAX = (1 << 64) - 1
I64_MIN = -(1 << 63)
I64_MAX = (1 << 63) - 1
ENVELOPE = set("""schema_version domain kind writer actor boot run_nonce stimulus_nonce
seq previous prefix_len prior_prefix_sha256 subject tid task_seq source cursor_start
cursor_end loss_start loss_end from_ns through_ns clock data""".split())
REF = set("writer seq previous proof through_len through_sha256 cursor_end loss_end".split())
BIRTH = set("pid start_ticks exe_sha256 uid gid cred_source".split())
CLOCK = set("sample_seq m0 r b m1".split())
CALL = set("op object cut begin_ns end_ns begin_clock end_clock rc errno".split())
COPY = set("""case_id variant controls_pin_ref original_index original_ref original_kind
row_length offset byte_count bytes_hex""".split())
RESULT = set("""case_id variant class changed_field injected_value cut expected_path actual_path
expected_gate actual_gate expected_counts actual_counts expected_unknowns actual_unknowns
last_good reopened_ref native_outcomes evidence_rows case_rc""".split())
BASELINE = ("baseline", "shared")
DIRECTORY = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = Path("/home/cosmo/foundry/.hermes/evidence/plan-review-20261129")
JOURNAL = EVIDENCE / "b4-w3-d3a-fixture-2"
FIXTURE = "docs/acceptance/w3/w23cand-host/qualification.pack"
BUILD_FLAGS = (
    "-std=gnu11", "-O2", "-Wall", "-Wextra", "-Werror", "-fno-pie", "-no-pie", "-static",
    "-fno-stack-protector", "-fcf-protection=none", "-Wl,--build-id=none", "-Wl,-z,noexecstack",
    "-ffreestanding", "-nostdlib", "-Wl,-e,_start",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Refusal(ValueError):
    def __init__(self, disposition, cut, expected, actual):
        self.disposition = disposition
        self.cut = cut
        self.expected = expected
        self.actual = actual
        super().__init__(f"{disposition} at {cut}")


_replay_comparisons = ContextVar("replay_comparisons", default=None)


def require(passes, cut, expected, actual):
    if not passes:
        raise Refusal("FAIL", cut, expected, actual)
    capture = _replay_comparisons.get()
    if capture is not None and cut not in ("object_key", "identifier", "hex", "u64", "digest", "number",
                                           "encoding", "escaped_string", "reference", "clock", "native_call"):
        capture.append((cut, expected, actual))


def need(value, cut, expected):
    if value is None:
        raise Refusal("BLOCKED", cut, expected, None)
    return value


def equal(cut, expected, actual):
    need(expected, cut, "expected operand")
    need(actual, cut, expected)
    require(canonical(actual) == canonical(expected), cut, expected, actual)


def keys(obj, fields, cut):
    actual = sorted(obj) if type(obj) is dict else type(obj).__name__
    require(type(obj) is dict and obj.keys() == fields, cut, sorted(fields), actual)


def uint(value):
    require(type(value) is int and 0 <= value <= U64_MAX, "u64", [0, U64_MAX], value)
    return value


def identifier(value):
    require(type(value) is str and re.fullmatch(r"[A-Za-z0-9_.-]+", value),
            "identifier", "ASCII identifier", value)
    return value


def digest(value):
    require(type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value),
            "digest", "lowercase sha256", value)
    return value


def hexbytes(value):
    require(type(value) is str and re.fullmatch(r"(?:[a-f0-9]{2})*", value),
            "hex", "lowercase octets", value)
    return bytes.fromhex(value)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"),
                      sort_keys=True).encode("utf-8")


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result and k.isascii(), "object_key", "unique ASCII", k)
        result[k] = v
    return result


def invalid_number(value):
    raise Refusal("FAIL", "number", "integer", value)


def load_canonical(raw):
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                         parse_float=invalid_number, parse_constant=invalid_number)
    except Refusal:
        raise
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise Refusal("FAIL", "json", "canonical UTF-8 JSON", type(exc).__name__) from exc
    require(b"\\" not in raw, "escaped_string", "unescaped strings", sha(raw))
    require(canonical(obj) == raw, "encoding", "canonical UTF-8 JSON", sha(raw))
    return obj


def framed(obj):
    raw = canonical(obj) + b"\n"
    require(len(raw) < ROW_LIMIT, "row_bytes", ROW_LIMIT - 1, len(raw))
    return raw


def decode_row(raw):
    require(len(raw) < ROW_LIMIT, "row_bytes", ROW_LIMIT - 1, len(raw))
    if not raw.endswith(b"\n"):
        raise Refusal("BLOCKED", "torn_final_row", "LF", len(raw))
    return load_canonical(raw[:-1])


def owner(obj):
    keys(obj, {"case_id", "variant"}, "control_owner")
    return identifier(obj["case_id"]), identifier(obj["variant"])


def check_ref(ref):
    keys(ref, REF, "reference")
    identifier(ref["writer"])
    for k in ("seq", "through_len", "cursor_end", "loss_end"):
        uint(ref[k])
    for k in ("previous", "through_sha256", "proof"):
        digest(ref[k])


def check_birth(birth):
    keys(birth, BIRTH, "birth")
    for k in ("pid", "gid", "uid", "start_ticks"):
        uint(birth[k])
    digest(birth["exe_sha256"])
    equal("cred_source", "proc_status_real", birth["cred_source"])


def check_clock(clock):
    if isinstance(clock, dict) and clock.keys() < CLOCK and "sample_seq" in clock:
        for value in clock.values():
            uint(value)
        if {"m0", "m1"} <= clock.keys():
            width = clock["m1"] - clock["m0"]
            require(0 <= width <= 5_000_000, "clock_bracket", [0, 5_000_000], width)
        raise Refusal("BLOCKED", "clock", sorted(CLOCK),
                      dict(missing=sorted(CLOCK - clock.keys()), sample=clock))
    keys(clock, CLOCK, "clock")
    for v in clock.values():
        uint(v)
    width = clock["m1"] - clock["m0"]
    require(0 <= width <= 5_000_000, "clock_bracket", [0, 5_000_000], width)


def clock_distance(first, second):
    for clock in (first, second):
        check_clock(clock)
    for k in ("r", "b"):
        a, b = first[k] - first["m1"], first[k] - first["m0"]
        c, d = second[k] - second["m1"], second[k] - second["m0"]
        require(all(I64_MIN <= x <= I64_MAX for x in (a, b, c, d)),
                "clock_arithmetic", [I64_MIN, I64_MAX], [a, b, c, d])
        distance = max(0, c - b, a - d)
        require(distance <= 10_000_000, "clock_distance", 10_000_000,
                {"kind": k, "first": [a, b], "second": [c, d], "distance": distance})


PAYLOADS = {
    "stage_pin": "stage item producer decision expected_source actual_source expected actual comparison read_call",
    "start": "manifest_ref rubric_ref fixture root root_mnt_id pin_chain ticks_per_sec pidns_ino mntns_ino kernel_release run_start_ns run_deadline_ns",
    "claim": "operand_ref claim_stat open_call write_call file_sync dir_sync launch_count_before",
    "setup": "role op requested observed call",
    "handle": "observer role birth proc_before proc_after pidfd_number poll_call open_call",
    "gate": "action owner pipe_dev pipe_ino end fd access_mode permit_bytes call",
    "native": "call",
    "writer_inventory": "cut observer target_role target_birth barrier_ref original_ids slots slot_count list_sha256 enum_call",
    "post_close": "original writer_birth pre_inventory_ref closed_slot close_call observer_birth departure_ref live_inventory_refs terminal_refs",
    "stop": "stop stop_ns",
    "clone_entry": "stop stop_ns creator flags site_map",
    "birth_event": "stop stop_ns creator child_pid_from_msg",
    "birth_stop": "stop stop_ns task observed_child_pid",
    "clone_return": "stop stop_ns creator child_pid_from_return",
    "birth_join": "creator child fork_ref initial_ref return_ref task handle_ref",
    "exec_entry": "stop stop_ns task exec_fd exec_flags envp_word path_literal argv_table argv_literals pre_fd_list list_sha256",
    "exec_event": "stop stop_ns task former_tid image post_fd_list list_sha256",
    "exec_return": "stop stop_ns",
    "open_entry": "stop stop_ns task exe site_map dirfd path_literal flags mode cwd cwd_mnt_id",
    "open_return": "stop stop_ns task exe site_map slot",
    "hold_entry": "stop stop_ns task exe site_map clock_id flags timespec_literal sec nsec rem_word fd",
    "hold_return": "stop stop_ns task exe site_map fd",
    "held_close": "stop stop_ns task exe fd proc_syscall_nr proc_syscall_arg0 registration_ref",
    "holder_held": "task exe slot generation_ref proc_syscall_nr proc_syscall_arg0 registration_ref held_ref sample_call",
    "close_return": "stop stop_ns task fd lookup_call handle_ref",
    "exit_entry": "stop stop_ns status_arg",
    "exit_event": "stop stop_ns",
    "peer_socket": "side registered_birth socket_stat socket_type passcred peer_pid peer_uid peer_gid start_ticks handle_ref call",
    "registration": "subject reader holder tid fd challenge edge phase",
    "checkpoint": "cut original",
    "resume": "purpose request target_tid stop_ref resume_begin_ns resume_end_ns resume_rc resume_errno begin_clock end_clock",
    "release_check": "response_ref stop_ref generation_ref proc_tid stat_state syscall_nr fd_number status_call stat_call syscall_call peer_handle_ref poll_call revents peer_live",
    "durable": "original append_call file_sync dir_sync fsynced_ns readback_call readback_end_ns read_bytes read_sha256",
    "original_check": "purpose original opened_stat opened_mnt_id open_call read_call completed_ns actual_length actual_sha256",
    "ack_sent": "packet registration_ref held_ref peer_socket_ref io sent_ns",
    "ack_received": "packet registration_ref held_ref peer_message_ref io received_ns check_call checked_ns original_check_refs",
    "consumed": "registration_ref held_ref ack_received_ref ack_sha256 challenge received_ns checked_ns deadline_ns",
    "peer_loss": "role last_live detected release_begin release_end ordering",
    "disarm": "cause_ref start_ns cleanup_deadline_ns",
    "kill": "role identity_ref signal call",
    "terminal": "role identity_ref wait_owner waitid_call si_pid si_code si_status",
    "reap": "role terminal_ref wait_owner waitpid_call raw_status",
    "shutdown": "cut source_tips counts uncovered fd_recheck name_recheck wait_refs gate_disposition kill_disposition end_ns",
    "missing": "class predicate operation source cut known_fields expected actual native_rc errno last_good last_cursor unknown_from_ns unknown_through_ns",
    "case_result": " ".join(sorted(RESULT)),
    "control_evidence": " ".join(sorted(COPY)),
    "result_review": "reviewer utc reviewer_birth verdict_ref reopened_seals row_results facility_limits unknowns held_points lv_dq_credit scope decision",
    "driver_custody_copy": "length sha256 bytes_hex",
    "row_decision": "row predicate source_refs expected actual comparison disposition reason",
}
PAYLOADS.update(peer_message=PAYLOADS["peer_socket"] + " scm_pid scm_uid scm_gid msg_flags cred_count rights_count other_count byte_count",
                consume_durable=PAYLOADS["durable"] + " consumed_ns", response_sent=PAYLOADS["ack_sent"] + " consume_ref",
                consume_received=PAYLOADS["ack_received"] + " consume_ref", violation=PAYLOADS["missing"])


def check_payload(row):
    kind = row["kind"]
    data = row["data"]
    require(kind in PAYLOADS, "record_kind", sorted(PAYLOADS), kind)
    require(type(data) is dict, "record_data", "object", type(data).__name__)
    fields = set(PAYLOADS[kind].split())
    if kind == "disarm" and row["writer"] == "driver":
        fields.update(("supervision_origin", "supervision_deadline_ns"))
    if kind == "native":
        call = data["call"]
        receipt_kind = {"reader": "durable", "holder": "consume_durable"}.get(row["writer"])
        if (receipt_kind and call["cut"] == receipt_kind and
                (call["op"], call["object"]) == ("fsync", "events.jsonl")):
            fields.add("receipt_append_call")
    if kind == "setup" and data.get("op") == "rt_sigaction" and row["writer"] in ("holder", "reader"):
        fields.add("startup_inventory")
        startup = data["startup_inventory"]
        keys(startup, {"enum_call", "slots"}, "startup_inventory")
        keys(startup["enum_call"], {"enumerators"}, "startup_enum_call")
        enumerated_residual(startup["slots"], startup["enum_call"]["enumerators"])
    if kind == "start" and row["writer"] == "reader":
        fields.add("leaf_mount")
        mount = data["leaf_mount"]
        keys(mount, {"comparison", "prepare", "run"}, "leaf_mount_fields")
        equal("leaf_mount_comparison", "observed_not_compared_across_stages", mount["comparison"])
        uint(mount["prepare"])
        uint(mount["run"])
    if kind in ("terminal", "reap") and "scheduled_exit" in data:
        fields.add("scheduled_exit")
        require(type(data.get("scheduled_exit")) is bool, "scheduled_exit", "boolean", data.get("scheduled_exit"))
    if kind == "stage_pin":
        if row["writer"] == "controls" and data.get("stage") == "controls" and "admission" in data:
            fields.add("admission")
        if (data.get("stage"), data.get("item")) == ("prepare", "sha256") and "custody_table" in data:
            fields.add("custody_table")
        if data.get("stage") == "authority" and data.get("item") == "authority_anchor":
            fields.add("authority_anchor")
        if (row["writer"], data.get("stage"), data.get("item")) == ("driver", "design", "sha256"):
            if "design_bytes_hex" in data:
                fields.add("design_bytes_hex")
    if kind == "writer_inventory" and data.get("cut") == "post_close":
        fields.add("departure_ref")
    if kind == "writer_inventory" and data.get("cut") not in ("pre_close", "post_close") and "owner_inventory" in data:
        fields.add("owner_inventory")
    if (kind == "writer_inventory" and row["writer"] == "driver"
            and data.get("cut") in ("pre_close", "post_close")
            and data.get("target_role") in ("reader", "holder")
            and data.get("barrier_ref", {}).get("writer") == data["target_role"]):
        fields.add("owner_inventory")
    if kind == "registration" and row["writer"] == "reader":
        fields.add("other_registration")
    if kind == "resume" and data.get("purpose") == "release_close":
        fields.update(("consume_ref", "release_check_ref"))
    if kind == "original_check" and row["writer"] == "holder":
        fields.add("actual_final_proof")
    if kind == "claim" and data.keys() < fields and fields - data.keys() <= CLAIM_CALLS.keys():
        claim_completions(data, data["operand_ref"]["bytes"])
    keys(data, fields, kind + "_fields")
    if kind in ("missing", "violation"):
        check_ref(data["last_good"])
    if kind == "stage_pin":
        keys(data["comparison"], {"predicate", "source", "field", "expected", "actual"}, "comparison")
    for name, value in data.items():
        if name == "call" or name.endswith("_call"):
            expected = CALL
            if name == "enum_call" and kind == "writer_inventory" and row["writer"] in ("reader", "holder") and data["cut"] == "pre_close":
                expected = CALL | {"enumerators"}
                enumerated_residual(data["slots"], value["enumerators"])
            keys(value, expected, "native_call")
            for clock in ("begin_clock", "end_clock"):
                check_clock(value[clock])


class Chain:
    """Validate framing and return full through-row references, always over original bytes."""

    def __init__(self, writer, controls=False):
        self.writer = writer
        self.controls = controls
        self.prefix = hashlib.sha256()
        self.length = 0
        self.seq = 0
        self.previous = sha(b"")
        self.cursors = {}
        self.task_sequences = {}
        self.binding = None

    def links(self):
        return dict(writer=self.writer, seq=self.seq + 1, previous=self.previous,
                    prefix_len=self.length, prior_prefix_sha256=self.prefix.hexdigest())

    def accept(self, raw):
        if self.writer in ("reader", "holder"):
            require(raw.isascii(), "encoding", "ASCII journal", sha(raw))
        require(self.length + len(raw) <= STREAM_MAX, "journal_bytes", STREAM_MAX,
                self.length + len(raw))
        row = decode_row(raw)
        keys(row, ENVELOPE | ({"control_owner"} if self.controls else set()), "envelope")
        if self.controls:
            owner(row["control_owner"])
        equal("schema_version", 1, row["schema_version"])
        equal("domain", DOMAIN, row["domain"])
        for name, value in self.links().items():
            equal(name, value, row[name])
        identifier(row["kind"])
        check_payload(row)
        identifier(row["source"])
        require(type(row["boot"]) is str and re.fullmatch(
            r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", row["boot"]),
            "boot", "UUID", row["boot"])
        for k in ("run_nonce", "stimulus_nonce"):
            if row[k] is not None:
                digest(row[k])
        session = row["boot"], row["run_nonce"], row["stimulus_nonce"]
        if self.binding:
            equal("stream_binding", self.binding, session)
        check_birth(row["actor"])
        if row["subject"] is not None:
            check_birth(row["subject"])
        check_clock(row["clock"])
        for k in ("cursor_start", "cursor_end", "loss_start", "loss_end", "from_ns", "through_ns"):
            uint(row[k])
        for begin, end in (("from_ns", "through_ns"), ("loss_start", "loss_end"),
                           ("cursor_start", "cursor_end")):
            require(row[begin] <= row[end], begin, row[begin], row[end])
        source = row["source"]
        equal("source_continuity", self.cursors.get(source, (0, 0)),
              (row["cursor_start"], row["loss_start"]))
        if row["tid"] is None:
            require(row["task_seq"] is None, "task_seq", None, row["task_seq"])
        else:
            tid = uint(row["tid"])
            task = row["subject"]
            key = (task["start_ticks"] if task else None, tid)
            equal("task_seq", self.task_sequences.get(key, 0) + 1, row["task_seq"])
            self.task_sequences[key] = row["task_seq"]
        self.cursors[source] = row["cursor_end"], row["loss_end"]
        self.binding = session
        self.seq += 1
        self.prefix.update(raw)
        self.previous = sha(raw)
        self.length += len(raw)
        ref = dict(writer=self.writer, seq=self.seq, previous=row["previous"], proof=self.previous,
                   through_len=self.length, through_sha256=self.prefix.hexdigest(),
                   cursor_end=row["cursor_end"], loss_end=row["loss_end"])
        return row, ref


def design_projection(projection, accepted, read):
    for name in ("bytes", "sha256"):
        equal("design_read_" + name, accepted.get(name), read.get(name))
    need(projection, "design_projection", accepted)
    raw = hexbytes(projection)
    equal("design_projection_length", accepted["bytes"], len(raw))
    measured = sha(raw)
    if measured != accepted["sha256"]:
        raise Refusal("FAIL", "design_projection_digest", accepted,
                      dict(bytes=len(raw), sha256=measured, design_bytes_hex=projection))
    return raw


def pin_names(real, baseline):
    equal("baseline_pin_names", real, baseline)
    equal("pin_name_order", sorted(set(tuple(pair) for pair in real)), real)
    for stage, item in real:
        identifier(stage)
        identifier(item)
    return real


def braces(token):
    match = re.search(r"\{([A-Za-z0-9_,]+)\}", token)
    if not match:
        yield token
        return
    for word in match[1].split(","):
        yield from braces(token[:match.start()] + word + token[match.end():])


def identifier_map(design, names):
    """Expand the two tables in the accepted design projection, in wire order."""
    equal("map_design_digest", DESIGN_SHA256, sha(design))
    header = "| case_id | variant tokens | Injection or boundary in the matrix |"
    parts = design.decode("utf-8").split(header)
    equal("map_table_count", 2, len(parts) - 1)
    original, supplement = [part.split("\n\n", 1)[0].splitlines()[2:] for part in parts[1:]]
    equal("map_supplement", [["B2", " ".join(PARKED_VARIANTS)]],
          [[cell.strip(" `") for cell in line.split("|")[1:3]] for line in supplement])
    pairs = []
    for line in original + supplement:
        match = re.fullmatch(r"\| ([BF][1-6]) \| `([^`]+)` \| .* \|", line)
        require(match is not None, "map_row", "case and variant tokens", line)
        case, tokens = match.groups()
        for token in tokens.split():
            if token == "missing_pin.P":
                variants = (f"missing_pin.{n}.{side}" for n in range(len(names))
                            for side in ("expected", "actual"))
            elif token == "writer_slot.W":
                variants = (f"writer_slot.{role}.{other}" for role, inheritors in (
                    ("driver", "driver holder reader helper subject"),
                    ("holder", "holder reader helper subject"),
                    ("reader", "reader helper subject")) for other in inheritors.split())
            else:
                variants = braces(token)
            pairs.extend((case, identifier(variant)) for variant in variants)
    equal("unique_pairs", len(pairs), len(set(pairs)))
    return pairs


def reconstruct(chunks, original, controls_pin_ref, controls_pin):
    """Check original and copied bytes before trusting owners or result positions."""
    equal("controls_length", controls_pin["bytes"], len(original))
    equal("controls_digest", controls_pin["sha256"], sha(original))
    array = load_canonical(original)
    require(type(array) is list and bool(array), "controls_array", "nonempty array", type(array).__name__)
    by_index = collections.defaultdict(list)
    for chunk in chunks:
        keys(chunk, COPY, "control_evidence")
        equal("controls_pin_ref", controls_pin_ref, chunk["controls_pin_ref"])
        index = uint(chunk["original_index"])
        require(index < len(array), "original_index", len(array), index)
        by_index[index].append(chunk)
    chain = Chain("controls", controls=True)
    decoded = []
    for i, item in enumerate(array):
        raw = hexbytes(item)
        row, ref = chain.accept(raw)
        parts = by_index[i]
        ranges = []
        next_offset = 0
        rebuilt = bytearray()
        for part in parts:
            equal("original_ref", ref, part["original_ref"])
            equal("original_kind", row["kind"], part["original_kind"])
            equal("row_length", len(raw), part["row_length"])
            length = uint(part["byte_count"])
            offset = uint(part["offset"])
            require(0 < length <= CHUNK_MAX and offset + length <= len(raw),
                    "chunk_bounds", [len(raw), CHUNK_MAX], [offset, length])
            payload = hexbytes(part["bytes_hex"])
            equal("byte_count", length, len(payload))
            ranges.append([offset, offset + length])
            if offset < next_offset:
                raise Refusal("FAIL", "copy_overlap", next_offset,
                              dict(index=i, ref=ref, ranges=ranges, offset=offset))
            next_offset = offset + length
            rebuilt.extend(payload)
        if len(rebuilt) != len(raw):
            raise Refusal("BLOCKED", "copy_coverage", [0, len(raw)],
                          dict(index=i, ref=ref, ranges=ranges))
        equal("copied_bytes", raw.hex(), rebuilt.hex())
        decoded.append((row, ref))
    copy_pin = sha(canonical([b"".join(hexbytes(p["bytes_hex"]) for p in by_index[i]).hex()
                              for i in range(len(array))]))
    equal("reconstructed_pin", controls_pin["sha256"], copy_pin)
    for i, (row, ref) in enumerate(decoded):
        target = owner(row["control_owner"])
        for part in by_index[i]:
            label = part["case_id"], part["variant"]
            if target != label:
                raise Refusal("FAIL", "copied_label", target,
                              dict(label=label, chunk=part, ref=ref, pin=controls_pin))
    return decoded


def validate_results(decoded, copied, expected, design):
    observations = {}
    by_sequence = {}
    positions = collections.defaultdict(list)
    copy_positions = collections.defaultdict(list)
    original_results = []
    for i, (row, ref) in enumerate(decoded):
        pair = owner(row["control_owner"])
        data = row["data"]
        if row["kind"] == "case_result":
            keys(data, RESULT, "case_result")
            equal("result_owner", pair, (data["case_id"], data["variant"]))
            positions[pair].append((i, ref))
            original_results.append(data)
        for target in data.get("evidence_rows", []):
            if type(target) is not dict or not (set(target) & {"through_sha256", "proof"}):
                continue
            check_ref(target)
            seen = observations.get(canonical(target))
            if seen is None and (target["writer"], target["seq"]) in by_sequence:
                raise Refusal("FAIL", "evidence_proof", by_sequence[target["writer"], target["seq"]], target)
            if seen is None:
                raise Refusal("BLOCKED", "evidence_lookup", target, dict(result=ref, found=False))
            if seen != pair and seen != BASELINE:
                raise Refusal("FAIL", "evidence_ownership", [pair, BASELINE],
                              dict(owner=seen, selected=target, result=ref))
        observations[canonical(ref)] = pair
        by_sequence[ref["writer"], ref["seq"]] = ref
    for i, data in enumerate(copied):
        copy_positions[(data["case_id"], data["variant"])].append(i)
    equal("copied_result_data", original_results, copied)
    missing = []
    for pair in sorted(set(positions) | set(expected)):
        found = positions[pair]
        wanted = int(pair in expected)
        if len(found) > wanted:
            raise Refusal("FAIL", "result_multiplicity", dict(pair=pair, count=wanted),
                          dict(original=found, copied=copy_positions[pair]))
        if len(found) < wanted:
            missing.append(pair)
    if missing:
        raise Refusal("BLOCKED", "expected_pair_coverage", missing,
                      dict(original=list(positions.items()), copied=list(copy_positions.items())))
    evidence = {canonical(ref): r for r, ref in decoded}
    baseline = {(r["data"]["stage"], r["data"]["item"]): (r["data"]["actual"], ref)
                for r, ref in decoded if owner(r["control_owner"]) == BASELINE and r["kind"] == "stage_pin"}
    names = list(baseline)
    values = {key: val for key, (val, _) in baseline.items()}
    budget = None
    for data in copied:
        for field in ("path", "gate", "counts", "unknowns"):
            equal("case_" + field, data["expected_" + field], data["actual_" + field])
        pair = data["case_id"], data["variant"]
        equal("frozen_case_path", expected_path(pair), data["expected_path"])
        equal("specified_control_cut", specified_cut(pair), data["cut"])
        equal("changed_field", pair[1], data["changed_field"])
        refs = data["evidence_rows"]
        need(refs or None, "control_observation", pair)
        observed = evidence[canonical(refs[-1])]
        equal("control_observation_owner", pair, owner(observed["control_owner"]))
        equal("control_reopened", refs[-1], data["reopened_ref"])
        equal("control_prefix", refs[-1], data["last_good"])
        path = {"violation": "FAIL", "missing": "BLOCKED", "stage_pin": "PASS"}.get(observed["kind"])
        equal("control_observed_path", path, data["actual_path"])
        operands = observed["data"]
        if path == "PASS":
            cut = boundary_cut(operands["actual"])
            expected_bound = bound_specification(pair, operands["actual"]["operands"])
            equal("boundary_specification", expected_bound, operands["expected"])
            equal("boundary_comparison", [expected_bound, operands["actual"]], [operands["comparison"][k] for k in ("expected", "actual")])
            equal("boundary_variant", pair[1], operands["item"])
        else:
            equal("observed_injection", pair[1], operands["predicate"])
            equal("injected_value", data["injected_value"], operands["known_fields"][0]["value"])
            equal("control_baseline", refs[0], operands["last_good"])
            cut = operands["cut"]
        equal("control_observed_cut", specified_cut(pair), cut)
        variant = pair[1]
        ordinal = int(variant.split(".")[1]) if variant.startswith("missing_pin.") else 0
        key = names[ordinal]
        equal("selected_baseline", baseline[key][1], refs[0])
        injection = dict(stage=key[0], item=key[1], side=variant.split(".")[-1], present=values[key],
                         absent=None) if variant.startswith("missing_pin.") else variant
        equal("specified_injection", injection, data["injected_value"])
        # Re-run deterministic comparisons with the reconstructed shared inputs.
        # Handoff descriptors have per-open kernel identities. Use the retained
        # bytes and actual identity for those two observations.
        if variant in ("final_handoff_absent", "final_departure_sample_absent"):
            replay_handoff(variant, operands)
        elif variant in COPY_FAULTS:
            replay_copy_fault(variant, operands["expected"], operands["actual"], expected)
        else:
            if variant.startswith("journal_bytes.") and budget is None:
                budget = capacity_control()
            try:
                value = control_operation(pair, names, values, refs[0], budget, design=design)
            except Refusal as exc:
                equal("replayed_comparison", [exc.disposition, exc.cut, exc.expected, exc.actual],
                      [path, cut, operands["expected"], operands["actual"]])
            else:
                equal("replayed_comparison", ["PASS", value], [path, operands["actual"]])
        gate, counts, native = observed_effects(pair, observed)
        equal("replayed_gate", gate, data["actual_gate"])
        equal("replayed_counts", counts, data["actual_counts"])
        equal("required_counts", required_counts(pair), counts)
        equal("replayed_unknowns", sorted(k for k,v in counts.items() if v is None), data["actual_unknowns"])
        equal("replayed_calls", native, data["native_outcomes"])
        equal("case_rc", 0, data["case_rc"])


def verdict(dispositions):
    for priority in ("FAIL", "BLOCKED", "PENDING", "NOT-RUN"):
        if priority in dispositions:
            return priority
    return "PASS"


def checkpoint_budget(rows, checkpoint_ref=None):
    starts = [(r, q) for r, q in rows if r["kind"] == "start"]
    checkpoints = [(r, q) for r, q in rows if r["kind"] == "checkpoint" and r["data"]["cut"] == "start"]
    for name, found in (("reader_start", starts), ("reader_checkpoint", checkpoints)):
        need(found or None, name, 1)
        equal(name + "_count", 1, len(found))
    (start, start_ref), (checkpoint, ref) = starts[0], checkpoints[0]
    if checkpoint_ref is not None:
        equal("start_checkpoint_ref", checkpoint_ref, ref)
    equal("checkpoint_predecessor", start_ref, checkpoint["data"]["original"]["ref"])
    origin = uint(checkpoint["from_ns"])
    equal("checkpoint_origin", [origin, origin], [start["from_ns"], start["data"]["run_start_ns"]])
    limit = uint(origin + 10_000_000_000)
    equal("checkpoint_deadline", limit, start["data"]["run_deadline_ns"])
    return origin, limit


def checked_deadline(arm_ns, start_ns):
    arm_ns = uint(arm_ns)
    start_ns = uint(start_ns)
    return min(uint(arm_ns + 2_000_000_000), uint(start_ns + 10_000_000_000))


def deadline_check(now, arm, start, cut, issued):
    limit = checked_deadline(arm, start)
    margin = limit - uint(now)
    measured = dict(now=now, arm_ns=arm, run_start_ns=start, issued=issued, margin_ns=margin)
    if margin <= 0:
        raise Refusal("FAIL" if issued else "BLOCKED", cut, {"before": limit},
                      measured)
    require(margin > 0, cut, {"before": limit}, measured)
    return margin


def deadline_from_calls(now, arm, start, action, calls):
    issued = [call for call in calls if call["cut"] == action]
    try:
        return deadline_check(now, arm, start, action, bool(issued))
    except Refusal as exc:
        raise Refusal(exc.disposition, exc.cut, exc.expected, dict(exc.actual, calls=list(calls))) from exc


def one_call(call, op=None):
    keys(call, CALL, "native_call")
    if op:
        equal("native_operation", op, call["op"])
    for name in ("begin_clock", "end_clock"):
        check_clock(call[name])
    begin, end = uint(call["begin_ns"]), uint(call["end_ns"])
    require(begin <= end, "call_order", begin, end)
    native_result(call["cut"], op or call["op"], call["rc"], call["errno"], call)


def native_result(cut, operation, rc, error, observation):
    if rc is None:
        raise Refusal("BLOCKED", cut, operation, observation)
    if rc == -1:
        uint(error)
        raise Refusal("BLOCKED", cut, operation, observation)
    require(error is None, "success_errno", {"errno": None}, {"rc": rc, "errno": error})


def syscall_info_result(stop):
    # The reader serializes the native syscall-info return as Stop.info_len.
    native_result("PTRACE_GET_SYSCALL_INFO", "PTRACE_GET_SYSCALL_INFO", stop.get("info_len"), None, stop)


def final_custody(fd, identity, copies=None, observation=None):
    import fcntl
    need(fd, "final_handoff_absent", identity)
    st = os.fstat(fd)
    dev_ino_mount = (st.st_dev, st.st_ino, fd_mount(fd))
    equal("driver_custody_identity", identity, dev_ino_mount)
    bits = fcntl.F_SEAL_WRITE | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_GROW | fcntl.F_SEAL_SEAL
    state = observation if observation is not None else {}
    state.update(identity=list(dev_ino_mount), size=st.st_size, required_seals=bits)
    try:
        state["seals"] = fcntl.fcntl(fd, fcntl.F_GET_SEALS)
    except OSError as exc:
        state.update(seals=None, seal_errno=exc.errno)
    data = os.pread(fd, min(st.st_size, STREAM_MAX), 0)
    if copies is not None:
        for offset in range(0, len(data), CHUNK_MAX):
            chunk = data[offset:offset + CHUNK_MAX]
            copies.append(dict(offset=offset, length=len(chunk), sha256=sha(chunk), bytes_hex=chunk.hex()))
    require(st.st_size <= STREAM_MAX, "journal_bytes", STREAM_MAX, st.st_size)
    if len(data) < st.st_size:
        raise Refusal("BLOCKED", "handoff_pread", st.st_size, len(data))
    rows = []
    chain = Chain("driver_custody")
    for raw in data.splitlines(keepends=True):
        rows.append(chain.accept(raw))
    if len(rows) < 2:
        raise Refusal("BLOCKED", "final_inventory", 2, [r for _, r in rows])
    equal("handoff_rows", 2, len(rows))
    if observation is None:
        check_handoff_seals(state)
    return dict(length=len(data), sha256=sha(data), bytes_hex=data.hex()), rows


def check_handoff_seals(state):
    seals = need(state.get("seals"), "driver_custody_seals", state)
    bits = state["required_seals"]
    require(seals & bits == bits, "driver_custody_seals", bits, seals)
    return state


def departure(inventory):
    if inventory["kind"] == "missing":
        missing = inventory["data"]
        if missing["predicate"] == "driver_self_inventory.through_ns":
            raise Refusal("BLOCKED", "departure_order", missing["expected"], missing)
        fields = {item["field"]: item["value"] for item in missing["known_fields"]}
        return need(fields.get("departure_ns"), "departure_order", "driver departure")
    equal("inventory_kind", "writer_inventory", inventory["kind"])
    return uint(inventory["through_ns"])


def origin_clocks(rows):
    # sample_seq is assigned at acquisition and survives deferred append.
    samples = {}
    for row, _ in rows:
        clocks = [row["clock"]]
        # A driver census can embed another owner's observations. Only the
        # envelope and the local producer's native calls share a sequence.
        if row.get("writer") in ("holder", "reader"):
            for value in row["data"].values():
                if isinstance(value, dict) and CALL <= value.keys():
                    equal("native_clock_bounds", [value["begin_clock"]["m1"], value["end_clock"]["m0"]],
                          [value["begin_ns"], value["end_ns"]])
                    clocks.extend((value["begin_clock"], value["end_clock"]))
            if row["kind"] == "resume":
                clocks.extend(row["data"][field] for field in ("begin_clock", "end_clock"))
        for clock in clocks:
            check_clock(clock)
            seq = clock["sample_seq"]
            if seq in samples:
                equal("origin_clock_identity", samples[seq], clock)
            samples[seq] = clock
    ordered = [samples[seq] for seq in sorted(samples)]
    for first, second in zip(ordered, ordered[1:]):
        require(first["m1"] <= second["m0"], "monotonic_regression", first, second)
        clock_distance(first, second)


def registered_exit(events, registration, enrolled, *, exit_status=0):
    """The image can change at exec. Boot, PID and start ticks bind the task."""
    check_birth(enrolled)
    found = []
    for event, ref in events:
        target = event["subject"]
        if event["writer"] == "reader" and target and (
                event["boot"], event["run_nonce"], event["stimulus_nonce"],
                target["pid"], target["start_ticks"]) == (
                registration["boot"], registration["run_nonce"], registration["stimulus_nonce"],
                enrolled["pid"], enrolled["start_ticks"]):
            for field in ("uid", "gid", "cred_source"):
                equal("exit_registered_" + field, enrolled[field], target[field])
            found.append((event, ref))
    need(found or None, "exit_event", enrolled)
    equal("exit_event_count", 1, len(found))
    event, ref = found[0]
    equal("exit_envelope_tid", enrolled["pid"], event["tid"])
    require(uint(event["task_seq"]) > 0, "exit_task_seq", "positive", event["task_seq"])
    stop = event["data"]["stop"]
    equal("exit_event_tid", enrolled["pid"], stop["wait_tid"])
    equal("exit_event", 6, stop["event_code"])
    equal("exit_event_status", (6 << 16) | (5 << 8) | 0x7f, stop["raw_wait_status"])
    message = uint(stop["event_msg"])
    if exit_status is not None:
        equal("exit_event_message", exit_status, message)
    return ref


def exit_continuation(resumes, event, ref):
    selected = [r for r, _ in resumes if r["writer"] == ref["writer"] and r["data"]["stop_ref"] == ref]
    need(selected or None, "exit_only_resume", ref)
    equal("exit_continuation_count", 1, len(selected))
    row, data = selected[0], selected[0]["data"]
    equal("exit_continuation_task", [event["boot"], event["subject"], event["tid"]],
          [row["boot"], row["subject"], row["tid"]])
    equal("exit_continuation", ["exit_only", 7, event["tid"], 0, None],
          [data["purpose"], data["request"], data["target_tid"], data["resume_rc"], data["resume_errno"]])
    require(row["seq"] > event["seq"] and row["task_seq"] > event["task_seq"]
            and data["resume_begin_ns"] >= event["through_ns"], "exit_continuation_order",
            [event["seq"], event["task_seq"], event["through_ns"]], [row["seq"], row["task_seq"], data["resume_begin_ns"]])

    return row


def bound_wait_call(row, field, role, phase, rc):
    call = row["data"][field]
    one_call(call, "waitid" if phase == "terminal" else "waitpid")
    equal("wait_call_binding", [role, phase, rc, row["from_ns"], row["through_ns"]],
          [call["object"], call["cut"], call["rc"], call["begin_ns"], call["end_ns"]])
    equal("wait_call_clocks", [call["begin_ns"], call["end_ns"], row["clock"]],
          [call["begin_clock"]["m1"], call["end_clock"]["m0"], call["end_clock"]])
    clock_distance(call["begin_clock"], call["end_clock"])
    return call


def wait_sequence(rows, role, task, owner, *, resumed=None, cutoff=U64_MAX):
    """Check one original's pending calls, completed inspection and separate reap."""
    pid = task["pid"]
    last = resumed["data"]["resume_end_ns"] if resumed else 0
    terminal = reap = None
    for row, ref in rows:
        kind, data = row["kind"], row["data"]
        pending = kind == "native" and (data["call"]["cut"] in ("terminal", "reap")
                                        or data["call"]["op"] in ("waitid", "waitpid"))
        if not pending and kind not in ("terminal", "reap"):
            continue
        target = data["call"]["object"] if pending else data["role"]
        if target != role and row["tid"] != pid:
            continue
        equal("wait_task_binding", [role, owner, task, pid],
              [target, row["actor"], row["subject"], row["tid"]])
        phase = "reap" if terminal else "terminal"
        expected = "native" if pending else phase
        require(reap is None and kind == expected, "owned_wait_order", phase, kind)
        if resumed:
            require(row["seq"] > resumed["seq"], "wait_after_continuation", resumed["seq"], ref)
        field = "call" if pending else "waitid_call" if kind == "terminal" else "waitpid_call"
        call = bound_wait_call(row, field, role, phase, pid if kind == "reap" else 0)
        require(last <= call["begin_ns"] <= call["end_ns"] <= cutoff, "owned_wait_interval",
                [last, cutoff], call)
        last = call["end_ns"]
        if pending:
            keys(data, {"call"}, "native_fields")
            continue
        equal("wait_owner", owner, data["wait_owner"])
        if kind == "terminal":
            equal("terminal_pid", pid, data["si_pid"])
            terminal_status(data)
            terminal = row, ref
        else:
            equal("terminal_ref", terminal[1], data["terminal_ref"])
            reconcile_reap(terminal[0]["data"], data["raw_status"], call)
            reap = row, ref
    return terminal, reap


def reader_death_sequence(rows, role, registration, enrolled, cutoff=U64_MAX):
    events = [(r, q) for r, q in rows if r["kind"] == "exit_event"]
    kills = [(r, q) for r, q in rows if r["kind"] == "kill" and r["data"]["role"] == role]
    expected_status = 0
    index = {canonical(q): r for r, q in rows}
    if kills:
        kill, _ = unique_witness("fatal_kill", kills)
        data = kill["data"]
        handle = ref_lookup(index, data["identity_ref"])
        equal("fatal_kill_binding", ["handle", role, enrolled, registration["actor"], enrolled["pid"], 9],
              [handle["kind"], handle["data"]["role"], handle["data"]["birth"], kill["actor"], kill["tid"], data["signal"]])
        one_call(data["call"], "pidfd_send_signal")
        equal("fatal_kill_call", [role, 0], [data["call"]["object"], data["call"]["rc"]])
        # On teardown the actual reap supplies the comparison for GETEVENTMSG.
        expected_status = None
    ref = registered_exit(events, registration, enrolled, exit_status=expected_status)
    event = ref_lookup(index, ref)
    if kills:
        equal("fatal_exit_task", kill["subject"], event["subject"])
        require(kill["seq"] < event["seq"] and data["call"]["end_ns"] <= event["from_ns"],
                "fatal_exit_order", kill["seq"], ref)
    resumed = exit_continuation([(r, q) for r, q in rows if r["kind"] == "resume"], event, ref)
    term, reap = wait_sequence(rows, role, event["subject"], registration["actor"], resumed=resumed, cutoff=cutoff)
    need(term and reap, role + "_wait", "terminal and reap")
    if kills:
        equal("fatal_terminal_handle", kill["data"]["identity_ref"], term[0]["data"]["identity_ref"])
    equal("exit_message_status", event["data"]["stop"]["event_msg"], reap[0]["data"]["raw_status"])
    return term, reap, bool(kills)


def close_barrier(post_row, index, driver_birth, live_roles, *, unborn=()):
    post = post_row["data"]
    selector = need(post.get("departure_ref"), "departure_selector", "departure_ref")
    pre_ref = post["pre_inventory_ref"]
    expected = dict(barrier_ref=pre_ref, observer_birth=driver_birth,
                    endpoint="driver_self_inventory.through_ns")
    for key, value in expected.items():
        equal("departure_" + key, value, selector.get(key))
    equal("departure_selector", expected, selector)
    equal("close_observer", driver_birth, post["observer_birth"])
    equal("post_close_actor", driver_birth, post_row["actor"])
    pre = ref_lookup(index, pre_ref)
    equal("pre_close_writer", post["original"]["writer"], pre["writer"])
    equal("pre_close_kind", "writer_inventory", pre["kind"])
    equal("pre_close_cut", "pre_close", pre["data"]["cut"])
    equal("closing_birth", post["writer_birth"], pre["data"]["target_birth"])
    equal("closing_actor", post["writer_birth"], pre["actor"])
    equal("closing_ref", pre_ref, post["original"]["ref"])
    equal("closing_slot", [[post["original"]["writer"], post["closed_slot"]]],
          writable_slots([pre["data"]], post["original"]))
    session = [post_row[k] for k in ("boot", "run_nonce", "stimulus_nonce")]
    equal("pre_close_session", session, [pre[k] for k in ("boot", "run_nonce", "stimulus_nonce")])
    close = post["close_call"]
    one_call(close, "close")
    equal("writer_close_rc", 0, close["rc"])
    live = {}
    for entry in post["live_inventory_refs"]:
        role = entry["role"]
        require(role not in live, "inventory_multiplicity", 1, entry)
        row = ref_lookup(index, entry["ref"])
        equal("inventory_session", session, [row[k] for k in ("boot", "run_nonce", "stimulus_nonce")])
        equal("inventory_writer", post_row["writer"], row["writer"])
        equal("inventory_actor", driver_birth, row["actor"])
        fields = row["data"]
        if row["kind"] == "missing":
            fields = {item["field"]: item["value"] for item in fields["known_fields"]}
        else:
            equal("inventory_kind", "writer_inventory", row["kind"])
        for key, value in (("cut", "post_close"), ("observer", driver_birth),
                           ("barrier_ref", pre_ref), ("departure_ref", expected),
                           ("target_role", role), ("target_birth", entry["birth"])):
            equal("live_inventory_" + key, value, fields.get(key))
        if role == "driver":
            equal("departure_target", driver_birth, entry["birth"])
        if role == post["original"]["writer"]:
            equal("closed_target", post["writer_birth"], entry["birth"])
        live[role] = (row, fields)
    for role in live_roles:
        need(live.get(role), "missing_live_inventory", role)
    equal("close_live_roles", sorted(live_roles), sorted(live))
    # A selector is resolved against the original, including rows omitted by
    # the referring post_close. Missing inventory projections carry the same fields.
    candidates = []
    for key, original_row in index.items():
        if (original_row["writer"] != post_row["writer"] or original_row["actor"] != driver_birth
                or [original_row[k] for k in ("boot", "run_nonce", "stimulus_nonce")] != session):
            continue
        fields = original_row["data"]
        if original_row["kind"] == "missing":
            fields = {item["field"]: item["value"] for item in fields["known_fields"]}
        elif original_row["kind"] != "writer_inventory":
            continue
        if (fields.get("cut") == "post_close" and fields.get("barrier_ref") == pre_ref
                and fields.get("observer") == driver_birth and fields.get("target_birth") == driver_birth):
            candidates.append(load_canonical(key))
    equal("departure_inventory_multiplicity", [next(e["ref"] for e in post["live_inventory_refs"]
                                                   if e["role"] == "driver")], candidates)
    self_row = live["driver"][0]
    absent = self_row["kind"] == "missing" and self_row["data"]["predicate"] == "driver_self_inventory.through_ns"
    end = None if absent else departure(self_row)
    owner = post["original"]["writer"]
    if owner in ("reader", "holder") and end is not None:
        compare_owner_inventory(live[owner][1], selector, end)
    for row, fields in live.values():
        enum = fields["enum_call"]
        one_call(enum)
        require(close["end_ns"] <= enum["begin_ns"] <= enum["end_ns"] and (end is None or enum["end_ns"] <= end),
                "departure_order", end, [close, enum])
    check_original_slots([fields for _, fields in live.values()], post["original"])
    exited = []
    for entry in post["terminal_refs"]:
        terminal = ref_lookup(index, entry["ref"])
        role = entry["role"]
        equal("terminal_kind", "terminal", terminal["kind"])
        equal("terminal_session", session, [terminal[k] for k in ("boot", "run_nonce", "stimulus_nonce")])
        term = terminal["data"]
        equal("terminal_role", role, term["role"])
        target = ref_lookup(index, term["identity_ref"])
        equal("terminal_birth", entry["birth"], target["data"]["birth"])
        equal("terminal_pid", entry["birth"]["pid"], term["si_pid"])
        one_call(term["waitid_call"], "waitid")
        equal("terminal_rc", 0, term["waitid_call"]["rc"])
        require(end is None or term["waitid_call"]["end_ns"] <= end, "terminal_after_departure", end, term["waitid_call"])
        exited.append(role)
    expected_exited = sorted({"driver", "reader", "holder", "helper", "subject"} - set(live_roles) - set(unborn))
    for role in expected_exited:
        need(role if role in exited else None, "missing_terminal", role)
    equal("closed_terminal_roles", expected_exited, exited)
    return departure(self_row)


def fd_mount(fd):
    for line in Path(f"/proc/self/fdinfo/{fd}").read_bytes().splitlines():
        if line.startswith(b"mnt_id:"):
            return uint(int(line.split()[1]))
    raise Refusal("BLOCKED", "fdinfo_mnt_id", "mnt_id", None)


def file_stat(st):
    sec, nsec = divmod(st.st_mtime_ns, 1_000_000_000)
    return dict(dev=st.st_dev, ino=st.st_ino, uid=st.st_uid, gid=st.st_gid,
                mode=st.st_mode, nlink=st.st_nlink, size=st.st_size, mtime_sec=sec, mtime_nsec=nsec)


def read_leaf(directory, name, limit, mode=None, *, pread=None, open_file=os.open):
    require("/" not in name and name not in ("", ".", ".."), "leaf_name", "single name", name)
    fd = open_file(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK, dir_fd=directory)
    try:
        st = os.fstat(fd)
        require(stat.S_ISREG(st.st_mode), "regular_leaf", "regular", st.st_mode)
        if mode is not None:
            equal("leaf_mode", mode, stat.S_IMODE(st.st_mode))
            equal("leaf_owner", os.getuid(), st.st_uid)
            equal("leaf_nlink", 1, st.st_nlink)
        require(st.st_size <= limit, "file_limit", limit, st.st_size)
        if pread is None:
            raw = bytearray()
            while len(raw) <= limit:
                piece = os.read(fd, min(1 << 20, limit + 1 - len(raw)))
                if not piece:
                    break
                raw.extend(piece)
        else:
            raw = pread(fd, st.st_size)
        require(len(raw) <= limit, "file_limit", limit, len(raw))
        equal("leaf_stat", file_stat(st), file_stat(os.fstat(fd)))
        equal("leaf_length", st.st_size, len(raw))
        return bytes(raw), dict(stat=file_stat(st), mnt_id=fd_mount(fd), bytes=len(raw), sha256=sha(raw))
    finally:
        os.close(fd)


def private_dir(dfd, name, create=False):
    if create:
        os.mkdir(name, mode=0o700, dir_fd=dfd)
        os.fsync(dfd)
    fd = os.open(name, DIRECTORY, dir_fd=dfd)
    try:
        st = os.fstat(fd)
        equal("directory_mode", 0o700, stat.S_IMODE(st.st_mode))
        equal("directory_owner", os.getuid(), st.st_uid)
    except BaseException:
        os.close(fd)
        raise
    return fd


def exclusive_leaf(dfd, name, data, mode=0o600):
    fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_WRONLY,
                 mode, dir_fd=dfd)
    with os.fdopen(fd, "wb") as f:
        os.fchmod(f.fileno(), mode)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.fsync(dfd)


def predecessor_file(stage, path, read):
    try:
        return read()
    except FileNotFoundError as exc:
        raise Refusal("BLOCKED", "predecessor_open", path,
                      dict(stage=stage, path=path, operation="openat", rc=-1, errno=exc.errno)) from exc


def design_acceptance_date(review):
    equal("review_date", "2026-12-16", review.get("date"))


def accepted_design(dfd):
    design, pin = read_leaf(dfd, "design.txt", ROW_LIMIT - 1, 0o600)
    equal("design_pin", DESIGN_SHA256, pin["sha256"])
    review = private_dir(dfd, "review")
    try:
        raw, review_pin = predecessor_file("design_review", "review/design.json",
            lambda: read_leaf(review, "design.json", ROW_LIMIT - 1, 0o600))
    finally:
        os.close(review)
    accepted = decode_row(raw)
    equal("design_length", pin["bytes"], accepted["design"]["bytes"])
    equal("design_digest", pin["sha256"], accepted["design"]["sha256"])
    equal("design_decision", "ACCEPTED", accepted["decision"])
    design_acceptance_date(accepted)
    equal("review_digest", REVIEW_SHA256, accepted["review"]["sha256"])
    equal("design_rubric", {f"AM-{i}": True for i in range(1, 10)}, accepted["review"]["rubric"])
    equal("owner_anchor", "1582309940456849501", accepted["acceptance_basis"]["owner_message"])
    for name, value in (("decision", "ACCEPT"), ("must", 0), ("should", 1)):
        equal("review_" + name, value, accepted["review"][name])
    return design, pin, accepted, review_pin


def sample(seq):
    import time
    m0 = time.clock_gettime_ns(time.CLOCK_MONOTONIC)
    r = time.clock_gettime_ns(time.CLOCK_REALTIME)
    b = time.clock_gettime_ns(time.CLOCK_BOOTTIME)
    m1 = time.clock_gettime_ns(time.CLOCK_MONOTONIC)
    return dict(sample_seq=seq, m0=m0, r=r, b=b, m1=m1)


def birth(pid):
    with open(f"/proc/{pid}/stat", "rb") as f:
        before = f.read().rsplit(b") ", 1)[1].split()[19]
    uid = gid = None
    with open(f"/proc/{pid}/status", "rb") as f:
        for line in f:
            if line.startswith(b"Uid:"):
                uid = int(line.split()[1])
            elif line.startswith(b"Gid:"):
                gid = int(line.split()[1])
    with open(f"/proc/{pid}/exe", "rb") as f:
        image = hashlib.file_digest(f, "sha256").hexdigest()
    with open(f"/proc/{pid}/stat", "rb") as f:
        after = f.read().rsplit(b") ", 1)[1].split()[19]
    equal("birth_ticks", int(before), int(after))
    return dict(pid=pid, start_ticks=int(after), exe_sha256=image,
                uid=need(uid, "real_uid", "proc_status_real"),
                gid=need(gid, "real_gid", "proc_status_real"), cred_source="proc_status_real")


def file_pin(path):
    with open(path, "rb") as f:
        first = file_stat(os.fstat(f.fileno()))
        digest_value = hashlib.file_digest(f, "sha256").hexdigest()
        last = file_stat(os.fstat(f.fileno()))
        equal("stat_across_hash", first, last)
        return dict(stat=first, mnt_id=fd_mount(f.fileno()), bytes=last["size"], sha256=digest_value)


def elf_projections(image, role, symbols):
    import struct
    header = struct.unpack_from("<16sHHIQQQIHHHHHH", image)
    ident, elf_type, machine, version, entry, phoff, _, _, _, phsize, phnum, *_ = header
    equal("elf_ident", [127, 69, 76, 70, 2, 1], list(ident[:6]))
    equal("elf_type", 2, elf_type)
    equal("elf_machine", 62, machine)
    equal("elf_version", 1, version)
    equal("phentsize", 56, phsize)
    segments = []
    for i in range(phnum):
        ty, flags, off, va, _, size, memsz, align = struct.unpack_from("<IIQQQQQQ", image, phoff + i * phsize)
        require(ty != 3, "elf_interp", "absent", ty)
        if ty == 1:
            require(size <= memsz and off + size <= len(image), "elf_segment", len(image), [off, size])
            segments.append(dict(flags=flags, offset=off, address=va, bytes=size, memory=memsz, align=align))
    entries = [s for s in segments if s["flags"] & 1 and s["address"] <= entry < s["address"] + s["bytes"]]
    equal("entry_segment_count", 1, len(entries))
    sites = {}
    literals = {}
    for name, (address, size, typ) in symbols.items():
        if not name.startswith(role + "_") and name not in ("fixture_path", "sleep_interval", "exec_path", "subject_name", "subject_argv"):
            continue
        ranges = [s for s in segments if s["address"] <= address < s["address"] + s["bytes"]]
        equal("symbol_segment_count", 1, len(ranges))
        seg = ranges[0]
        offset = seg["offset"] + address - seg["address"]
        if typ == "OBJECT":
            require(not (seg["flags"] & 2), "literal_mapping", "read only", seg)
            literals[name] = dict(address=address, offset=offset, length=size, hex=image[offset:offset + size].hex())
        elif typ == "NOTYPE":
            equal("syscall_opcode", "0f05", image[offset:offset + 2].hex())
            sites[name] = dict(address=address, offset=offset, ip=address + 2, hex="0f05")
    return dict(type="EXEC", machine="x86_64", entry=entry, interp=False, pie=False,
                segments=segments, sites=sites, literals=literals)


def measured_symbols(image):
    """Read global symbol names and ranges from the reopened amd64 ELF."""
    import struct
    shoff, = struct.unpack_from("<Q", image, 40)
    entsize, count = struct.unpack_from("<HH", image, 58)
    equal("elf_shentsize", 64, entsize)
    sections = [struct.unpack_from("<IIQQQQIIQQ", image, shoff + i * entsize) for i in range(count)]
    result = {}
    for _, kind, _, _, offset, length, link, _, _, stride in sections:
        if kind != 2:
            continue
        equal("elf_symentsize", 24, stride)
        strings_offset, strings_length = sections[link][4:6]
        strings = image[strings_offset:strings_offset + strings_length]
        for pos in range(offset, offset + length, stride):
            n, info, other, section, address, size = struct.unpack_from("<IBBHQQ", image, pos)
            if info >> 4 not in (1, 2) or other or not section:
                continue
            name = strings[n:strings.index(b"\0", n)].decode("ascii")
            result[name] = address, size, {0: "NOTYPE", 1: "OBJECT", 2: "FUNC"}.get(info & 15)
    return result


def prepare(dfd):
    import fcntl
    import subprocess
    design, design_pin, accepted, review_pin = accepted_design(dfd)
    try:
        bfd = private_dir(dfd, "build", create=True)
    except FileExistsError:
        bfd = private_dir(dfd, "build")
    build = JOURNAL / "build"
    compiler = "/usr/bin/gcc"
    inspector = "/usr/bin/readelf"
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    observer = birth(os.getpid())
    commands = []
    def command(argv, capture=False):
        before = sample(len(commands) * 2 + 1)
        proc = subprocess.run(argv, cwd=ROOT, env={"LC_ALL": "C", "PATH": "/usr/bin:/bin", "TMPDIR": str(build)},
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                              check=False)
        after = sample(len(commands) * 2 + 2)
        commands.append(dict(argv=[s.replace(str(JOURNAL), f"E/{JOURNAL.name}") for s in argv],
                             begin_clock=before, end_clock=after, boot=boot, observer=observer,
                             exit_code=proc.returncode if proc.returncode >= 0 else None,
                             signal=-proc.returncode if proc.returncode < 0 else None))
        equal("build_command_exit", 0, proc.returncode)
        return proc.stdout.decode("ascii") if capture else ""
    try:
        fcntl.flock(bfd, fcntl.LOCK_EX)
        def unlink_stale(name):
            try:
                os.unlink(name, dir_fd=bfd)
            except FileNotFoundError:
                return
            os.fsync(bfd)

        unlink_stale("manifest.json")
        version = command([compiler, "--version"], True).splitlines()[0]
        inspect_version = command([inspector, "--version"], True).splitlines()[0]
        tools = {p: file_pin(p) for p in (compiler, inspector, "/usr/bin/python3")}
        rel = "scripts/b4/d3a/"
        sources = {rel + name: file_pin(ROOT / (rel + name)) for name in
                   ("subject.c", "launcher.c", "holder.c", "reader.c", "parent.py")}
        build_pins = {}
        for role in ("subject", "launcher", "reader", "holder"):
            src = rel + role + ".c"
            dest = str(build / role)
            recipe = [compiler, *BUILD_FLAGS, src]
            unlink_stale(role)
            fd = os.open(role, os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_RDWR,
                         0o700, dir_fd=bfd)
            with os.fdopen(fd, "rb") as binary:
                command([*recipe, "-o", dest])
                st = os.fstat(fd)
                installed = os.stat(role, dir_fd=bfd, follow_symlinks=False)
                require(os.path.samestat(st, installed), "link_output_identity",
                        file_stat(st), file_stat(installed))
                os.fchmod(fd, 0o700)
                os.fsync(fd)
                image = binary.read()
            os.fsync(bfd)
            facts = command([inspector, "-W", "-h", "-l", "-s", "-d", dest], True)
            require("EXEC (Executable file)" in facts and "INTERP" not in facts.split("Symbol table")[0],
                    "readelf_headers", "static EXEC", role)
            symbols = {}
            for line in facts.splitlines():
                match = re.fullmatch(r"\s*\d+: ([0-9a-f]+)\s+(\d+)\s+(\w+)\s+(?:GLOBAL|WEAK)\s+DEFAULT\s+\d+\s+(\w+)", line)
                if match:
                    symbols[match[4]] = (int(match[1], 16), int(match[2]), match[3])
            public = elf_projections(image, role, symbols if role in ("subject", "launcher") else {})
            equal("entry_symbol", symbols["_start"][0], public["entry"])
            build_pins[role] = dict(file=file_pin(dest), recipe=commands[-2]["argv"], **public)
        fixture = file_pin(ROOT / FIXTURE)
        manifest_digest = (ROOT / FIXTURE).with_name("input-manifest.sha256").read_text().splitlines()[4].split()
        equal("fixture_manifest_name", "qualification.pack", manifest_digest[1])
        second = re.search(r"qualification\.pack \| `([a-f0-9]{64})`", (ROOT / "docs/acceptance/b4/w3/readiness.md").read_text())[1]
        equal("fixture_manifest_pin", manifest_digest[0], fixture["sha256"])
        equal("fixture_readiness_pin", second, fixture["sha256"])
        equal("fixture_length", 588, fixture["bytes"])
        manifest = dict(schema_version=1, domain=DOMAIN, stage="prepare", decision="COMPLETED",
                        design=design_pin, design_review=review_pin, rubric=accepted["review"]["rubric"],
                        fixture=fixture, fixture_manifest_sha256=manifest_digest[0],
                        fixture_readiness_sha256=second, tools=tools, compiler=version,
                        readelf=inspect_version, sources=sources, images=build_pins, commands=commands)
        exclusive_leaf(bfd, "manifest.json", framed(manifest))
    finally:
        os.close(bfd)


def named_pins(manifest):
    """Give every recipe word, literal, site, tool and source its own R1 item."""
    pins = {}
    def add(stage, item, value):
        key = stage, item
        require(key not in pins, "duplicate_pin_name", "unique", list(key))
        pins[key] = value
    for stage in ("design_review", "prepare", "controls", "implementation_review"):
        for item in ("bytes", "sha256", "date", "decision"):
            add(stage, item, None)
    add("controls", "original", None)
    for item in ("actor", "scope", "date", "authority_anchor"):
        add("authority", item, None)
    for item in ("bytes", "sha256"):
        add("design", item, manifest["design"][item])
    for item, value in manifest["rubric"].items():
        add("rubric", item, value)
    for item in ("compiler", "readelf", "fixture_manifest_sha256", "fixture_readiness_sha256"):
        add("build", item, manifest[item])
    for item in ("bytes", "sha256"):
        add("fixture", item, manifest["fixture"][item])
    for kind in ("tools", "sources"):
        for name, pin in manifest[kind].items():
            for field in ("sha256", "bytes"):
                add(kind, Path(name).name + "." + field, pin[field])
    for role, image in manifest["images"].items():
        for i, word in enumerate(image["recipe"]):
            add("recipe", f"{role}.{i}", word)
        for item in ("type", "machine", "entry", "interp", "pie", "segments"):
            add("elf", role + "." + item, image[item])
        for field in ("bytes", "sha256"):
            add("elf", role + "." + field, image["file"][field])
        for kind in ("sites", "literals"):
            for name, record in image[kind].items():
                for field, value in record.items():
                    add(kind, f"{role}.{name}.{field}", value)
    return dict(sorted(pins.items()))


def frozen_inventory(design, manifest, baseline=None):
    pins = named_pins(manifest)
    names = list(pins)
    if baseline is not None:
        pin_names(names, baseline)
    return pins, identifier_map(design, names)


def compare_stage_file(cut, expected, actual):
    # fdinfo mount identifiers describe the namespace of the open descriptor.
    # A different command sandbox may bind the same inode on a new mount.
    for field in ("bytes", "sha256"):
        equal(cut, expected[field], actual[field])
    for field in ("dev", "ino", "mode", "nlink", "mtime_sec", "mtime_nsec"):
        equal(cut, {field: expected["stat"][field]}, {field: actual["stat"][field]})
    return {"comparison": "observed_not_compared_across_stages",
            "prepare": expected["mnt_id"], "run": actual["mnt_id"]}


def projection_origin(stage, item):
    if stage == "build":
        return {
            "compiler": ("version", "/usr/bin/gcc"),
            "readelf": ("version", "/usr/bin/readelf"),
            "fixture_manifest_sha256": ("pread", str(Path(FIXTURE).with_name("input-manifest.sha256"))),
            "fixture_readiness_sha256": ("pread", "docs/acceptance/b4/w3/readiness.md"),
        }[item]
    if stage == "sources":
        return "pread", "scripts/b4/d3a/" + item.rsplit(".", 1)[0]
    if stage == "tools":
        return "pread", "/usr/bin/" + item.rsplit(".", 1)[0]
    if stage in ("sites", "literals", "elf"):
        return "pread", "build/" + item.split(".", 1)[0]
    if stage == "authority":
        return "read_file", "b4-w3-preparatory-authorization.md"
    return "pread", {"design": "design.txt", "design_review": "review/design.json", "prepare": "build/manifest.json",
                     "controls": "controls/results.json", "implementation_review": "review/implementation.json", "rubric": "review/design.json", "fixture": FIXTURE, "recipe": "build/manifest.json"}[stage]


def checked_manifest(dfd, mount_observations=None, measured=None, observe=None):
    import fcntl
    design, design_pin, accepted, review_pin = accepted_design(dfd)
    bfd = private_dir(dfd, "build")
    try:
        fcntl.flock(bfd, fcntl.LOCK_SH)
        raw, pin = predecessor_file("prepare", "build/manifest.json",
            lambda: read_leaf(bfd, "manifest.json", ROW_LIMIT - 1, 0o600))
        manifest = decode_row(raw)
        equal("prepare_disposition", "COMPLETED", manifest["decision"])
        observations = {}
        observations["design.txt"] = compare_stage_file("prepare_design", manifest["design"], design_pin)
        observations["review/design.json"] = compare_stage_file(
            "prepare_design_review", manifest["design_review"], review_pin)
        required_sources = {f"scripts/b4/d3a/{role}" for role in
                            ("reader.c", "subject.c", "launcher.c", "holder.c", "parent.py")}
        equal("source_inventory", sorted(required_sources), sorted(manifest["sources"]))
        def public_file(path):
            if observe is None:
                return None, file_pin(ROOT / path)
            with open(ROOT / path, "rb") as f:
                fd = f.fileno()
                st = file_stat(os.fstat(fd))
                raw = observe("pread", path, lambda: os.pread(fd, st["size"], 0), len)
                equal("projection_stat", st, file_stat(os.fstat(fd)))
                equal("projection_length", st["size"], len(raw))
                return raw, dict(stat=st, mnt_id=fd_mount(fd), bytes=len(raw), sha256=sha(raw))

        for name, frozen in manifest["sources"].items():
            _, actual = public_file(name)
            observations[name] = compare_stage_file("source_binding", frozen, actual)
            if measured is not None:
                measured.setdefault("sources", {})[name] = actual
        for role in ("subject", "launcher", "reader", "holder"):
            recipe = ["/usr/bin/gcc", *BUILD_FLAGS, f"scripts/b4/d3a/{role}.c",
                      "-o", f"E/{JOURNAL.name}/build/{role}"]
            equal("prepare_recipe", recipe, manifest["images"][role]["recipe"])
            def read_image(fd, size):
                return observe("pread", "build/" + role, lambda: os.pread(fd, size, 0), len)
            image, actual = read_leaf(bfd, role, STREAM_MAX, 0o700, pread=read_image if observe else None)
            observations["build/" + role] = compare_stage_file("elf_binding", manifest["images"][role]["file"], actual)
            if measured is not None:
                symbols = measured_symbols(image) if role in ("subject", "launcher") else {}
                commands = [cmd for cmd in manifest["commands"] if cmd["argv"][-1:] == recipe[-1:]
                            and cmd["argv"][0] == recipe[0]]
                equal("recipe_invocation_count", 1, len(commands))
                equal("recipe_exit", 0, commands[0]["exit_code"])
                equal("invoked_recipe", recipe, commands[0]["argv"])
                measured.setdefault("images", {})[role] = dict(file=actual, recipe=commands[0]["argv"],
                                                               **elf_projections(image, role, symbols))
        for tool in ("/usr/bin/gcc", "/usr/bin/readelf", "/usr/bin/python3"):
            _, actual = public_file(tool)
            observations[tool] = compare_stage_file("tool_binding", manifest["tools"][tool], actual)
            if measured is not None:
                measured.setdefault("tools", {})[tool] = actual
        fixture, observations[FIXTURE] = preflight_fixture(manifest["fixture"], os.lstat(ROOT / FIXTURE).st_mode,
                                                          lambda: public_file(FIXTURE)[1])
        if measured is not None:
            import subprocess
            def source_text(path):
                return public_file(path)[0].decode() if observe else (ROOT / path).read_text()
            manifest_line = source_text(str(Path(FIXTURE).with_name("input-manifest.sha256"))).splitlines()[4].split()
            equal("fixture_manifest_name", "qualification.pack", manifest_line[1])
            readiness = source_text("docs/acceptance/b4/w3/readiness.md")
            second = re.search(r"qualification\.pack \| `([a-f0-9]{64})`", readiness)
            need(second, "fixture_readiness_pin", FIXTURE)
            measured.update(design=design_pin, rubric=accepted["review"]["rubric"], fixture=fixture,
                            fixture_manifest_sha256=manifest_line[0], fixture_readiness_sha256=second[1])
            for label, tool in (("compiler", "/usr/bin/gcc"), ("readelf", "/usr/bin/readelf")):
                def version():
                    return subprocess.run([tool, "--version"], env={"LC_ALL": "C"}, stdout=subprocess.PIPE)
                proc = observe("version", tool, version, lambda result: result.returncode) if observe else version()
                equal("version_exit", 0, proc.returncode)
                measured[label] = proc.stdout.decode().splitlines()[0]
        if mount_observations is not None:
            mount_observations.update(observations)
        return design, manifest, pin
    finally:
        os.close(bfd)


def ref_lookup(index, ref):
    check_ref(ref)
    result = index.get(canonical(ref))
    if result is None:
        raise Refusal("BLOCKED", "reference_lookup", ref, None)
    return result


def held_tuple(reader, holder, reg, generation, held_ref):
    tid = reg["tid"]
    slot = reg["fd"]["slot"]
    equal("held_wait_tid", tid, reader["stop"]["wait_tid"])
    for who, obs in (("reader", reader), ("holder", holder)):
        task = obs["task"]
        equal(who + "_proc_tid", tid, task.get("proc_tid"))
        equal(who + "_stat_pid", tid, task["stat_pid"])
        equal(who + "_tgid", tid, task["status_tgid"])
        equal(who + "_ppid", reg["reader"]["pid"], task["stat_ppid"])
        equal(who + "_tracer", reg["reader"]["pid"], task["status_tracer_pid"])
        equal(who + "_ticks", reg["subject"]["start_ticks"], task["stat_start_ticks"])
        equal(who + "_state", "t", task["stat_state"])
        equal(who + "_live", True, task["pidfd_live"])
        equal(who + "_proc_pair", [3, slot["number"]], [obs["proc_syscall_nr"], obs["proc_syscall_arg0"]])
    for k in ("pidns_ino", "mntns_ino"):
        equal(k, reader["task"][k], holder["task"][k])
    equal("held_entry", [3, slot["number"]], [reader["stop"]["nr"], reader["stop"]["arg0"]])
    equal("held_reader_slot", slot, reader["fd"]["slot"])
    equal("held_holder_slot", slot, holder["slot"])
    equal("held_reader_generation", generation, reader["fd"]["generation_ref"])
    equal("held_holder_generation", generation, holder["generation_ref"])
    equal("held_reference", held_ref, holder["held_ref"])
    equal("held_image", reader["exe"], holder["exe"])


def check_release(row, response, held, generation, peer_handle, reg, arm, start):
    obs = row["data"]
    equal("release_source", "reader_proc_pidfd", row["source"])
    for key, expected in (("response_ref", response), ("stop_ref", held), ("generation_ref", generation),
                          ("peer_handle_ref", peer_handle), ("proc_tid", reg["tid"]), ("stat_state", "t"),
                          ("syscall_nr", 3), ("fd_number", reg["fd"]["slot"]["number"])):
        equal("release_check_" + key, expected, obs[key])
    last = row["from_ns"]
    equal("release_check_from", obs["status_call"]["begin_ns"], last)
    for key in ("status_call", "stat_call", "syscall_call", "poll_call"):
        call = obs[key]
        one_call(call)
        require(last <= call["begin_ns"], "release_check_order", last, call)
        deadline_from_calls(call["end_ns"], arm, start, key, [dict(call, cut=key)])
        last = call["end_ns"]
    equal("release_check_end", last, row["through_ns"])
    equal("holder_poll", [0, 0, True], [obs["poll_call"]["rc"], obs["revents"], obs["peer_live"]])


def peer_credentials(peer, message, registration, receiver):
    expected = registration["reader" if receiver == "holder" else "holder"]
    check_birth(expected)
    equal("peer_registered_birth", expected, peer["registered_birth"])
    for prefix, obs in (("peer", peer), ("scm", message)):
        equal(prefix + "_credentials", [expected[k] for k in ("pid", "uid", "gid")],
              [obs[f"{prefix}_{k}"] for k in ("pid", "uid", "gid")])
    equal("ancillary_counts", [1, 0, 0],
          [message[k] for k in ("cred_count", "rights_count", "other_count")])
    import socket
    equal("truncation", 0, message["msg_flags"] & (socket.MSG_TRUNC | socket.MSG_CTRUNC))


def checked_original_prefix(check, expected_original, ref, stream, *, holder=True):
    original = check["original"]
    check_ref(ref)
    for field in ("writer", "path", "dir_dev", "dir_ino", "dev", "ino", "mnt_id"):
        equal("original_" + field, expected_original[field], original[field])
    equal("original_offset", 0, original["offset"])
    equal("original_ref", ref, original["ref"])
    equal("opened_identity", [original["dev"], original["ino"], original["mnt_id"]],
          [check["opened_stat"]["dev"], check["opened_stat"]["ino"], check["opened_mnt_id"]])
    for field, op in (("open_call", "openat"), ("read_call", "pread")):
        one_call(check[field], op)
        equal("original_call_object", expected_original["path"].rsplit("/", 1)[-1], check[field]["object"])
    require(check["open_call"]["end_ns"] <= check["read_call"]["begin_ns"], "original_open_before_read",
            check["open_call"], check["read_call"])
    equal("original_length", ref["through_len"], original["length"])
    equal("original_hash", ref["through_sha256"], original["sha256"])
    size = uint(original["length"])
    if len(stream) < size:
        raise Refusal("BLOCKED", "original_suffix", size, len(stream))
    prefix = stream[:size]
    if not prefix.endswith(b"\n"):
        raise Refusal("FAIL", "original_range_end", "row LF", size)
    last = prefix.rfind(b"\n", 0, -1) + 1
    actual = [len(prefix), sha(prefix), sha(prefix[last:])]
    expected = [size, ref["through_sha256"], ref["proof"]]
    equal("prefix_on_reopen", expected, actual)
    equal("original_readback", expected[:2], [check["actual_length"], check["actual_sha256"]])
    if holder:
        equal("holder_readback", expected[2], check["actual_final_proof"])
    equal("prefix_read_count", size, check["read_call"]["rc"])
    return actual


def receipt_durability(rows, marker, receipt, sent, deadline):
    """Replay the marker, receipt and two following fsyncs on one original."""
    marker_row, marker_ref = marker
    receipt_row, receipt_ref = receipt
    kind, writer = receipt_row["kind"], receipt_row["writer"]
    d = receipt_row["data"]
    sync_rows = rows[receipt_ref["seq"]:receipt_ref["seq"] + 2]
    if len(sync_rows) != 2:
        raise Refusal("BLOCKED", "receipt_fsync_rows", 2, len(sync_rows))
    for row, _ in sync_rows:
        equal("receipt_sync_kind", "native", row["kind"])
    file_row, dir_row = (row["data"] for row, _ in sync_rows)
    read = d["readback_call"]
    origin = d["original"]
    equal("receipt_prefix", [writer, f"run/{writer}/events.jsonl", 0, marker_ref,
                             marker_ref["through_len"], marker_ref["through_sha256"]],
          [origin[k] for k in ("writer", "path", "offset", "ref", "length", "sha256")])
    equal("receipt_readback", [marker_ref["through_len"], marker_ref["through_sha256"]],
          [d["read_bytes"], d["read_sha256"]])
    equal("receipt_times", [d["dir_sync"]["end_ns"], read["end_ns"]],
          [d["fsynced_ns"], d["readback_end_ns"]])
    if kind == "consume_durable":
        equal("consumed_ns", d["fsynced_ns"], d["consumed_ns"])
    send = sent[0]["data"]
    calls = (
        (d["append_call"], "write", "events.jsonl", marker_row["kind"], marker_ref["through_len"] - marker_row["prefix_len"]),
        (d["file_sync"], "fsync", "events.jsonl", kind, 0),
        (d["dir_sync"], "fsync", writer, kind, 0),
        (read, "pread", "events.jsonl", kind, d["read_bytes"]),
        (file_row["receipt_append_call"], "write", "events.jsonl", kind, receipt_ref["through_len"] - receipt_row["prefix_len"]),
        (file_row["call"], "fsync", "events.jsonl", kind, 0),
        (dir_row["call"], "fsync", writer, kind, 0),
        (send["io"], "sendmsg", "socket", sent[0]["kind"], send["packet"]["length"]),
    )
    require(marker_ref["seq"] < receipt_ref["seq"] < sync_rows[-1][1]["seq"] < sent[1]["seq"],
            "receipt_sequence", "marker, receipt, fsyncs, send",
            [marker_ref, receipt_ref, sync_rows[-1][1], sent[1]])
    last = None
    for call, op, target, cut, rc in calls:
        one_call(call, op)
        equal("receipt_operation", [target, cut, rc], [call["object"], call["cut"], call["rc"]])
        equal("receipt_clock_bounds", [call["begin_clock"]["m1"], call["end_clock"]["m0"]],
              [call["begin_ns"], call["end_ns"]])
        if last is not None:
            require(last["end_ns"] <= call["begin_ns"], "receipt_order", last["end_ns"], call["begin_ns"])
        require(call["end_ns"] < deadline, "receipt_deadline", deadline, call["end_ns"])
        last = call
    return [c for c, *_ in calls]


def literal_join(pointer, mapping, aliases, pin, reviewed, image):
    begin = uint(mapping["start"])
    end = uint(mapping["end"])
    ptr = uint(pointer)
    length = uint(reviewed["length"])
    require(begin <= ptr and uint(ptr + length) <= end, "literal_address", [begin, end], [ptr, length])
    equal("literal_backing", [pin["stat"]["dev"], pin["stat"]["ino"]], [mapping["dev"], mapping["ino"]])
    require(mapping["perms"].startswith("r-"), "literal_permissions", "r-", mapping["perms"])
    offset = uint(uint(mapping["file_offset"]) + ptr - begin)
    equal("literal_offset", reviewed["offset"], offset)
    equal("literal_digest", pin["sha256"], sha(image))
    equal("literal_length", pin["bytes"], len(image))
    equal("literal_bytes", reviewed["hex"], image[offset:offset + length].hex())
    require(len(aliases) <= 32, "aliases", 32, len(aliases))
    previous_end = 0
    for alias in aliases:
        equal("alias_backing", [mapping["dev"], mapping["ino"]], [alias["dev"], alias["ino"]])
        start, stop = uint(alias["start"]), uint(alias["end"])
        require(previous_end <= start < stop and (stop <= begin or end <= start), "alias_range",
                [previous_end, begin, end], [start, stop])
        previous_end = stop
        lo = uint(alias["file_offset"])
        hi = uint(lo + stop - start)
        require(offset < hi and lo < offset + length, "alias_overlap", [offset, offset + length], [lo, hi])
        require(re.fullmatch(r"[r-]-[x-][ps]", alias["perms"]), "writable_alias", "non-writable mapping", alias)


def packet_bytes(packet, kind):
    common = set("schema_version domain kind boot run_nonce stimulus_nonce challenge reader holder subject tid deadline_ns".split())
    extra = (set("edge phase syscall fd reg arm held durable stop_ns fsynced_ns".split()) if kind == "ack"
             else set("ack_sha256 registration held consume consume_durable consumed_ns".split()))
    keys(packet, {"length", "sha256", "hex"}, "packet")
    raw = hexbytes(packet["hex"])
    require(1 <= len(raw) <= 4096, "packet_bytes", [1, 4096], len(raw))
    equal("packet_length", len(raw), packet["length"])
    equal("packet_digest", sha(raw), packet["sha256"])
    body = load_canonical(raw)
    keys(body, common | extra, "packet_fields")
    for k, v in (("kind", kind), ("domain", DOMAIN), ("schema_version", 1)):
        equal("packet_" + k, v, body[k])
    for k in ("run_nonce", "stimulus_nonce", "challenge"):
        digest(body[k])
    for k in ("reader", "holder", "subject"):
        check_birth(body[k])
    if kind == "ack":
        for k, v in (("edge", "fixture.close"), ("phase", "entry"), ("syscall", 3)):
            equal("packet_" + k, v, body[k])
        refs = ("reg", "arm", "held", "durable")
    else:
        digest(body["ack_sha256"])
        refs = ("registration", "held", "consume", "consume_durable")
    for k in refs:
        check_ref(body[k])
    return body


def verified_stream(raw, writer, controls=False):
    chain = Chain(writer, controls)
    records = []
    for line in raw.splitlines(keepends=True):
        records.append(chain.accept(line))
    return records


def journal_r9(commands):
    records = verified_stream(commands, "driver")
    pins = {}
    copies = []
    results = []
    for row, ref in records:
        data = row["data"]
        if row["kind"] == "stage_pin":
            key = (data["stage"], data["item"])
            require(key not in pins, "stage_pin_duplicate", "one row", key)
            pins[key] = data, ref
            equal("stage_pin", data["expected"], data["actual"])
        elif row["kind"] == "control_evidence":
            copies.append(data)
        elif row["kind"] == "case_result":
            results.append(data)
    def get(key):
        return need(pins.get(key), "preflight_pin", key)
    size = get(("design", "bytes"))[0]
    digest_row = get(("design", "sha256"))[0]
    accepted = {"bytes": size["expected"], "sha256": digest_row["expected"]}
    read = {"bytes": size["actual"], "sha256": digest_row["actual"]}
    design = design_projection(digest_row.get("design_bytes_hex"), accepted, read)
    ctl, pin_ref = get(("controls", "original"))
    expected_pin = ctl["actual"]
    # Discover the source arrays from the authenticated driver bytes only.
    groups = collections.defaultdict(list)
    for chunk in copies:
        groups[uint(chunk["original_index"])].append(chunk)
    if not groups:
        raise Refusal("BLOCKED", "copy_coverage", expected_pin, [])
    indices = sorted(groups)
    for i, idx in enumerate(indices):
        if i != idx:
            raise Refusal("BLOCKED", "copy_coverage", i, indices)
    array = []
    for idx in indices:
        parts = groups[idx]
        ranges = [(p["offset"], p["offset"] + p["byte_count"]) for p in parts]
        total = uint(parts[0]["row_length"])
        require(total < ROW_LIMIT, "row_bytes", ROW_LIMIT - 1, total)
        last = 0
        for part, (lo, hi) in zip(parts, ranges):
            equal("row_length", total, part["row_length"])
            require(0 < uint(part["byte_count"]) <= CHUNK_MAX and hi <= total,
                    "chunk_bounds", [total, CHUNK_MAX], [lo, hi])
            if lo < last:
                raise Refusal("FAIL", "copy_overlap", last, dict(index=idx, ref=part["original_ref"],
                                                               ranges=ranges, offset=lo))
            last = hi
        if ranges[0][0] or last != total or any(a[1] != b[0] for a, b in zip(ranges, ranges[1:])):
            raise Refusal("BLOCKED", "copy_coverage", [0, total],
                          dict(index=idx, ref=parts[0]["original_ref"], ranges=ranges))
        array.append("".join(p["bytes_hex"] for p in parts))
    original = canonical(array)
    decoded = reconstruct(copies, original, pin_ref, expected_pin)
    baseline = [(r["data"]["stage"], r["data"]["item"]) for r, _ in decoded
                if owner(r["control_owner"]) == BASELINE and r["kind"] == "stage_pin"]
    names = pin_names(sorted(pins), baseline)
    pairs = identifier_map(design, names)
    validate_results(decoded, results, set(pairs), design)
    return pairs


def synthetic_clock(t, seq):
    return dict(sample_seq=seq, m0=t, r=1_800_000_000_000_000_000 + t, b=t, m1=t)


def synthetic_call(op, target, t, rc=0, errno=None):
    return dict(op=op, object=target, cut=op, begin_ns=t, end_ns=t + 1,
                begin_clock=synthetic_clock(t, t), end_clock=synthetic_clock(t + 1, t + 1),
                rc=rc, errno=errno)


def synthetic_birth(role, pid):
    return dict(pid=pid, start_ticks=100 + pid, exe_sha256=sha(role.encode("ascii")),
                uid=1000, gid=1000, cred_source="proc_status_real")


def stage_data(stage, item, value):
    row = dict(stage=stage, item=item, producer="prepare", decision="ACCEPTED",
               expected_source="predecessor", actual_source="readback", expected=value, actual=value,
               comparison=dict(predicate="equality", source="readback", field=item, expected=value, actual=value),
               read_call=synthetic_call("read", item, 1, 1))
    if (stage, item) == ("authority", "authority_anchor"):
        row["authority_anchor"] = "1582309940456849501"
    return row


class Synthetic:
    """Deterministic origin and kernel adapters. No descriptors or children are created."""

    def __init__(self, writer):
        self.chain = Chain(writer, controls=(writer == "controls"))
        self.rows = []
        self.refs = []
        self.actor = synthetic_birth(writer, {"driver": 11, "reader": 12, "holder": 13,
                                             "controls": 14, "driver_custody": 11}[writer])

    def append(self, kind, data, pair=None, *, subject=None, tid=None, source=None, begin=None, through=None):
        i = self.chain.seq + 1
        source = source or self.chain.writer
        cursor = self.chain.cursors.get(source, (0,0))[0]
        origin = synthetic_clock(i if through is None else through, i)
        row = dict(schema_version=1, domain=DOMAIN, kind=kind, actor=self.actor,
                   boot="00000000-0000-4000-8000-000000000001", run_nonce=None, stimulus_nonce=None,
                   subject=None, tid=None, task_seq=None, source=source, cursor_start=cursor,
                   cursor_end=cursor + 1, loss_start=0, loss_end=0, from_ns=i if begin is None else begin,
                   through_ns=i if through is None else through, clock=origin,
                   data=data, **self.chain.links())
        if self.chain.writer != "controls":
            row["run_nonce"] = sha(b"synthetic run")
            row["stimulus_nonce"] = sha(b"synthetic stimulus")
        if subject or tid is not None:
            tid = subject["pid"] if tid is None else tid
            key = (subject["start_ticks"] if subject else None, tid)
            row.update(subject=subject, tid=tid, task_seq=self.chain.task_sequences.get(key, 0) + 1)
        if pair:
            row["control_owner"] = {"case_id": pair[0], "variant": pair[1]}
        raw = framed(row)
        _, ref = self.chain.accept(raw)
        self.rows.append(raw)
        self.refs.append(ref)
        return ref

    def data(self):
        return b"".join(self.rows)


def control_copy(driver, source, copy_pin, mutate=None, chunk_size=CHUNK_MAX, split_index=None):
    copy_results = []
    for i, (raw, ref) in enumerate(zip(source.rows, source.refs)):
        row = decode_row(raw)
        size = len(raw) // 2 + 1 if i == split_index else chunk_size
        for off in range(0, len(raw), size):
            payload = raw[off:off + size]
            data = dict(**row["control_owner"], controls_pin_ref=copy_pin, original_index=i,
                        original_ref=ref, original_kind=row["kind"], row_length=len(raw), offset=off,
                        byte_count=len(payload), bytes_hex=payload.hex())
            if mutate:
                data = mutate(data)
            if data is not None:
                driver.append("control_evidence", data)
        if row["kind"] == "case_result":
            copy_results.append(row["data"])
    for data in copy_results:
        driver.append("case_result", data)


def case_data(pair, changed, injected, cut, expected, actual, refs, native, expected_counts, actual_counts,
              expected_unknowns, actual_unknowns, expected_gate, actual_gate, tip, reopened):
    passed = (expected == actual and expected_counts == actual_counts and expected_unknowns == actual_unknowns
              and expected_gate == actual_gate)
    return dict(case_id=pair[0], variant=pair[1], **{"class": pair[0]},
                changed_field=changed, injected_value=injected, cut=cut, expected_path=expected,
                actual_path=actual, expected_gate=expected_gate, actual_gate=actual_gate,
                expected_counts=expected_counts, actual_counts=actual_counts, expected_unknowns=expected_unknowns,
                actual_unknowns=actual_unknowns, last_good=tip, reopened_ref=reopened, native_outcomes=native,
                evidence_rows=refs, case_rc=0 if passed else 1)


def missing_data(predicate, cut, expected, actual, last, case="B2"):
    return dict(**{"class": case}, predicate=predicate, operation="compare", source="controls", cut=cut,
                known_fields=[], expected=expected, actual=actual, native_rc=None, errno=None,
                last_good=last, last_cursor=last["cursor_end"], unknown_from_ns=None, unknown_through_ns=None)


def genesis(writer):
    return dict(writer=writer, seq=0, previous=sha(b""), proof=sha(b""), through_len=0,
                through_sha256=sha(b""), cursor_end=0, loss_end=0)


def expected_path(pair):
    cls, variant = pair
    if cls.startswith("B"):
        return "BLOCKED"
    if cls == "F5" and (variant.endswith((".equal", ".at_max")) or variant == "release_minus1"):
        return "PASS"
    return "FAIL"


# Section 8 names the injected operand. Bind it to the predicate that consumes
# it independently of the adapter's exception or returned summary.
_CONTROL_CUTS = {}
for _cut, _variants in {
    "read": "denied_proc denied_fd denied_mapping", "PTRACE_SEIZE": "seize_eperm",
    "getsockopt": "unsupported_peer_option",
    "pidfd_open": "failed_pidfd", "openat": "failed_open", "poll": "failed_poll",
    "fsync": "failed_fsync", "pread": "failed_readback", "waitid": "failed_wait",
    "barrier_deadline": "unreturned_call", "unregistered_target": "foreign_attach_refused",
    "PTRACE_SYSCALL": "release_close_returned_error", "PTRACE_GET_SYSCALL_INFO": "unsupported_syscall_info missing_capability",
    "birth_event": "missing_creator_event", "birth_stop": "missing_newborn_stop",
    "clone_return": "missing_clone_return wrong_clone_return", "holder_proc_tid": "missing_projection",
    "close_return": "missing_close_return", "subject_wait": "missing_terminal missing_reap",
    "ack_received": "missing_ack", "consume_received": "missing_response", "durable": "lost_fsync_receipt",
    "torn_final_row": "short_append torn_consume_marker torn_final_row",
    "copy_coverage": "source_chunk_absent", "departure_order": "final_departure_sample_absent",
    "expected_pair_coverage": "expected_case_result_absent", "pending_ack": "absent_until_cutoff",
    "cleanup_terminal": "cleanup_expired",
    "fixture_binding": "fixture_hash fixture_length regular_identity mode nlink substitute_inode",
    "stage_pin_decision": "predecessor_decision", "stage_pin_sha256": "predecessor_binding",
    "stage_pin_reader.sha256": "pin_build", "stage_pin_subject.subject_close.ip": "pin_site",
    "stage_pin_gcc.sha256": "pin_tool", "directory_chain": "chain_component", "gate_writers": "gate_writer",
    "directory_mode": "dir_mode_0750 dir_mode_0770", "permit_before_checkpoint": "early_permit",
    "exec_image_fd": "exec_fd", "exec_envp": "nonzero_envp", "exec_post_slots": "extra_post_exec_fd",
    "claim_multiplicity": "extra_claim", "launch_multiplicity": "extra_launch",
    "real_ppid": "wrong_ppid", "tgid": "wrong_tgid", "tracer": "wrong_tracer", "wait_tid": "wrong_wait_tid",
    "proc_tid": "wrong_proc_tid", "fork_pid": "wrong_fork_pid", "clone_flags": "wrong_flags",
    "syscall_site_ip": "wrong_site", "birth_ticks": "wrong_start_ticks", "birth_pidns_ino": "wrong_namespace",
    "birth_exec_image": "wrong_image", "initial_event": "wrong_stop_kind",
    "execution_before_attach": "executed_before_attach",
    "opened_cwd": "wrong_cwd", "literal_address": "wrong_path_pointer", "literal_backing": "wrong_backing_map",
    "literal_offset": "wrong_file_offset alternate_path", "literal_bytes": "wrong_literal_bytes",
    "fixture_leaf_type": "substitute_link",
    "subject_slots": "fd_extra", "fd_generation": "fd_reopened fd_duplicated",
    "held_holder_generation": "wrong_generation", "held_entry": "stop_arg stop_syscall",
    "sleep_args": "wrong_clock wrong_sleep_operand", "hold_elapsed": "latency_below_min",
    "held_holder_slot": "held_dev held_ino held_mount held_flags", "release_check_syscall_nr": "release_check_syscall",
    "release_check_fd_number": "release_check_fd", "opened_fd": "error_open", "sleep_return": "error_sleep",
    "close_result": "error_close", "fd_after_close": "slot_present", "return_exit_order": "early_exit",
    "exit_status": "wrong_exit_arg", "terminal_pid": "wrong_terminal_pid", "terminal_exit": "wrong_exit_status",
    "reap_pid": "mismatching_reap", "peer_credentials": "socket_peer both_wrong_gid",
    "scm_credentials": "message_cred", "truncation": "truncation_flag", "ancillary_counts": "rights extra_ancillary",
    "packet_roundtrip": "packet_bytes swap_ref swap_nonce swap_challenge mutate_packet",
    "slot_challenge": "replayed_ack.fresh duplicate_ack.fresh", "consumed_right": "replayed_ack.spent duplicate_ack.spent",
    "one_register": "second_registration", "one_append_consume": "second_consume",
    "one_PTRACE_SYSCALL": "second_resume", "one_connect": "reconnect", "original_mnt_id": "original_mount",
    "release_authority": "release_despite_veto release_despite_missing_receipt",
    "clock_bracket": "bracket", "clock_distance": "distance", "u64": "arithmetic_overflow",
    "shutdown_end": "shutdown", "response_recv": "response_recv_at_deadline", "poll_call": "final_live_poll_at_deadline",
    "release": "release_minus1", "row_seal": "mutate_row", "schema_version": "mutate_schema",
    "previous": "mutate_predecessor", "prior_prefix_sha256": "mutate_prefix", "seq": "mutate_seq",
    "source_continuity": "mutate_source_identity mutate_cursor_binding", "source_row_count": "mutate_count",
    "original_seal": "mutate_seal", "causal_order": "impossible_order", "uncovered_count": "false_zero",
    "disarmed_resume": "unauthorized_continuation", "adopted_reap_pid": "fabricated_cleanup",
    "replayed_control": "false_control_acceptance false_control_count false_control_cut",
    "mixed_observations": "mixed_b2_then_f2 mixed_f2_then_b2", "copy_overlap": "source_chunk_overlap",
    "evidence_ownership": "source_row_wrong_variant", "copied_label": "source_chunk_label_shared",
}.items():
    _CONTROL_CUTS.update(dict.fromkeys(_variants.split(), _cut))


def specified_cut(pair):
    cls, variant = pair
    group, _, rest = variant.partition(".")
    if cls == "B4":
        return "peer_loss"
    if group == "missing_pin":
        return "pin_operands"
    if cls == "B1" and rest and group.startswith("missing_"):
        if group == "missing_acceptance":
            return "review_date" if rest == "design" else "implementation_date"
        return {"missing_predecessor": "predecessor_open", "missing_journal": "open_read",
                "missing_claim": "claim_completion", "missing_clock": "clock"}[group]
    if group == "expire":
        return rest.split(".")[1]
    if group == "writer_slot":
        return "original_writers"
    if cls == "F5":
        return group if group == "packet_bytes" else _CONTROL_CUTS.get(group, group)
    return _CONTROL_CUTS.get(variant, _CONTROL_CUTS.get(group, variant))


class Decisions:
    def __init__(self):
        self.rows = []

    def record(self, row, predicate, refs, expected, actual, function, capture=False):
        pairs = [] if capture else None
        token = _replay_comparisons.set(pairs)
        try:
            measured = function()
            outcome = "PASS"
            reason = predicate
            if measured is not None:
                actual = measured
        except Refusal as exc:
            expected, actual = exc.expected, exc.actual
            outcome, reason = exc.disposition, exc.cut
        except (KeyError, IndexError, TypeError, OSError) as exc:
            actual = {"missing": str(exc)}
            outcome, reason = "BLOCKED", predicate
        finally:
            _replay_comparisons.reset(token)
        if pairs:
            if outcome != "PASS":
                pairs.append((reason, expected, actual))
            expected = [dict(predicate=p, value=e) for p, e, _ in pairs]
            actual = [dict(predicate=p, value=a) for p, _, a in pairs]
        self.rows.append(dict(row=row, predicate=predicate, source_refs=refs, expected=expected,
                              actual=actual, comparison=predicate, disposition=outcome, reason=reason))

    def summary(self):
        return {f"R{i}": verdict([r["disposition"] for r in self.rows if r["row"] == f"R{i}"])
                for i in range(1, 10)}


CLAIM_CALLS = dict(open_call="openat", write_call="write", file_sync="fsync", dir_sync="fsync")


def claim_completions(claim, operand_bytes):
    missing = []
    for field, op in CLAIM_CALLS.items():
        if field not in claim:
            missing.append(field)
        else:
            one_call(claim[field], op)
    if missing:
        # Check each independently known result and order before the absent witness.
        present = [field for field in CLAIM_CALLS if field in claim]
        for field in present:
            rc = claim[field]["rc"]
            if field == "open_call":
                uint(rc)
            else:
                equal("claim_completion", operand_bytes if field == "write_call" else 0, rc)
        for a, b in zip(present, present[1:]):
            transfer_order("claim_order", claim[a], claim[b])
        raise Refusal("BLOCKED", "claim_completion", list(CLAIM_CALLS),
                      dict(missing=missing, claim=claim))
    uint(claim["open_call"]["rc"])
    equal("claim_completion", [operand_bytes, 0, 0], [claim[k]["rc"] for k in ("write_call", "file_sync", "dir_sync")])
    for a, b in zip(CLAIM_CALLS, list(CLAIM_CALLS)[1:]):
        transfer_order("claim_order", claim[a], claim[b])


def verify_original_bytes(originals, custody=None, identity=None, *, seals=None, images=None, original_refusals=None):
    decisions = Decisions()
    streams = {}
    verified_originals = set()
    index = {}
    by_kind = collections.defaultdict(list)
    copies = []
    def read_stream(writer):
        if writer in (original_refusals or {}):
            raise original_refusals[writer]
        raw = need(originals.get(writer), "journal_" + writer, writer)
        chain = Chain(writer)
        for line in raw.splitlines(keepends=True):
            row, ref = chain.accept(line)
            index[canonical(ref)] = row
            by_kind[row["kind"]].append((row, ref))
            streams.setdefault(writer, []).append((row, ref))
        need(chain.seq or None, "empty_original", writer)
        verified_originals.add(writer)
        return dict(writer=writer, bytes=chain.length, sha256=chain.prefix.hexdigest(), tip=ref)
    for writer in ("driver", "reader", "holder"):
        decisions.record("R8", "original_" + writer, [], writer, None, lambda w=writer: read_stream(w))
    def single(kind, writer=None):
        found = [(r, ref) for r, ref in by_kind[kind] if writer is None or r["writer"] == writer]
        return unique_witness(kind, found)
    def data(kind, writer=None):
        return single(kind, writer)[0]["data"]
    def pin(stage, item):
        found = [r["data"] for r, _ in by_kind["stage_pin"] if r["writer"] == "driver"
                 and (r["data"]["stage"], r["data"]["item"]) == (stage, item)]
        need(found or None, "stage_pin", [stage, item])
        equal("stage_pin_multiplicity", 1, len(found))
        equal("stage_pin_value", found[0]["expected"], found[0]["actual"])
        return found[0]["actual"]
    def image_operand(role):
        raw, seal = need((images or {}).get(role), "reopened_image", role)
        equal("image_bytes", pin("elf", role + ".bytes"), len(raw))
        equal("image_digest", pin("elf", role + ".sha256"), sha(raw))
        return raw, seal
    def reviewed_site(role, label, entry):
        image, seal = image_operand(role)
        def site(field):
            return pin("sites", f"{role}.{label}.{field}")
        address = site("address")
        equal("syscall_site_ip", site("ip"), entry["stop"]["ip"])
        equal("syscall_site_address", address, entry["stop"]["ip"] - 2)
        mapping = entry["site_map"]
        require(mapping["perms"].startswith("r-x"), "site_permissions", "r-x", mapping)
        literal_join(address, mapping, [], seal, dict(offset=site("offset"), length=2, hex=site("hex")), image)
    def reviewed_literal(role, name, operand):
        image, seal = image_operand(role)
        reviewed = {f: pin("literals", f"{role}.{name}.{f}") for f in ("address", "offset", "length", "hex")}
        equal("literal_projection", [name, reviewed["address"], reviewed["offset"], reviewed["length"],
                                      reviewed["hex"], seal["sha256"]],
              [operand[k] for k in ("id", "pointer", "reviewed_offset", "length", "reviewed_hex", "image_sha256")])
        mapping = operand["mapping"]
        equal("literal_computed_offset", operand["computed_offset"], uint(mapping["file_offset"] + operand["pointer"] - mapping["start"]))
        literal_join(operand["pointer"], mapping, operand["aliases"], seal, reviewed, image)
    def decision(number, name, kinds, function):
        refs = [ref for k in kinds for _, ref in by_kind[k]]
        decisions.record("R" + str(number), name, refs, kinds, None, function,
                         capture=name not in ("refusal_controls", "coverage"))
    for row, ref in by_kind["stage_pin"]:
        facts = row["data"]
        def bound_pin():
            pin_operands(facts)
            equal("pin_comparison", [facts[k] for k in ("item", "expected", "actual")],
                  [facts["comparison"][k] for k in ("field", "expected", "actual")])
            call = facts["read_call"]
            stage, item = facts["stage"], facts["item"]
            op, path = projection_origin(stage, item)
            equal("pin_source_call", [path, path, op, "preflight"],
                  [facts["actual_source"], call["object"], call["op"], call["cut"]])
            if op == "version":
                equal("version_status", 0, call["rc"])
            elif item == "bytes" or item.endswith(".bytes") and stage in ("elf", "sources", "tools"):
                equal("pin_source_length", facts["actual"], call["rc"])
            one_call(call)
        decisions.record("R1", facts["stage"] + "." + facts["item"], [ref],
                         facts["expected"], facts["actual"], bound_pin, capture=True)
    for row, number in (("start", 1), ("claim", 1), ("exec_entry", 2), ("birth_join", 3),
                        ("open_entry", 4), ("held_close", 5), ("release_check", 6), ("close_return", 7)):
        decision(number, row, [row], lambda k=row: single(k)[1])
    def claim():
        c = data("claim", "driver")
        equal("prior_launch_count", 0, c["launch_count_before"])
        operand = need(originals.get("operand"), "operand_bytes", "run/operand.json")
        claimed = need(originals.get("claimed"), "claim_bytes", "run/claimed")
        equal("claim_bytes", operand.hex(), claimed.hex())
        equal("operand_ref", dict(path="run/operand.json", bytes=len(operand), sha256=sha(operand)), c["operand_ref"])
        bound = decode_row(operand)
        for role in ("reader", "holder", "driver"):
            first = streams[role][0][0]
            equal("claim_nonces", [bound[k] for k in ("run_nonce", "stimulus_nonce")],
                  [first[k] for k in ("run_nonce", "stimulus_nonce")])
        equal("claim_stat", c["claim_stat"], seals["claimed"]["stat"])
        claim_completions(c, len(operand))
        fixture = data("start", "reader")["fixture"]
        equal("fixture_length", 588, fixture["bytes"])
        for item in ("fixture_manifest_sha256", "fixture_readiness_sha256"):
            equal(item, pin("build", item), fixture["sha256"])
        for kind in ("birth_event", "birth_stop", "clone_return", "birth_join"):
            single(kind, "reader")
        child = data("birth_join", "reader")["child"]["pid"]
        equal("single_subject", [child] * 3, [data("birth_event")["child_pid_from_msg"],
                                              data("birth_stop")["observed_child_pid"],
                                              data("clone_return")["child_pid_from_return"]])
        for role in ("reader", "driver"):
            registered = [r["data"]["birth"] for r, _ in by_kind["handle"]
                          if r["writer"] == role and r["data"]["role"] == "subject"]
            equal("subject_registration_" + role, [data("birth_join", "reader")["child"]], registered)
        root = data("start", "reader")
        equal("directory_chain_length", [5, 5], [len(bound["pin_chain"]), len(root["pin_chain"])])
        equal("root_directory", root["pin_chain"][0], dict(stat=root["root"], mnt_id=root["root_mnt_id"]))
        for expected, observed in zip(bound["pin_chain"], root["pin_chain"]):
            for key in ("dev", "ino", "mode", "uid"):
                equal("directory_" + key, expected["stat"][key], observed["stat"][key])
            equal("directory_mount", expected["mnt_id"], observed["mnt_id"])
            equal("directory_custody", [stat.S_IFDIR, 1000, 0], [stat.S_IFMT(observed["stat"]["mode"]),
                  observed["stat"]["uid"], observed["stat"]["mode"] & 0o022])
        for ref_key, stage in (("manifest_ref", "prepare"), ("rubric_ref", "design_review")):
            row = ref_lookup(index, root[ref_key])
            equal("start_stage_pin", ["driver", "stage_pin", stage, "sha256", bound["bindings"][stage]["sha256"]],
                  [row["writer"], row["kind"], row["data"]["stage"], row["data"]["item"], row["data"]["actual"]])
        for stage, binding in bound["bindings"].items():
            for field in ("bytes", "sha256"):
                equal("claim_binding", binding[field], pin(stage, field))
    decision(1, "claim_durability", ["claim", "start"], claim)
    def manifest_pins():
        raw = need(originals.get("manifest"), "prepare_manifest", "build/manifest.json")
        equal("reopened_manifest", [pin("prepare", "bytes"), pin("prepare", "sha256")], [len(raw), sha(raw)])
        manifest = decode_row(raw)
        expected = named_pins(manifest)
        stage_rows = [r for r, _ in by_kind["stage_pin"] if r["writer"] == "driver"]
        rows = [r["data"] for r in stage_rows]
        _, claim_ref = single("claim", "driver")
        require(all(r["seq"] < claim_ref["seq"] for r in stage_rows), "preflight_before_claim",
                claim_ref, [r["seq"] for r in stage_rows])
        for item, value in (("actor", "lunarpulse_"), ("date", "2026-12-15T08:14:47.702Z"),
                            ("scope", "one bounded fixture measurement"), ("authority_anchor", "1582309940456849501")):
            equal("authority_" + item, value, pin("authority", item))
        dates = []
        for stage, disposition in (("design_review", "ACCEPTED"), ("prepare", "COMPLETED"),
                                   ("controls", "COMPLETED"), ("implementation_review", "ACCEPTED")):
            equal("predecessor_" + stage, disposition, pin(stage, "decision"))
            dates.append(pin(stage, "date"))
        equal("predecessor_order", sorted(dates), dates)
        equal("design_review_date", "2026-12-16", dates[0])
        equal("complete_pin_names", list(expected), sorted((d["stage"], d["item"]) for d in rows))
        for d in rows:
            value = expected[d["stage"], d["item"]]
            if value is not None:
                equal("reviewed_pin_" + d["stage"] + "." + d["item"], value, d["expected"])
        for role in ("reader", "holder"):
            for row, _ in streams[role]:
                equal("principal_birth", streams[role][0][0]["actor"], row["actor"])
            equal("principal_image_" + role, pin("elf", role + ".sha256"), streams[role][0][0]["actor"]["exe_sha256"])
        launches = [r["data"]["call"] for r, _ in by_kind["native"] if r["data"]["call"]["op"] == "fork"]
        for writer, target in (("driver", "holder"), ("holder", "reader"), ("reader", "helper")):
            child = data("birth_join")["creator"] if target == "helper" else streams[target][0][0]["actor"]
            calls = [r["data"]["call"] for r, _ in by_kind["native"] if r["writer"] == writer
                     and (r["data"]["call"]["op"], r["data"]["call"]["object"]) == ("fork", target)]
            equal("fork_" + target, [child["pid"]], [c["rc"] for c in calls])
        equal("scope_launch_count", 3, len(launches))
    decision(1, "manifest_pins", ["stage_pin", "native", "birth_join"], manifest_pins)
    def attachment():
        handles = [r for r, _ in by_kind["handle"] if r["writer"] == "reader" and r["data"]["role"] == "helper"]
        need(handles or None, "attachment_handle", "reader helper handle")
        equal("attachment_handle_count", 1, len(handles))
        handle = handles[0]["data"]
        helper = handle["birth"]
        equal("attachment_helper", handles[0]["actor"], handle["observer"])
        for key in ("proc_before", "proc_after"):
            equal("attachment_sample_birth", [helper, handle["observer"]["pid"]],
                  [handle[key]["birth"], handle[key]["ppid"]])
        for r, _ in by_kind["clone_entry"]:
            if r["writer"] == "reader":
                equal("attachment_creator", helper, r["data"]["creator"])
        one_call(handle["open_call"], "pidfd_open")
        one_call(handle["poll_call"], "poll")
        equal("attachment_handle_rc", [handle["pidfd_number"], 0], [handle["open_call"]["rc"], handle["poll_call"]["rc"]])
        prior_end = handle["poll_call"]["end_ns"]
        for op, options in (("PTRACE_SEIZE", 0x10005f), ("PTRACE_INTERRUPT", 0)):
            setups = [r for r, _ in by_kind["setup"] if r["writer"] == "reader" and r["data"]["op"] == op]
            need(setups or None, "attachment", op)
            equal("attachment_setup_count", 1, len(setups))
            row = setups[0]
            fact = row["data"]
            call = fact["call"]
            one_call(call, op)
            equal("attachment_setup", [handles[0]["actor"], "reader", "reader", "setup", options, 0, 0],
                  [row["actor"], fact["role"], call["object"], call["cut"], fact["requested"], fact["observed"], call["rc"]])
            equal("attachment_origin", ["reader_control", call["begin_ns"], call["end_ns"]], [row["source"], row["from_ns"], row["through_ns"]])
            require(prior_end <= call["begin_ns"], "attachment_order", prior_end, call)
            prior_end = call["end_ns"]
        stopped = [r for r, _ in by_kind["stop"] if r["writer"] == "reader" and r["subject"] == helper
                   and r["data"]["stop"]["event_code"] == 128]
        need(stopped or None, "helper_interrupt_stop", helper)
        row = stopped[0]
        equal("interrupt_origin_source", ["reader_wait", row["data"]["stop_ns"], row["data"]["stop_ns"]],
              [row["source"], row["from_ns"], row["through_ns"]])
        raw = row["data"]["stop"]["raw_wait_status"]
        equal("interrupt_stop", [helper["pid"], helper["pid"], True, 5, 128],
              [row["tid"], row["data"]["stop"]["wait_tid"], os.WIFSTOPPED(raw), os.WSTOPSIG(raw), raw >> 16])
        stop_ns = row["data"]["stop_ns"]
        require(prior_end <= stop_ns, "interrupt_origin", prior_end, stop_ns)
        child = next((r["data"]["birth"] for r, _ in by_kind["handle"]
                      if r["writer"] == "reader" and r["data"]["role"] == "subject"), None)
        need(child, "subject_handle", "bound child")
        for kind in ("exec_entry", "exec_event"):
            execution, _ = single(kind, "reader")
            expected = dict(child)
            if kind == "exec_event":
                expected["exe_sha256"] = execution["data"]["image"]["sha256"]
            equal("execution_birth", expected, execution["subject"])
            origin = execution["data"]["stop_ns"]
            equal("execution_origin", [origin, origin, child["pid"]], [execution["from_ns"], execution["through_ns"], execution["tid"]])
            require(stop_ns <= origin, "execution_before_attach", stop_ns, origin)
    decision(3, "attachment", ["setup", "handle", "stop", "clone_entry", "exec_entry", "exec_event"], attachment)

    def initial_stop():
        child = data("birth_stop", "reader")
        stop = child["stop"]
        equal("initial_event", 128, stop["event_code"])
        equal("initial_signal", [True, 5, 128], [os.WIFSTOPPED(stop["raw_wait_status"]),
              os.WSTOPSIG(stop["raw_wait_status"]), stop["raw_wait_status"] >> 16])
        equal("wait_tid", child["observed_child_pid"], stop["wait_tid"])
    decision(3, "initial_stop", ["birth_stop"], initial_stop)

    def clone_result():
        row = data("clone_return", "reader")
        stop = row["stop"]
        require(stop["rval"] > 0 and not stop["is_error"], "clone_return", "positive child PID", stop)
        equal("clone_return", stop["rval"], row["child_pid_from_return"])
        equal("clone_return", data("birth_stop", "reader")["observed_child_pid"], stop["rval"])
        syscall_info_result(stop)
    decision(3, "clone_result", ["clone_return", "birth_stop"], clone_result)

    def birth_join():
        ent = data("clone_entry")
        equal("clone_nr", 56, ent["stop"]["nr"])
        equal("clone_flags", 0x8000 | 17, ent["flags"])
        reviewed_site("launcher", "launcher_clone", ent)
        equal("clone_site_id", "launcher_clone", ent["stop"]["site_id"])
        event, event_ref = single("birth_event")
        child, child_ref = single("birth_stop")
        returned, ret_ref = single("clone_return")
        join = data("birth_join")
        tid = join["child"]["pid"]
        for ref, field in ((event_ref, "fork_ref"), (child_ref, "initial_ref"), (ret_ref, "return_ref")):
            equal("birth_" + field, ref, join[field])
        equal("fork_event", 1, event["data"]["stop"]["event_code"])
        equal("initial_event", 128, child["data"]["stop"]["event_code"])
        equal("initial_signal", 5, os.WSTOPSIG(child["data"]["stop"]["raw_wait_status"]))
        task = join["task"]
        for k, v in (("fork_pid", event["data"]["child_pid_from_msg"]),
                     ("clone_return", returned["data"]["child_pid_from_return"]),
                     ("wait_tid", child["data"]["stop"]["wait_tid"]),
                     ("proc_tid", task["proc_tid"]), ("tgid", task["status_tgid"])):
            equal(k, tid, v)
        actor = single("birth_join")[0]["actor"]
        h = ref_lookup(index, join["handle_ref"])
        equal("birth_handle", ["handle", "subject", join["child"], actor],
              [h["kind"], h["data"]["role"], h["data"]["birth"], h["data"]["observer"]])
        for key, op, rc in (("open_call", "pidfd_open", h["data"]["pidfd_number"]), ("poll_call", "poll", 0)):
            one_call(h["data"][key], op)
            equal("birth_handle_rc", rc, h["data"][key]["rc"])
        equal("fork_message", tid, event["data"]["stop"]["event_msg"])
        equal("clone_exit", [tid, False, single("clone_entry")[1]],
              [returned["data"]["stop"][k] for k in ("rval", "is_error", "entry_ref")])
        equal("real_ppid", actor["pid"], task["stat_ppid"])
        equal("tracer", actor["pid"], task["status_tracer_pid"])
        equal("birth_ticks", join["child"]["start_ticks"], task["stat_start_ticks"])
        for ns in ("pidns_ino", "mntns_ino"):
            equal("birth_" + ns, child["data"]["task"][ns], task[ns])
        equal("pidfd_live", True, task["pidfd_live"])
        joined = single("birth_join")[1]["seq"]
        require(max(child_ref["seq"], event_ref["seq"], ret_ref["seq"], join["handle_ref"]["seq"]) < joined,
                "birth_join_order", joined, [child_ref, event_ref, ret_ref, join["handle_ref"]])
        resumes = [r for r, _ in by_kind["resume"] if r["writer"] == "reader" and r["data"]["target_tid"] == tid]
        need(resumes or None, "first_child_resume", child_ref)
        equal("first_child_resume_stop", child_ref, resumes[0]["data"]["stop_ref"])
        for r, ref in by_kind["resume"]:
            if r["data"]["target_tid"] == tid:
                require(ref["seq"] > joined, "first_resume_before_join", joined, ref)
        for kind in ("exec_entry", "exec_event"):
            execution, q = single(kind, "reader")
            require(joined < q["seq"], "execution_before_join", joined, q)
            equal("execution_tid", tid, execution["tid"])
        clean_exec_checks(data("exec_entry", "reader"), data("exec_event", "reader"))
        compare_stage_file("birth_exec_image", image_operand("subject")[1], data("exec_event", "reader")["image"])
    decision(3, "birth_join_operands", ["birth_event", "birth_stop", "clone_return", "birth_join"], birth_join)
    def clean_exec():
        entry, event = data("exec_entry"), data("exec_event")
        clean_exec_checks(entry, event)
        reviewed_literal("launcher", "exec_path", entry["path_literal"])
        reviewed_literal("launcher", "subject_argv", entry["argv_table"]["literal"])
        equal("argv_count", 1, len(entry["argv_literals"]))
        reviewed_literal("launcher", "subject_name", entry["argv_literals"][0])
        equal("argv_words", [entry["argv_literals"][0]["pointer"], 0], entry["argv_table"]["words"])
        compare_stage_file("exec_subject_image", event["image"], image_operand("subject")[1])
    decision(2, "clean_exec", ["exec_entry", "exec_event"], clean_exec)
    def startup_slots():
        manifest = decode_row(originals["manifest"])
        for role, expected in (("holder", [6, 10, 11, 12, 13]), ("reader", [3, 4, 5, 6, 10, 11])):
            setup = [r["data"] for r, _ in by_kind["setup"] if r["writer"] == role and r["data"]["op"] == "rt_sigaction"]
            equal("startup_record_count", 1, len(setup))
            inventory = setup[0]["startup_inventory"]
            slots = enumerated_residual(inventory["slots"], inventory["enum_call"]["enumerators"])
            equal("inherited_slots_" + role, expected, [s["number"] for s in slots])
            by_fd = {s["number"]: s for s in slots}
            equal("inherited_cloexec", [False] * len(expected), [s["cloexec"] for s in slots])
            equal("journal_root_mode", stat.S_IFDIR | 0o700, by_fd[6]["target_mode"])
            ends = [s for s in slots if s["number"] >= 10]
            equal("barrier_distinct", len(ends), len({(s["target_stat_dev"], s["target_stat_ino"]) for s in ends}))
            for end in ends:
                equal("barrier_end", [stat.S_IFIFO, (end["number"] - 10) % 2],
                      [stat.S_IFMT(end["target_mode"]), end["fdinfo_flags"] & (os.O_ACCMODE | os.O_NONBLOCK)])
            if role == "reader":
                for fd, name in ((4, "subject"), (5, "launcher")):
                    st = manifest["images"][name]["file"]["stat"]
                    equal("inherited_" + name, [st["dev"], st["ino"], st["mode"], os.O_RDONLY],
                          [by_fd[fd][k] for k in ("target_stat_dev", "target_stat_ino", "target_mode")] +
                          [by_fd[fd]["fdinfo_flags"] & os.O_ACCMODE])
    decision(2, "startup_slots", ["setup", "stage_pin"], startup_slots)
    def inventory_replay():
        bound = ref_lookup(index, data("start", "reader")["manifest_ref"])
        equal("custody_pin", ["driver", "stage_pin", "prepare", "sha256"],
              [bound["writer"], bound["kind"], bound["data"]["stage"], bound["data"]["item"]])
        table = need(bound["data"].get("custody_table"), "expected_slot_table", "prepare custody cuts")
        equal("custody_table", custody_table(), table)
        rows = [r for r, _ in streams["driver"] if r["kind"] == "writer_inventory"]
        pins = {}
        for role in ("driver", "holder", "reader"):
            seal = need((seals or {}).get(role), "original_seal", role)
            pins[role] = dict(dev=seal["stat"]["dev"], ino=seal["stat"]["ino"], mnt_id=seal["mnt_id"])
        numbers = {}
        for role in ("reader", "holder"):
            posts = [r["data"] for r, _ in by_kind["post_close"] if r["writer"] == "driver" and
                     r["data"]["original"]["writer"] == role]
            need(posts or None, "closing_slot", role)
            numbers[role] = posts[0]["closed_slot"]["number"]
        gate_ends = [r["data"] for r, _ in by_kind["gate"] if r["data"]["action"] == "create"]
        equal("gate_created_ends", ["read", "write"], sorted(end["end"] for end in gate_ends))
        gate_slots = {end["end"]: end for end in gate_ends}
        for key in ("pipe_dev", "pipe_ino"):
            equal("gate_" + key, gate_slots["read"][key], gate_slots["write"][key])
        gate = gate_slots["write"]
        gate = dict(gate, write_fd=gate["fd"])
        command = decode_row(originals["operand"])
        equal("custody_handoff_pin", identity, command["custody_identity"])
        helper = data("birth_join", "reader")["creator"]
        child = data("birth_join", "reader")["child"]
        births = dict(driver=streams["driver"][0][0]["actor"], reader=streams["reader"][0][0]["actor"],
                      holder=streams["holder"][0][0]["actor"], helper=helper, subject=child)
        inherited = data("exec_entry", "reader")["pre_fd_list"][0]
        pos = 0
        for stage in table:
            group = rows[pos:pos + len(stage["live"])]
            pos += len(group)
            if len(group) != len(stage["live"]):
                raise Refusal("BLOCKED", "custody_group", stage, [r["data"]["target_role"] for r in group])
            inv = [r["data"] for r in group]
            equal("custody_roles", stage["live"], sorted(i["target_role"] for i in inv))
            equal("custody_cut", [stage["cut"]] * len(group), [i["cut"] for i in inv])
            observed = {i["target_role"]: i for i in inv}
            cut = stage["cut"]
            if cut == "child_post_exec":
                births["subject"] = dict(child, exe_sha256=pin("elf", "subject.sha256"))
            for fields in inv:
                equal("custody_target_birth", births[fields["target_role"]], fields["target_birth"])
                equal("custody_observer", births["driver"], fields["observer"])
                handoffs = [s for s in fields["slots"] if
                            [s["target_stat_dev"], s["target_stat_ino"], s["fdinfo_mnt_id"]] == list(identity)]
                equal("custody_handoff_slot", [[stage["custody_fd"], True]] if fields["target_role"] == "driver" else [],
                      [[s["number"], s["cloexec"]] for s in handoffs])
                equal("custody_barrier", inv[0]["barrier_ref"], fields["barrier_ref"])
                ids = inventory_journals(fields["original_ids"], gate, bool(stage["gate_reader"] or stage["gate_writer"]))
                equal("inventory_open_owners", stage["writers"], sorted(v["role"] for v in ids))
                for v in ids:
                    role = v["role"]
                    equal("inventory_original", pins[role], {k: v[k] for k in pins[role]})
                    if role == "driver" and fields is inv[0] and (pos == 1 or cut == "writer_reopen"):
                        numbers[role] = v["number"]
                    equal("inventory_writer_slot", numbers[role], v["number"])
                if "owner_inventory" in fields:
                    own = fields["owner_inventory"]
                    equal("owner_slot_table", enumerated_residual(own["slots"], own["enum_call"]["enumerators"]),
                          fields["slots"])
            for role, original in pins.items():
                active = role if role in stage["writers"] else None
                check_original_slots(inv, original, active, numbers.get(role) if active else None)
            check_gate_writers(observed, gate, stage["gate_writer"] == "holder")
            read_end = []
            if stage["gate_reader"]:
                role = stage["gate_reader"]
                read_end.append([role, gate_slots["read"]["fd"] if role == "holder" else 3])
            equal("custody_gate_readers", read_end, [[role, s["number"]] for role, record in observed.items()
                  for s in record["slots"] if s["fdinfo_flags"] & os.O_ACCMODE == os.O_RDONLY and
                  (s["target_stat_dev"], s["target_stat_ino"]) == (gate["pipe_dev"], gate["pipe_ino"])])
            uncloexec = dict(inherited, cloexec=False, fdinfo_flags=inherited["fdinfo_flags"] & ~os.O_CLOEXEC)
            if "helper" in observed:
                pipe_slots = [s for s in observed["helper"]["slots"] if s["number"] == 3]
                if read_end:
                    equal("helper_gate_slot", 1, len(pipe_slots))
                    equal("helper_gate_cloexec", False, pipe_slots[0]["cloexec"])
                equal("helper_inherited_slots", (pipe_slots if read_end else []) + [uncloexec], observed["helper"]["slots"])
            if "subject" in observed:
                slots = observed["subject"]["slots"]
                if cut in ("child_initial_stop", "child_pre_exec"):
                    equal("subject_exec_slot", [uncloexec if cut == "child_initial_stop" else inherited], slots)
                    equal("subject_inherited_slot_numbers", [4], [s["number"] for s in slots])
                    seal = image_operand("subject")[1]
                    equal("inherited_image", [seal["stat"]["dev"], seal["stat"]["ino"]],
                          [slots[0]["target_stat_dev"], slots[0]["target_stat_ino"]])
                else:
                    expected = [data("registration", "holder")["fd"]["slot"]] if cut in ("held_entry", "pre_release") else []
                    check_subject_slots(expected, slots)
        equal("custody_inventory_count", pos, len(rows))
    decision(2, "inventory_cuts", ["writer_inventory", "post_close", "start", "gate"], inventory_replay)
    def credentials(receiver):
        other = "holder" if receiver == "reader" else "reader"
        reg = data("registration", "holder")
        sock = data("peer_socket", receiver)
        msg = data("peer_message", receiver)
        peer_credentials(sock, msg, reg, receiver)
        handle = ref_lookup(index, sock["handle_ref"])
        equal("registered_peer_handle", [receiver, "handle", other, reg[other]],
              [handle["writer"], handle["kind"], handle["data"]["role"], handle["data"]["birth"]])
        equal("registered_peer_live", 0, handle["data"]["poll_call"]["rc"])
        for record in (sock, msg):
            equal("peer_connection", [receiver, reg[other], reg[other]["start_ticks"], sock["handle_ref"],
                                      1, 5, sock["socket_stat"]],
                  [record[k] for k in ("side", "registered_birth", "start_ticks", "handle_ref",
                                        "passcred", "socket_type", "socket_stat")])
            equal("socket_peer_ids", [reg[other][k] for k in ("pid", "uid", "gid")],
                  [record["peer_" + k] for k in ("pid", "uid", "gid")])
        one_call(sock["call"], "getsockopt")
        one_call(msg["call"], "recvmsg")
        equal("socket_call", 0, sock["call"]["rc"])
        equal("message_count", msg["byte_count"], msg["call"]["rc"])
        incoming = data("ack_received" if receiver == "holder" else "consume_received", receiver)
        equal("message_packet_length", incoming["packet"]["length"], msg["byte_count"])
    for role in ("holder", "reader"):
        decision(2, role + "_peer_credentials", ["registration", "peer_socket", "peer_message", "handle"],
                 lambda: credentials(role))
    def owner_close(role, roles):
        found = [(row, ref) for row, ref in by_kind["post_close"]
                 if row["writer"] == "driver" and row["data"]["original"]["writer"] == role]
        need(found or None, role + "_post_close", role)
        equal(role + "_post_close_count", 1, len(found))
        driver = streams["driver"][0][0]["actor"]
        return close_barrier(found[0][0], index, driver, roles)
    for role, live_roles in (("reader", ("driver", "reader", "holder")),
                             ("holder", ("driver", "holder"))):
        decision(2, role + "_post_close", ["post_close", "writer_inventory"],
                 lambda role=role, roles=live_roles: owner_close(role, roles))
    def temporary_driver_cut():
        posts = [r for r, _ in by_kind["post_close"] if r["writer"] == "driver" and r["data"]["original"]["writer"] == "driver"]
        need(posts or None, "temporary_driver_close", "driver post_close")
        equal("temporary_driver_close_count", 1, len(posts))
        post = posts[0]
        end = close_barrier(post, index, post["actor"], ("driver",), unborn=("holder", "reader", "helper", "subject"))
        forks = [r["data"]["call"] for r, _ in by_kind["native"] if r["writer"] == "driver"
                 and r["data"]["call"]["op"] == "fork" and r["data"]["call"]["object"] == "holder"]
        equal("holder_creation_count", 1, len(forks))
        require(end < forks[0]["begin_ns"], "post_close_before_creation", end, forks[0])
        transitions = [r["data"]["call"] for r,_ in by_kind["native"] if r["writer"] == "driver"
                       and r["data"]["call"]["cut"] == "holder_image_staging"]
        equal("staging_transitions", [["openat","build"], ["openat","build/holder"], ["close","build"],
                                      ["close","build/holder"]], [[c["op"], c["object"]] for c in transitions])
        previous = end
        for call in transitions:
            one_call(call)
            require(previous <= call["begin_ns"], "staging_order", previous, call)
            previous = call["end_ns"]
        require(transitions[2]["end_ns"] <= forks[0]["begin_ns"] <= forks[0]["end_ns"] <= transitions[3]["begin_ns"],
                "staged_fork_order", forks[0], transitions)
    decision(2, "temporary_driver_close", ["post_close", "writer_inventory", "native"], temporary_driver_cut)
    def named_close_seals():
        for role in ("driver", "reader", "holder"):
            posts = [r["data"] for r,_ in by_kind["post_close"] if r["data"]["original"]["writer"] == role]
            need(posts or None, "named_close_cut", role)
            equal("named_close_count", 1, len(posts))
            post = posts[0]
            original = post["original"]
            checks = [r["data"] for r,_ in by_kind["original_check"] if r["writer"] == "driver" and
                      r["data"]["purpose"] == "closed_original" and r["data"]["original"]["writer"] == role]
            need(checks or None, "named_seal", role)
            equal("named_seal_count", 1, len(checks))
            check = checks[0]
            expected = need((seals or {}).get(role), "reopened_owner", role)
            checked_original_prefix(check, original, original["ref"], originals[role], holder=False)
            if role == "driver":  # The temporarily closed prefix precedes later appends.
                equal("temporary_named_stat", original["stat"], check["opened_stat"])
            else:
                equal("named_closed_stat", expected["stat"], check["opened_stat"])
            equal("named_closed_identity", [expected["stat"]["dev"], expected["stat"]["ino"], expected["mnt_id"],
                                           expected["dir_dev"], expected["dir_ino"]],
                  [original[k] for k in ("dev", "ino", "mnt_id", "dir_dev", "dir_ino")])
            require(post["close_call"]["end_ns"] <= check["open_call"]["begin_ns"],
                    "seal_after_close", post["close_call"], check["open_call"])
    decision(2, "named_close_seals", ["original_check", "post_close"], named_close_seals)
    handoff_state = {}
    def handoff():
        copy, rows = final_custody(custody, need(identity, "final_handoff_identity", "identity"), copies, handoff_state)
        inv, inv_ref = rows[0]
        if inv["kind"] == "missing" and inv["data"]["predicate"] != "driver_self_inventory.through_ns":
            raise Refusal("BLOCKED", "final_inventory", "complete final inventory", inv["data"])
        post_row = rows[1][0]
        equal("final_close_kind", "post_close", post_row["kind"])
        post = post_row["data"]
        index[canonical(inv_ref)] = inv
        close_barrier(post_row, index, streams["driver"][0][0]["actor"], ("driver",))
        if inv["kind"] == "writer_inventory":
            fields = inv["data"]
            equal("final_open_writers", [], fields["original_ids"])
            for role in ("driver", "reader", "holder"):
                seal = seals[role]
                check_original_slots([fields], dict(dev=seal["stat"]["dev"], ino=seal["stat"]["ino"], mnt_id=seal["mnt_id"]))
            equal("final_custody_slot", [[9, True]], [[slot["number"], slot["cloexec"]] for slot in fields["slots"]
                  if [slot["target_stat_dev"], slot["target_stat_ino"], slot["fdinfo_mnt_id"]] == list(identity)])
        original = post["original"]
        raw = originals["driver"]
        equal("final_command_length", original["length"], len(raw))
        equal("final_command_range", ["driver", "run/commands.jsonl", 0],
              [original["writer"], original["path"], original["offset"]])
        equal("final_command_hash", original["sha256"], sha(raw))
        equal("final_command_ref", original["ref"], streams["driver"][-1][1])
        seal = need((seals or {}).get("driver"), "reopened_command", original)
        equal("final_command_stat", original["stat"], seal["stat"])
        equal("final_command_identity", [original[k] for k in ("dev", "ino", "mnt_id", "dir_dev", "dir_ino")],
              [seal["stat"]["dev"], seal["stat"]["ino"], seal["mnt_id"], seal["dir_dev"], seal["dir_ino"]])
        return copy
    decision(2, "final_driver_custody", ["writer_inventory", "terminal"], handoff)
    decisions.record("R2", "handoff_seals", [], "complete seal mask", handoff_state,
                     lambda: check_handoff_seals(handoff_state), capture=True)
    def lifetime():
        ent = data("open_entry")
        equal("open_nr", 257, ent["stop"]["nr"])
        equal("open_flags", os.O_NOFOLLOW | os.O_CLOEXEC | os.O_RDONLY, ent["flags"])
        equal("open_dirfd", -100, ent["dirfd"])
        equal("open_mode", 0, ent["mode"])
        root = data("start", "reader")
        reviewed_literal("subject", "fixture_path", ent["path_literal"])
        equal("relative_fixture_path", (FIXTURE.encode() + b"\0").hex(), ent["path_literal"]["reviewed_hex"])
        check_open_cwd(root, ent)
        for kind, label in (("open_entry", "subject_openat"), ("open_return", "subject_openat"),
                            ("hold_entry", "subject_sleep"), ("hold_return", "subject_sleep")):
            observed = data(kind, "reader")
            equal("lifetime_image", data("exec_event", "reader")["image"], observed["exe"])
            reviewed_site("subject", label, observed)
        reviewed_literal("subject", "sleep_interval", data("hold_entry")["timespec_literal"])
        opened, generation = single("open_return")
        start = opened["data"]
        check_open_return(start)
        slot, fixture = start["slot"], root["fixture"]
        equal("live_fixture_identity", [fixture["stat"]["dev"], fixture["stat"]["ino"], fixture["mnt_id"],
                                         fixture["stat"]["ino"], fixture["stat"]["mode"], os.O_RDONLY, True],
              [slot[k] for k in ("target_stat_dev", "target_stat_ino", "fdinfo_mnt_id", "fdinfo_ino", "target_mode")]
              + [slot["fdinfo_flags"] & os.O_ACCMODE, slot["cloexec"]])
        for enter, leave in (("open_entry", "open_return"), ("hold_entry", "hold_return")):
            equal("lifetime_entry_ref", single(enter)[1], data(leave)["stop"]["entry_ref"])
        for kind in ("hold_entry", "hold_return", "held_close"):
            obs = data(kind)
            check_generation(generation, obs["fd"])
            equal("fd_lifetime", start["slot"], obs["fd"]["slot"])
        # Every wait advances the reader's kernel cursor. Include unexpected
        # waits and continuations in the comparison, even with a different TID.
        first = single("open_entry", "reader")[1]
        last = single("held_close", "reader")[1]
        track = [(r, q) for r, q in streams["reader"][first["seq"] - 1:last["seq"]]
                 if r["source"] == "reader_wait" or r["kind"] == "resume"]
        stops = ("open_entry", "open_return", "hold_entry", "hold_return", "held_close")
        for kind, expected_site in (("open_entry", "subject_openat"), ("hold_entry", "subject_sleep"), ("held_close", "subject_close")):
            stop = data(kind, "reader")["stop"]
            equal("entry_site_and_op", [expected_site, 1, pin("sites", "subject." + expected_site + ".ip")],
                  [stop["site_id"], stop["op"], stop["ip"]])
        equal("file_lifetime_transitions", ["open_entry", "resume", "open_return", "resume", "hold_entry",
              "resume", "hold_return", "resume", "held_close"], [r["kind"] for r, _ in track])
        tid = data("birth_join", "reader")["child"]["pid"]
        for kind in stops:
            observed = data(kind, "reader")
            equal("lifetime_stop_identity", [tid, 0, 0xc000003e, 0x857f],
                  [observed["stop"][k] for k in ("wait_tid", "event_code", "arch", "raw_wait_status")])
        for (stop, q), (resume, _) in zip(track[::2], track[1::2]):
            expected_purpose = "arm_after_sleep" if stop["kind"] == "hold_return" else "trace_step"
            equal("lifetime_continuation", [q, expected_purpose, tid, 24, 0, None],
                  [resume["data"][k] for k in ("stop_ref", "purpose", "target_tid", "request", "resume_rc", "resume_errno")])
        return sleep_observation(data("hold_entry"), data("hold_return"), start["stop_ns"],
                                 data("held_close")["stop_ns"])
    decision(4, "fd_lifetime", ["open_return", "hold_entry", "hold_return", "held_close"], lifetime)
    def held():
        record, ref = single("held_close")
        reg, reg_ref = single("registration", "holder")
        independent, _ = single("holder_held", "holder")
        for row in (record, independent):
            equal("held_task_session", [reg[k] for k in ("boot", "run_nonce", "stimulus_nonce")] +
                  [reg["data"]["subject"], reg["data"]["tid"]],
                  [row[k] for k in ("boot", "run_nonce", "stimulus_nonce", "subject", "tid")])
        equal("held_task", record["data"]["task"], independent["data"]["task"])
        equal("registered_generation", single("open_return", "reader")[1], reg["data"]["fd"]["generation_ref"])
        equal("held_image_birth", reg["data"]["subject"]["exe_sha256"], independent["data"]["exe"]["sha256"])
        equal("holder_registration", reg_ref, independent["data"]["registration_ref"])
        equal("reader_registration", single("registration", "reader")[1], record["data"]["registration_ref"])
        held_tuple(record["data"], independent["data"], reg["data"], single("open_return")[1], ref)
    decision(5, "held_tuple", ["held_close", "holder_held", "open_return", "registration"], held)
    def reader_original_checks():
        durable, durable_ref = single("durable", "reader")
        held_ref = single("held_close", "reader")[1]
        ack = packet_bytes(data("ack_sent", "reader")["packet"], "ack")
        equal("ack_held", held_ref, ack["held"])
        equal("ack_durable", durable_ref, ack["durable"])
        receipt = durable["data"]
        origin = receipt["original"]
        seal = seals["reader"]
        equal("held_original_identity", [seal["stat"]["dev"], seal["stat"]["ino"], seal["mnt_id"],
              seal["dir_dev"], seal["dir_ino"]], [origin[k] for k in ("dev", "ino", "mnt_id", "dir_dev", "dir_ino")])
        equal("reader_original_path", "run/reader/events.jsonl", origin["path"])
        equal("reader_original_writer", "reader", origin["writer"])
        equal("durable_prefix_ref", held_ref, origin["ref"])
        equal("reader_original_offset", 0, origin["offset"])
        equal("reader_prefix_seal", [held_ref["through_len"], held_ref["through_sha256"]],
              [origin["length"], origin["sha256"]])
        checks = [r["data"] for r, _ in by_kind["original_check"] if r["writer"] == "holder"]
        proofs = []
        for q in (held_ref, durable_ref):
            matching = [c for c in checks if c["original"]["ref"] == q]
            need(matching or None, "holder_original_check", q)
            equal("holder_original_check_count", 1, len(matching))
            proofs.append(checked_original_prefix(matching[0], origin, q, originals["reader"]))
        return proofs
    decision(5, "held_prefixes", ["held_close", "durable", "ack_sent", "original_check"], reader_original_checks)
    def exchange():
        regrow, registration = single("registration", "holder")
        reg = regrow["data"]
        echo, echo_ref = single("registration", "reader")
        equal("registration_echo", dict(reg, other_registration=registration), echo["data"])
        held, held_ref = single("held_close", "reader")
        equal("held_registration", echo_ref, held["data"]["registration_ref"])
        arm, = only_resume("arm_after_sleep")
        start, _ = checkpoint_budget(streams.get("reader", []))
        arm_call = arm[0]["data"]
        equal("arm_observation", [single("hold_return", "reader")[1], reg["tid"], 24, 0, None],
              [arm_call[k] for k in ("stop_ref", "target_tid", "request", "resume_rc", "resume_errno")])
        deadline = checked_deadline(arm_call["resume_begin_ns"], start)
        require(arm_call["resume_end_ns"] <= held["data"]["stop_ns"] < deadline, "arm_before_held",
                [arm_call["resume_end_ns"], deadline], held["data"]["stop_ns"])
        common = dict(schema_version=1, domain=DOMAIN, **{k: regrow[k] for k in ("boot", "run_nonce", "stimulus_nonce")},
                      **{k: reg[k] for k in ("reader", "holder", "subject", "challenge", "tid")}, deadline_ns=deadline)
        durable, durable_ref = single("durable", "reader")
        consumed, consume_ref = single("consumed", "holder")
        receipt, receipt_ref = single("consume_durable", "holder")
        ack = dict(common, kind="ack", edge="fixture.close", phase="entry", syscall=3, fd=reg["fd"], reg=registration,
                   arm=arm[1], held=held_ref, durable=durable_ref, stop_ns=held["data"]["stop_ns"],
                   fsynced_ns=durable["data"]["fsynced_ns"])
        ack_digest = sha(canonical(ack))
        response = dict(common, kind="consumed", registration=registration, held=held_ref, ack_sha256=ack_digest,
                        consume=consume_ref, consume_durable=receipt_ref, consumed_ns=receipt["data"]["consumed_ns"])
        for expected, sender, receiver, tx, rx, marker, proof in (
                (ack, "reader", "holder", "ack_sent", "ack_received", held_ref, durable_ref),
                (response, "holder", "reader", "response_sent", "consume_received", consume_ref, receipt_ref)):
            sent, received = data(tx, sender), data(rx, receiver)
            raw = canonical(expected)
            packet = dict(length=len(raw), hex=raw.hex(), sha256=sha(raw))
            for record in (sent, received):
                equal("wire_body", expected, packet_bytes(record["packet"], expected["kind"]))
                equal("wire_octets", packet, record["packet"])
                equal("packet_bindings", [registration, held_ref], [record["registration_ref"], record["held_ref"]])
                if expected is response:
                    equal("response_consume", consume_ref, record["consume_ref"])
            equal("send_socket", single("peer_socket", sender)[1], sent["peer_socket_ref"])
            msg, msg_ref = single("peer_message", receiver)
            equal("receive_message", msg_ref, received["peer_message_ref"])
            equal("receive_io", len(raw), msg["data"]["byte_count"])
            for field in ("begin_clock", "end_clock", "begin_ns", "end_ns", "rc", "errno"):
                equal("receive_call_binding", [msg["data"]["call"][field]], [received["io"][field]])
            for call, op, rc in ((sent["io"], "sendmsg", len(raw)), (received["io"], "recvmsg", len(raw)),
                                 (received["check_call"], "check", 0)):
                one_call(call, op)
                equal("wire_call_rc", rc, call["rc"])
                require(call["end_ns"] < deadline, "wire_deadline", deadline, call["end_ns"])
            equal("wire_times", [sent["io"]["begin_ns"], received["io"]["end_ns"], received["check_call"]["end_ns"]],
                  [sent["sent_ns"], received["received_ns"], received["checked_ns"]])
            require(sent["sent_ns"] <= received["received_ns"] <= received["check_call"]["begin_ns"],
                    "wire_order", sent["sent_ns"], [received["received_ns"], received["check_call"]["begin_ns"]])
            equal("prefix_check_count", 2, len(received["original_check_refs"]))
            for ref, checked in zip((marker, proof), received["original_check_refs"]):
                row = ref_lookup(index, checked)
                equal("prefix_check_owner", [receiver, "original_check"], [row["writer"], row["kind"]])
                check = row["data"]
                source = data("durable" if sender == "reader" else "consume_durable", sender)["original"]
                seal = need((seals or {}).get(sender), "prefix_file_seal", sender)
                equal("prefix_registered_file", [source[k] for k in ("dev", "ino", "mnt_id", "dir_dev", "dir_ino")],
                      [seal["stat"]["dev"], seal["stat"]["ino"], seal["mnt_id"], seal["dir_dev"], seal["dir_ino"]])
                checked_original_prefix(check, source, ref, originals[sender], holder=receiver == "holder")
                equal("prefix_check_end", check["read_call"]["end_ns"], check["completed_ns"])
                require(check["completed_ns"] <= received["check_call"]["begin_ns"], "prefix_before_verify",
                        received["check_call"]["begin_ns"], check["completed_ns"])
        recv, recv_ref = single("ack_received", "holder")
        check_ack_right(data("ack_received", "holder")["packet"], data("registration", "holder")["challenge"],
                        streams["holder"][:recv_ref["seq"]-1])
        equal("consume_marker", dict(registration_ref=registration, held_ref=held_ref, ack_received_ref=recv_ref,
                                     ack_sha256=ack_digest, challenge=reg["challenge"], deadline_ns=deadline,
                                     received_ns=recv["data"]["received_ns"], checked_ns=recv["data"]["checked_ns"]),
              consumed["data"])
        require(ack["fsynced_ns"] <= consumed["data"]["received_ns"] <= consumed["data"]["checked_ns"]
                <= receipt["data"]["append_call"]["begin_ns"], "consume_order",
                [ack["fsynced_ns"], receipt["data"]["append_call"]["begin_ns"]], consumed["data"])
    def only_resume(purpose):
        matches = [(r, q) for r, q in by_kind["resume"] if r["writer"] == "reader" and r["data"]["purpose"] == purpose]
        need(matches or None, purpose, "resume")
        equal("resume_count", 1, len(matches))
        return matches
    decision(6, "release_authority", ["resume", "peer_loss", "missing", "consume_durable", "disarm"],
             lambda: check_release_authority(streams.get("reader", []), streams.get("holder", [])))
    decision(6, "one_use_history", ["registration", "consumed", "resume", "peer_socket"],
             lambda: one_use_history([item for role in ("reader", "holder") for item in streams.get(role, [])]))
    decision(6, "packet_exchange", ["registration", "ack_sent", "ack_received", "response_sent", "consume_received",
                                    "consumed", "consume_durable", "durable", "original_check"], exchange)
    def receipt_chain(writer, marker, receipt, sent):
        start, _ = checkpoint_budget(streams.get("reader", []))
        arm = [r for r, _ in by_kind["resume"] if r["writer"] == "reader" and r["data"]["purpose"] == "arm_after_sleep"]
        need(arm or None, "arm_after_sleep", "successful arm")
        equal("arm_count", 1, len(arm))
        equal("arm_rc", 0, arm[0]["data"]["resume_rc"])
        deadline = checked_deadline(arm[0]["data"]["resume_begin_ns"], start)
        return receipt_durability(streams[writer], single(marker, writer), single(receipt, writer), single(sent, writer), deadline)
    for number, role, marker, receipt, sent in ((5, "reader", "held_close", "durable", "ack_sent"),
                                                (6, "holder", "consumed", "consume_durable", "response_sent")):
        decision(number, receipt + "_publication", [marker, receipt, "native", sent, "resume", "start", "checkpoint"],
                 lambda: receipt_chain(role, marker, receipt, sent))
    def release():
        resumes = [r for r, _ in by_kind["resume"]]
        def purpose(p):
            matches = [r for r in resumes if r["data"]["purpose"] == p]
            if not matches:
                raise Refusal("BLOCKED", p, 1, 0)
            equal("resume_count", 1, len(matches))
            return matches[0]
        arm = purpose("arm_after_sleep")["data"]["resume_begin_ns"]
        start, _ = checkpoint_budget(streams.get("reader", []))
        obs, ref = single("release_check")
        final = purpose("release_close")
        c = obs["data"]
        reg = data("registration", "holder")
        check_release(obs, single("consume_received")[1], single("held_close")[1], single("open_return")[1],
                      data("peer_socket", "reader")["handle_ref"], reg, arm, start)
        peer = ref_lookup(index, c["peer_handle_ref"])
        equal("holder_handle_birth", reg["holder"], peer["data"]["birth"])
        equal("release_ref", ref, final["data"]["release_check_ref"])
        equal("release_tid", reg["tid"], final["data"]["target_tid"])
        equal("release_stop", c["stop_ref"], final["data"]["stop_ref"])
        equal("release_consume", single("consumed", "holder")[1], final["data"]["consume_ref"])
        response, response_ref = single("consume_received", "reader")
        equal("outstanding_stop_continuations", [final["seq"]],
              [r["seq"] for r in resumes if r["writer"] == "reader" and r["data"]["stop_ref"] == c["stop_ref"]])
        require(response_ref["seq"] < ref["seq"] and response["data"]["checked_ns"] <= obs["from_ns"],
                "response_before_release_check", [ref["seq"], obs["from_ns"]],
                [response_ref["seq"], response["data"]["checked_ns"]])
        require(obs["seq"] < final["seq"], "release_sequence", obs["seq"], final["seq"])
        require(obs["through_ns"] <= final["data"]["resume_begin_ns"], "release_interval",
                obs["through_ns"], final["data"]["resume_begin_ns"])
        if final["data"]["resume_rc"] < 0:
            raise Refusal("BLOCKED", "release_returned_error", 0, final["data"])
        equal("release_rc", 0, final["data"]["resume_rc"])
        equal("release_request", [24, None], [final["data"]["request"], final["data"]["resume_errno"]])
        calls = [r["data"]["call"] for r, q in streams["reader"][ref["seq"]:final["seq"] - 1]
                 if r["kind"] == "native" and r["data"]["call"]["cut"] == "pre_release"]
        equal("final_check_calls", ["status", "stat", "syscall", "holder"], [c["object"] for c in calls])
        last = obs["through_ns"]
        for call in calls:
            one_call(call, "poll" if call["object"] == "holder" else "read")
            require(last <= call["begin_ns"], "final_check_order", last, call["begin_ns"])
            last = call["end_ns"]
        equal("final_holder_poll", 0, calls[-1]["rc"])
        require(last <= final["data"]["resume_begin_ns"], "final_check_before_resume",
                last, final["data"]["resume_begin_ns"])
        return deadline_check(final["data"]["resume_end_ns"], arm, start, "release_end", True)
    decision(6, "release", ["registration", "resume", "release_check", "consume_received"], release)
    def release_counts():
        held = single("held_close", "reader")[1]
        successful = [q for r, q in by_kind["resume"] if r["writer"] == "reader" and
                      r["data"]["stop_ref"] == held and r["data"]["resume_rc"] == 0]
        actual = [sum(r["writer"] == "holder" for r, _ in by_kind[k]) for k in ("registration", "consumed", "consume_durable")]
        equal("release_counts", [1, 1, 1, 1], actual + [len(successful)])
        end = ref_lookup(index, successful[0])["data"]["resume_end_ns"]
        arm = only_resume("arm_after_sleep")[0][0]["data"]["resume_begin_ns"]
        start, _ = checkpoint_budget(streams.get("reader", []))
        return deadline_check(end, arm, start, "release_end", True)
    decision(6, "release_counts_and_margin", ["registration", "held_close", "consume_durable", "consumed", "resume"], release_counts)
    def return_and_exit():
        close_observation(data("close_return"), single("held_close")[1])
        close, close_ref = single("close_return", "reader")
        held, held_ref = single("held_close", "reader")
        equal("closed_generation_and_slot", held["data"]["fd"], close["data"]["fd"])
        equal("closed_handle", data("birth_join", "reader")["handle_ref"], close["data"]["handle_ref"])
        exit_row, _ = single("exit_entry", "reader")
        equal("close_exit_identity", [held["subject"], held["tid"]], [exit_row["subject"], exit_row["tid"]])
        check_exit_order(held_ref, close_ref, exit_row)
        equal("exit_nr", 231, data("exit_entry")["stop"]["nr"])
        equal("exit_status", 0, data("exit_entry")["status_arg"])
    decision(7, "return_and_death", ["close_return", "exit_entry", "held_close"], return_and_exit)
    def role_death(role):
        join, _ = single("birth_join", "reader")
        enrolled = join["data"]["child" if role == "subject" else "creator"]
        (term, ref), (reap, _), fatal = reader_death_sequence(streams["reader"], role, join, enrolled)
        handle = ref_lookup(index, term["data"]["identity_ref"])
        equal("terminal_handle", ["reader", "handle", role, enrolled],
              [handle["writer"], handle["kind"], handle["data"]["role"], handle["data"]["birth"]])
        if fatal:
            raise Refusal("BLOCKED", role + "_scheduled_exit", "scheduled exit", dict(terminal=ref, reap=reap["data"]))
        wait_observations(enrolled["pid"], term["data"], ref, reap["data"])
    for role in ("helper", "subject"):
        decision(7, role + "_return_and_wait", ["birth_join", "exit_event", "resume", "terminal", "reap"],
                 lambda role=role: role_death(role))
    def covered():
        tips = {}
        for writer in ("reader", "driver", "holder"):
            rows = need(streams.get(writer), "coverage_stream", writer)
            for r, _ in rows:
                loss_accounting(r)
                if r["kind"] == "peer_loss":
                    raise Refusal("BLOCKED", "lost_coverage", "continuous required coverage", r["data"])
                if r["kind"] == "missing":
                    if r["data"]["class"] == "B2" and r["data"]["operation"] in ("encode_park", "write"):
                        principal_refusal(r)
                    raise Refusal("BLOCKED", "missing_coverage", r["data"]["expected"], r["data"])
            origin_clocks(rows)
            tip = rows[-1][1]
            equal("coverage_original_seal", [seals[writer]["bytes"], seals[writer]["sha256"]],
                  [tip["through_len"], tip["through_sha256"]])
            tips[writer] = tip
        need(by_kind["shutdown"] or None, "shutdown", "terminal accounting")
        return {writer: [tip["through_len"], tip["through_sha256"]] for writer, tip in tips.items()}
    def shutdown_time():
        shutdown, _ = single("shutdown", "driver")
        completed = shutdown["data"]
        if completed["cut"] in ("bootstrap_blocked", "cleanup"):
            raise Refusal("BLOCKED", "shutdown_coverage", "complete shutdown", completed)
        _, bound = checkpoint_budget(streams.get("reader", []))
        end = uint(completed["end_ns"])
        equal("shutdown_disposition", "on_time" if end <= bound else "late", completed["cut"])
        require(end <= bound, "shutdown_end", bound, end)
    decision(8, "driver_shutdown_time", ["start", "checkpoint", "shutdown"], shutdown_time)
    def shutdown_sources():
        completed = data("shutdown", "driver")
        roles = {role: streams[role] for role in ("reader", "holder")}
        counts = sourced_counts(roles, roles)
        equal("shutdown_sourced_counts", counts, completed["counts"])
        for name, count in counts.items():
            equal("positive_" + name, 1, count["value"])
        for role, rows in roles.items():
            checkpoint, checkpoint_ref = single("checkpoint", role)
            pre = rows[checkpoint_ref["seq"] - 2][1]
            cp = checkpoint["data"]["original"]
            equal("checkpoint_prefix", [role, 0, pre, pre["through_len"], pre["through_sha256"]],
                  [cp[k] for k in ("writer", "offset", "ref", "length", "sha256")])
            equal("checkpoint_cut", "start", checkpoint["data"]["cut"])
            syncs = rows[checkpoint_ref["seq"]:checkpoint_ref["seq"] + 2]
            equal("checkpoint_sync_count", 2, len(syncs))
            last = checkpoint["through_ns"]
            for (native, _), target in zip(syncs, ("events.jsonl", role)):
                equal("checkpoint_sync_kind", "native", native["kind"])
                call = native["data"]["call"]
                one_call(call, "fsync")
                equal("checkpoint_sync_target", [target, "start", 0], [call["object"], call["cut"], call["rc"]])
                require(last <= call["begin_ns"], "checkpoint_sync_order", last, call["begin_ns"])
                last = call["end_ns"]
            row, ref = single("shutdown", role)
            final = row["data"]
            tips = {}
            for original, q in rows[:ref["seq"] - 1]:
                tips[original["source"]] = q
            equal("local_source_tips", [{"source": source, "ref": q} for source, q in tips.items()], final["source_tips"])
            equal("driver_source_tip", rows[-1][1], completed["source_tips"][role])
            equal("source_counter_names", sorted(counts), sorted(final["counts"]))
            run_start, run_bound = checkpoint_budget(roles["reader"])
            stop = data("held_close", "reader")["stop_ns"]
            consumed = data("consume_durable", "holder")["consumed_ns"]
            resume = only_resume("release_close")[0][0]["data"]
            intervals = dict(close_successes=[stop, final["end_ns"]], consumed=[stop, consumed],
                             exits=[run_start, final["end_ns"]],
                             held_entries=[run_start, stop] if role == "reader" else [stop, consumed],
                             release_resumes=[resume["resume_begin_ns"], resume["resume_end_ns"]])
            require(final["end_ns"] <= run_bound, "principal_shutdown_end", run_bound, final["end_ns"])
            expected_waits = ("helper", "subject") if role == "reader" else ("reader",)
            waits = []
            for target in expected_waits:
                for kind in ("terminal", "reap"):
                    found = [q for r, q in rows if r["kind"] == kind and r["data"]["role"] == target]
                    equal("owned_wait_count", 1, len(found))
                    waits.extend(found)
            equal("owned_shutdown_waits", waits, final["wait_refs"])
            for name, source in final["counts"].items():
                selected = counts[name]["refs"][0]
                if role == "holder" and name == "held_entries":
                    selected = single("holder_held", role)[1]
                original = ref_lookup(index, selected)
                equal("source_counter", [selected, original["source"], counts[name]["value"]],
                      [source["ref"], source["source"], source["count"]])
                equal("counter_interval_" + name, intervals[name], [source["from_ns"], source["through_ns"]])
                require(source["from_ns"] <= source["through_ns"] <= final["end_ns"], "source_interval",
                        final["end_ns"], [source["from_ns"], source["through_ns"]])
            equal("shutdown_uncovered", [], final["uncovered"])
            equal("shutdown_actions", ["shutdown", "permitted", "none"],
                  [final[k] for k in ("cut", "gate_disposition", "kill_disposition")])
        equal("driver_uncovered", [], completed["uncovered"])
        equal("driver_gate_disposition", "permit_closed", completed["gate_disposition"])
        expected = data("start", "reader")["fixture"]
        reader = data("shutdown", "reader")
        for key in ("fd_recheck", "name_recheck"):
            equal("reader_" + key, expected, reader[key])
            equal("driver_" + key, reader[key], completed[key])
        holder, holder_ref = single("shutdown", "holder")
        prior = streams["holder"][holder_ref["seq"] - 2][1]
        named = holder["data"]["name_recheck"]
        equal("holder_fd_recheck", named["opened_stat"], holder["data"]["fd_recheck"])
        checked_original_prefix(named, data("consume_durable", "holder")["original"], prior, originals["holder"])
        equal("holder_original_size", prior["through_len"], named["opened_stat"]["size"])
        equal("command_shutdown_tip", streams["driver"][single("shutdown", "driver")[1]["seq"] - 2][1],
              completed["source_tips"]["driver"])
        for observer, role in (("holder", "reader"), ("driver", "holder")):
            terminal, q = [(r, q) for r, q in by_kind["terminal"] if r["writer"] == observer and r["data"]["role"] == role][0]
            reaps = [r for r, _ in by_kind["reap"] if r["writer"] == observer and r["data"]["role"] == role]
            equal("principal_reap_count", 1, len(reaps))
            actor = streams[observer][0][0]["actor"]
            equal("principal_wait_owner", [actor, actor], [terminal["data"]["wait_owner"], reaps[0]["data"]["wait_owner"]])
            wait_observations(streams[role][0][0]["actor"]["pid"], terminal["data"], q, reaps[0]["data"])
        terminals = sorted(((r["data"]["role"], q) for r, q in by_kind["terminal"]), key=lambda item: item[0])
        equal("driver_terminal_roles", ["helper", "holder", "reader", "subject"], [t for t, _ in terminals])
        equal("driver_terminal_refs", [q for _, q in terminals], completed["wait_refs"])
    def count_coverage():
        # Evaluate the claimed zero even on a lost source. Positive shutdown
        # comparisons cannot run to completion on those streams.
        completed = data("shutdown", "driver")
        roles = {role: streams.get(role, []) for role in ("reader", "holder")}
        for name, counter in completed["counts"].items():
            if counter["value"] == 0 and counter["source"] in roles:
                records = roles[counter["source"]]
                closed = (counter["source"] in verified_originals and
                          sum(r["kind"] == "shutdown" for r,_ in records) == 1 and
                          not any(r["kind"] in ("missing", "peer_loss") for r,_ in records) and
                          all(r["loss_end"] == 0 for r,_ in records))
                check_count_coverage(roles, name, counter, [counter["source"]] if closed else [])
    decision(8, "count_coverage", ["shutdown", "missing", "peer_loss"], count_coverage)
    def teardown_bounds():
        starts = [row["data"]["start_ns"] for row, _ in by_kind["disarm"]]
        if not starts:
            completed = data("shutdown", "driver")
            equal("unissued_kill", "unissued", completed["kill_disposition"])
            equal("teardown_count", 0, len(by_kind["kill"]))
            return
        start, driver_limit = cleanup_cutoff(min(starts), [r for r, _ in by_kind["disarm"]])
        principal_limit = uint(start + 2_000_000_000)
        for row, _ in by_kind["disarm"]:
            if row["writer"] == "driver":
                bounds = row["data"]
                origin = bounds["supervision_origin"]
                if origin == "claim_open":
                    expected = uint(data("claim", "driver")["open_call"]["begin_ns"] + 10_000_000_000)
                else:
                    equal("driver_disarm_origin", "reader_checkpoint", origin)
                    _, expected = checkpoint_budget(streams["reader"])
                equal("supervision_deadline", expected, bounds["supervision_deadline_ns"])
        for kind, field in (("terminal", "waitid_call"), ("reap", "waitpid_call"), ("kill", "call")):
            for row, _ in by_kind[kind]:
                call = row["data"][field]
                if call["end_ns"] >= start:
                    limit = driver_limit if row["writer"] == "driver" else principal_limit
                    require(call["end_ns"] <= limit, "cleanup_" + kind, limit, call)
        raise Refusal("BLOCKED", "disarmed_coverage", "continuous required coverage", by_kind["disarm"])
    for row, ref in by_kind["terminal"]:
        decisions.record("R8", "terminal_status", [ref], [1, 2, 3], row["data"]["si_code"],
                         lambda: terminal_status(row["data"]))
    for kill, kill_ref in by_kind["kill"]:
        if kill["writer"] == "reader":
            def fatal_sequence():
                starts = [r["data"]["start_ns"] for r, _ in by_kind["disarm"]]
                need(starts or None, "disarm", kill_ref)
                handle = ref_lookup(index, kill["data"]["identity_ref"])
                (_, t), (_, r), _ = reader_death_sequence(streams["reader"], kill["data"]["role"], handle,
                                                          handle["data"]["birth"], min(starts) + 2_000_000_000)
                return [t, r]
            decision(8, "fatal_" + kill["data"]["role"] + "_wait", ["kill", "exit_event", "resume", "terminal", "reap"],
                     fatal_sequence)

    def adoption_coverage():
        shutdown = data("shutdown", "driver")
        if shutdown["cut"] not in ("cleanup", "bootstrap_blocked"):
            return
        waits = [q for q in shutdown["wait_refs"] if q["writer"] != "driver"]
        proven = []
        accounted = set()
        disarms = [r for r, _ in by_kind["disarm"]]
        need(disarms or None, "disarm", "cleanup bound")
        _, limit = cleanup_cutoff(min(r["data"]["start_ns"] for r in disarms), disarms)
        owners = {r["data"]["role"]:r["data"]["birth"] for r, _ in by_kind["handle"] if r["writer"] == "driver"}
        for gap_ref in shutdown["uncovered"]:
            gap = ref_lookup(index, gap_ref)["data"]
            if gap.get("predicate") != "shutdown_coverage":
                continue
            for claim in gap["actual"].get("owner_reaped", []):
                role, writer = claim["role"], gap["source"]
                require(role not in accounted, "duplicate_owner_pair", 1, claim)
                registered = dict(birth=need(owners.get(role), "registered_birth", role))
                if role == "subject":
                    registered["exec_digest"] = pin("elf", "subject.sha256")
                cut = uint(claim["reconciliation_cut_ns"])
                require(cut <= uint(claim["through_ns"]) < limit, "owner_reconciliation_interval", limit, claim)
                equal("owner_claim_birth", registered["birth"], claim["birth"])
                pair = owner_wait_pair(role, registered, writer, streams, owners, cut, limit)
                need(pair, "owner_wait_pair", claim)
                equal("owner_wait_refs", list(pair), [claim["ref"], claim["reap_ref"]])
                if role == "subject":
                    t = ref_lookup(index, pair[0])
                    equal("owner_exit_count", dict(source=writer, refs=[pair[0]], value=1,
                          from_ns=t["from_ns"], through_ns=t["through_ns"]), shutdown["counts"]["exits"])
                for kind, q in zip(("terminal", "reap"), pair):
                    matches = [other for r, other in by_kind[kind] if r["data"]["role"] == role]
                    equal("owner_unique_" + kind, [q], matches)
                accounted.add(role)
                proven.extend(pair)
        equal("owner_shutdown_waits", sorted(proven, key=canonical), sorted(waits, key=canonical))
        return waits
    decision(8, "adoption_coverage", ["shutdown", "terminal", "reap"], adoption_coverage)
    decision(8, "teardown_bounds", ["disarm", "kill", "terminal", "reap"], teardown_bounds)
    decision(8, "shutdown_sources", ["shutdown", "start", "holder_held", "consumed", "held_close",
                                     "close_return", "resume", "terminal"], shutdown_sources)
    for row, ref in by_kind["violation"]:
        info = row["data"]
        rubric = "R2" if info["predicate"] == "writer_close_self_inventory" else "R8"
        decisions.rows.append(dict(row=rubric, predicate=info["predicate"], source_refs=[ref],
                                   expected=info["expected"], actual=info["actual"], comparison=info["operation"],
                                   disposition="FAIL", reason=info["cut"]))
    for loss, loss_ref in by_kind["peer_loss"]:
        rows = [r for entries in streams.values() for r, _ in entries]
        starts = by_kind["start"]
        run_start = starts[0][0]["data"]["run_start_ns"] if starts else None
        decisions.record("R6", "loss_at_release", [loss_ref], "proved release before loss", loss["data"],
                         lambda: replay_peer_loss(loss, rows, run_start))
    expected_seals = {role: [seal["bytes"], seal["sha256"]] for role, seal in (seals or {}).items()
                      if role in ("reader", "driver", "holder")}
    decisions.record("R8", "coverage", [ref for _, ref in by_kind["shutdown"]], expected_seals, None, covered)
    decision(9, "refusal_controls", ["stage_pin"], lambda: journal_r9(originals.get("driver", b"")))
    return dict(schema_version=1, domain=DOMAIN, row_decisions=decisions.rows, driver_custody_copy=copies, driver_custody_stat=handoff_state,
                dispositions={**decisions.summary(), "R10": "PENDING"})


def pin_inputs(names, conflicting=False):
    out = list(names)
    if conflicting:
        stage, item = out[0]
        out[0] = (stage, item + ".conflict")
    return out


def structural_copy_sample(design, names, fault):
    """Finite operands for the copy predicates embedded in the inner controls original."""
    ctl = Synthetic("controls")
    pinned = {"bytes": len(design), "sha256": sha(design)}
    names = sorted(set(names) | {("controls", "original"), ("design", "bytes"), ("design", "sha256")})
    shared = []
    for stage, item in pin_inputs(names, fault == "baseline_name"):
        value = pinned.get(item, 1) if stage == "design" else 1
        shared.append(ctl.append("stage_pin", stage_data(stage, item, value), BASELINE))
    # This transcript exercises R9 inputs. Its cases are adapter observations,
    # never offered as the completed refusal controls of the real fixture.
    pairs = identifier_map(design, names)
    test_pair = ("B1", "denied_fd")
    # Creating the two observations before either result lets the reference
    # lookup succeed in the wrong-owner case, as required by §8 line 211.
    denied = {}
    for variant in ("denied_proc", "denied_fd"):
        obs = missing_data("fdinfo", "held_close", "readable", None, shared[-1], "B1")
        obs.update(operation="read", native_rc=-1, errno=13)
        denied[variant] = ctl.append("missing", obs, ("B1", variant))
    for pair in pairs:
        path = expected_path(pair)
        if pair[0] == "B1" and pair[1] in denied:
            observed = denied[pair[1]]
            if pair == test_pair and fault == "source_row_wrong_variant":
                observed = denied["denied_proc"]
            if pair == test_pair and fault == "unavailable_ref":
                observed = {**observed, "seq": observed["seq"] + 1_000_000,
                            "proof": sha(b"absent evidence"), "through_sha256": sha(b"absent prefix")}
            native = [synthetic_call("read", "fdinfo", 1, -1, 13)]
            cut = "held_close"
        else:
            observed = shared[-1]
            native = []
            cut = pair[1]
        result = case_data(pair, pair[1], pair[1], cut, path, path, [observed], native,
                           {}, {}, [], [], "continue" if path == "PASS" else "disarm",
                           "continue" if path == "PASS" else "disarm", observed, observed)
        if pair == ("B1", "denied_fd") and fault == "absent_pair":
            continue
        ctl.append("case_result", result, pair)
        if pair == ("B1", "denied_fd") and fault == "duplicate_pair":
            ctl.append("case_result", result, pair)
    return copy_fixture_commands(design, names, fault, ctl, denied["denied_fd"]["seq"] - 1)


@lru_cache(maxsize=1)
def inner_cases(design, names):
    source = Synthetic("controls")
    pins = dict.fromkeys(names, 1)
    pairs = identifier_map(design, names)
    # Put the removable result last. Extra observations for the two denied
    # reads must precede either result so a cross-owner Ref genuinely resolves.
    last = ("B1", "denied_fd")
    pairs = [p for p in pairs if p != last] + [last]
    failures = emit_control_cases(source, pins, pairs, design, inner=True)
    equal("inner_case_failures", 0, failures)
    return tuple(source.rows)


def synthetic_r9_input(design, names, fault=None):
    names = tuple(sorted(names))
    ctl = Synthetic("controls")
    selected = foreign = None
    for raw in inner_cases(design, names):
        row = decode_row(raw)
        kind, data = row["kind"], row["data"]
        pair = owner(row["control_owner"])
        if fault == "baseline_name" and ctl.chain.seq == 0:
            data = dict(data, item=data["item"] + ".conflict")
        if kind == "native" and pair == ("B1", "denied_fd"):
            selected = ctl.chain.seq
        if kind == "case_result" and pair == ("B1", "denied_fd"):
            if fault == "absent_pair":
                continue
            if fault in ("source_row_wrong_variant", "unavailable_ref"):
                old = data["evidence_rows"][1]
                target = foreign if fault == "source_row_wrong_variant" else dict(old, seq=old["seq"] + 1_000_000,
                              proof=sha(b"absent evidence"), through_sha256=sha(b"absent prefix"))
                data = dict(data, evidence_rows=[data["evidence_rows"][0], target, data["evidence_rows"][-1]])
        ref = ctl.append(kind, data, pair)
        if kind == "native" and pair == ("B1", "denied_proc"):
            foreign = ref
        if kind == "case_result" and pair == ("B1", "denied_fd") and fault == "duplicate_pair":
            ctl.append(kind, data, pair)
    return copy_fixture_commands(design, names, fault, ctl, selected)


def copy_fixture_commands(design, names, fault, ctl, selected):
    pinned = {"bytes": len(design), "sha256": sha(design)}
    arr = canonical([raw.hex() for raw in ctl.rows])
    driver = Synthetic("driver")
    for stage, item in names:
        if (stage, item) == ("controls", "original"):
            value = dict(bytes=len(arr), sha256=sha(arr))
        elif stage == "design":
            value = pinned[item]
        else:
            value = 1
        pin = stage_data(stage, item, value)
        if (stage, item) == ("design", "sha256") and fault != "absent_projection":
            projection = design
            if fault == "wrong_projection":
                projection = bytes([design[0] ^ 1]) + design[1:]
            pin["design_bytes_hex"] = projection.hex()
        ref = driver.append("stage_pin", pin)
        if (stage, item) == ("controls", "original"):
            ctl_ref = ref
    def mutate(chunk):
        if chunk["original_index"] != selected:
            return chunk
        if fault == "source_chunk_label_shared" and chunk["offset"] == 0:
            return dict(chunk, case_id=BASELINE[0], variant=BASELINE[1])
        if chunk["offset"] and fault == "source_chunk_absent":
            return None
        if chunk["offset"] and fault == "source_chunk_overlap":
            offset = chunk["offset"] - 1
            return dict(chunk, offset=offset, byte_count=chunk["byte_count"] + 1,
                        bytes_hex=ctl.rows[selected][offset:].hex())
        return chunk
    control_copy(driver, ctl, ctl_ref, mutate, split_index=selected)
    return driver.data()


def journal_access(writer, read):
    try:
        return read()
    except OSError as exc:
        raise Refusal("BLOCKED", "open_read", writer, dict(errno=exc.errno)) from exc


def verify_stage(dfd, custody=9):
    run = private_dir(dfd, "run")
    seals = {}
    inputs = {}
    missing = []
    original_refusals = {}
    try:
        for writer in ("driver", "reader", "holder"):
            sub = None
            try:
                sub = os.dup(run) if writer == "driver" else private_dir(run, writer)
                name = "commands.jsonl" if writer == "driver" else "events.jsonl"
                raw, seal = journal_access(writer, lambda: read_leaf(sub, name, STREAM_MAX, 0o600))
                parent_stat = os.fstat(sub)
                seal.update(dir_dev=parent_stat.st_dev, dir_ino=parent_stat.st_ino)
                inputs[writer] = raw
                seals[writer] = seal
            except (Refusal, OSError) as exc:
                problem = exc if isinstance(exc, Refusal) else Refusal("BLOCKED", "open_read", writer,
                                                                        dict(errno=exc.errno))
                original_refusals[writer] = problem
                missing.append(dict(writer=writer, disposition=problem.disposition, operation=problem.cut,
                                    expected=problem.expected, actual=problem.actual))
            finally:
                if sub is not None:
                    os.close(sub)
        identity = None
        for key, name in (("claimed", "claimed"), ("operand", "operand.json")):
            try:
                inputs[key], seals[key] = read_leaf(run, name, ROW_LIMIT - 1, 0o600)
                if key == "operand":
                    identity = decode_row(inputs[key])["custody_identity"]
            except (OSError, KeyError, Refusal) as exc:
                missing.append(dict(original=name, operation="open_read_decode", error=str(exc)))
        images = {}
        try:
            build = private_dir(dfd, "build")
            try:
                inputs["manifest"], _ = read_leaf(build, "manifest.json", ROW_LIMIT - 1, 0o600)
                for role in ("subject", "launcher"):
                    images[role] = read_leaf(build, role, STREAM_MAX, 0o700)
            finally:
                os.close(build)
        except (OSError, Refusal) as exc:
            missing.append(dict(original="build", operation="read_image", error=str(exc)))
        result = verify_original_bytes(inputs, custody, identity, seals=seals, images=images, original_refusals=original_refusals)
        result.update(reopened_seals=seals, missing_originals=missing)
        # The verdict is a collection. In particular a partial handoff can
        # occupy multiple bounded custody-copy records.
        raw = canonical(result) + b"\n"
        try:
            exclusive_leaf(run, "verdict.json", raw)
        except FileExistsError:
            pass
        print(canonical(result["dispositions"]).decode())
        return 0 if verdict(list(result["dispositions"].values())[:-1]) == "PASS" else 2
    finally:
        os.close(run)


def capacity_control():
    """Inject the over-limit journal and measure both decoder and retention bounds."""
    stream = Synthetic("reader")
    call = synthetic_call("read", "qualification.pack", 0, 9)
    data = {"call": call}
    # Use the size of fully framed rows, including changing decimal fields.
    # Native reads of either nine or ten bytes are valid on the public pack.
    while stream.chain.length < STREAM_MAX:
        try:
            stream.append("native", data)
        except Refusal as exc:
            if exc.cut != "journal_bytes":
                raise
            break
    row_count = len(stream.rows)
    remainder = STREAM_MAX - stream.chain.length
    require(0 <= remainder < row_count // 3, "capacity_fixture", row_count // 3, remainder)
    del stream
    stream = Synthetic("reader")
    for i in range(row_count):
        call = synthetic_call("read", "qualification.pack", 0, 9 if i < row_count - remainder else 10)
        stream.append("native", {"call": call})
    equal("journal_bytes.at_max", STREAM_MAX, stream.chain.length)
    at_max = stream.refs[-1]
    suffix = decode_row(stream.rows[-1])
    suffix["data"]["call"]["rc"] = 100 if suffix["data"]["call"]["rc"] == 10 else 10
    over = framed(suffix)
    prefix = Chain("reader")
    for row in stream.rows[:-1]:
        prefix.accept(row)
    lower = prefix.length + len(over)
    equal("journal_bytes.over_size", STREAM_MAX + 1, lower)
    try:
        prefix.accept(over)
    except Refusal as exc:
        if exc.disposition != "FAIL" or exc.cut != "journal_bytes" or exc.actual != lower:
            raise
    else:
        raise Refusal("FAIL", "journal_bytes.over", "FAIL", "PASS")
    digest_over = prefix.prefix.copy()
    digest_over.update(over)
    return dict(case_id="F5", variant="journal_bytes.over", source_bytes=lower,
                source_sha256=digest_over.hexdigest(), expected_max=STREAM_MAX,
                valid_prefix_sha256=prefix.prefix.hexdigest(), valid_prefix_bytes=prefix.length,
                at_max=at_max, last_good=stream.refs[-2], differing_row=over.hex(), refusal_cut="journal_bytes",
                min_verbatim_copy_bytes=2 * lower)


class ControlOriginal:
    def __init__(self):
        self.chain = Chain("controls", controls=True)
        self.actor = birth(os.getpid())
        self.boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        self.rows = []

    def append(self, kind, data, pair):
        i = self.chain.seq + 1
        clock = sample(i)
        row = dict(schema_version=1, domain=DOMAIN, kind=kind, actor=self.actor,
                   boot=self.boot, run_nonce=None, stimulus_nonce=None, subject=None, tid=None,
                   task_seq=None, source="controls", cursor_start=i - 1, cursor_end=i,
                   loss_start=0, loss_end=0, from_ns=clock["m0"], through_ns=clock["m1"], clock=clock,
                   control_owner={"case_id": pair[0], "variant": pair[1]}, data=data, **self.chain.links())
        raw = framed(row)
        _, ref = self.chain.accept(raw)
        self.rows.append(raw.hex())
        return ref


def synthetic_pin(key, actual):
    stage, item = key
    if item in ("sha256", "original") or item.endswith("sha256"):
        original = canonical([stage, item])
        pin = {"bytes": len(original), "sha256": sha(original)}
        return pin if item == "original" else pin["sha256"]
    if actual is not None:
        return actual
    if item == "date":
        return "2026-12-16"
    if item == "decision":
        return "ACCEPTED"
    if item == "bytes":
        return 128
    return item


def peer_control(variant):
    import socket
    fault, _, direction = variant.partition(".")
    reg = {role: synthetic_birth(role, pid) for role, pid in (("holder", 11), ("reader", 12))}
    receiver = "reader" if direction == "response" else "holder"
    birth = reg["holder" if receiver == "reader" else "reader"]
    peer = {"registered_birth": birth, **{"peer_" + k: birth[k] for k in ("pid", "uid", "gid")}}
    msg = dict(cred_count=1, rights_count=0, other_count=0, msg_flags=0,
               **{"scm_" + k: birth[k] for k in ("pid", "uid", "gid")})
    if fault in ("socket_peer", "both_wrong_gid"):
        peer["peer_gid"] += 1
    if fault in ("message_cred", "both_wrong_gid"):
        msg["scm_gid"] += 1
    if fault == "rights":
        msg["rights_count"] = 1
    if fault == "extra_ancillary":
        msg["other_count"] = 1
    if fault == "truncation_flag":
        msg["msg_flags"] = socket.MSG_TRUNC
    peer_credentials(peer, msg, reg, receiver)


def literal_control(variant):
    path = FIXTURE.encode("ascii") + b"\0"
    offset = 16
    image = bytes(offset) + path + b"./" + path
    mapping = dict(start=4096, end=4096 + len(image), file_offset=0,
                   dev=1, ino=2, perms="r--p")
    pin = dict(stat=dict(dev=1, ino=2), bytes=len(image), sha256=sha(image))
    reviewed = dict(offset=offset, length=len(path), hex=path.hex())
    pointer = mapping["start"] + offset
    aliases = []
    if variant == "wrong_path_pointer":
        pointer = mapping["end"]
    elif variant == "alternate_path":
        pointer += len(path)
    elif variant == "wrong_file_offset":
        mapping["file_offset"] += 1
    elif variant == "wrong_backing_map":
        mapping["ino"] += 1
    elif variant == "wrong_literal_bytes":
        reviewed["hex"] = (b"X" + path[1:]).hex()
    else:
        count = {"aliases.over": 33, "aliases.at_max": 32, "writable_alias": 1}[variant]
        for i in range(count):
            addr = 8192 * (i + 1)
            aliases.append(dict(mapping, start=addr, end=addr + len(image),
                                perms="rw-p" if variant == "writable_alias" else "r--p"))
    literal_join(pointer, mapping, aliases, pin, reviewed, image)
    return evaluate_bound("aliases", dict(entries=aliases))


def original_control(variant):
    stream = Synthetic("reader")
    ref = stream.append("native", {"call": synthetic_call("read", FIXTURE, 1, 1)})
    raw = stream.data()
    original = dict(writer="reader", path="run/reader/events.jsonl", dir_dev=1, dir_ino=2,
                    dev=1, ino=3, mnt_id=4, offset=0, length=len(raw), sha256=sha(raw), ref=ref)
    field = variant.removeprefix("original_")
    field = {"hash": "sha256", "mount": "mnt_id"}.get(field, field)
    if field == "path":
        bad = "run/holder/events.jsonl"
    elif field == "sha256":
        bad = sha(b"")
    else:
        bad = original[field] + 1
    check = dict(original={**original, field: bad}, opened_stat={"dev": 1, "ino": 3}, opened_mnt_id=4,
                 open_call=synthetic_call("openat", "events.jsonl", 4, 5),
                 read_call=synthetic_call("pread", "events.jsonl", 6, len(raw)),
                 actual_length=len(raw), actual_sha256=sha(raw), actual_final_proof=ref["proof"])
    return checked_original_prefix(check, original, ref, raw)


def held_control(variant):
    reader = synthetic_birth("reader", 12)
    subject = synthetic_birth("subject", 16)
    tid = subject["pid"]
    slot = dict(number=0, target_stat_dev=1, target_stat_ino=5, target_mode=0o100600,
                fdinfo_ino=5, fdinfo_mnt_id=7, fdinfo_flags=os.O_CLOEXEC, cloexec=True)
    task = dict(proc_tid=tid, stat_pid=tid, stat_ppid=reader["pid"], stat_start_ticks=subject["start_ticks"],
                stat_state="t", status_tgid=tid, status_tracer_pid=reader["pid"], pidns_ino=6,
                mntns_ino=7, pidfd_live=True)
    source = Synthetic("reader")
    generation, held = [source.append("native", {"call": synthetic_call("read", "fdinfo", t, 1)})
                        for t in (1, 3)]
    fd = dict(slot=slot, generation_ref=generation)
    reg = dict(reader=reader, subject=subject, tid=tid, fd=fd)
    fields = dict(task=task, exe=subject["exe_sha256"], proc_syscall_nr=3, proc_syscall_arg0=0)
    entry = dict(**fields, stop=dict(wait_tid=tid, nr=3, arg0=0), fd=fd)
    holder = dict(**fields, slot=dict(slot), generation_ref=generation, held_ref=held)
    if variant == "missing_projection":
        holder["task"] = dict(task, proc_tid=None)
    elif variant in ("reader_proc_pair", "holder_proc_pair"):
        (entry if variant == "reader_proc_pair" else holder)["proc_syscall_arg0"] = 1
    elif variant in ("stop_arg", "stop_syscall"):
        entry["stop"]["arg0" if variant == "stop_arg" else "nr"] += 1
    elif variant == "wrong_generation":
        holder["generation_ref"] = held
    else:
        key = {"held_dev": "target_stat_dev", "held_ino": "target_stat_ino",
               "held_mount": "fdinfo_mnt_id", "held_flags": "fdinfo_flags"}[variant]
        holder["slot"][key] += 1
    return held_tuple(entry, holder, reg, generation, held)


def birth_control(variant, *, omit=None):
    """Mutate a reader's kernel and proc observations before framing its original."""
    reader = Synthetic("reader")
    driver = Synthetic("driver")
    images = {}
    for role, raw, ino in (("launcher", bytes.fromhex("00000f050f05") + bytes(10) + b"subject\0" + bytes(8) + (4112).to_bytes(8,"little") + bytes(24), 2),
                           ("subject", b"subject image", 3)):
        seal = dict(bytes=len(raw), mnt_id=7, sha256=sha(raw),
                    stat=dict(dev=1, ino=ino, uid=1000, gid=1000, mode=0o100700, nlink=1,
                              size=len(raw), mtime_sec=1, mtime_nsec=0))
        images[role] = raw, seal
        for key in ("bytes", "sha256"):
            driver.append("stage_pin", stage_data("elf", role + "." + key, seal[key]))
    for field, value in dict(ip=4100, address=4098, offset=2, hex="0f05").items():
        driver.append("stage_pin", stage_data("sites", "launcher.launcher_clone." + field, value))
    helper = dict(synthetic_birth("launcher", 16), exe_sha256=images["launcher"][1]["sha256"])
    child = dict(helper, pid=17, start_ticks=200)
    task = dict(proc_tid=17, stat_pid=17, stat_ppid=reader.actor["pid"], stat_start_ticks=200,
                stat_state="t", status_tgid=17, status_tracer_pid=reader.actor["pid"],
                pidns_ino=41, mntns_ino=42, pidfd_live=True)
    mapping = dict(start=4096, end=8192, file_offset=0, dev=1, ino=2, perms="r-xp")
    gate_slot = dict(number=3, target_stat_dev=1, target_stat_ino=8, target_mode=0o10600,
                     fdinfo_ino=8, fdinfo_mnt_id=7, fdinfo_flags=os.O_RDONLY, cloexec=False)
    executable_slot = dict(gate_slot, number=4, target_stat_ino=3, fdinfo_ino=3, target_mode=0o100700)
    parked = dict(birth=helper, exe=images["launcher"][1]["stat"], mntns_ino=42, pidns_ino=41,
                  ppid=reader.actor["pid"], slots=[gate_slot, executable_slot])
    reader.append("handle", dict(observer=reader.actor, role="helper", birth=helper,
                  proc_before=parked, proc_after=dict(parked),
                  pidfd_number=6, open_call=synthetic_call("pidfd_open", "helper", 0, 6),
                  poll_call=synthetic_call("poll", "helper", 1)), source="reader_control", begin=0, through=2)
    for op, options, t in (("PTRACE_SEIZE", 0x10005f, 2), ("PTRACE_INTERRUPT", 0, 3)):
        call = dict(synthetic_call(op, "reader", t), cut="setup")
        reader.append("setup", dict(call=call, op=op, requested=options, observed=0, role="reader"),
                      source="reader_control", begin=t, through=t+1)
    reader.append("stop", dict(stop=dict(wait_tid=16, event_code=128, raw_wait_status=0x80057f), stop_ns=4),
                  subject=helper, source="reader_wait", begin=4, through=4)
    ent = dict(wait_tid=16, raw_wait_status=0x857f, event_code=0, op=1, info_len=80,
               arch=0xc000003e, nr=56, ip=4102 if variant == "wrong_site" else 4100, site_id="launcher_clone")
    entry = reader.append("clone_entry", dict(stop=ent, stop_ns=5, creator=helper, site_map=mapping,
                                              flags=17 if variant == "wrong_flags" else 0x8011), subject=helper, source="reader_wait", begin=5, through=5)
    fork = dict(wait_tid=16, raw_wait_status=0x1057f, event_code=1, event_msg=17)
    birth_stop = dict(wait_tid=18 if variant == "wrong_wait_tid" else 17,
                      raw_wait_status=0x80057f, event_code=1 if variant == "wrong_stop_kind" else 128)
    clone_return = dict(wait_tid=16, raw_wait_status=0x857f, event_code=0, info_len=33,
                        op=2, arch=0xc000003e, ip=4100, rval=17, is_error=False, entry_ref=entry)
    refs = {}
    for kind, data in (
            ("birth_event", dict(creator=helper, stop_ns=6, stop=fork,
                                 child_pid_from_msg=18 if variant == "wrong_fork_pid" else 17)),
            ("birth_stop", dict(task=dict(task), observed_child_pid=17, stop_ns=7, stop=birth_stop)),
            ("clone_return", dict(creator=helper, stop_ns=8, stop=clone_return,
                                  child_pid_from_return=18 if variant == "wrong_clone_return" else 17))):
        missing = {"birth_event": "missing_creator_event", "birth_stop": "missing_newborn_stop",
                   "clone_return": "missing_clone_return"}
        if variant != missing[kind] and kind != omit:
            refs[kind] = reader.append(kind, data, subject=None if kind == "birth_stop" else helper,
                                       tid=data["stop"]["wait_tid"], source="reader_wait",
                                       begin=data["stop_ns"], through=data["stop_ns"])
    target = {"wrong_ppid": "stat_ppid", "wrong_tgid": "status_tgid", "wrong_tracer": "status_tracer_pid",
              "wrong_proc_tid": "proc_tid", "wrong_namespace": "pidns_ino", "wrong_start_ticks": "stat_start_ticks"}
    handle = reader.append("handle", dict(observer=reader.actor, role="subject", birth=child,
                           proc_before=dict(pid=17, ppid=12, start_ticks=200), proc_after=dict(task),
                           pidfd_number=7, open_call=synthetic_call("pidfd_open", "subject", 4, 7),
                           poll_call=synthetic_call("poll", "subject", 6)))
    joined_task = dict(task)
    if variant in target:
        joined_task[target[variant]] += 1
    resume = dict(purpose="trace_step", request=24, target_tid=17,
                  stop_ref=refs.get("birth_stop", entry), resume_begin_ns=9, resume_end_ns=10,
                  resume_rc=0, resume_errno=None, begin_clock=synthetic_clock(9, 9),
                  end_clock=synthetic_clock(10, 10))
    if variant == "first_resume_before_join":
        reader.append("resume", resume)
    if len(refs) == 3:
        reader.append("birth_join", dict(creator=helper, child=child, fork_ref=refs["birth_event"],
                                         initial_ref=refs["birth_stop"], return_ref=refs["clone_return"],
                                         task=joined_task, handle_ref=handle))
    if variant != "first_resume_before_join":
        reader.append("resume", resume)
    execs = exec_control(None)
    def literal(name, offset, length):
        raw, pin = images["launcher"]
        return dict(aliases=[], computed_offset=offset, id=name, image_sha256=pin["sha256"],
                    length=length, mapping=mapping, pointer=4096 + offset,
                    reviewed_hex=raw[offset:offset + length].hex(), reviewed_offset=offset)
    stop = dict(ent, wait_tid=17, nr=322, site_id="launcher_exec", ip=4102)
    execs["entry"].update(stop=stop, stop_ns=10, task=task, path_literal=literal("exec_path", 8, 1),
                          argv_table=dict(literal=literal("subject_argv", 32, 16), words=[4112, 0]),
                          argv_literals=[literal("subject_name", 16, 8)])
    execs["event"].update(stop=dict(wait_tid=17, event_code=4, event_msg=17, raw_wait_status=0x4057f),
                          stop_ns=12, task=task, former_tid=17, image=dict(images["subject"][1]))
    if variant == "wrong_image":
        execs["event"]["image"]["sha256"] = images["launcher"][1]["sha256"]
    when = 0 if variant == "executed_before_attach" else 10
    execs["entry"]["stop_ns"] = when
    reader.append("exec_entry", execs["entry"], subject=child, source="reader_wait", begin=when, through=when)
    executed = dict(child, exe_sha256=execs["event"]["image"]["sha256"])
    event_time = 1 if variant == "executed_before_attach" else when + 2
    execs["event"]["stop_ns"] = event_time
    reader.append("exec_event", execs["event"], subject=executed, source="reader_wait", begin=event_time, through=event_time)

    # The later successful file/ACK/exit observations cannot supply a missing birth.
    packet = control_packet()
    slot = packet["fd"]["slot"]
    subject_map = dict(mapping, ino=images["subject"][1]["stat"]["ino"])
    def wait(kind, at, stop, **fields):
        return reader.append(kind, dict(stop=stop, stop_ns=at, **fields), subject=executed,
                             source="reader_wait", begin=at, through=at)
    generation = wait("open_return", 20, dict(rval=slot["number"], is_error=False, wait_tid=17),
                      task=task, exe=images["subject"][1], site_map=subject_map, slot=slot)
    fd = dict(slot=slot, generation_ref=generation)
    holder = Synthetic("holder")
    reg = dict(subject=executed, reader=reader.actor, holder=holder.actor, tid=17, fd=fd,
               challenge=packet["challenge"], edge="fixture.close", phase="entry")
    peer_fd = reader.append("handle", dict(role="holder", birth=holder.actor, observer=reader.actor,
                proc_before=holder.actor, proc_after=holder.actor, pidfd_number=8,
                open_call=synthetic_call("pidfd_open","holder",13,8), poll_call=synthetic_call("poll","holder",15)))
    sock = reader.append("peer_socket", dict(side="reader", registered_birth=holder.actor, socket_stat=dict(dev=1, ino=40),
                socket_type=5, passcred=1, peer_pid=holder.actor["pid"], peer_uid=1000, peer_gid=1000,
                start_ticks=holder.actor["start_ticks"], handle_ref=peer_fd, call=synthetic_call("connect","holder",21)))
    enrollment = holder.append("registration", reg, begin=22, through=22)
    echo = reader.append("registration", dict(reg, other_registration=enrollment), begin=23, through=23)
    arm_at = 50_000_030
    sleep_entry = wait("hold_entry", 24, dict(nr=230, wait_tid=17), task=task, exe=images["subject"][1],
                       site_map=subject_map, clock_id=1, flags=0, timespec_literal=dict(sec=0,nsec=50_000_000),
                       sec=0, nsec=50_000_000, rem_word=0, fd=fd)
    sleep_return = wait("hold_return", arm_at-1, dict(rval=0, is_error=False, entry_ref=sleep_entry, wait_tid=17),
                        task=task, exe=images["subject"][1], site_map=subject_map, fd=fd)
    arm = reader.append("resume", dict(resume, stop_ref=sleep_return, purpose="arm_after_sleep", resume_begin_ns=arm_at,
                        resume_end_ns=arm_at+1, begin_clock=synthetic_clock(arm_at, 30),
                        end_clock=synthetic_clock(arm_at+1, 31)), subject=executed, begin=arm_at, through=arm_at+1)
    at = arm_at + 4
    held = wait("held_close", at, dict(wait_tid=17, nr=3, arg0=slot["number"]), task=task, exe=images["subject"][1],
                fd=fd, proc_syscall_nr=3, proc_syscall_arg0=slot["number"], registration_ref=echo)
    original = dict(writer="reader", path="run/reader/events.jsonl", dev=1, ino=101, mnt_id=7, dir_dev=1,
                    dir_ino=102, offset=0, length=held["through_len"], sha256=held["through_sha256"], ref=held)
    marker_write = dict(synthetic_call("write", "events.jsonl", at+1, len(reader.rows[-1])), cut="held_close")
    sync = lambda target,t: dict(synthetic_call("fsync", target, t), cut="durable")
    receipt = reader.append("durable", dict(original=original, append_call=marker_write,
              file_sync=sync("events.jsonl",at+3), dir_sync=sync("reader",at+5), fsynced_ns=at+6,
              readback_call=dict(synthetic_call("pread", "events.jsonl", at+7, held["through_len"]), cut="durable"),
              readback_end_ns=at+8, read_bytes=held["through_len"], read_sha256=held["through_sha256"]),
              begin=at+1, through=at+8)
    append = dict(synthetic_call("write","events.jsonl",at+9,len(reader.rows[-1])), cut="durable")
    reader.append("native",dict(call=sync("events.jsonl",at+11),receipt_append_call=append))
    reader.append("native",dict(call=sync("reader",at+13)))
    packet.update(reg=enrollment, arm=arm, fd=fd, held=held, durable=receipt, tid=17, subject=executed,
                  run_nonce=sha(b"synthetic run"), stimulus_nonce=sha(b"synthetic stimulus"),
                  deadline_ns=checked_deadline(arm_at, 4), stop_ns=at, fsynced_ns=at+6)
    raw = canonical(packet)
    wire = dict(hex=raw.hex(), length=len(raw), sha256=sha(raw))
    sent = reader.append("ack_sent", dict(packet=wire, registration_ref=enrollment, held_ref=held, peer_socket_ref=sock,
                         io=dict(synthetic_call("sendmsg", "socket", at+15,len(raw)), cut="ack_sent"), sent_ns=at+15))
    closed = wait("close_return", at+24, dict(entry_ref=held, wait_tid=17, rval=0, is_error=False),
                  task=task, fd=fd, lookup_call=synthetic_call("stat","fd/0",at+25,-1,2), handle_ref=handle)
    exited = wait("exit_entry", at+28, dict(nr=231, wait_tid=17), status_arg=0)
    retained = verified_stream(reader.data(), "reader")
    row = lambda ref: retained[ref["seq"]-1]
    receipt_durability(retained, row(held), row(receipt), row(sent), packet["deadline_ns"])
    packet_bytes(wire, "ack")
    close_observation(row(closed)[0]["data"], held)
    check_exit_order(held, closed, row(exited)[0])
    outcome = verify_original_bytes({"driver": driver.data(), "reader": reader.data()}, images=images)
    rows = [r for r in outcome["row_decisions"] if r["row"] == "R3"]
    status = verdict([r["disposition"] for r in rows])
    joined = next(r for r in rows if r["predicate"] == "birth_join_operands")
    result = (joined if status != "FAIL" and joined["disposition"] == status
              else next(r for r in rows if r["disposition"] == status))
    if result["disposition"] != "PASS":
        # Keep the independent verdicts and the causal positions without
        # duplicating every successful R3 predicate inside each matrix row.
        decisions = [{k:r[k] for k in ("predicate", "reason", "disposition")} for r in rows]
        evidence = []
        for raw in reader.rows:
            r = decode_row(raw)
            item = {k:r[k] for k in ("kind", "seq", "source", "cursor_end", "from_ns", "through_ns")}
            if r["kind"] in ("setup", "birth_event", "clone_return", "birth_stop", "birth_join"):
                item["data"] = r["data"]
            evidence.append(item)
        expected, actual = result["expected"], result["actual"]
        if isinstance(expected, list) and expected and isinstance(expected[-1], dict) and "predicate" in expected[-1]:
            expected, actual = expected[-1]["value"], actual[-1]["value"]
        raise Refusal(result["disposition"], result["reason"], expected,
                      dict(observed=actual, refs=refs, last_good=reader.refs[-1], decisions=decisions,
                           reader_rows=evidence, ack_digest=wire["sha256"], closed=closed, exit_ref=exited))
    return dict(result, decisions=rows)


def writer_control(variant):
    _, writer, target = variant.split(".")
    original = dict(dev=3, ino=5, mnt_id=7)
    slot = dict(number=6, target_stat_dev=3, target_stat_ino=5, target_mode=0o100600,
                fdinfo_ino=5, fdinfo_mnt_id=7, fdinfo_flags=os.O_WRONLY | os.O_APPEND, cloexec=True)
    inventories = []
    for role in sorted({writer, target}):
        slots = [slot] if role == writer else []
        if role == target:
            slots = [*slots, dict(slot, number=8)]
        inventories.append(dict(target_role=role, slots=slots, slot_count=len(slots),
                                list_sha256=sha(canonical(slots))))
    return check_original_slots(inventories, original, writer, 6)


def integrity_control(variant):
    stream = Synthetic("reader")
    stream.append("native", {"call": synthetic_call("read", FIXTURE, 1, 2)})
    stream.append("native", {"call": synthetic_call("pread", FIXTURE, 4, 3)})
    first, last = stream.rows
    row = decode_row(last)
    if variant == "mutate_row":
        row["data"]["call"]["rc"] += 1
        expected = stream.refs[-1]
        actual = verified_stream(first + framed(row), "reader")[-1][1]
        return equal("row_seal", expected, actual)
    if variant == "torn_final_row":
        return verified_stream(first + last[:-1], "reader")
    fields = {"mutate_schema": ("schema_version", 2), "mutate_predecessor": ("previous", sha(b"wrong row")),
              "mutate_prefix": ("prior_prefix_sha256", sha(b"wrong prefix")), "mutate_seq": ("seq", 4),
              "mutate_source_identity": ("source", "other"), "mutate_cursor_binding": ("cursor_start", 0)}
    key, value = fields[variant]
    row[key] = value
    return verified_stream(first + framed(row), "reader")


BOUND_SOURCES = {
    "clock_bracket": ("clock_gettime", 5_000_000),
    "clock_distance": ("clock_distance", 10_000_000),
    "shutdown_end": ("driver_shutdown", None),
    "release": ("release_close", None),
    "slots": ("fd_inventory", 16),
    "aliases": ("proc_maps", 32),
    "components": ("path_walk", 64),
    "argv": ("argv_table", 16),
    "packet_bytes": ("recvmsg", 4096),
    "row_bytes": ("framed_row", ROW_LIMIT - 1),
    "journal_bytes": ("verified_prefix", STREAM_MAX),
}


def evaluate_bound(bound, operands):
    source, limit = BOUND_SOURCES[bound]
    strict = bound == "release"
    if bound == "clock_bracket":
        sample = operands["sample"]
        check_clock(sample)
        value = sample["m1"] - sample["m0"]
    elif bound == "clock_distance":
        a, b = operands["first"], operands["second"]
        clock_distance(a, b)
        value = max([0] + [max(b[k]-b["m1"]-(a[k]-a["m0"]), a[k]-a["m1"]-(b[k]-b["m0"]))
                           for k in ("r", "b")])
    elif bound == "shutdown_end":
        limit = uint(operands["run_start_ns"] + 10_000_000_000)
        value = uint(operands["end_ns"])
    elif bound == "release":
        limit = checked_deadline(operands["arm_ns"], operands["run_start_ns"])
        one_call(operands["call"], "PTRACE_SYSCALL")
        equal("release_success", 0, operands["call"]["rc"])
        value = uint(operands["call"]["end_ns"])
    elif bound in ("aliases", "slots", "components", "argv"):
        value = len(operands["entries"])
    elif bound == "packet_bytes":
        value = len(hexbytes(operands["packet_hex"]))
    elif bound == "row_bytes":
        # Reproduce these deterministic framed bytes without copying a MiB into one evidence row.
        padding = uint(operands["padding_bytes"])
        require(padding <= ROW_LIMIT, "padding_bytes", ROW_LIMIT, padding)
        raw = b'{"padding":"' + b"x" * padding + b'"}\n'
        decode_row(raw)
        equal("row_digest", sha(raw), operands["sha256"])
        value = len(raw)
    else:
        ref = operands["tip"]
        check_ref(ref)
        value = ref["through_len"]
    require(value < limit if strict else value <= limit, bound, limit, value)
    return dict(bound=bound, source=source, operands=operands, measurement=value, limit=limit,
                comparison="lt" if strict else "le", margin=limit-value)


def bound_specification(pair, inputs):
    bound = specified_cut(pair)
    limit = BOUND_SOURCES[bound][1]
    if bound == "release":
        limit = checked_deadline(inputs["arm_ns"], inputs["run_start_ns"])
    elif bound == "shutdown_end":
        limit = uint(inputs["run_start_ns"] + 10_000_000_000)
    return dict(bound=bound, comparison="lt" if bound == "release" else "le", limit=limit)


def boundary_cut(observation):
    replayed = evaluate_bound(observation["bound"], observation["operands"])
    equal("bound_replay", replayed, observation)
    equal("boundary_margin", int(replayed["comparison"] == "lt"), replayed["margin"])
    return replayed["bound"]


def bound_control(variant):
    key, boundary = variant.split(".")
    excess = int(boundary in ("over", "plus1"))
    if key == "shutdown":
        return evaluate_bound("shutdown_end", dict(run_start_ns=200, end_ns=10_000_000_200+excess))
    if key == "row_bytes":
        padding = ROW_LIMIT - 1 + excess - len(framed({"padding": ""}))
        raw = b'{"padding":"' + b"x" * padding + b'"}\n'
        return evaluate_bound(key, dict(padding_bytes=padding, sha256=sha(raw)))
    count = BOUND_SOURCES[key][1] + excess
    if key == "packet_bytes":
        return evaluate_bound(key, dict(packet_hex=bytes(count).hex()))
    return evaluate_bound(key, dict(entries=list(range(count))))


def control_observation(compare, operation, source, **known):
    # Annotate the original exception at the file/kernel boundary. Its comparator
    # owns both the disposition and cut, and its operands survive R9 replay.
    try:
        return compare()
    except Refusal as exc:
        exc.actual = dict(comparison=exc.actual, operation=operation, source=source, **known)
        raise


def synthetic_file(files, path):
    import errno
    try:
        return files[path]
    except KeyError:
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), path) from None


def predecessor_control(group, field):
    design = b"synthetic accepted design"
    def pin(raw):
        return dict(bytes=len(raw), sha256=sha(raw))
    review = dict(decision="ACCEPTED", date="2026-12-16", design=pin(design))
    implementation = dict(decision="ACCEPTED", date="2026-12-16")
    if group == "acceptance":
        del (review if field == "design" else implementation)["date"]
    files = {"design.txt": design, "review/design.json": framed(review),
             "build/manifest.json": framed(dict(decision="COMPLETED")), "controls/results.json": canonical([])}
    stages = ("design", "design_review", "prepare", "controls")
    implementation["bindings"] = {stage: pin(files[projection_origin(stage, "bytes")[1]]) for stage in stages}
    files["review/implementation.json"] = framed(implementation)
    issued = pin(files["review/implementation.json"])
    stage = field if group == "predecessor" else field + "_review"
    path = projection_origin(stage, "bytes")[1]
    if group == "predecessor":
        del files[path]
    observations = {}
    def read(stage, parent, name, limit):
        path = f"{parent}/{name}" if parent else name
        raw = synthetic_file(files, path)
        call = dict(synthetic_call("pread", path, 2 * len(observations) + 1, len(raw)), cut="preflight")
        observations[stage] = pin(raw), call
        return raw
    def compare():
        # The initial accepted-design check precedes the measured readback.
        raw = predecessor_file("design_review", "review/design.json", lambda: synthetic_file(files, "review/design.json"))
        design_acceptance_date(decode_row(raw))
        predecessor_file("prepare", "build/manifest.json", lambda: synthetic_file(files, "build/manifest.json"))
        return measurement_predecessors(read, issued, observations)
    known = dict(stage=stage, observations=observations, issued=issued)
    if group == "acceptance":
        return control_observation(compare, "date", path, missing="date",
                                   review=review if field == "design" else implementation, **known)
    return control_observation(compare, "openat", path, missing=path, **known)


def prerequisite_control(variant):
    group, _, field = variant.removeprefix("missing_").partition(".")
    if group in ("predecessor", "acceptance"):
        return predecessor_control(group, field)
    if group == "claim":
        operand = framed(dict(run_nonce=sha(b"synthetic run"), stimulus_nonce=sha(b"synthetic stimulus")))
        claim = dict(operand_ref=dict(path="run/operand.json", bytes=len(operand), sha256=sha(operand)),
                     claim_stat=dict(dev=1, ino=2, uid=1000, gid=1000, mode=stat.S_IFREG | 0o600,
                                     nlink=1, size=len(operand), mtime_sec=1, mtime_nsec=0),
                     launch_count_before=0)
        for i, (key, op) in enumerate(CLAIM_CALLS.items()):
            name = key.removesuffix("_call")
            target = "run" if name == "dir_sync" else "claimed"
            rc = {"open": 6, "write": len(operand)}.get(name, 0)
            claim[key] = dict(synthetic_call(op, target, 1 + 2*i, rc), cut="claim_" + name)
        key = {"open": "open_call", "write": "write_call"}.get(field, field)
        del claim[key]
        return control_observation(lambda: Synthetic("driver").append("claim", claim), CLAIM_CALLS[key],
                                   "driver", missing=key, last_good=genesis("driver"))
    if group == "journal":
        files = {}
        tips = {}
        for writer in ("driver", "reader", "holder"):
            stream = Synthetic(writer)
            stream.append("native", dict(call=synthetic_call("read", "fixture", 1, 1)), begin=1, through=2)
            files[writer] = stream.data()
        del files[field]
        def reopen():
            for writer in ("driver", "reader", "holder"):
                raw = journal_access(writer, lambda: synthetic_file(files, writer))
                tips[writer] = verified_stream(raw, writer)[-1][1]
        return control_observation(reopen, "openat", field, missing="original", reopened=tips, last_good=genesis(field))
    if group == "clock":
        stream = Synthetic("reader")
        stream.append("native", dict(call=synthetic_call("read", "fixture", 2, 1)), through=4)
        row, _ = verified_stream(stream.data(), "reader")[0]
        # sample_seq is assigned at acquisition, independent of append order.
        row["clock"] = synthetic_clock(4, 4)
        del row["clock"][field]
        return control_observation(lambda: origin_clocks([(row, None)]), "clock_gettime", "reader",
                                   missing=field, last_good=genesis("reader"))
    if group == "capability":
        stream = Synthetic("reader")
        helper = synthetic_birth("launcher", 16)
        entry = stream.append("clone_entry", dict(stop=dict(wait_tid=16, raw_wait_status=0x857f, event_code=0,
                              info_len=80, op=1, arch=0xc000003e, ip=4100, nr=56, site_id="launcher_clone"),
                              stop_ns=2, creator=helper, site_map=dict(start=4096, end=8192, file_offset=0,
                              dev=1, ino=2, perms="r-xp"), flags=0x8011), subject=helper, begin=2, through=2)
        stream.append("birth_event", dict(creator=helper, stop_ns=3, child_pid_from_msg=17,
                      stop=dict(wait_tid=16, raw_wait_status=0x1057f, event_code=1, event_msg=17)),
                      subject=helper, begin=3, through=3)
        child = synthetic_birth("subject", 17)
        initial = stream.append("birth_stop", dict(observed_child_pid=17, stop_ns=4,
                    task=dict(proc_tid=17, stat_pid=17, status_tgid=17, stat_ppid=12, status_tracer_pid=12,
                              stat_start_ticks=child["start_ticks"], stat_state="t", pidfd_live=True,
                              pidns_ino=41, mntns_ino=42),
                    stop=dict(wait_tid=17, raw_wait_status=0x80057f, event_code=128)),
                    tid=17, begin=4, through=4)
        stop = dict(wait_tid=16, raw_wait_status=0x857f, event_code=0, info_len=33, op=2,
                    arch=0xc000003e, ip=4100, rval=17, is_error=False, entry_ref=entry)
        del stop["info_len"]
        stream.append("clone_return", dict(stop=stop, stop_ns=5, creator=helper, child_pid_from_return=17),
                      subject=helper, begin=5, through=5)
        returned = verified_stream(stream.data(), "reader")[-1][0]["data"]
        return control_observation(lambda: syscall_info_result(returned["stop"]),
                                   "PTRACE_GET_SYSCALL_INFO", "reader", missing="info_len", last_good=initial)
    raise ValueError(variant)


def preflight_fixture(frozen, named_mode, reopen):
    equal("fixture_leaf_type", stat.S_IFREG, stat.S_IFMT(named_mode))
    observed = reopen()
    return observed, compare_stage_file("fixture_binding", frozen, observed)


def file_control(variant):
    import copy
    frozen = dict(bytes=588, sha256=sha(bytes(588)), mnt_id=5,
                  stat=dict(dev=1, ino=2, uid=1000, gid=1000, mode=stat.S_IFREG | 0o600,
                            nlink=1, size=588, mtime_sec=10, mtime_nsec=0))
    measured = copy.deepcopy(frozen)
    if variant == "fixture_hash":
        measured["sha256"] = sha(b"changed")
    elif variant == "fixture_length":
        measured["bytes"] += 1
        measured["stat"]["size"] += 1
    else:
        key, value = {
            "regular_identity": ("dev", 3), "mode": ("mode", stat.S_IFREG | 0o644),
            "nlink": ("nlink", 2), "substitute_inode": ("ino", 12),
            "substitute_link": ("mode", stat.S_IFLNK | 0o777)
        }[variant]
        measured["stat"][key] = value
    return preflight_fixture(frozen, measured["stat"]["mode"], lambda: measured)


def release_control(variant):
    arm, start = 100, 0
    limit = checked_deadline(arm, start)
    reg = dict(tid=13, fd=dict(slot=dict(number=3)))
    chain = Synthetic("reader")
    held, generation, response, handle = [chain.append("native", {"call": synthetic_call("pread", "pin", t, 1)})
                                           for t in (5, 10, 15, 20)]
    fields = dict(stop_ref=held, generation_ref=generation, peer_handle_ref=handle, response_ref=response,
                  proc_tid=13, stat_state="t", syscall_nr=3, fd_number=3, revents=0, peer_live=True)
    for key, op, t in (("status", "read", 200), ("stat", "read", 203), ("syscall", "read", 206),
                       ("poll", "poll", 209)):
        fields[key + "_call"] = synthetic_call(op, key, t, 0 if key == "poll" else 5)
    if variant in ("release_check_syscall", "release_check_fd"):
        fields["syscall_nr" if variant.endswith("syscall") else "fd_number"] += 1
    result = dict(source="reader_proc_pidfd", from_ns=200, through_ns=fields["poll_call"]["end_ns"], data=fields)
    try:
        check_release(result, response, held, generation, handle, reg, arm, start)
    except Refusal as exc:
        raise Refusal(exc.disposition, exc.cut, exc.expected,
                      dict(differing=exc.actual, observation=result, deadline=limit, reader_original=chain.data().hex())) from exc
    return result


def control_packet():
    chain = Synthetic("reader")
    references = [chain.append("native", {"call": synthetic_call("pread", "journal", t, 1)})
                  for t in (1, 3, 5, 7)]
    slot = dict(number=0, target_stat_dev=1, target_stat_ino=2, target_mode=0o100600,
                fdinfo_ino=2, fdinfo_mnt_id=7, fdinfo_flags=os.O_CLOEXEC, cloexec=True)
    body = dict(schema_version=1, domain=DOMAIN, kind="ack", boot="00000000-0000-4000-8000-000000000001",
                run_nonce=sha(b"run"), stimulus_nonce=sha(b"stimulus"), challenge=sha(b"right"), tid=14,
                reader=chain.actor, holder=synthetic_birth("holder", 13), subject=synthetic_birth("subject", 14),
                deadline_ns=500, edge="fixture.close", phase="entry", syscall=3, fd=dict(slot=slot, generation_ref=references[0]), reg=references[0],
                arm=references[1], held=references[2], durable=references[3], stop_ns=40, fsynced_ns=80)
    return body


def packet_control(variant):
    sent = control_packet()
    received = dict(sent)
    if variant == "swap_challenge":
        received["challenge"] = sha(b"second right")
    elif variant == "swap_nonce":
        received["stimulus_nonce"] = sent["run_nonce"]
    elif variant == "swap_ref":
        received["held"], received["durable"] = sent["durable"], sent["held"]
    elif variant in ("packet_bytes", "mutate_packet"):
        received["fd"] = dict(sent["fd"], slot=dict(sent["fd"]["slot"], number=1))
    raw = canonical(received)
    packet = dict(length=len(raw) - int(variant == "packet_length"), sha256=sha(raw), hex=raw.hex())
    decoded = packet_bytes(packet, "ack")
    equal("packet_roundtrip", sent, decoded)
    return packet


def clean_exec_checks(entry, event, pinned_fd=4):
    equal("exec_nr", 322, entry["stop"]["nr"])
    equal("exec_envp", 0, entry["envp_word"])
    equal("exec_flags", 0x1000, entry["exec_flags"])
    equal("exec_pre_slot_count", 1, len(entry["pre_fd_list"]))
    slot = entry["pre_fd_list"][0]
    equal("exec_image_fd", pinned_fd, entry["exec_fd"])
    equal("exec_fd", entry["exec_fd"], slot["number"])
    equal("exec_cloexec", True, slot["cloexec"])
    equal("exec_post_slots", [], event["post_fd_list"])
    for obs, field in ((entry, "pre_fd_list"), (event, "post_fd_list")):
        equal("exec_list_hash", sha(canonical(obs[field])), obs["list_sha256"])
    equal("exec_event", 4, event["stop"]["event_code"])


def exec_control(variant):
    slot = dict(number=4, target_stat_dev=1, target_stat_ino=5, target_mode=0o100700,
                fdinfo_ino=5, fdinfo_mnt_id=7, fdinfo_flags=os.O_CLOEXEC, cloexec=True)
    after = [slot] if variant == "extra_post_exec_fd" else []
    entry = dict(stop={"nr": 322}, exec_fd=5 if variant == "exec_fd" else 4,
                 exec_flags=0 if variant == "exec_flags" else 0x1000,
                 envp_word=4 if variant == "nonzero_envp" else 0, pre_fd_list=[slot],
                 list_sha256=sha(canonical([slot])))
    event = dict(stop={"event_code": 4}, post_fd_list=after, list_sha256=sha(canonical(after)))
    clean_exec_checks(entry, event)
    return dict(entry=entry, event=event)


def pin_operands(row):
    if row.get("expected") is None or row.get("actual") is None:
        raise Refusal("BLOCKED", "pin_operands", "both pin operands", {k: row.get(k) for k in ("stage", "item", "expected", "actual")})
    equal("pin_operands", row.get("expected"), row.get("actual"))


def pin_control(variant, names, values):
    keys = {"pin_build": ("elf", "reader.sha256"), "pin_site": ("sites", "subject.subject_close.ip"),
            "pin_tool": ("tools", "gcc.sha256"), "predecessor_binding": ("prepare", "sha256"),
            "predecessor_decision": ("implementation_review", "decision")}
    key = keys[variant]
    expected = values[key]
    if variant == "predecessor_decision":
        actual = "WITHHELD"
    elif isinstance(expected, int):
        actual = expected + 1
    else:
        actual = sha(canonical(["changed", expected]))
    require(key in names, "required_pin", key, names)
    return equal("stage_pin_" + key[1], expected, actual)


def sleep_observation(entry, returned, opened_ns, held_ns):
    equal("sleep_nr", 230, entry["stop"]["nr"])
    equal("sleep_args", [1, 0, 0, 50_000_000, 0],
          [entry[k] for k in ("clock_id", "flags", "sec", "nsec", "rem_word")])
    equal("sleep_return", [0, False], [returned["stop"]["rval"], returned["stop"]["is_error"]])
    elapsed = held_ns - opened_ns
    require(elapsed >= 50_000_000, "hold_elapsed", 50_000_000, elapsed)
    return elapsed


def close_observation(closed, held):
    equal("close_entry_ref", held, closed["stop"]["entry_ref"])
    equal("close_result", [0, False], [closed["stop"]["rval"], closed["stop"]["is_error"]])
    equal("fd_after_close", [-1, 2], [closed["lookup_call"]["rc"], closed["lookup_call"]["errno"]])


def wait_observations(bound, term, ref, reap):
    one_call(term["waitid_call"], "waitid")
    equal("waitid_rc", 0, term["waitid_call"]["rc"])
    equal("terminal_pid", bound, term["si_pid"])
    equal("terminal_ref", ref, reap["terminal_ref"])
    equal("terminal_exit", [1, 0], [term["si_code"], term["si_status"]])
    one_call(reap["waitpid_call"], "waitpid")
    equal("reap_pid", term["si_pid"], reap["waitpid_call"]["rc"])
    equal("reap_status", 0, reap["raw_status"])
    if "scheduled_exit" in term or "scheduled_exit" in reap:
        equal("scheduled_exit", [True, True], [term.get("scheduled_exit"), reap.get("scheduled_exit")])


def loss_accounting(row):
    increment = int(row["kind"] == "peer_loss")
    equal("loss_count", uint(row["loss_start"] + increment), row["loss_end"])


def replay_peer_loss(row, rows, start):
    data = row["data"]
    observed = release_history(rows, start)
    release = [r["data"] for r in rows if r["writer"] == "reader" and r["kind"] == "resume"
               and r["data"]["purpose"] == "release_close"]
    begin, end = data["release_begin"], data["release_end"]
    if release:
        for retained, field in ((begin, "resume_begin_ns"), (end, "resume_end_ns")):
            if retained is not None:
                equal("loss_" + field, release[0][field], retained)
        begin, end = release[0]["resume_begin_ns"], release[0]["resume_end_ns"]
    detected, live = data["detected"], data["last_live"]
    if begin is not None and detected is not None and detected <= begin:
        order = "before_release"
    elif end is not None and live is not None and end <= live:
        order = "after_release"
    elif None not in (begin, end, live, detected) and live <= detected and live < end and begin < detected:
        order = "overlap"
    elif observed["ordering"] == "loss_before_release":
        order = "before_release"
    else:
        order = "unknown"
    if order == "before_release" and release and release[0]["resume_rc"] == 0:
        raise Refusal("FAIL", "known_release_veto", "no successful release after detection", [data, release])
    if order != "after_release" or observed["counts"]["release_resumes"] != 1:
        raise Refusal("BLOCKED", "peer_loss_order", "proved release before loss", dict(order=order, loss=data, outcome=observed))
    return dict(order=order, loss=data, outcome=observed)


def stop_result_control(variant):
    trace = Synthetic("reader")
    subject = synthetic_birth("subject", 17)
    held = trace.append("native", {"call": synthetic_call("read", "syscall", 10, 4)})
    if variant in ("missing_terminal", "missing_reap", "wrong_exit_status", "mismatching_reap", "wrong_terminal_pid"):
        term = dict(role="subject", identity_ref=held, wait_owner=trace.actor,
                    waitid_call=synthetic_call("waitid", "subject", 101), si_code=1,
                    si_pid=subject["pid"] + int(variant == "wrong_terminal_pid"),
                    si_status=int(variant == "wrong_exit_status"))
        if variant != "missing_terminal":
            ref = trace.append("terminal", term)
        reap = dict(role="subject", terminal_ref=held if variant == "missing_terminal" else ref,
                    wait_owner=trace.actor, raw_status=0,
                    waitpid_call=synthetic_call("waitpid", "subject", 104, 17 + int(variant == "mismatching_reap")))
        if variant != "missing_reap":
            trace.append("reap", reap)
        records = {row["kind"]: (row["data"], q) for row, q in verified_stream(trace.data(), "reader")}
        for kind in ("terminal", "reap"):
            if kind not in records:
                raise Refusal("BLOCKED", "subject_wait", kind, records)
        return wait_observations(subject["pid"], *records["terminal"], records["reap"][0])
    closed = dict(stop=dict(entry_ref=held, rval=-5 if variant == "error_close" else 0,
                            is_error=variant == "error_close"), stop_ns=100,
                  task={"proc_tid": 17}, fd={"number": 3}, handle_ref=held,
                  lookup_call=synthetic_call("stat", "fd/3", 99, 0 if variant == "slot_present" else -1,
                                             None if variant == "slot_present" else 2))
    if variant in ("error_close", "slot_present", "missing_close_return", "wrong_exit_arg"):
        if variant != "missing_close_return":
            trace.append("close_return", closed)
        trace.append("exit_entry", dict(stop={"nr": 231}, stop_ns=101, status_arg=int(variant == "wrong_exit_arg")))
        records = {row["kind"]: row for row, _ in verified_stream(trace.data(), "reader")}
        if "close_return" not in records:
            raise Refusal("BLOCKED", "close_return", held, dict(last_good=trace.refs[-1], exit=records["exit_entry"]))
        close_observation(records["close_return"]["data"], held)
        return equal("exit_status", 0, records["exit_entry"]["data"]["status_arg"])
    entry = dict(stop={"nr": 230}, clock_id=int(variant != "wrong_clock"), flags=0, sec=0,
                 nsec=50_000_000 + int(variant == "wrong_sleep_operand"), rem_word=0)
    returned = dict(stop={"rval": -4 if variant == "error_sleep" else 0, "is_error": variant == "error_sleep"})
    return sleep_observation(entry, returned, 10, 50_000_010 - int(variant == "latency_below_min"))


def gate_identity(gate):
    return dict(kind="gate_pipe", dev=uint(gate["pipe_dev"]), ino=uint(gate["pipe_ino"]))


def inventory_journals(ids, gate, gate_present):
    gates = [item for item in ids if "kind" in item]
    equal("inventory_gate_identity", [gate_identity(gate)] if gate_present else [], gates)
    return [item for item in ids if "kind" not in item]


def check_gate_writers(inventories, gate, before_permit):
    writers = [(role, s["number"]) for role, inv in inventories.items() for s in inv["slots"]
               if (s["target_stat_dev"], s["target_stat_ino"]) == (gate["pipe_dev"], gate["pipe_ino"])
               and s["fdinfo_flags"] & os.O_ACCMODE in (os.O_WRONLY, os.O_RDWR)]
    equal("gate_writers", [("holder", gate["write_fd"])] if before_permit else [], writers)


def transfer_order(predicate, earlier, later):
    one_call(earlier)
    one_call(later)
    require(earlier["end_ns"] <= later["begin_ns"], predicate,
            dict(completed=earlier["end_ns"]), dict(earlier=earlier, later=later))


def transfer_control(variant):
    early = synthetic_call("pread" if variant == "premature_readback_receipt" else "fsync", "events.jsonl", 10, 0)
    late = synthetic_call("write" if variant == "premature_readback_receipt" else "sendmsg", "receipt", 9, 1)
    return transfer_order(variant, early, late)


def cutoff_control(variant):
    arm, start = 10, 0
    deadline = checked_deadline(arm, start)
    if variant == "absent_until_cutoff":
        poll = synthetic_call("poll", "ack", deadline - 1, 0)
        one_call(poll)
        try:
            deadline_from_calls(poll["end_ns"], arm, start, "pending_ack", [poll])
        except Refusal as exc:
            raise Refusal(exc.disposition, exc.cut, exc.expected, dict(poll=poll, pending="ack", issued=int(exc.actual["issued"]),
                                                                        arm_ns=arm, run_start_ns=start)) from exc
    else:
        _, cutoff = cleanup_cutoff(arm, [])
        wait = synthetic_call("waitid", "subject", cutoff - 1, 0)
        result = dict(call=wait, si_pid=0, terminal_ref=None, phase="terminal_pending", cutoff=cutoff)
        if wait["end_ns"] >= cutoff and result["si_pid"] == 0:
            raise Refusal("BLOCKED", "cleanup_terminal", "bound terminal before cutoff", result)
        return result
    return poll


class CompletionChannel:
    """A writer-close entrance becomes readable only when the close returns."""
    def __init__(self, begin, completion):
        self.completion = completion
        self.time = begin["begin_ns"]

    def register(self, fd, events):
        self.fd, self.events = fd, events

    def poll(self, milliseconds):
        until = self.time + milliseconds * 1_000_000
        if self.completion is not None and self.completion["end_ns"] + 3 <= until:
            self.time = self.completion["end_ns"] + 3
            return [(self.fd, self.events)]
        self.time = until
        return []


def await_close_completion(begin, completion, ref, cutoff):
    channel = CompletionChannel(begin, completion)
    def read(fd, size):
        end = completion["end_ns"]
        slots = [dict(number=i, target_stat_dev=1, target_stat_ino=20+i, target_mode=0o40700,
                      fdinfo_ino=20+i, fdinfo_mnt_id=3, fdinfo_flags=os.O_RDONLY, cloexec=True) for i in range(3)]
        enumerators = [[i, os.O_RDONLY, 1, 20+i, 3, end, 1, 2, 3] for i in range(3)]
        original = dict(writer="reader", path="run/reader/events.jsonl", dir_dev=1, dir_ino=2, dev=1,
                        ino=3, mnt_id=4, offset=0, length=ref["through_len"], sha256=ref["through_sha256"], ref=ref)
        return framed(dict(domain=DOMAIN, schema_version=1, kind="parked", barrier="writer_close",
                           self_inventory=slots, enum_call=dict(enumerators=enumerators), clock=synthetic_clock(end+3, end+3),
                           close_call={**begin, **completion}, original=original))
    pipes = BarrierPipes({"reader": 7}, {}, cutoff, poller=channel, now=lambda: channel.time, read=read,
                         capacity=lambda fd: PARKED_FRAME_CAP)
    return control_observation(pipes.receive, begin["op"], "reader", missing="return", last_begin=begin,
                               completion=completion, last_good=ref, cutoff=cutoff)


def partial_control(variant):
    stream = Synthetic("reader")
    if variant == "unreturned_call":
        valid = stream.append("native", dict(call=synthetic_call("fsync", "events.jsonl", 2)), begin=2, through=3)
        close = dict(synthetic_call("close", "events.jsonl", 4), cut="writer_close")
        begin = {k: close[k] for k in ("op", "object", "cut", "begin_ns", "begin_clock")}
        return await_close_completion(begin, None, valid, 10_000_000_000)
    valid = stream.append("native", {"call": synthetic_call("poll", "helper", 2, 0)})
    op = synthetic_call("write", "events.jsonl", 4, 1)
    if variant == "torn_consume_marker":
        holder = Synthetic("holder")
        ref = holder.append("native", {"call": synthetic_call("recvmsg", "ack", 4, 10)})
        holder.append("consumed", dict(registration_ref=ref, held_ref=ref, ack_received_ref=ref,
                                       ack_sha256=sha(b"ack"), challenge=sha(b"right"), received_ns=4,
                                       checked_ns=5, deadline_ns=20))
        try:
            verified_stream(holder.data()[:-5], "holder")
        except Refusal as exc:
            raise Refusal(exc.disposition, exc.cut, exc.expected,
                          dict(last_good=ref, received_bytes=len(holder.rows[-1]) - 5, reusable=False)) from exc
    if variant in ("short_append", "missing_suffix"):
        tip = stream.append("native", {"call": op})
        size = len(stream.rows[-1])
        if variant == "short_append":
            op["rc"] = size - 1
            actual = stream.rows[-1][:op["rc"]]
            try:
                verified_stream(stream.rows[0] + actual, "reader")
            except Refusal as exc:
                raise Refusal(exc.disposition, exc.cut, size, dict(call=op, last_good=valid, partial=actual.hex())) from exc
        prefix = verified_stream(stream.rows[0], "reader")
        if prefix[-1][1]["through_len"] < tip["through_len"]:
            raise Refusal("BLOCKED", "missing_suffix", tip, prefix[-1][1])
    if variant == "source_gap":
        gap = dict(last_good=valid, cursor=valid["cursor_end"], loss_start=0, loss_end=1)
        if gap["loss_end"] > gap["loss_start"]:
            raise Refusal("BLOCKED", "source_gap", "continuous witness", gap)
    if variant in ("proc_running", "truncated_syscall_info"):
        value = "running" if variant == "proc_running" else 24
        wanted = "stopped tuple" if variant == "proc_running" else 80
        call = synthetic_call("read" if variant == "proc_running" else "PTRACE_GET_SYSCALL_INFO",
                              "subject", 6, 7 if variant == "proc_running" else value)
        if value == "running" or call["rc"] < 80:
            raise Refusal("BLOCKED", variant, wanted, dict(value=value, call=call, last_good=valid))
    raise NotImplementedError(variant)


def release_history(rows, run_start):
    """Classify only the retained release and loss observations, in one clock domain."""
    def matching(kind, purpose=None):
        return [row["data"] for row in rows if row["kind"] == kind and
                (purpose is None or row["data"].get("purpose") == purpose)]

    arms = matching("resume", "arm_after_sleep")
    releases = matching("resume", "release_close")
    require(len(releases) <= 1, "release_multiplicity", 1, releases)
    losses = matching("peer_loss")
    disarms = matching("disarm")
    counts = dict(held_entries=len(matching("held_close")) or None,
                  consumed=len(matching("consume_durable")) or None,
                  release_resumes=None, close_successes=None, exits=None)
    outcome = dict(ordering="unknown", counts=counts, margin_ns=None)
    observed = releases[0] if releases else {}
    begin = observed.get("resume_begin_ns")
    end = observed.get("resume_end_ns")
    rc = observed.get("resume_rc")
    detected = [loss["detected"] for loss in losses if loss.get("detected") is not None]
    if rc == 0:
        arm = need(arms[0] if arms else None, "arm", "arm_after_sleep")
        need(end, "release_completion", "returned release upper bound")
        outcome["margin_ns"] = deadline_check(end, arm["resume_begin_ns"], need(run_start, "run_start", "reader checkpoint origin"),
                                              "release_end", True)
        counts["release_resumes"] = 1
        require(not any(t <= begin for t in detected), "known_release_veto", "no release after detection",
                dict(release=observed, losses=losses))
        require(begin is not None and begin <= end, "release_interval", "begin <= end", observed)
        if any(loss.get("last_live") is not None and end <= loss["last_live"] for loss in losses):
            outcome["ordering"] = "release_observed"
        elif not losses:
            outcome["ordering"] = "release_observed"
    elif rc == -1:
        counts["release_resumes"] = 0
    elif (begin is None and not any(loss.get("release_begin") is not None for loss in losses)
          and detected and any(r["writer"] == "reader" and r["kind"] == "disarm"
                               and r["data"]["start_ns"] >= min(detected) for r in rows)
          and all(r.get("loss_end") == 0 for r in rows if r["writer"] == "reader")
          and not any(r["kind"] == "missing" and r["data"].get("predicate") in
                      ("release_completion", "source_gap") for r in rows if r["writer"] == "reader")):
        # Continuous reader coverage through its own veto, with no pending call.
        outcome["ordering"] = "loss_before_release"
        counts["release_resumes"] = 0
    for row in matching("durable"):
        need(matching("held_close") or None, "receipt_without_held", row)
    for closed in matching("close_return"):
        if closed["stop"]["rval"] == 0 and not closed["stop"]["is_error"]:
            equal("matched_close_entry", observed.get("stop_ref"), closed["stop"]["entry_ref"])
            counts["close_successes"] = 1
    if not disarms:
        need(None, "disarm", "loss or refusal disarm")
    return outcome


def loss_expected_counts(variant):
    held = variant in ("ack_channel_loss", "reader_loss.after_consume", "reader_loss.in_release",
                       "reader_loss.before_seal", "holder_loss.before_release", "holder_loss.after_release",
                       "holder_loss.overlap")
    released = variant in ("reader_loss.before_seal", "holder_loss.after_release", "holder_loss.overlap")
    vetoed = variant in ("holder_loss.before_permit", "holder_loss.before_release", "ack_channel_loss")
    return dict(held_entries=1 if held else None, consumed=1 if held and variant != "ack_channel_loss" else None,
                release_resumes=1 if released else 0 if vetoed else None,
                close_successes=1 if variant == "reader_loss.before_seal" else None, exits=None)


class LossKernel:
    """Scripted proc, readiness and wait returns for the production takeover loop."""
    def __init__(self, parent, children, statuses, ready):
        self.parent = parent
        self.children = children
        self.by_fd = {c["pidfd"]: c["birth"] for c in children.values()}
        self.statuses = statuses
        self.available = set(ready)
        self.time = 70

    def now(self):
        self.time += 1
        return self.time

    def sleep(self, seconds):
        self.time += 1

    def parent_ticks(self, pid):
        birth = next(b for b in self.by_fd.values() if b["pid"] == pid)
        return self.parent, birth["start_ticks"]

    def bound_pid(self, fd):
        return self.by_fd[fd]["pid"]

    def ready(self, fd):
        return self.bound_pid(fd) in self.available

    def signal_kill(self, fd):
        self.available.add(self.bound_pid(fd))

    def terminal(self, fd):
        from types import SimpleNamespace
        pid = self.bound_pid(fd)
        status = self.statuses[pid]
        return SimpleNamespace(si_pid=pid, si_code=os.CLD_KILLED if status else os.CLD_EXITED, si_status=status)

    def reap(self, pid):
        return pid, self.statuses[pid]


def loss_control(variant):
    # Last retained milestone for each independently injected interruption.
    milestones = ("gate", "helper", "registration", "seize", "permit", "birth", "arm",
                  "held", "durable", "consume", "issue", "return", "close")
    last = {
        "reader_loss.before_helper_return": "gate", "reader_loss.unregistered_helper": "helper",
        "reader_loss.registered_before_seize": "registration", "reader_loss.after_seize": "seize",
        "reader_loss.creator_half": "birth", "reader_loss.newborn_half": "birth",
        "reader_loss.after_consume": "consume", "reader_loss.in_release": "issue",
        "reader_loss.before_seal": "close", "holder_loss.before_permit": "seize",
        "holder_loss.before_release": "consume", "holder_loss.after_release": "return",
        "holder_loss.overlap": "return", "both_loss.before_permit": "seize",
        "both_loss.after_permit": "permit", "ack_channel_loss": "durable",
    }[variant]
    reached = milestones[:milestones.index(last) + 1]
    reader_alive = variant.startswith("holder_loss") or variant == "ack_channel_loss"
    live_peers = {"reader": reader_alive, "holder": not variant.startswith(("both_loss", "holder_loss")), "driver": True}
    rows = []

    def retain(writer, kind, **data):
        rows.append(dict(writer=writer, kind=kind, data=data, loss_start=0, loss_end=0))

    for role, alive in live_peers.items():
        retain("driver", "native", call=dict(synthetic_call("poll", role, 51, int(not alive)), cut="loss_detection"))
    polls = {r["data"]["call"]["object"]: r["data"]["call"] for r in rows}
    waiter = next(role for role in ("reader", "holder", "driver") if polls[role]["rc"] == 0)
    retain("holder", "gate", action="create", pipe_dev=1, pipe_ino=2, writers=["holder"], permit_bytes=0)
    if "helper" in reached:
        retain("reader", "native", call=synthetic_call("fork", "helper", 5, 16))
    if "registration" in reached:
        for observer in ("driver", "holder"):
            retain(observer, "handle", role="helper", birth=synthetic_birth("launcher", 16),
                   open_call=synthetic_call("pidfd_open", "helper", 8, 7))
    if "seize" in reached:
        retain("reader", "native", call=synthetic_call("PTRACE_SEIZE", "helper", 10))
    if "permit" in reached:
        retain("holder", "gate", action="permit", permit_bytes=1, call=synthetic_call("write", "gate", 14, 1))
    if "birth" in reached:
        if not variant.endswith("newborn_half"):
            retain("reader", "birth_event", child_pid_from_msg=17, stop_ns=20)
        if not variant.endswith("creator_half"):
            retain("reader", "birth_stop", observed_child_pid=17, stop_ns=21)
    refs = control_packet()
    if "arm" in reached:
        retain("reader", "resume", purpose="arm_after_sleep", resume_begin_ns=30, resume_end_ns=31, resume_rc=0)
    if "held" in reached:
        retain("reader", "held_close", stop_ns=36, proc_syscall_nr=3, proc_syscall_arg0=0)
    if "durable" in reached:
        retain("reader", "durable", fsynced_ns=40, original=dict(ref=refs["held"]))
    if "consume" in reached:
        retain("holder", "consume_durable", consumed_ns=45, file_sync=synthetic_call("fsync", "consumed", 44))
    if "issue" in reached:
        retain("reader", "resume", purpose="release_close", request=24, target_tid=17, stop_ref=refs["held"],
               resume_begin_ns=50, resume_end_ns=52 if "return" in reached else None,
               resume_rc=0 if "return" in reached else None, resume_errno=None)
    if "close" in reached:
        retain("reader", "close_return", stop=dict(entry_ref=refs["held"], rval=0, is_error=False))
    detected = 51 if variant.endswith(("overlap", "in_release")) else 60
    live = 48 if detected == 51 else 55
    retain(waiter, "peer_loss", role=variant.split("_")[0], last_live=live, detected=detected,
           release_begin=50 if "issue" in reached else None, release_end=52 if "return" in reached else None)
    disarm_start, cutoff = cleanup_cutoff(detected, [])
    retain(waiter, "disarm", start_ns=disarm_start, cleanup_deadline_ns=cutoff)
    permitted = any(r["kind"] == "gate" and r["data"]["action"] == "permit" and
                    r["data"]["call"]["rc"] == 1 for r in rows)
    registrations = {r["data"]["birth"]["pid"] for r in rows if r["kind"] == "handle"}
    if not permitted:
        retain(waiter, "gate", action="close" if waiter == "holder" else "writer_gone",
               pipe_dev=1, pipe_ino=2, writers=[], permit_bytes=0)
    # Only a bound handle gets a signal. An unregistered, EOF-exited child is
    # inspected and bound while waitable. Uncertain creation stays unknown.
    created = {r["data"]["call"]["object"]: r["data"]["call"]["rc"] for r in rows
               if r["kind"] == "native" and r["data"]["call"]["op"] == "fork"}
    halves = {r["kind"]: r["data"] for r in rows if r["kind"] in ("birth_event", "birth_stop")}
    if halves:
        created["subject"] = next(iter(halves.values())).get("child_pid_from_msg") or halves["birth_stop"]["observed_child_pid"]
    if "arm" in reached:
        retain("reader", "birth_join", child=synthetic_birth("subject", created["subject"]))
    joined = any(r["kind"] == "birth_join" for r in rows)
    children, statuses, ready = {}, {}, set()
    journal = Synthetic(waiter)
    for task, pid in created.items():
        role = "pending_child" if task == "subject" and not joined else task
        eof_exit = task == "helper" and pid not in registrations
        if eof_exit:
            retain(waiter, "gate", action="eof", permit_bytes=0, call=synthetic_call("read", "gate", 62, 0))
            retain(waiter, "native", call=synthetic_call("waitid", "P_ALL.WNOWAIT", 64), si_pid=pid)
        birth = synthetic_birth("launcher" if task == "helper" else "subject", pid)
        fd = 7 if task == "helper" else 8
        handle = dict(role=role, birth=birth, observer=journal.actor, pidfd_number=fd,
                      proc_before=birth, proc_after=birth, open_call=synthetic_call("pidfd_open", role, 66, fd),
                      poll_call=synthetic_call("poll", role, 68))
        q = journal.append("handle", handle)
        retain(waiter, "handle", **handle)
        children[role] = dict(pidfd=fd, birth=birth, ref=q)
        if eof_exit or task == "helper" and halves or role == "pending_child":
            ready.add(pid)
        statuses[pid] = 0 if task == "helper" and (eof_exit or halves) else 9
    kernel = LossKernel(journal.actor["pid"], children, statuses, ready)
    def clock():
        now = kernel.now()
        return synthetic_clock(now, now)
    journal.next_clock = clock

    class ReopenedTakeover(Takeover):
        def observe(self):
            # Loss detection and first disarm have already been retained.
            self.rows = {}

    takeover = ReopenedTakeover(None, None, journal, detected, genesis(waiter))
    class WaitJournal:
        actor = journal.actor
        next_clock = staticmethod(clock)
        def append(self, kind, data, **origin):
            if kind == "disarm" and waiter != "driver":
                data = {k:v for k,v in data.items() if k in ("cause_ref","start_ns","cleanup_deadline_ns")}
            q = journal.append(kind, data, begin=origin.get("begin"), through=origin.get("through"))
            if kind != "disarm":
                retain(waiter, kind, **data)
            return q
    takeover.journal = WaitJournal()
    drain_adopted(takeover.journal, children, takeover, kernel=kernel)
    permits = sum(r["data"]["permit_bytes"] for r in rows
                  if r["kind"] == "gate" and r["data"]["action"] == "permit")
    equal("loss_permit_count", int("permit" in reached), permits)
    for row in rows:
        if row["kind"] == "terminal":
            term = row["data"]
            reap, = [r["data"] for r in rows if r["kind"] == "reap" and r["data"]["role"] == term["role"]]
            one_call(term["waitid_call"], "waitid")
            one_call(reap["waitpid_call"], "waitpid")
            equal("takeover_wait_pid", term["si_pid"], reap["waitpid_call"]["rc"])
            status = reap["raw_status"]
            reconcile_reap(term, status, reap["waitpid_call"])
            if os.WIFSIGNALED(status):
                equal("takeover_terminal", [2, os.WTERMSIG(status)], [term["si_code"], term["si_status"]])
            else:
                equal("takeover_terminal", [1, os.WEXITSTATUS(status)], [term["si_code"], term["si_status"]])
    outcome = release_history(rows, 0)
    expected_order = ("release_observed" if variant.endswith(("after_release", "before_seal"))
                      else "loss_before_release" if reader_alive and last != "return" else "unknown")
    equal("loss_ordering", expected_order, outcome["ordering"])
    for name, mark in (("held_entries", "held"), ("consumed", "consume"), ("close_successes", "close")):
        equal("loss_" + name, [1 if mark in reached else None], [outcome["counts"][name]])
    expected_release = 1 if "return" in reached else 0 if expected_order == "loss_before_release" else None
    equal("loss_release_count", [expected_release], [outcome["counts"]["release_resumes"]])
    raise Refusal("BLOCKED", "peer_loss", "continuous required coverage",
                  dict(**outcome, rows=rows, waiter=waiter, last_milestone=last, permit_count=permits,
                       native_outcomes=[v for r in rows for k, v in r["data"].items()
                                        if k == "call" or k.endswith("_call")]))


def check_ack_right(packet, challenge, rows):
    incoming = packet_bytes(packet, "ack")
    equal("slot_challenge", challenge, incoming["challenge"])
    equal("consumed_right", [], [r["data"] for r, _ in rows
                                if r["kind"] == "consumed" and r["data"]["challenge"] == challenge])


def check_release_authority(reader, holder):
    disarmed = None
    for i, (row, ref) in enumerate(reader):
        if row["kind"] == "disarm":
            disarmed = ref
        if disarmed and row["kind"] == "resume":
            resume = row["data"]
            observed = dict(disarm_ref=disarmed, resume_ref=ref, resume=resume)
            require((resume["purpose"], resume["request"]) == ("exit_only", 7),
                    "disarmed_resume", ["exit_only", 7], observed)
            stop = ref_lookup({canonical(q): r for r, q in reader[:i]}, resume["stop_ref"])
            require(stop["kind"] == "exit_event" and stop["data"]["stop"]["event_code"] == 6 and
                    stop["data"]["stop"]["raw_wait_status"] == (6 << 16 | 5 << 8 | 0x7f),
                    "disarmed_resume", "classified exit event", dict(observed, stop=stop))
            if resume["resume_rc"] == 0:
                exit_continuation([(row, ref)], stop, resume["stop_ref"])
        release = row["data"]
        if row["kind"] != "resume" or release["purpose"] != "release_close" or release["resume_rc"] != 0:
            continue
        prior = reader[:i]
        vetoes = [q for r, q in prior if r["kind"] == "peer_loss" and
                  r["data"]["detected"] is not None and r["data"]["detected"] <= release["resume_begin_ns"]]
        gaps = [q for r, q in prior if r["kind"] == "missing" and r["data"]["predicate"] == "consume_durable"]
        receipts = [q for r, q in holder if r["kind"] == "consume_durable" and
                    r["data"]["original"]["ref"] == release["consume_ref"] and
                    r["data"]["readback_end_ns"] <= release["resume_begin_ns"]]
        require(not vetoes and (not gaps or receipts), "release_authority", "successful release with authority",
                dict(release=release, known_veto=vetoes, receipt_gaps=gaps, receipts=receipts))


def one_use_history(rows):
    for writer, kind, role, predicate in (
            ("holder", "registration", None, "one_register"), ("holder", "consumed", None, "one_append_consume"),
            ("reader", "resume", "release_close", "one_PTRACE_SYSCALL"), ("reader", "peer_socket", None, "one_connect")):
        records = [q for r,q in rows if r["writer"] == writer and r["kind"] == kind
                   and (role is None or r["data"]["purpose"] == role)]
        require(len(records) <= 1, predicate, 1, records)


def exchange_control(variant):
    """Reopen a synthetic one-use slot and compare the retained packet or transition."""
    ack = control_packet()
    arm, start = 30, 0
    deadline = checked_deadline(arm, start)
    ack["deadline_ns"] = deadline
    body = canonical(ack)
    packet = dict(hex=body.hex(), length=len(body), sha256=sha(body))
    challenge = ack["challenge"]
    holder = Synthetic("holder")
    received = holder.append("native", dict(call=synthetic_call("recvmsg", "ack", 100, len(body))))
    marker = dict(registration_ref=ack["reg"], held_ref=ack["held"], ack_received_ref=received,
                  ack_sha256=packet["sha256"], challenge=challenge, received_ns=101,
                  checked_ns=102, deadline_ns=ack["deadline_ns"])
    consumed = holder.append("consumed", marker)
    sync = dict(synthetic_call("fsync", "holder", 106), cut="consume_durable")
    prefix = holder.data()
    original = dict(writer="holder", path="run/holder/events.jsonl", dir_dev=1, dir_ino=2,
                    dev=1, ino=3, mnt_id=4, offset=0, length=len(prefix), sha256=sha(prefix), ref=consumed)
    durability = dict(original=original, append_call=dict(synthetic_call("write", "events.jsonl", 103, len(holder.rows[-1])), cut="consumed"),
                      file_sync=dict(synthetic_call("fsync", "events.jsonl", 105), cut="consume_durable"), dir_sync=sync, consumed_ns=107,
                      fsynced_ns=107, readback_call=dict(synthetic_call("pread", "events.jsonl", 108, len(prefix)), cut="consume_durable"),
                      readback_end_ns=109, read_bytes=len(prefix), read_sha256=sha(prefix))
    receipt = holder.append("consume_durable", durability)
    reopened = verified_stream(holder.data(), "holder")
    markers = [row["data"] for row, _ in reopened if row["kind"] == "consumed"]
    observed = dict(reopened=markers, consume_ref=consumed, receipt_ref=receipt, packet=packet,
                    durability=durability, native_outcomes=[sync])
    response = {k: v for k, v in ack.items() if k in (
        "schema_version", "domain", "boot", "run_nonce", "stimulus_nonce", "challenge",
        "reader", "holder", "subject", "tid", "deadline_ns")}
    response.update(kind="consumed", ack_sha256=sha(body), registration=ack["reg"],
                    held=ack["held"], consume=consumed, consume_durable=receipt, consumed_ns=sync["end_ns"])
    raw = canonical(response)
    wire = dict(length=len(raw), sha256=sha(raw), hex=raw.hex())
    packet_bytes(wire, "consumed")
    send = dict(synthetic_call("sendmsg", "socket", 114, len(raw)), cut="response_sent")
    if variant in RELEASE_EFFECTS:
        holder.append("native", dict(call=dict(synthetic_call("fsync", "events.jsonl", 111), cut="consume_durable"),
                      receipt_append_call=dict(synthetic_call("write", "events.jsonl", 110, len(holder.rows[-1])),
                                               cut="consume_durable")))
        holder.append("native", dict(call=dict(synthetic_call("fsync", "holder", 112), cut="consume_durable")))
        holder.append("response_sent", dict(packet=wire, registration_ref=ack["reg"], held_ref=ack["held"],
                                            peer_socket_ref=received, io=send, sent_ns=115, consume_ref=consumed))
    recv = synthetic_call("recvmsg", "response", deadline - 1 if variant == "response_recv_at_deadline" else 115,
                          len(raw))
    reader = Synthetic("reader")
    if variant == "release_close_returned_error":
        identities = {}
        for role, task in (("helper", synthetic_birth("launcher", 16)), ("subject", ack["subject"])):
            fd = 5 if role == "helper" else 6
            proc = dict(pid=task["pid"], ppid=reader.actor["pid"], start_ticks=task["start_ticks"])
            identities[role] = reader.append("handle", dict(role=role, birth=task, observer=reader.actor,
                proc_before=proc, proc_after=proc, pidfd_number=fd,
                open_call=synthetic_call("pidfd_open", role, 1, fd), poll_call=synthetic_call("poll", role, 3)))
        # Helper shutdown precedes subject exec and the later release error.
        control_wait_pair(reader, "helper", 16, identities["helper"], 5, os.CLD_EXITED, 0, 0)
    raw_holder = None
    try:
        if variant.startswith(("duplicate_ack.", "replayed_ack.")):
            if variant.startswith("replayed_ack"):
                stored = bytes.fromhex(packet["hex"])
                replay = dict(hex=stored.hex(), length=len(stored), sha256=sha(stored))
                observed["original_ack_digest"] = markers[0]["ack_sha256"]
                equal("replay_bytes", markers[0]["ack_sha256"], replay["sha256"])
                packet = replay
            observed["native_outcomes"].append(synthetic_call("recvmsg", "ack", 110, packet["length"]))
            current = challenge if variant.endswith(".spent") else sha(b"fresh right")
            check_ack_right(packet, current, reopened)
        elif variant in ("second_registration", "second_consume", "second_resume", "reconnect"):
            kind = {"second_registration": "registration", "second_consume": "consumed",
                    "second_resume": "resume", "reconnect": "peer_socket"}[variant]
            payloads = dict(registration={k: ack[k] for k in ("subject", "reader", "holder", "tid", "fd", "challenge", "edge", "phase")},
                            consumed=marker)
            if kind == "resume":
                payloads[kind] = dict(purpose="release_close", target_tid=ack["tid"], request=24,
                    stop_ref=ack["held"], consume_ref=consumed, release_check_ref=ack["durable"],
                    resume_begin_ns=120, resume_end_ns=121, resume_rc=0, resume_errno=None,
                    begin_clock=synthetic_clock(120, 1), end_clock=synthetic_clock(121, 2))
            if kind == "peer_socket":
                peer = ack["holder"]
                payloads[kind] = dict(side="reader", registered_birth=peer, socket_stat={}, socket_type=5, passcred=1,
                    peer_pid=peer["pid"], peer_uid=peer["uid"], peer_gid=peer["gid"], start_ticks=peer["start_ticks"],
                    handle_ref=ack["held"], call=synthetic_call("connect", "holder", 10))
            owner = reader if kind in ("resume", "peer_socket") else holder
            for i in range(1 if kind == "consumed" else 2):
                payload = dict(payloads[kind])
                if kind == "resume" and i:
                    payload.update(resume_begin_ns=125, resume_end_ns=126, begin_clock=synthetic_clock(125, 3),
                                   end_clock=synthetic_clock(126, 4))
                owner.append(kind, payload)
            one_use_history(verified_stream(owner.data(), owner.chain.writer))
        elif variant.startswith("release_despite_"):
            if variant.endswith("_veto"):
                reader.append("peer_loss", dict(role="holder", last_live=108, detected=109, release_begin=None,
                              release_end=None, ordering="before_release"), begin=108, through=109)
            else:
                # Publish the spent marker but interrupt the durable receipt.
                raw_holder = b"".join(holder.rows[:consumed["seq"]])
                observed.update(receipt_ref=None, native_outcomes=[])
                del observed["durability"]
                reader.append("missing", missing_data("consume_durable", "response", receipt, None, genesis("reader")),
                              begin=108, through=109)
            call = synthetic_call("PTRACE_SYSCALL", "subject", 112)
            reader.append("resume", dict(purpose="release_close", target_tid=ack["tid"], request=24,
                          stop_ref=ack["held"], consume_ref=consumed, release_check_ref=ack["durable"],
                          resume_begin_ns=112, resume_end_ns=113, resume_rc=call["rc"], resume_errno=call["errno"],
                          begin_clock=call["begin_clock"], end_clock=call["end_clock"]), begin=112, through=113)
            observed["native_outcomes"].append(call)
            return check_release_authority(verified_stream(reader.data(), "reader"),
                                           verified_stream(holder.data() if raw_holder is None else raw_holder, "holder"))
        elif variant in ("release_close_returned_error", "final_live_poll_at_deadline"):
            import errno
            reg = dict(tid=ack["tid"], fd=ack["fd"])
            number = reg["fd"]["slot"]["number"]
            generation = reader.append("open_return", dict(stop=dict(rval=number, is_error=False), stop_ns=10,
                                       task=dict(proc_tid=ack["tid"]), exe=ack["subject"]["exe_sha256"],
                                       site_map=dict(start=4096, end=8192), slot=reg["fd"]["slot"]))
            handle = reader.append("handle", dict(observer=ack["reader"], role="holder", birth=ack["holder"],
                                   proc_before=ack["holder"], proc_after=ack["holder"], pidfd_number=7,
                                   open_call=synthetic_call("pidfd_open", "holder", 7, 7),
                                   poll_call=synthetic_call("poll", "holder", 9)))
            proofs = []
            for pos, q in enumerate((consumed, receipt)):
                size = q["through_len"]
                observation = dict(purpose="consume" if pos == 0 else "consume_durable",
                                   original=dict(original, length=size, sha256=q["through_sha256"], ref=q),
                                   opened_stat=dict(dev=1, ino=3), opened_mnt_id=4,
                                   open_call=synthetic_call("openat", "events.jsonl", 117 + pos*4, 7),
                                   read_call=synthetic_call("pread", "events.jsonl", 119 + pos*4, size),
                                   completed_ns=120 + pos*4, actual_length=size, actual_sha256=q["through_sha256"])
                checked_original_prefix(observation, original, q, holder.data(), holder=False)
                proofs.append(reader.append("original_check", observation))
            recv_ref = reader.append("consume_received", dict(packet=wire, registration_ref=ack["reg"],
                                     held_ref=ack["held"], peer_message_ref=received, io=recv, received_ns=116,
                                     check_call=synthetic_call("check", "response", 125), checked_ns=126,
                                     original_check_refs=proofs, consume_ref=consumed))
            check = dict(response_ref=recv_ref, stop_ref=ack["held"], generation_ref=generation,
                         proc_tid=ack["tid"], stat_state="t", syscall_nr=3, fd_number=number,
                         peer_handle_ref=handle, revents=0, peer_live=True)
            for t, field in enumerate(("status", "stat", "syscall", "poll")):
                check[field + "_call"] = synthetic_call("poll" if field == "poll" else "read", field,
                                                         128 + t * 2, 0 if field == "poll" else 8)
            if variant == "final_live_poll_at_deadline":
                import select
                observed["poll_request"] = dict(fd=7, events=select.POLLIN, timeout=0)
                check["poll_call"] = synthetic_call("poll", "holder", deadline - 1)
            observed.update(response=wire, release_check=check, arm_ns=arm, start_ns=start)
            observed["native_outcomes"].extend([send, recv])
            checked = reader.append("release_check", check, source="reader_proc_pidfd", begin=128,
                                    through=check["poll_call"]["end_ns"])
            check_release(dict(source="reader_proc_pidfd", from_ns=128, through_ns=check["poll_call"]["end_ns"], data=check),
                          recv_ref, ack["held"], generation, handle, reg, arm, start)
            call = synthetic_call("PTRACE_SYSCALL", "subject", 140, -1, errno.ESRCH)
            resumed = dict(purpose="release_close", request=24, target_tid=ack["tid"], stop_ref=ack["held"],
                           consume_ref=consumed, release_check_ref=checked, resume_begin_ns=140, resume_end_ns=141,
                           resume_rc=call["rc"], resume_errno=call["errno"],
                           begin_clock=call["begin_clock"], end_clock=call["end_clock"])
            q = reader.append("resume", resumed)
            reader.append("disarm", dict(cause_ref=q, start_ns=141, cleanup_deadline_ns=2_000_000_141))
            disarm_ref = reader.refs[-1]
            killed = synthetic_call("pidfd_send_signal", "subject", 143, 0)
            reader.append("kill", dict(role="subject", identity_ref=identities["subject"], signal=9, call=killed),
                          begin=143, through=144)
            control_wait_pair(reader, "subject", ack["tid"], identities["subject"], 145, os.CLD_KILLED, 9, 9)
            rechecked = verified_stream(reader.data(), "reader")
            releases = [r["data"] for r, _ in rechecked if r["kind"] == "resume"]
            observed.update(response=wire, release_check=check, resume=resumed, disarm_ref=disarm_ref,
                            counts=dict(consumed=len(markers), release_calls=len(releases),
                                        release_resumes=sum(r["resume_rc"] == 0 for r in releases)))
            observed["native_outcomes"].append(call)
            deadline_check(call["end_ns"], arm, start, "release_return", True)
            one_call(call, "PTRACE_SYSCALL")
        elif variant == "response_recv_at_deadline":
            peer = ack["holder"]
            socket = dict(registered_birth=peer, **{"peer_" + k: peer[k] for k in ("pid", "uid", "gid")})
            msg = dict(cred_count=1, rights_count=0, other_count=0, msg_flags=0,
                       **{"scm_" + k: peer[k] for k in ("pid", "uid", "gid")})
            peer_credentials(socket, msg, ack, "reader")
            observed.update(response=wire, peer=socket, message=msg, received_ns=recv["end_ns"],
                            counts=dict(consumed=len(markers), release_calls=0, release_resumes=0))
            observed["native_outcomes"].extend([send, recv])
            deadline_check(recv["end_ns"], arm, start, "response_recv", True)
    except Refusal as exc:
        observed["holder_original"] = (holder.data() if raw_holder is None else raw_holder).hex()
        observed["reader_original"] = reader.data().hex()
        if variant in RELEASE_EFFECTS:
            if variant == "response_recv_at_deadline":
                reader.append("native", dict(call=recv))
            if variant != "release_close_returned_error":
                t = exc.actual["now"]
                reader.append("disarm", dict(cause_ref=reader.refs[-1], start_ns=t,
                                             cleanup_deadline_ns=t + 2_000_000_000))
            observed.update(holder_original=holder.data().hex(), reader_original=reader.data().hex(),
                            arm_ns=arm, start_ns=start)
            observed["counts"] = replay_release_effect(variant, observed)
        raise Refusal(exc.disposition, exc.cut, exc.expected, dict(observed, differing=exc.actual)) from exc


RELEASE_EFFECTS = {"release_close_returned_error", "response_recv_at_deadline", "final_live_poll_at_deadline"}


def control_wait_pair(reader, role, pid, identity, when, code, status, raw):
    waited = synthetic_call("waitid", role, when)
    term = reader.append("terminal", dict(role=role, identity_ref=identity, wait_owner=reader.actor,
                         waitid_call=waited, si_pid=pid, si_code=code, si_status=status),
                         begin=when, through=waited["end_ns"])
    reaped = synthetic_call("waitpid", role, when+2, pid)
    reader.append("reap", dict(role=role, terminal_ref=term, wait_owner=reader.actor,
                  waitpid_call=reaped, raw_status=raw), begin=reaped["begin_ns"], through=reaped["end_ns"])


def released_error_teardown(reader, disarm, response):
    counts = {}
    origin = disarm[0]["start_ns"]
    _, cutoff = cleanup_cutoff(origin, [dict(kind="disarm", data=disarm[0])])
    for role in ("helper", "subject"):
        def observed(kind):
            records = [(r, q) for r,q in reader if r["kind"] == kind and r["data"].get("role") == role]
            return unique_witness(role + "_" + kind, records)
        handle, handle_ref = observed("handle")
        term, term_ref = observed("terminal")
        reap, reap_ref = observed("reap")
        t, r = term["data"], reap["data"]
        pid = handle["data"]["birth"]["pid"]
        equal("teardown_binding", [handle_ref, term_ref, handle["actor"], handle["actor"]],
              [t["identity_ref"], r["terminal_ref"], t["wait_owner"], r["wait_owner"]])
        if role == "subject":
            equal("teardown_subject", response["subject"], handle["data"]["birth"])
            signal, signal_ref = observed("kill")
            one_call(signal["data"]["call"], "pidfd_send_signal")
            equal("teardown_signal_target", [handle_ref, 9], [signal["data"]["identity_ref"], signal["data"]["signal"]])
            require(disarm[1]["seq"] < signal_ref["seq"] < term_ref["seq"], "teardown_signal_order",
                    disarm[1], [signal_ref, term_ref])
            require(origin <= signal["data"]["call"]["begin_ns"] <= signal["data"]["call"]["end_ns"] <=
                    t["waitid_call"]["begin_ns"], "teardown_signal_interval", origin, [signal["data"]["call"], t])
        else:
            require(reap_ref["seq"] < disarm[1]["seq"] and r["waitpid_call"]["end_ns"] <= origin,
                    "helper_before_disarm", disarm[1], reap_ref)
        one_call(t["waitid_call"], "waitid")
        equal("teardown_wait", [pid, 0], [t["si_pid"], t["waitid_call"]["rc"]])
        one_call(r["waitpid_call"], "waitpid")
        reconcile_reap(t, r["raw_status"], r["waitpid_call"])
        require(t["waitid_call"]["end_ns"] <= r["waitpid_call"]["begin_ns"] <= r["waitpid_call"]["end_ns"] <= cutoff,
                "teardown_wait_interval", cutoff, [t["waitid_call"], r["waitpid_call"]])
        counts[role + "_terminal"] = int(t["si_pid"] == pid)
        counts[role + "_reaped"] = int(r["waitpid_call"]["rc"] == pid)
    return counts


def replay_release_effect(variant, state):
    holder = verified_stream(hexbytes(state["holder_original"]), "holder")
    reader = verified_stream(hexbytes(state["reader_original"]), "reader")
    def observations(rows, kind):
        return [(r["data"], q) for r, q in rows if r["kind"] == kind]
    marker, = observations(holder, "consumed")
    receipt, = observations(holder, "consume_durable")
    equal("spent_marker", state["consume_ref"], marker[1])
    equal("spent_receipt", state["receipt_ref"], receipt[1])
    durable = receipt[0]
    prefix = bytes.fromhex(state["holder_original"])[:marker[1]["through_len"]]
    equal("spent_readback", [len(prefix), sha(prefix), marker[1]],
          [durable["read_bytes"], durable["read_sha256"], durable["original"]["ref"]])
    for key in ("file_sync", "dir_sync"):
        one_call(durable[key], "fsync")
    response = packet_bytes(state["response"], "consumed")
    equal("spent_response", [marker[1], receipt[1], marker[0]["ack_sha256"]],
          [response["consume"], response["consume_durable"], response["ack_sha256"]])
    limit = checked_deadline(state["arm_ns"], state["start_ns"])
    equal("spent_deadline", limit, response["deadline_ns"])
    receipt_durability(holder, holder[marker[1]["seq"]-1], holder[receipt[1]["seq"]-1], holder[-1], limit)
    disarms = observations(reader, "disarm")
    need(disarms or None, "spent_disarm", "reader disarm")
    equal("spent_disarm_count", 1, len(disarms))
    disarm = disarms[0]
    releases = [(d,q) for d,q in observations(reader, "resume") if d["purpose"] == "release_close"]
    suffix = reader[disarm[1]["seq"]:]
    if variant == "release_close_returned_error":
        equal("disarmed_release_retry", [], [q for r,q in suffix if r["kind"] == "resume" and r["data"]["purpose"] == "release_close"])
    else:
        equal("disarmed_suffix", reader[-1][1], disarm[1])
    cause = reader[disarm[1]["seq"] - 2]
    equal("disarmed_at_cause", cause[1], disarm[0]["cause_ref"])
    if variant == "final_live_poll_at_deadline":
        import select
        check = cause[0]["data"]
        handle, = observations(reader, "handle")
        equal("final_poll_handle", [handle[1], handle[0]["pidfd_number"], select.POLLIN, 0],
              [check["peer_handle_ref"], *[state["poll_request"][k] for k in ("fd","events","timeout")]])
        equal("late_poll_source", ["release_check", "reader_proc_pidfd", limit],
              [cause[0][k] for k in ("kind","source","through_ns")])
        equal("late_poll", [limit-1, limit, 0, None, 0, True],
              [check["poll_call"][k] for k in ("begin_ns", "end_ns", "rc", "errno")] +
              [check["revents"], check["peer_live"]])
        received, = observations(reader, "consume_received")
        equal("poll_response_ref", received[1], check["response_ref"])
        reopened = observations(reader, "original_check")
        equal("final_response_proofs", [q for _,q in reopened], received[0]["original_check_refs"])
        equal("response_proof_count", 2, len(reopened))
        for (proof,_), (_,q) in zip(reopened, (marker, receipt)):
            checked_original_prefix(proof, durable["original"], q, hexbytes(state["holder_original"]), holder=False)
            require(proof["completed_ns"] <= received[0]["checked_ns"] < check["status_call"]["begin_ns"],
                    "final_response_checked", received[0]["checked_ns"], proof)
        for key in ("status_call", "stat_call", "syscall_call"):
            one_call(check[key], "read")
            require(check[key]["end_ns"] < limit, "final_on_time_reads", limit, check[key])
        equal("final_stopped_tuple", ["t", 3, response["tid"]], [check["stat_state"], check["syscall_nr"], check["proc_tid"]])
        equal("final_response", state["response"], received[0]["packet"])
        equal("final_receive_count", state["response"]["length"], received[0]["io"]["rc"])
    elif variant == "response_recv_at_deadline":
        call = cause[0]["data"]["call"]
        equal("late_receive", ["recvmsg", limit-1, limit, state["response"]["length"]],
              [call[k] for k in ("op","begin_ns","end_ns","rc")])
    else:
        import errno
        checked, checked_ref = unique_witness("release_check", observations(reader, "release_check"))
        received, received_ref = unique_witness("consume_received", observations(reader, "consume_received"))
        generation = unique_witness("open_return", observations(reader, "open_return"))[1]
        peer = unique_witness("holder_handle", [(d,q) for d,q in observations(reader, "handle") if d["role"] == "holder"])[1]
        ack = packet_bytes(state["packet"], "ack")
        check_release(reader[checked_ref["seq"]-1][0], received_ref, ack["held"], generation, peer, ack,
                      state["arm_ns"], state["start_ns"])
        resumed = cause[0]["data"]
        equal("release_error_binding", ["resume", 24, ack["tid"], checked_ref, ack["held"]],
              [cause[0]["kind"], resumed["request"], resumed["target_tid"], resumed["release_check_ref"], resumed["stop_ref"]])
        require(received["checked_ns"] <= checked["status_call"]["begin_ns"] <= checked["poll_call"]["end_ns"] <=
                resumed["resume_begin_ns"] <= resumed["resume_end_ns"] < limit, "release_error_interval", limit, resumed)
        equal("returned_release_error", [-1, errno.ESRCH, marker[1]],
              [cause[0]["data"][k] for k in ("resume_rc","resume_errno","consume_ref")])
    teardown = released_error_teardown(reader, disarm, response) if variant == "release_close_returned_error" else {}
    return dict(**teardown, consumed=len(observations(holder, "consumed")), release_calls=len(releases),
                release_resumes=sum(d["resume_rc"] == 0 for d, _ in releases))


def final_inventory_control(variant):
    """Only the handoff or its departure clock is removed; keep the command original."""
    driver = Synthetic("driver")
    slot = dict(number=8, target_stat_dev=1, target_stat_ino=2, target_mode=0o100600,
                fdinfo_ino=2, fdinfo_flags=os.O_WRONLY | os.O_APPEND, fdinfo_mnt_id=3, cloexec=True)
    terminal = []
    for n, role in enumerate(("helper", "holder", "reader", "subject"), 12):
        child = synthetic_birth(role, n)
        q = driver.append("handle", dict(role=role, birth=child, observer=driver.actor, proc_before=child,
                                         proc_after=child, pidfd_number=7, open_call=synthetic_call("pidfd_open", role, 1, 7),
                                         poll_call=synthetic_call("poll", role, 3)))
        q = driver.append("terminal", dict(role=role, identity_ref=q, wait_owner=driver.actor,
                                           waitid_call=synthetic_call("waitid", role, 5),
                                           si_code=1, si_pid=n, si_status=0))
        terminal.append(dict(role=role, birth=child, ref=q))
        driver.append("reap", dict(role=role, terminal_ref=q, wait_owner=driver.actor,
                                   waitpid_call=synthetic_call("waitpid", role, 7, n), raw_status=0))
    identity = dict(writer="driver", path="run/commands.jsonl", dev=1, ino=2, mnt_id=3, dir_dev=1, dir_ino=4)
    inv = dict(cut="pre_close", observer=driver.actor, target_role="driver", target_birth=driver.actor,
               barrier_ref=driver.refs[-1], original_ids=[identity], slots=[slot], slot_count=1,
               list_sha256=sha(canonical([slot])), enum_call=synthetic_call("getdents64", "driver", 10))
    pre = driver.append("writer_inventory", inv)
    original = dict(identity, ref=pre, length=len(driver.data()), sha256=sha(driver.data()), offset=0)
    selector = dict(observer_birth=driver.actor, barrier_ref=pre, endpoint="driver_self_inventory.through_ns")
    inv.update(cut="post_close", barrier_ref=pre, departure_ref=selector, original_ids=[], slots=[],
               slot_count=0, list_sha256=sha(canonical([])), enum_call=synthetic_call("getdents64", "driver", 16))
    custody = Synthetic("driver_custody")
    custody.actor = driver.actor
    partial = missing_data(selector["endpoint"], "post_close", "departure_ns", None, genesis("driver_custody"))
    partial["known_fields"] = [dict(field=k, value=v) for k, v in inv.items()]
    ref = custody.append("missing", partial)
    post = dict(original=original, pre_inventory_ref=pre, closed_slot=slot, writer_birth=driver.actor,
                observer_birth=driver.actor, departure_ref=selector, terminal_refs=terminal,
                close_call=synthetic_call("close", "commands.jsonl", 14),
                live_inventory_refs=[dict(role="driver", birth=driver.actor, ref=ref)])
    custody.append("post_close", post)
    fd = os.memfd_create("offline-custody", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
    try:
        identity = custody_slot(fd)
        copy = None
        try:
            if variant == "final_handoff_absent":
                return final_custody(None, identity)
            seal_custody(fd, custody.data())
            copy, rows = final_custody(fd, identity)
            all_rows = verified_stream(driver.data(), "driver") + rows
            index = {canonical(q): r for r, q in all_rows}
            return close_barrier(rows[1][0], index, driver.actor, ["driver"])
        except Refusal as exc:
            actual = dict(observed=exc.actual, custody_identity=identity, command_tip=pre, original=original,
                          commands=driver.data().hex(),
                          wait_refs=terminal, handoff=None if variant == "final_handoff_absent" else copy)
            raise Refusal(exc.disposition, exc.cut, exc.expected, actual) from exc
    finally:
        os.close(fd)


COPY_FAULTS = {"source_chunk_absent", "source_chunk_overlap", "source_chunk_label_shared",
               "source_row_wrong_variant", "expected_case_result_absent"}


def replay_copy_fault(variant, expected, actual, pairs):
    if variant == "expected_case_result_absent":
        missing = ("B1", "denied_fd")
        equal("missing_result", [missing], expected)
        for side in ("original", "copied"):
            counts = {tuple(pair): len(positions) for pair, positions in actual[side]}
            equal("result_count_names", sorted(pairs), sorted(set(counts) | {missing}))
            counts.setdefault(missing, 0)
            equal("result_counts", [int(pair != missing) for pair in sorted(counts)],
                  [counts[pair] for pair in sorted(counts)])
    elif variant == "source_row_wrong_variant":
        check_ref(actual["selected"])
        check_ref(actual["result"])
        equal("cross_variant_target", [["B1","denied_fd"], BASELINE], expected)
        equal("cross_variant_owner", ["B1","denied_proc"], actual["owner"])
        require(actual["selected"]["seq"] < actual["result"]["seq"], "cross_variant_order", actual["result"], actual["selected"])
    elif variant == "source_chunk_label_shared":
        chunk = actual["chunk"]
        equal("copied_original_owner", ["B1","denied_fd"], expected)
        equal("copied_shared_label", [BASELINE, BASELINE], [actual["label"], [chunk["case_id"], chunk["variant"]]])
        equal("copied_ref", actual["ref"], chunk["original_ref"])
        digest(actual["pin"]["sha256"])
        uint(actual["pin"]["bytes"])
    else:
        check_ref(actual["ref"])
        ranges = actual["ranges"]
        if variant == "source_chunk_absent":
            equal("chunk_start", [0,0], [expected[0], ranges[0][0]])
            require(len(ranges) == 1 and 0 < ranges[0][1] < expected[1], "absent_suffix", expected, ranges)
        else:
            equal("overlap_offsets", [0, expected, expected-1, expected-1],
                  [ranges[0][0], ranges[0][1], ranges[1][0], actual["offset"]])
            require(len(ranges) == 2 and ranges[1][1] > expected > 1, "overlap_ranges", expected, ranges)


def replay_handoff(variant, operands):
    state = operands["actual"]
    commands = verified_stream(hexbytes(state["commands"]), "driver")
    equal("handoff_command_tip", state["command_tip"], commands[-1][1])
    equal("handoff_command_hash", state["original"]["sha256"], state["command_tip"]["through_sha256"])
    equal("handoff_wait_roles", ["helper", "holder", "reader", "subject"], [w["role"] for w in state["wait_refs"]])
    try:
        if variant == "final_handoff_absent":
            require(state["handoff"] is None, "withheld_handoff", None, state["handoff"])
            final_custody(None, state["custody_identity"])
        else:
            handoff = state["handoff"]
            raw = hexbytes(handoff["bytes_hex"])
            equal("handoff_copy", [len(raw), sha(raw)], [handoff["length"], handoff["sha256"]])
            rows = verified_stream(raw, "driver_custody")
            index = {canonical(q): r for r,q in commands + rows}
            close_barrier(rows[-1][0], index, commands[-1][0]["actor"], ["driver"])
    except Refusal as exc:
        equal("handoff_replayed_refusal", [exc.disposition, exc.cut, exc.expected, exc.actual],
              ["BLOCKED", operands["cut"], operands["expected"], state["observed"]])
    else:
        raise Refusal("FAIL", "handoff_control_accepted", "BLOCKED", "PASS")


def missing_witness_control(variant):
    if variant == "missing_projection":
        return held_control(variant)
    absent = {"missing_ack": "ack_received", "missing_response": "consume_received",
              "lost_fsync_receipt": "durable"}[variant]
    originals = {role: Synthetic(role) for role in ("reader", "holder")}
    packet = control_packet()
    ref = packet["held"]
    io = synthetic_call("recvmsg", "socket", 15, len(canonical(packet)))
    check = synthetic_call("check", "packet", 17)
    received = dict(packet=dict(hex=canonical(packet).hex(), length=io["rc"], sha256=sha(canonical(packet))),
                    registration_ref=packet["reg"], held_ref=ref, peer_message_ref=ref,
                    io=io, received_ns=16, check_call=check, checked_ns=18, original_check_refs=[])
    durable = dict(original=dict(ref=ref), append_call=synthetic_call("write", "events.jsonl", 4, 1),
                   file_sync=synthetic_call("fsync", "events.jsonl", 6), dir_sync=synthetic_call("fsync", "reader", 8),
                   fsynced_ns=9, readback_call=synthetic_call("pread", "events.jsonl", 10, 1),
                   readback_end_ns=11, read_bytes=1, read_sha256=sha(b"x"))
    required = (("reader", "durable", durable), ("holder", "ack_received", received),
                ("reader", "consume_received", dict(received, consume_ref=ref)))
    for role, kind, payload in required:
        if kind != absent:
            originals[role].append(kind, payload)
    rows = {role: verified_stream(stream.data(), role) if stream.rows else []
            for role, stream in originals.items()}
    try:
        for role, kind, _ in required:
            unique_witness(kind, [(r, q) for r, q in rows[role] if r["kind"] == kind])
    except Refusal as exc:
        raise Refusal(exc.disposition, exc.cut, exc.expected,
                      dict(count=exc.actual, originals={role: stream.data().hex() for role, stream in originals.items()})) from exc


def unique_witness(kind, found):
    if not found:
        raise Refusal("BLOCKED", kind, 1, 0)
    equal(kind + "_count", 1, len(found))
    return found[0]


def scope_control(variant):
    if variant == "chain_component":
        path = [dict(component=name, dev=1, ino=i + 1) for i, name in enumerate(Path(FIXTURE).parts[:-1])]
        observed = [*path[:-1], dict(path[-1], ino=100)]
        return equal("directory_chain", path, observed)
    if variant == "early_permit":
        return transfer_order("permit_before_checkpoint", synthetic_call("fsync", "checkpoint", 8),
                              synthetic_call("write", "gate", 7, 1))
    if variant == "foreign_target":
        enrolled = [16, 17]
        call = synthetic_call("PTRACE_SEIZE", "19", 10)
        return require(int(call["object"]) in enrolled, "foreign_target", enrolled, call)
    op = "claim" if variant == "extra_claim" else "launch"
    calls = [synthetic_call("openat" if op == "claim" else "fork", op, t, i)
             for t, i in ((2, 7), (4, 8))]
    return require(sum(c["rc"] >= 0 for c in calls) == 1, op + "_multiplicity", 1, calls)


def check_open_cwd(root, ent):
    fields = ("dev", "ino", "mode", "uid")
    equal("opened_cwd", [root["root"][k] for k in fields] + [root["root_mnt_id"]],
          [ent["cwd"][k] for k in fields] + [ent["cwd_mnt_id"]])


def check_open_return(opened):
    equal("opened_fd", opened["slot"]["number"], opened["stop"]["rval"])
    equal("open_error", False, opened["stop"]["is_error"])


def check_subject_slots(expected, slots):
    equal("subject_slots", expected, slots)


def check_generation(generation, observed):
    equal("fd_generation", generation, observed["generation_ref"])


def check_exit_order(held, closed, exited):
    require(held["seq"] < closed["seq"] < exited["seq"], "return_exit_order", closed, [held, exited["seq"]])


def task_history_control(variant):
    if variant in ("wrong_cwd", "error_open"):
        stream = Synthetic("reader")
        cwd = dict(dev=1, ino=2, uid=1000, mode=0o40700)
        start = dict(root=cwd, root_mnt_id=3)
        ref = stream.append("open_entry", dict(stop=dict(nr=257), stop_ns=2, task={}, exe={}, site_map={},
                            dirfd=-100, path_literal={}, flags=os.O_NOFOLLOW|os.O_CLOEXEC, mode=0,
                            cwd=dict(cwd, ino=4 if variant == "wrong_cwd" else 2), cwd_mnt_id=3))
        stream.append("open_return", dict(stop=dict(entry_ref=ref, is_error=variant == "error_open",
                      rval=-2 if variant == "error_open" else 0), stop_ns=3, task={}, exe={}, site_map={}, slot=dict(number=0)))
        entry, returned = verified_stream(stream.data(), "reader")
        check_open_cwd(start, entry[0]["data"])
        return check_open_return(returned[0]["data"])
    stream = Synthetic("reader")
    slot = control_packet()["fd"]["slot"]
    open_stop = dict(stop=dict(rval=0, is_error=False), stop_ns=10, task=dict(proc_tid=17),
                     exe=synthetic_birth("subject", 17)["exe_sha256"], site_map={}, slot=slot)
    opened = stream.append("open_return", open_stop)
    if variant == "fd_extra":
        driver = Synthetic("driver")
        slots = [slot, dict(slot, number=1)]
        driver.append("writer_inventory", dict(cut="held_entry", observer=driver.actor, target_role="subject",
                      target_birth=synthetic_birth("subject", 17), barrier_ref=opened, original_ids=[],
                      slot_count=len(slots), slots=slots, list_sha256=sha(canonical(slots)),
                      enum_call=synthetic_call("getdents64", "subject", 20)))
        inv = verified_stream(driver.data(), "driver")[0][0]["data"]
        return check_subject_slots([open_stop["slot"]], inv["slots"])
    if variant in ("fd_reopened", "fd_duplicated"):
        op = "openat" if variant == "fd_reopened" else "dup2"
        replaced = stream.append("native", dict(call=synthetic_call(op, FIXTURE, 20, 0)))
    else:
        replaced = opened
    fd = dict(slot=slot, generation_ref=replaced)
    held = stream.append("held_close", dict(stop=dict(wait_tid=17, nr=3, arg0=0), stop_ns=24,
                         task=open_stop["task"], exe=open_stop["exe"], fd=fd, proc_syscall_nr=3,
                         proc_syscall_arg0=0, registration_ref=genesis("reader")))
    if variant == "early_exit":
        stream.append("exit_entry", dict(stop=dict(nr=231), stop_ns=25, status_arg=0))
        closed = stream.append("close_return", dict(stop=dict(rval=0, is_error=False, entry_ref=held),
                               stop_ns=27, task=open_stop["task"], fd=fd, handle_ref=opened,
                               lookup_call=synthetic_call("stat", "fd/0", 28, -1, 2)))
        rows = verified_stream(stream.data(), "reader")
        return check_exit_order(held, closed, rows[-2][0])
    rows = verified_stream(stream.data(), "reader")
    return check_generation(rows[0][1], rows[-1][0]["data"]["fd"])


def check_count_coverage(rows, name, counter, complete):
    derived = sourced_counts(rows, complete)[name]
    equal("uncovered_count", dict(value=derived["value"], refs=derived["refs"]),
          dict(value=counter["value"], refs=counter["refs"]))


def accounting_control(variant):
    trace = Synthetic("reader")
    tip = trace.append("native", dict(call=synthetic_call("read", "fixture", 2, 3)))
    if variant.startswith("mixed_"):
        rows = []
        checks = [(birth_control, "wrong_ppid"), (partial_control, "missing_suffix")]
        if variant.endswith("b2_then_f2"):
            checks.reverse()
        for compare, injection in checks:
            try:
                compare(injection)
            except Refusal as exc:
                rows.append(dict(disposition=exc.disposition, cut=exc.cut, expected=exc.expected, actual=exc.actual))
        equal("mixed_predicates", sorted(["FAIL", "BLOCKED"]), sorted(r["disposition"] for r in rows))
        outcome = verdict([r["disposition"] for r in rows])
        if outcome != "PASS":
            raise Refusal(outcome, "mixed_observations", "all predicates pass", rows)
    if variant == "mutate_seal":
        return equal("original_seal", tip["through_sha256"], sha(trace.data() + b"x"))
    if variant == "impossible_order":
        return transfer_order("causal_order", synthetic_call("fsync", "receipt", 10),
                              synthetic_call("sendmsg", "response", 9))
    if variant == "unauthorized_continuation":
        subject = synthetic_birth("subject", 17)
        held = trace.append("stop", dict(stop=dict(wait_tid=17, raw_wait_status=0x857f, event_code=0,
                            info_len=80, op=1, arch=0xc000003e, ip=4100, nr=3, arg0=0, site_id="subject_close"),
                            stop_ns=6), subject=subject, begin=6, through=6)
        trace.append("disarm", dict(cause_ref=held, start_ns=10, cleanup_deadline_ns=2_000_000_010),
                     begin=10, through=10)
        call = synthetic_call("PTRACE_SYSCALL", "subject", 12)
        trace.append("resume", dict(purpose="trace_step", request=24, target_tid=17, stop_ref=held,
                     resume_begin_ns=call["begin_ns"], resume_end_ns=call["end_ns"], resume_rc=call["rc"],
                     resume_errno=call["errno"], begin_clock=call["begin_clock"], end_clock=call["end_clock"]),
                     subject=subject, begin=12, through=13)
        return control_observation(lambda: check_release_authority(verified_stream(trace.data(), "reader"), []),
                                   call["op"], "reader", last_good=trace.refs[-2], native_outcomes=[call])
    if variant == "fabricated_cleanup":
        waited = synthetic_call("waitpid", "helper", 10, 0)
        trace.append("reap", dict(role="helper", terminal_ref=tip, wait_owner=trace.actor, waitpid_call=waited, raw_status=0))
        reopened = verified_stream(trace.data(), "reader")[-1][0]["data"]
        return reconcile_reap(dict(si_pid=16, si_code=os.CLD_EXITED, si_status=0), reopened["raw_status"], reopened["waitpid_call"])
    if variant == "false_zero":
        rows = verified_stream(trace.data(), "reader")
        return check_count_coverage({"reader": rows}, "release_resumes", dict(value=0, refs=[]), [])
    if variant == "mutate_count":
        rows = verified_stream(trace.data(), "reader")
        return equal("source_row_count", dict(count=2, tip=tip), dict(count=len(rows), tip=rows[-1][1]))
    pair = ("B1", "denied_fd")
    call = synthetic_call("read", "fdinfo", 10, -1, 13)
    try:
        one_call(call)
    except Refusal as exc:
        actual = dict(path=exc.disposition, cut=exc.cut, counts=dict(calls=1))
    recorded = dict(actual)
    field = variant.removeprefix("false_control_")
    if field == "acceptance":
        recorded["path"] = "PASS"
    elif field == "cut":
        recorded["cut"] = "release"
    else:
        recorded["counts"] = dict(calls=0)
    require(actual == recorded, "replayed_control", dict(pair=pair, replay=actual),
            dict(reported=recorded, counts=actual["counts"], native_outcomes=[call]))


def parked_sample():
    slots = [dict(number=n, cloexec=True, fdinfo_flags=os.O_RDONLY, fdinfo_ino=n+12,
                  fdinfo_mnt_id=3, target_mode=0o40700, target_stat_dev=1, target_stat_ino=n+12)
             for n in range(3)]
    enums = [[n, os.O_RDONLY, 1, n+12, 3, 10, 1, 2, 3] for n in range(3)]
    return dict(domain=DOMAIN, schema_version=1, kind="parked", barrier="writer_open",
                self_inventory=slots, enum_call=dict(enumerators=enums), clock=synthetic_clock(14, 1))


def injected_entrance(chunks):
    import select
    chunks = iter(chunks)

    class Ready:
        def register(self, fd, events):
            self.fd = fd

        def poll(self, milliseconds):
            return [(self.fd, select.POLLIN | select.POLLHUP)]

    return BarrierPipes({"reader": 7}, {}, 1_000_000, poller=Ready(), read=lambda fd, size: next(chunks),
                        now=lambda: 1, capacity=lambda fd: PARKED_FRAME_CAP)


def parked_control(variant):
    import errno
    if variant in ("parked_frame_size", "parked_frame_torn"):
        frame = parked_sample()
        if variant == "parked_frame_size":
            frame["operands"] = {"observed": "x" * PARKED_FRAME_CAP}
            raw = framed(frame)
            chunks = [raw[:PARKED_FRAME_CAP], raw[PARKED_FRAME_CAP:]]
        else:
            chunks = [framed(frame)[:-1], b""]
        return injected_entrance(chunks).receive()
    stream = Synthetic("reader")
    writing = variant == "parked_frame_short_write"
    fields = dict(barrier="helper_gated", errno=None if writing else errno.E2BIG,
                  capacity=PARKED_FRAME_CAP if writing else 5529,
                  encoded_bytes=6100 if writing else 5528, requested_bytes=6100 if writing else 2)
    row = missing_data("complete_parked_frame" if writing else "parked_operands", "helper_gated",
                       None, None, genesis("reader"))
    row.update(operation="write" if writing else "encode_park", source="reader",
               native_rc=4096 if writing else None, unknown_from_ns=1, unknown_through_ns=2,
               known_fields=[dict(field=k, value=v) for k, v in fields.items()])
    stream.append("missing", row, source="reader_control")
    reopened, _ = verified_stream(stream.data(), "reader")[0]
    return principal_refusal(reopened)


def control_operation(pair, names, values, baseline, budget, *, design=None, inner=False):
    cls, variant = pair
    if cls == "B2" and variant in PARKED_VARIANTS:
        return parked_control(variant)
    if cls == "B4":
        return loss_control(variant)
    if variant in ("final_handoff_absent", "final_departure_sample_absent"):
        return final_inventory_control(variant)
    if variant in ("missing_projection", "missing_ack", "missing_response", "lost_fsync_receipt"):
        return missing_witness_control(variant)
    if (variant.startswith(("duplicate_ack.", "replayed_ack.", "release_despite_")) or variant in
            ("second_registration", "second_consume", "second_resume", "reconnect",
             "release_close_returned_error", "response_recv_at_deadline", "final_live_poll_at_deadline")):
        return exchange_control(variant)
    if variant in ("chain_component", "early_permit", "extra_claim", "extra_launch", "foreign_target"):
        return scope_control(variant)
    if variant in ("wrong_cwd", "fd_extra",
                   "fd_reopened", "fd_duplicated", "error_open", "early_exit"):
        return task_history_control(variant)
    if variant in ("mutate_count", "mutate_seal", "impossible_order", "false_zero",
                   "unauthorized_continuation", "fabricated_cleanup", "false_control_acceptance",
                   "false_control_cut", "false_control_count", "mixed_f2_then_b2", "mixed_b2_then_f2"):
        return accounting_control(variant)
    if cls == "B1" and variant.startswith("missing_pin."):
        _, ordinal, side = variant.split(".")
        key = names[int(ordinal)]
        operands = stage_data(*key, values[key])
        operands[side] = None
        operands["comparison"][side] = None
        probe = Synthetic("driver")
        probe.append("stage_pin", operands)
        pin_operands(verified_stream(probe.data(), "driver")[0][0]["data"])
    elif variant in ("exec_fd", "exec_flags", "nonzero_envp", "extra_post_exec_fd"):
        return exec_control(variant)
    elif variant in ("pin_build", "pin_site", "pin_tool", "predecessor_binding", "predecessor_decision"):
        return pin_control(variant, names, values)
    elif variant in ("missing_close_return", "missing_terminal", "missing_reap", "wrong_clock",
                     "wrong_sleep_operand", "latency_below_min", "error_sleep", "error_close", "slot_present",
                     "wrong_exit_arg", "wrong_exit_status", "wrong_terminal_pid", "mismatching_reap"):
        return stop_result_control(variant)
    elif variant in ("premature_readback_receipt", "premature_response"):
        return transfer_control(variant)
    elif variant in ("cleanup_expired", "absent_until_cutoff"):
        return cutoff_control(variant)
    elif variant in ("unreturned_call", "short_append", "torn_consume_marker", "missing_suffix", "source_gap",
                     "proc_running", "truncated_syscall_info"):
        return partial_control(variant)
    elif variant == "gate_writer":
        slot = dict(number=5, target_stat_dev=1, target_stat_ino=2, fdinfo_flags=os.O_WRONLY)
        return check_gate_writers({"holder": {"slots": [slot]}, "helper": {"slots": [dict(slot, number=3)]}},
                                  dict(pipe_dev=1, pipe_ino=2, write_fd=5), True)
    elif variant == "foreign_attach_refused":
        return enrolled_target(19, {16, 17})
    elif cls == "B1" and variant.startswith("missing_"):
        return prerequisite_control(variant)
    elif cls == "F1" and variant in ("fixture_hash", "fixture_length", "regular_identity", "mode",
                                     "nlink", "substitute_inode", "substitute_link"):
        return file_control(variant)
    elif cls == "F1" and variant.startswith("dir_mode_"):
        measured = int(variant.split("_")[-1], 8)
        return equal("directory_mode", 0o700, measured)
    elif variant in ("release_check_syscall", "release_check_fd"):
        return release_control(variant)
    elif variant in ("packet_length", "packet_bytes", "swap_challenge", "swap_nonce", "swap_ref",
                     "mutate_packet"):
        return packet_control(variant)
    elif cls == "F1" and variant.startswith("writer_slot."):
        return writer_control(variant)
    elif (cls == "F2"
          or cls == "B2" and variant in ("missing_creator_event", "missing_newborn_stop", "missing_clone_return")):
        return birth_control(variant)
    elif variant in ("mutate_row", "mutate_schema", "mutate_predecessor", "mutate_prefix", "mutate_seq",
                     "mutate_source_identity", "mutate_cursor_binding", "torn_final_row"):
        return integrity_control(variant)
    elif cls == "F5" and variant.partition(".")[0] in ("shutdown", "slots", "components", "argv",
                                                      "packet_bytes", "row_bytes"):
        return bound_control(variant)
    elif variant == "monotonic_regression":
        return origin_clocks([({"clock": synthetic_clock(t, seq)}, None) for t, seq in ((10, 1), (9, 2))])
    elif cls == "B3" and variant.startswith("expire."):
        _, limiting, action, offset = variant.split(".")
        arm, start = (10, 0) if limiting == "arm" else (9_000_000_000, 0)
        deadline = checked_deadline(arm, start)
        now = deadline + int(offset == "plus1")
        calls = [dict(synthetic_call("clock_gettime", "CLOCK_MONOTONIC", now - 1), cut="pre_issue")]
        return observed_handoff(lambda: deadline_from_calls(calls[-1]["end_ns"], arm, start, action, calls),
                                lambda: calls.append(dict(synthetic_call(action, "subject", now), cut=action)))
    elif cls == "F5" and variant.startswith(("bracket.", "distance.")):
        kind, which = variant.split(".")
        c = synthetic_clock(100, 2)
        if kind == "bracket":
            c["m1"] += 5_000_000 + int(which == "over")
            check_clock(c)
        else:
            c["b"] += 10_000_000 + int(which == "over")
            clock_distance(synthetic_clock(10, 1), c)
        return (evaluate_bound("clock_bracket", dict(sample=c)) if kind == "bracket" else
                evaluate_bound("clock_distance", dict(first=synthetic_clock(10, 1), second=c)))
    elif cls == "F5" and variant == "arithmetic_overflow":
        checked_deadline(U64_MAX, 0)
    elif cls == "F5" and variant == "release_minus1":
        arm, start = 100, 0
        return evaluate_bound("release", dict(arm_ns=arm, run_start_ns=start,
                              call=synthetic_call("PTRACE_SYSCALL", "subject", checked_deadline(arm, start)-2)))
    elif cls == "F5" and variant.startswith("journal_bytes."):
        if variant.endswith(".over"):
            raise Refusal("FAIL", budget["refusal_cut"], STREAM_MAX, budget)
        return evaluate_bound("journal_bytes", dict(tip=budget["at_max"]))
    elif variant in {"denied_proc", "denied_fd", "denied_mapping", "seize_eperm",
                     "unsupported_syscall_info", "unsupported_peer_option",
                     "failed_pidfd", "failed_open", "failed_poll", "failed_fsync",
                     "failed_readback", "failed_wait"}:
        import errno
        op, obj, error = {
            "denied_proc": ("read", "status", errno.EACCES),
            "denied_fd": ("read", "fdinfo", errno.EACCES),
            "denied_mapping": ("read", "maps", errno.EACCES),
            "seize_eperm": ("PTRACE_SEIZE", "helper", errno.EPERM),
            "unsupported_syscall_info": ("PTRACE_GET_SYSCALL_INFO", "subject", errno.EIO),
            "unsupported_peer_option": ("getsockopt", "SO_PEERCRED", errno.ENOPROTOOPT),
            "failed_pidfd": ("pidfd_open", "helper", errno.EMFILE),
            "failed_open": ("openat", FIXTURE, errno.EACCES),
            "failed_poll": ("poll", "holder", errno.EINTR),
            "failed_fsync": ("fsync", "reader", errno.EIO),
            "failed_readback": ("pread", "reader", errno.EIO),
            "failed_wait": ("waitid", "helper", errno.ECHILD),
        }[variant]
        one_call(synthetic_call(op, obj, 1, -1, error), op)
    elif cls == "F4" and variant.partition(".")[0] in {
            "socket_peer", "message_cred", "both_wrong_gid", "truncation_flag", "rights", "extra_ancillary"}:
        return peer_control(variant)
    elif variant in {"wrong_path_pointer", "alternate_path", "wrong_file_offset", "wrong_backing_map",
                     "wrong_literal_bytes", "writable_alias", "aliases.over", "aliases.at_max"}:
        return literal_control(variant)
    elif variant in COPY_FAULTS:
        fault = "absent_pair" if variant == "expected_case_result_absent" else variant
        fixture = structural_copy_sample if inner else synthetic_r9_input
        return journal_r9(fixture(design if design is not None else (JOURNAL / "design.txt").read_bytes(), names, fault))
    elif variant.startswith(("ack_receipt.", "ack_check.", "durability.", "successful_release.")):
        action, offset = variant.split(".")
        end = checked_deadline(100, 0) + int(offset == "plus1")
        call = synthetic_call(action, "subject", end - 1)
        one_call(call)
        return deadline_from_calls(call["end_ns"], 100, 0, action, [call])
    elif cls == "F4" and variant.startswith("original_"):
        return original_control(variant)
    elif cls == "F3" and variant in {"reader_proc_pair", "holder_proc_pair", "stop_arg", "stop_syscall",
                                      "wrong_generation", "held_dev", "held_ino", "held_mount", "held_flags"}:
        return held_control(variant)
    else:
        raise NotImplementedError(variant)


def observed_effects(pair, row):
    cls, variant = pair
    if row["kind"] == "stage_pin":
        return admission_effect(row["data"]["admission"], specified_cut(pair)), {}, []
    fields = {item["field"]: item["value"] for item in row["data"]["known_fields"]}
    equal("retained_specified_cut", specified_cut(pair), fields["specified_cut"])
    actions = fields["gate_calls"]
    gate = admission_effect(actions, row["data"]["cut"])
    source = Synthetic("driver")
    refused = row["data"]
    problem = Refusal("FAIL" if row["kind"] == "violation" else "BLOCKED", refused["cut"],
                      refused["expected"], refused["actual"])
    trigger = actions[0]["start_ns"]
    cause = source.append(row["kind"], driver_refusal_data(problem, genesis("driver"), trigger, trigger))
    equal("disarm_at_observation", cause["proof"], actions[0]["cause_proof"])
    state = row["data"]["actual"]
    details = state if isinstance(state, dict) else {}
    counts = {}
    native = details.get("native_outcomes", [])
    if details.keys() == CALL:
        native = [details]
    if cls == "B3" and variant.startswith("expire."):
        calls = details["calls"]
        equal("pending_clock", details["now"], calls[0]["end_ns"])
        counts = dict(issued=sum(call["cut"] == row["data"]["cut"] for call in calls))
        equal("issue_state", bool(counts["issued"]), details["issued"])
        native = calls
    elif variant in ("release_check_syscall", "release_check_fd"):
        reader = verified_stream(hexbytes(details["reader_original"]), "reader")
        counts = dict(release_calls=sum(r["kind"] == "resume" and r["data"]["purpose"] == "release_close"
                                        for r,_ in reader))
    elif variant in RELEASE_EFFECTS:
        counts = replay_release_effect(variant, details)
    elif variant.startswith(("duplicate_ack.", "replayed_ack.")):
        rows = verified_stream(hexbytes(details["holder_original"]), "holder")
        marker, = [q for r, q in rows if r["kind"] == "consumed"]
        receipt, = [r["data"] for r, q in rows if r["kind"] == "consume_durable"]
        equal("reopened_first_consume", marker, receipt["original"]["ref"])
        equal("reopened_marker_bytes", marker["through_sha256"], receipt["read_sha256"])
        counts = dict(consumed=1, successful_reuses=sum(r["kind"] == "consumed" for r,_ in rows[marker["seq"]:]))
    elif cls == "B4":
        rows = details["rows"]
        counts = release_history(rows, 0)["counts"]
        native = [v for r in rows for k,v in r["data"].items() if k == "call" or k.endswith("_call")]
        disarm = need(next((r for r in rows if r["kind"] == "disarm"), None), "loss_disarm", variant)
        polls = [r["data"]["call"] for r in rows if r["kind"] == "native" and r["data"]["call"]["cut"] == "loss_detection"]
        live = {call["object"]: call["rc"] == 0 for call in polls}
        waiter = next(role for role in ("reader", "holder", "driver") if live[role])
        equal("loss_wait_owner", waiter, disarm["writer"])
        cutoff = disarm["data"]["cleanup_deadline_ns"]
        equal("loss_cleanup_bound", disarm["data"]["start_ns"] + 2_000_000_000, cutoff)
        for i, r in enumerate(rows):
            if r["kind"] in ("terminal", "reap", "kill"):
                equal("loss_action_owner", waiter, r["writer"])
                call = next(v for k,v in r["data"].items() if k == "call" or k.endswith("_call"))
                require(call["end_ns"] <= cutoff, "loss_action_bound", cutoff, call)
            if r["kind"] == "kill":
                require(any(o["kind"] == "handle" and o["data"]["role"] == r["data"]["role"] for o in rows[:i]),
                        "loss_signal_handle", r["data"]["role"], rows[:i])
        for terminal in (r["data"] for r in rows if r["kind"] == "terminal"):
            reap, = [r["data"] for r in rows if r["kind"] == "reap" and r["data"]["role"] == terminal["role"]]
            equal("control_reap", terminal["si_pid"], reap["waitpid_call"]["rc"])
            equal("control_status", terminal["si_status"], os.WTERMSIG(reap["raw_status"])
                  if os.WIFSIGNALED(reap["raw_status"]) else os.WEXITSTATUS(reap["raw_status"]))
    elif variant.startswith("false_control_"):
        counts = dict(calls=len(native))
    return gate, counts, native


def required_counts(pair):
    cls, variant = pair
    expected_counts = {}
    if cls == "B3" and variant.startswith("expire."):
        expected_counts = dict(issued=0)
    elif variant in ("release_check_syscall", "release_check_fd"):
        expected_counts = dict(release_calls=0)
    elif variant.startswith(("duplicate_ack.", "replayed_ack.")):
        expected_counts = dict(consumed=1, successful_reuses=0)
    elif variant.startswith("false_control_"):
        expected_counts = dict(calls=1)
    elif cls == "B4":
        expected_counts = loss_expected_counts(variant)
    elif variant in ("release_close_returned_error", "response_recv_at_deadline", "final_live_poll_at_deadline"):
        expected_counts = dict(consumed=1, release_calls=int(variant == "release_close_returned_error"),
                               release_resumes=0)
        if variant == "release_close_returned_error":
            expected_counts.update(helper_terminal=1, helper_reaped=1, subject_terminal=1, subject_reaped=1)
    return expected_counts


def observed_handoff(observe, issue):
    observation = observe()
    issue()
    return observation


def publish_before_eof(publish, close):
    publish()
    close()


def supervised_trial(operation, refuse):
    try:
        return operation()
    except (Refusal, OSError, ValueError, KeyError, IndexError, TypeError, KeyboardInterrupt) as exc:
        problem = exc if isinstance(exc, Refusal) else Refusal("BLOCKED", "driver_native", "returned operation",
                                                              failure_operands("driver_native", exc))
        refuse(problem)
        raise problem


class OfflineReleaseChannel:
    """Deterministic driver writer with read-only access to the published disarm."""
    def __init__(self, journal):
        self.journal = journal
        self.history = []

    def release(self):
        self.history.append(dict(op="release", rc=1))

    def close(self):
        records = verified_stream(self.journal.data(), "driver")
        row, _ = records[-1]
        equal("published_disarm", ["disarm", records[-2][1]], [row["kind"], row["data"]["cause_ref"]])
        self.history.append(dict(op=row["kind"], cut=records[-2][0]["data"]["predicate"],
                                 cause_proof=records[-2][1]["proof"], start_ns=row["data"]["start_ns"],
                                 cleanup_deadline_ns=row["data"]["cleanup_deadline_ns"],
                                 supervision_origin=row["data"]["supervision_origin"],
                                 supervision_deadline_ns=row["data"]["supervision_deadline_ns"]))
        self.history.append(dict(op="close_release_writer", rc=0))


def control_handoff(observe, channel):
    def refuse(problem):
        journal = channel.journal
        trigger = 10
        cause = journal.append("violation" if problem.disposition == "FAIL" else "missing",
                               driver_refusal_data(problem, genesis("driver"), trigger, trigger))
        takeover = Takeover(None, None, journal, trigger, cause, 10_000_000_000, bootstrap=True)
        takeover.acquire("entry", before_observe=channel.close, observe=lambda: None)
    return supervised_trial(lambda: observed_handoff(observe, channel.release), refuse)


def admission_effect(history, cut):
    if history == [dict(op="release", rc=1)]:
        return "continue"
    equal("refusal_at_decision", cut, history[0]["cut"])
    data = history[0]
    digest(data["cause_proof"])
    cleanup_cutoff(data["start_ns"], [dict(writer="driver", kind="disarm", data=data)])
    equal("post_refusal_transport", ["disarm", "close_release_writer"], [call["op"] for call in history])
    equal("release_writer_close", 0, history[-1]["rc"])
    return "disarm"


def emit_control_cases(source, pins, pairs, design, *, inner=False):
    names = list(pins)

    values = {k: synthetic_pin(k, v) for k, v in pins.items()}
    base = {key: source.append("stage_pin", stage_data(*key, values[key]), BASELINE) for key in names}
    pin_names(sorted(pins), list(base))
    extra = {}
    if inner:
        for v in ("denied_proc", "denied_fd"):
            extra[v] = source.append("native", dict(call=synthetic_call("read", "fdinfo", 1, -1, 13)), ("B1", v))
    budget = capacity_control()
    failed = 0
    reopened_chain = Chain("controls", controls=True)
    for pair in pairs:
        cls, variant = pair
        expected = expected_path(pair)
        baseline = base[names[0]]
        if variant.startswith("missing_pin."):
            baseline = base[names[int(variant.split(".")[1])]]
        cut = "compare"
        injected = variant
        operation = "compare"
        channel = OfflineReleaseChannel(Synthetic("driver"))
        try:
            actual_operand = control_handoff(lambda: control_operation(pair, names, values, baseline, budget,
                                                                       design=design, inner=inner), channel)
            actual, expected_operand = "PASS", actual_operand
            cut = boundary_cut(actual_operand)
        except Refusal as exc:
            actual, cut, expected_operand, actual_operand = exc.disposition, exc.cut, exc.expected, exc.actual
            if variant.startswith("missing_pin."):
                _, ordinal, side = variant.split(".")
                key = names[int(ordinal)]
                injected = {"stage": key[0], "item": key[1], "side": side,
                            "present": values[key], "absent": None}
        except NotImplementedError:
            actual, cut, expected_operand, actual_operand = "NOT-RUN", "control_adapter", variant, None
            operation = "unavailable"
        evidence = missing_data(variant, cut, expected_operand, actual_operand, baseline, cls)
        evidence["operation"] = operation
        evidence["known_fields"] = [{"field": "injected_value", "value": injected},
                                    {"field": "specified_cut", "value": specified_cut(pair)}]
        if isinstance(actual_operand, dict) and {"comparison", "source", "operation"} <= actual_operand.keys():
            evidence.update(operation=actual_operand["operation"], source=actual_operand["source"])
            for field in ("stage", "missing", "last_begin", "last_good", "cutoff"):
                if field in actual_operand:
                    evidence["known_fields"].append(dict(field=field, value=actual_operand[field]))
            comparison = actual_operand["comparison"]
            if isinstance(comparison, dict) and "errno" in comparison:
                evidence.update(native_rc=-1 if cut == "open_read" else comparison.get("rc"), errno=comparison["errno"])
            elif actual_operand.get("native_outcomes"):
                call = actual_operand["native_outcomes"][-1]
                evidence.update(native_rc=call["rc"], errno=call["errno"])
        if actual in ("BLOCKED", "FAIL"):
            evidence["known_fields"].append({"field": "gate_calls", "value": channel.history})
        if actual == "PASS":
            pin = stage_data("controls", variant, actual_operand)
            pin["expected"] = bound_specification(pair, actual_operand["operands"])
            pin.update(expected_source="design_v7", actual_source=actual_operand["source"])
            pin["comparison"].update(predicate=actual_operand["comparison"], source=actual_operand["source"], expected=pin["expected"])
            pin["admission"] = channel.history
            ref = source.append("stage_pin", pin, pair)
        else:
            kind = "violation" if actual == "FAIL" else "missing"
            ref = source.append(kind, evidence, pair)
        for saved in source.rows[reopened_chain.seq:ref["seq"]]:
            observed, reopened_ref = reopened_chain.accept(bytes.fromhex(saved) if isinstance(saved, str) else saved)
        equal("control_observation_reopen", ref, reopened_ref)
        expected_gate = "continue" if expected == "PASS" else "disarm"
        actual_gate, counts, native = observed_effects(pair, observed)
        unknowns = sorted(k for k, value in counts.items() if value is None)
        expected_counts = required_counts(pair)
        expected_unknowns = sorted(k for k, value in expected_counts.items() if value is None)
        result = case_data(pair, variant, injected, cut, expected, actual,
                           [baseline, extra[variant], ref] if variant in extra else [baseline, ref], native,
                           expected_counts, counts, expected_unknowns, unknowns, expected_gate, actual_gate,
                           ref, reopened_ref)
        if cut != specified_cut(pair):
            result["case_rc"] = 1
        source.append("case_result", result, pair)
        failed += result["case_rc"] != 0
    return failed


def controls(dfd):
    mount_observations = {}
    design, manifest, _ = checked_manifest(dfd, mount_observations)
    print(canonical({"stage": "controls", "file_observations": mount_observations}).decode(), flush=True)
    pins, pairs = frozen_inventory(design, manifest)
    source = ControlOriginal()
    names = list(pins)
    failed = emit_control_cases(source, pins, pairs, design)
    raw = canonical(source.rows)
    require(len(raw) <= STREAM_MAX, "controls_file_limit", STREAM_MAX, len(raw))
    try:
        cfd = private_dir(dfd, "controls", create=True)
    except FileExistsError:
        cfd = private_dir(dfd, "controls")
    try:
        import tempfile
        # Publish the complete replacement with one rename, keeping the old
        # original readable until the replacement has been synced.
        with tempfile.TemporaryDirectory(dir=JOURNAL / "build") as scratch:
            stage = os.open(scratch, DIRECTORY)
            try:
                exclusive_leaf(stage, "results.json", raw)
                os.replace("results.json", "results.json", src_dir_fd=stage, dst_dir_fd=cfd)
                os.fsync(cfd)
            finally:
                os.close(stage)
    finally:
        os.close(cfd)
    print(canonical(dict(stage="controls", pin_names=len(names), pairs=len(pairs),
                         failed=failed, bytes=len(raw), sha256=sha(raw))).decode())
    return 2 if failed else 0


def custody_slot(fd):
    import fcntl
    os.set_inheritable(fd, False)
    st = os.fstat(fd)
    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 0, "anonymous_custody",
            "anonymous regular file", file_stat(st))
    equal("empty_custody", 0, st.st_size)
    equal("unsealed_custody", 0, fcntl.fcntl(fd, fcntl.F_GET_SEALS))
    return [st.st_dev, st.st_ino, fd_mount(fd)]


def seal_custody(fd, origin):
    import fcntl
    require(0 < len(origin) <= STREAM_MAX, "handoff_length", STREAM_MAX, len(origin))
    verified_stream(origin, "driver_custody")
    cursor = 0
    while cursor < len(origin):
        count = os.pwrite(fd, origin[cursor:cursor + CHUNK_MAX], cursor)
        if not count:
            raise Refusal("BLOCKED", "custody_pwrite", len(origin), cursor)
        cursor += count
    flags = fcntl.F_SEAL_WRITE | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_GROW | fcntl.F_SEAL_SEAL
    fcntl.fcntl(fd, fcntl.F_ADD_SEALS, flags)
    equal("custody_seals", flags, fcntl.fcntl(fd, fcntl.F_GET_SEALS))


# Successive global cuts. A retained park is read once, when first entered.
HOLDER = "holder"
READER = "reader"
BARRIER_CUTS = (
    ("pre_reader_create", None, (HOLDER,)),
    ("reader_spawned", "pre_helper_create", (HOLDER,)),
    ("writer_open", "pre_helper_create", (READER,)),
    ("writer_open", "writer_open", (READER,)),
    ("writer_open", "helper_gated", (HOLDER,)),
    ("awaiting_checkpoint", "helper_gated", (READER,)),
    ("awaiting_checkpoint", "helper_stopped", (HOLDER,)),
    ("pre_gate_permit", "helper_stopped", (HOLDER,)),
    ("awaiting_ack", "helper_stopped", (READER,)),
    ("awaiting_ack", "helper_pre_clone", (READER,)),
    ("awaiting_ack", "child_initial_stop", (READER,)),
    ("awaiting_ack", "child_pre_exec", (READER,)),
    ("awaiting_ack", "child_post_exec", (HOLDER,)),
    ("ack_listening", "child_post_exec", (HOLDER, READER)),
    ("held_entry", "held_entry", (HOLDER, READER)),
    ("pre_release", "pre_release", (READER,)),
    ("pre_release", "pre_close", (READER,)),
    ("pre_release", "writer_close", (READER,)),
    ("pre_release", None, (HOLDER,)),
    ("pre_close", None, (HOLDER,)),
    ("writer_close", None, (HOLDER,)),
)


def custody_table():
    """Freeze the live roles and writable originals across successive driver censuses."""
    driver = ["driver"]
    principals = driver + ["holder", "reader"]
    grown = principals + ["helper"]
    all_roles = grown + ["subject"]
    def cut(name, live, writers):
        return dict(cut=name, live=sorted(live), writers=sorted(writers))
    stages = [cut("pre_close", driver, driver), cut("post_close", driver, []),
              cut("pre_reader_create", driver + ["holder"], []), cut("writer_reopen", driver + ["holder"], driver),
              cut("pre_helper_create", principals, driver), cut("writer_open", principals, driver + ["holder"]),
              cut("writer_open", grown, principals)]
    for name in ("helper_gated", "awaiting_checkpoint", "helper_stopped", "pre_gate_permit", "awaiting_ack",
                 "helper_pre_clone"):
        stages.append(cut(name, grown, principals))
    stages.append(cut("child_initial_stop", all_roles, principals))
    for name in ("child_pre_exec", "child_post_exec", "ack_listening", "held_entry", "pre_release"):
        stages.append(cut(name, principals + ["subject"], principals))
    stages.extend((cut("pre_close", principals, principals), cut("post_close", principals, driver + ["holder"]),
                   cut("pre_close", driver + ["holder"], driver + ["holder"]),
                   cut("post_close", driver + ["holder"], driver), cut("pre_close", driver, driver)))
    for stage in stages:
        name, live = stage["cut"], stage["live"]
        before = name in ("pre_reader_create", "writer_reopen", "pre_helper_create", "writer_open",
                          "helper_gated", "awaiting_checkpoint", "helper_stopped", "pre_gate_permit")
        reader = None
        if name in ("pre_reader_create", "writer_reopen"):
            reader = "holder"
        elif name == "pre_helper_create" or name == "writer_open" and "helper" not in live:
            reader = "reader"
        elif "helper" in live and name not in ("helper_pre_clone", "child_initial_stop"):
            reader = "helper"
        stage.update(custody_fd=9, gate_reader=reader, gate_writer="holder" if before else None)
    return stages


def enumerated_residual(slots, enumerators):
    import stat
    equal("enumerator_count", 3, len(enumerators))
    numbers = [s["number"] for s in slots]
    equal("sorted_unique_slots", sorted(set(numbers)), numbers)
    selected = set()
    for entry in enumerators:
        equal("enumerator_fields", 9, len(entry))
        number, access, dev, ino, mount, begin, opened, closing, closed = map(uint, entry)
        require(number in numbers and number not in selected, "enumerator_membership", numbers, entry)
        slot = slots[numbers.index(number)]
        equal("enumerator_directory", [os.O_RDONLY, access, dev, ino, mount, stat.S_IFDIR],
              [access, slot["fdinfo_flags"] & os.O_ACCMODE, slot["target_stat_dev"],
               slot["target_stat_ino"], slot["fdinfo_mnt_id"], stat.S_IFMT(slot["target_mode"])])
        require(opened <= closing <= closed, "enumerator_order", "open then close", entry)
        uint(begin + closed)
        selected.add(number)
    return [s for s in slots if s["number"] not in selected]


def read_parked(raw):
    row = decode_row(raw)
    equal("parked_domain", DOMAIN, row["domain"])
    equal("parked_schema", 1, row["schema_version"])
    if row["kind"] == "violation":
        keys(row, {"domain", "schema_version", "kind", "data"}, "bootstrap_frame")
        keys(row["data"], set(PAYLOADS["violation"].split()), "bootstrap_violation_fields")
        require(row["data"]["last_good"] is None, "bootstrap_prefix", None, row["data"]["last_good"])
        return row
    fields = {"domain", "kind", "clock", "barrier", "self_inventory", "enum_call", "schema_version"}
    if "operands" in row:
        fields.add("operands")
    if row["barrier"] == "writer_close":
        fields.update(("close_call", "original"))
    keys(row, fields, "parked_fields")
    equal("parked_kind", "parked", row["kind"])
    keys(row["enum_call"], {"enumerators"}, "parked_enum_call")
    enumerated_residual(row["self_inventory"], row["enum_call"]["enumerators"])
    check_clock(row["clock"])
    if row["barrier"] == "pre_close":
        check_ref(need(row.get("operands", {}).get("pre_inventory_ref"), "pre_inventory_ref", "Ref"))
    if row["barrier"] == "writer_close":
        one_call(row["close_call"], "close")
        equal("writer_close_rc", 0, row["close_call"]["rc"])
        check_ref(row["original"]["ref"])
    return row


def entrance_capacity(fd):
    import fcntl
    return fcntl.fcntl(fd, fcntl.F_GETPIPE_SZ)


class EntranceFrame:
    def __init__(self, role):
        self.role = role
        self.prefix = bytearray()
        self.digest = hashlib.sha256()
        self.count = 0

    def evidence(self, complete):
        return dict(role=self.role, buffered_bytes=self.count, capacity=PARKED_FRAME_CAP,
                    complete=complete, over_capacity=self.count > PARKED_FRAME_CAP,
                    prefix_sha256=self.digest.hexdigest())

    def consume(self, chunk):
        lf = chunk.find(b"\n")
        part = chunk if lf < 0 else chunk[:lf+1]
        self.count += len(part)
        self.digest.update(part)
        self.prefix.extend(part[:PARKED_FRAME_CAP - len(self.prefix)])
        if lf < 0:
            return None, b""
        if self.count > PARKED_FRAME_CAP:
            raise Refusal("BLOCKED", "parked_frame_size", PARKED_FRAME_CAP, self.evidence(True))
        return read_parked(bytes(self.prefix)), chunk[lf+1:]


class BarrierPipes:
    """Driver ends of BR_OUT and BR_IN. LF delimits each entrance on its own stream."""

    def __init__(self, outputs, inputs, deadline, *, poller=None, now=None, read=os.read, capacity=entrance_capacity):
        import select
        import time
        self.poll = select.poll() if poller is None else poller
        self.now = time.monotonic_ns if now is None else now
        self.read = read
        self.roles = {fd: role for role, fd in outputs.items()}
        self.frames = {fd: EntranceFrame(role) for fd, role in self.roles.items()}
        self.trailing = {}
        for fd, role in self.roles.items():
            size = capacity(fd)
            if size < PARKED_FRAME_CAP:
                raise Refusal("BLOCKED", "parked_frame_capacity", PARKED_FRAME_CAP,
                              dict(role=role, capacity=size, required=PARKED_FRAME_CAP))
            self.poll.register(fd, select.POLLIN)
        self.inputs = inputs
        self.deadline = deadline
        self.arm_observer = None

    def remaining(self):
        now = self.now()
        if now >= self.deadline:
            partial = [frame.evidence(False) for frame in self.frames.values() if frame.count]
            raise Refusal("BLOCKED", "barrier_deadline", self.deadline,
                          dict(now=now, partial=partial) if partial else now)
        return self.deadline - now

    def receive(self):
        import select
        while True:
            if self.arm_observer:
                limit = self.arm_observer()
                if limit is not None:
                    self.deadline = limit
                    self.arm_observer = None
            ms = (self.remaining() + 999_999) // 1_000_000
            if self.trailing:
                fd = next(iter(self.trailing))
                chunk = self.trailing.pop(fd)
            else:
                ready = self.poll.poll(min(ms, 10) if self.arm_observer else ms)
                self.remaining()
                if not ready:
                    continue
                fd, event = ready[0]
                role = self.roles[fd]
                state = self.frames[fd]
                if not event & select.POLLIN:
                    actual = dict(event=event, **state.evidence(False)) if state.count else event
                    raise Refusal("BLOCKED", "barrier_peer_loss", role, actual)
                try:
                    chunk = self.read(fd, PARKED_FRAME_CAP)
                except BrokenPipeError as exc:
                    if not state.count:
                        raise
                    raise Refusal("BLOCKED", "parked_frame_torn", "LF",
                                  dict(errno=exc.errno, **state.evidence(False))) from exc
                if not chunk:
                    if state.count:
                        raise Refusal("BLOCKED", "parked_frame_torn", "LF", state.evidence(False))
                    raise Refusal("BLOCKED", "barrier_eof", role, 0)
            role = self.roles[fd]
            frame, tail = self.frames[fd].consume(chunk)
            if frame is None:
                continue
            if tail:
                self.trailing[fd] = tail
            self.frames[fd] = EntranceFrame(role)
            self.remaining()
            if frame["kind"] == "violation":
                raise Refusal("FAIL", "pre_writer_violation", frame["data"]["expected"], dict(role=role, frame=frame))
            return role, frame

    def release(self, role):
        self.remaining()
        equal("barrier_release_length", 1, os.write(self.inputs[role], b"\x01"))

    def retire(self, role):
        self.poll.unregister(next(fd for fd, owner in self.roles.items() if owner == role))


def service_barriers(pipes, observe, wait_exit, end_ack_wait=None):
    parked = {}
    for holder, reader, releases in BARRIER_CUTS:
        required = {role: name for role, name in ((HOLDER, holder), (READER, reader)) if name}
        while parked.keys() != required.keys():
            role, frame = pipes.receive()
            require(role in required and role not in parked, "unexpected_entrance",
                    required, [role, frame["barrier"]])
            equal("barrier_name", required[role], frame["barrier"])
            parked[role] = frame
        def issue():
            for role in releases:
                # A double handoff has no intervening read, poll for a new frame, or observation.
                pipes.release(role)
                if end_ack_wait and role == READER and reader == "pre_release":
                    end_ack_wait()
                if parked.pop(role)["barrier"] == "writer_close":
                    pipes.retire(role)
                    wait_exit(role)
        observed_handoff(lambda: observe(parked), issue)


def inventory_slots(directory):
    """Read the open fd directory using getdents64 without duplicating it for readdir."""
    import ctypes
    import struct
    libc = ctypes.CDLL(None, use_errno=True)
    getdents = libc.getdents64
    getdents.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_size_t)
    getdents.restype = ctypes.c_ssize_t
    buf = ctypes.create_string_buffer(1024)
    numbers = []
    while True:
        count = getdents(directory, buf, len(buf))
        if count < 0:
            raise OSError(ctypes.get_errno(), "getdents64")
        if not count:
            return sorted(numbers), count
        batch = buf.raw[:count]
        offset = 0
        while offset < count:
            require(count - offset >= 20, "dirent_header", 20, count - offset)
            length = struct.unpack_from("=H", batch, offset + 16)[0]
            require(20 <= length <= count - offset, "dirent_length", count - offset, length)
            entry = batch[offset + 19:offset + length]
            name, nul, _ = entry.partition(b"\0")
            require(bool(nul), "dirent_terminator", 0, entry.hex())
            offset += length
            if name in (b".", b".."):
                continue
            require(name.isdigit(), "fd_number", "decimal", name.hex())
            number = uint(int(name))
            require(number not in numbers, "duplicate_slot", "unique", number)
            numbers.append(number)
            require(len(numbers) <= 16, "slots", 16, len(numbers))


def census(role, enrolled, begin_clock, next_clock):
    """Observe a registered live target, including the enumerator during a self scan."""
    import fcntl
    check_birth(enrolled)
    pid = enrolled["pid"]
    equal("inventory_birth_before", enrolled, birth(pid))
    directory = os.open(f"/proc/{pid}/fd", DIRECTORY)
    try:
        numbers, terminal_rc = inventory_slots(directory)
        slots = []
        for number in numbers:
            st = os.stat(str(number), dir_fd=directory)
            fields = {}
            # Only these three public descriptor projections appear in evidence.
            with open(f"/proc/{pid}/fdinfo/{number}", "rb") as info:
                for line in info:
                    key, _, value = line.partition(b":")
                    if key in (b"ino", b"flags", b"mnt_id"):
                        fields[key] = uint(int(value, 8 if key == b"flags" else 10))
            flags = need(fields.get(b"flags"), "fdinfo_flags", number)
            cloexec = bool(flags & os.O_CLOEXEC)
            if pid == os.getpid():
                equal("self_cloexec", cloexec, bool(fcntl.fcntl(number, fcntl.F_GETFD) & fcntl.FD_CLOEXEC))
            slots.append(dict(number=number, target_stat_dev=st.st_dev, target_stat_ino=st.st_ino,
                              target_mode=st.st_mode, fdinfo_flags=flags, cloexec=cloexec,
                              fdinfo_mnt_id=need(fields.get(b"mnt_id"), "fdinfo_mnt_id", number),
                              fdinfo_ino=need(fields.get(b"ino"), "fdinfo_ino", number)))
    finally:
        os.close(directory)
    equal("inventory_birth_after", enrolled, birth(pid))
    end = next_clock()
    call = dict(op="getdents64", object=role, cut="writer_inventory",
                begin_ns=begin_clock["m1"], end_ns=end["m0"], begin_clock=begin_clock,
                end_clock=end, rc=terminal_rc, errno=None)
    return dict(target_role=role, target_birth=enrolled, slots=slots, slot_count=len(slots),
                list_sha256=sha(canonical(slots)), enum_call=call)


def writable_slots(inventories, original):
    matches = []
    for inventory in inventories:
        slots = inventory["slots"]
        equal("inventory_count", len(slots), inventory["slot_count"])
        equal("inventory_hash", sha(canonical(slots)), inventory["list_sha256"])
        numbers = [s["number"] for s in slots]
        equal("inventory_slot_order", sorted(set(numbers)), numbers)
        require(len(slots) <= 16, "slots", 16, len(slots))
        for slot in slots:
            if (slot["target_stat_dev"], slot["target_stat_ino"], slot["fdinfo_mnt_id"]) == (
                    original["dev"], original["ino"], original["mnt_id"]):
                if slot["fdinfo_flags"] & os.O_ACCMODE in (os.O_WRONLY, os.O_RDWR):
                    matches.append([inventory["target_role"], slot])
    return matches


def check_original_slots(inventories, original, owner_role=None, owner_number=None):
    matches = writable_slots(inventories, original)
    expected = [] if owner_role is None else [[owner_role, owner_number]]
    actual = [[role, slot["number"]] for role, slot in matches]
    require(actual == expected, "original_writers", expected, matches)
    return matches


def fixture_directories(manifest):
    parts = Path(FIXTURE).parts
    fd = os.open(ROOT, DIRECTORY)
    chain = []
    try:
        for component in (None, *parts[:-1]):
            if component:
                child = os.open(component, DIRECTORY, dir_fd=fd)
                os.close(fd)
                fd = child
            st = os.fstat(fd)
            equal("fixture_directory_uid", 1000, st.st_uid)
            equal("fixture_directory_write", 0, st.st_mode & 0o022)
            chain.append(dict(stat=file_stat(st), mnt_id=fd_mount(fd)))
        _, actual = read_leaf(fd, parts[-1], 588, 0o600)
        compare_stage_file("fixture_file_pin", manifest["fixture"], actual)
        for key in ("fixture_manifest_sha256", "fixture_readiness_sha256"):
            equal(key, manifest[key], actual["sha256"])
        equal("fixture_length", 588, actual["bytes"])
        return chain
    finally:
        os.close(fd)


class DriverOriginal:
    """Keep complete origin rows across the driver's temporary writer closure."""

    def __init__(self, writer, actor, boot, operand, next_clock):
        self.chain = Chain(writer)
        self.actor = actor
        self.boot = boot
        self.operand = operand
        self.next_clock = next_clock
        self.fd = None
        self.pending = []
        self.tip = genesis(writer)
        self.poisoned = False
        self.launches = []
        self.closed_original = None

    def append(self, kind, data, *, begin=None, through=None, clock=None):
        require(not self.poisoned, "writer_poisoned", "usable original", self.tip)
        clock = self.next_clock() if clock is None else clock
        i = self.chain.seq
        row = dict(schema_version=1, domain=DOMAIN, kind=kind, actor=self.actor, boot=self.boot,
                   run_nonce=self.operand["run_nonce"], stimulus_nonce=self.operand["stimulus_nonce"],
                   subject=None, tid=None, task_seq=None, source=self.chain.writer, cursor_start=i,
                   cursor_end=i + 1, loss_start=0, loss_end=0, clock=clock,
                   from_ns=clock["m0"] if begin is None else begin,
                   through_ns=clock["m1"] if through is None else through, data=data, **self.chain.links())
        raw = framed(row)
        _, ref = self.chain.accept(raw)
        if self.fd is None:
            self.pending.append((raw, ref))
        else:
            self.write(raw, ref)
        return ref

    def write(self, raw, ref):
        self.poisoned = True
        count = os.write(self.fd, raw)
        if count != len(raw):
            raise Refusal("BLOCKED", "short_append", len(raw), dict(rc=count, last_good=self.tip))
        self.tip = ref
        self.poisoned = False

    def attach(self, fd):
        require(not self.poisoned and self.fd is None, "writer_attach", "closed", self.fd)
        self.fd = fd
        for raw, ref in self.pending:
            self.write(raw, ref)
        self.pending.clear()

    def reopen(self, run, closed):
        import fcntl
        raw, observed = read_leaf(run, "commands.jsonl", STREAM_MAX, 0o600)
        equal("closed_command_prefix", [closed["length"], closed["sha256"]],
              [len(raw), sha(raw)])
        equal("closed_command_ref", self.tip, closed["ref"])
        equal("closed_command_identity", [closed["dev"], closed["ino"], closed["mnt_id"]],
              [observed["stat"]["dev"], observed["stat"]["ino"], observed["mnt_id"]])
        fd = os.open("commands.jsonl", os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=run)
        try:
            st = os.fstat(fd)
            equal("reopened_command", [closed["dev"], closed["ino"], closed["mnt_id"], closed["length"]],
                  [st.st_dev, st.st_ino, fd_mount(fd), st.st_size])
            equal("reopen_append", os.O_APPEND, fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_APPEND)
            self.attach(fd)
        except BaseException:
            self.fd = None
            os.close(fd)
            raise

    def close_writer(self, run):
        fd = need(self.fd, "writer_close", "open driver writer")
        os.fsync(fd)
        os.fsync(run)
        st = os.fstat(fd)
        root = os.fstat(run)
        equal("driver_size", self.tip["through_len"], st.st_size)
        original = dict(writer="driver", path="run/commands.jsonl", dir_dev=root.st_dev, dir_ino=root.st_ino,
                        stat=file_stat(st), dev=st.st_dev, ino=st.st_ino, mnt_id=fd_mount(fd), offset=0,
                        length=st.st_size, sha256=self.tip["through_sha256"], ref=self.tip)
        begin = self.next_clock()
        self.fd = None
        error = None
        try:
            os.close(fd)
        except OSError as exc:
            error = exc.errno
        end = self.next_clock()
        call = dict(op="close", object="commands.jsonl", cut="post_close", begin_ns=begin["m1"],
                    end_ns=end["m0"], begin_clock=begin, end_clock=end, rc=0 if error is None else -1, errno=error)
        one_call(call, "close")
        self.closed_original = original
        return original, call


def compare_owner_inventory(fields, selector, end):
    owner = fields["owner_inventory"]
    residual = enumerated_residual(owner["slots"], owner["enum_call"]["enumerators"])
    if residual != fields["slots"]:
        expected = dict(slots=owner["slots"], slot_count=len(owner["slots"]), list_sha256=sha(canonical(owner["slots"])),
                        enumerators=owner["enum_call"]["enumerators"], residual=residual)
        actual = {k: fields[k] for k in ("slots", "slot_count", "list_sha256")}
        actual.update(departure_ref=selector, departure_ns=end)
        raise Refusal("FAIL", "writer_close_self_inventory", expected, actual)


def record_post_close(journal, pre_ref, closed_slot, original, close, live, terminal, original_ids, owner_inventory=None):
    """Collect every enumeration, then sample departure once while all live owners are parked."""
    one_call(close, "close")
    equal("writer_close_rc", 0, close["rc"])
    equal("final_pre_inventory_ref", pre_ref, original["ref"])
    selector = dict(barrier_ref=pre_ref, observer_birth=journal.actor, endpoint="driver_self_inventory.through_ns")
    open_ids = [item for item in original_ids if item.get("role") != original["writer"]]
    inventories = []
    for role, enrolled in sorted(live.items()):
        fields = census(role, enrolled, journal.next_clock(), journal.next_clock)
        fields.update(cut="post_close", observer=journal.actor, original_ids=open_ids,
                      barrier_ref=pre_ref, departure_ref=selector)
        inventories.append(fields)
    departure_clock = journal.next_clock()
    end = departure_clock["m0"]
    try:
        if owner_inventory is not None:
            observed = next(fields for fields in inventories if fields["target_role"] == original["writer"])
            observed["owner_inventory"] = owner_inventory
            compare_owner_inventory(observed, selector, end)
        check_original_slots(inventories, original)
        refs = []
        for fields in inventories:
            enum = fields["enum_call"]
            require(close["end_ns"] <= enum["begin_ns"] <= enum["end_ns"] <= end, "departure_order", end, [close, enum])
            clock = departure_clock if fields["target_role"] == "driver" else enum["end_clock"]
            through = end if fields["target_role"] == "driver" else enum["end_ns"]
            ref = journal.append("writer_inventory", fields, begin=enum["begin_ns"], through=through, clock=clock)
            refs.append(dict(role=fields["target_role"], birth=fields["target_birth"], ref=ref))
        post = dict(original=original, writer_birth=live[original["writer"]], pre_inventory_ref=pre_ref,
                    closed_slot=closed_slot, close_call=close, observer_birth=journal.actor,
                    departure_ref=selector, live_inventory_refs=refs, terminal_refs=sorted(terminal, key=lambda t: t["role"]))
        return journal.append("post_close", post, begin=close["begin_ns"], through=end, clock=departure_clock)
    except (OSError, Refusal) as exc:
        if isinstance(exc, Refusal):
            actual = exc.actual if isinstance(exc.actual, dict) else dict(observed=exc.actual)
            raise Refusal(exc.disposition, exc.cut, exc.expected,
                          dict(actual, departure_ref=selector, departure_ns=end)) from exc
        raise Refusal("BLOCKED", "post_close_native", "returned operation",
                      dict(failure_operands("post_close", exc), departure_ref=selector, departure_ns=end)) from exc


def owner_original(run, role, journal, expected_ref=None, *, retained=None, pinned=None, through=None):
    """Resolve a C principal's original using its fixed directory, name and session."""
    require(role in ("reader", "holder"), "principal_role", ["reader", "holder"], role)
    directory = private_dir(run, role)
    try:
        directory_stat = os.fstat(directory)
        raw, pin = read_leaf(directory, "events.jsonl", STREAM_MAX, 0o600)
        if pinned is not None:
            equal("owner_original_identity", pinned,
                  [directory_stat.st_dev, directory_stat.st_ino, pin["stat"]["dev"], pin["stat"]["ino"], pin["mnt_id"]])
        if through is not None:
            raw = raw[:through["through_len"]]
            equal("owner_prefix_length", through["through_len"], len(raw))
            equal("owner_prefix_digest", through["through_sha256"], sha(raw))
    finally:
        os.close(directory)
    rows = [] if retained is None else retained
    chain = Chain(role)
    expected_session = [journal.boot, journal.operand["run_nonce"], journal.operand["stimulus_nonce"]]
    for line in raw.splitlines(keepends=True):
        row, ref = chain.accept(line)
        equal("original_session", expected_session, [row[k] for k in ("boot", "run_nonce", "stimulus_nonce")])
        rows.append((row, ref))
    need(rows or None, "principal_original_empty", role)
    tip = rows[-1][1]
    origin = dict(writer=role, path=f"run/{role}/events.jsonl", dir_dev=directory_stat.st_dev,
                  dir_ino=directory_stat.st_ino, dev=pin["stat"]["dev"], ino=pin["stat"]["ino"],
                  mnt_id=pin["mnt_id"], offset=0, length=len(raw), sha256=sha(raw), ref=tip)
    if expected_ref is not None:
        equal("owner_tip", expected_ref, tip)
    return rows, origin, pin


def record_named_seal(journal, directory, original):
    name = original["path"].rsplit("/", 1)[-1]
    calls = {}
    def opened(path, flags, *, dir_fd):
        fd, calls["open_call"] = timed_native(journal.next_clock, "openat", name, "closed_original",
                                               lambda: os.open(path, flags, dir_fd=dir_fd), int)
        return fd
    def read(fd, size):
        raw, calls["read_call"] = timed_native(journal.next_clock, "pread", name, "closed_original",
                                               lambda: os.pread(fd, size, 0), len)
        return raw
    raw, pin = read_leaf(directory, name, STREAM_MAX, 0o600, open_file=opened, pread=read)
    end = journal.next_clock()
    observation = dict(purpose="closed_original", original=original, opened_stat=pin["stat"],
                       opened_mnt_id=pin["mnt_id"], completed_ns=end["m0"], actual_length=len(raw),
                       actual_sha256=pin["sha256"], **calls)
    journal.append("original_check", observation, begin=calls["open_call"]["begin_ns"], through=end["m0"], clock=end)
    equal("named_directory", [original["dir_dev"], original["dir_ino"]],
          [os.fstat(directory).st_dev, os.fstat(directory).st_ino])
    checked_original_prefix(observation, original, original["ref"], raw, holder=False)
    return pin


class OwnerClose:
    """One paired pre_close/writer_close entrance for a single C original."""

    def __init__(self, run, role, frame, journal, live, original_ids, terminal):
        equal("owner_pre_close", "pre_close", frame["barrier"])
        self.pre_ref = frame["operands"]["pre_inventory_ref"]
        rows, self.original, _ = owner_original(run, role, journal, self.pre_ref)
        pre = rows[-1][0]
        equal("closing_owner", live[role], pre["actor"])
        equal("pre_close_row_kind", "writer_inventory", pre["kind"])
        equal("pre_close_target", live[role], pre["data"]["target_birth"])
        equal("pre_close_cut", "pre_close", pre["data"]["cut"])
        equal("pre_close_self_inventory", pre["data"]["slots"], frame["self_inventory"])
        equal("pre_close_enumerators", pre["data"]["enum_call"]["enumerators"], frame["enum_call"]["enumerators"])
        registered = [item for item in original_ids if item.get("role") == role]
        equal("registered_writer_count", 1, len(registered))
        owner_fd = registered[0]["number"]
        for field in ("dev", "ino", "mnt_id"):
            equal("registered_original_" + field, registered[0][field], self.original[field])
        inventories = []
        for target, enrolled in sorted(live.items()):
            inv = census(target, enrolled, journal.next_clock(), journal.next_clock)
            inv.update(cut="pre_close", observer=journal.actor, barrier_ref=self.pre_ref, original_ids=original_ids)
            inventories.append(inv)
        matches = check_original_slots(inventories, self.original, role, owner_fd)
        self.closed_slot = matches[0][1]
        depart = journal.next_clock()
        owner = next(inv for inv in inventories if inv["target_role"] == role)
        owner["owner_inventory"] = dict(slots=frame["self_inventory"], enum_call=frame["enum_call"])
        compare_owner_inventory(owner, dict(barrier_ref=self.pre_ref, observer_birth=journal.actor,
                                            endpoint="driver_self_inventory.through_ns"), depart["m0"])
        for inv in inventories:
            enum = inv["enum_call"]
            is_self = inv["target_role"] == "driver"
            journal.append("writer_inventory", inv, begin=enum["begin_ns"],
                           through=depart["m0"] if is_self else enum["end_ns"],
                           clock=depart if is_self else enum["end_clock"])
        self.live = dict(live)
        self.terminal = list(terminal)
        self.original_ids = list(original_ids)

    def finish(self, run, frame, journal):
        equal("owner_after_close", "writer_close", frame["barrier"])
        equal("delivered_original", self.original, frame["original"])
        ref = record_post_close(journal, self.pre_ref, self.closed_slot, self.original, frame["close_call"],
                                self.live, self.terminal, self.original_ids,
                                dict(slots=frame["self_inventory"], enum_call=frame["enum_call"]))
        directory = private_dir(run, self.original["writer"])
        try:
            pin = record_named_seal(journal, directory, self.original)
        finally:
            os.close(directory)
        return ref, pin


def seal_final_close(journal, run, original_ids, terminal, custody):
    expected = ["helper", "holder", "reader", "subject"]
    equal("final_terminal_roles", expected, sorted(t["role"] for t in terminal))
    self_inv = census("driver", journal.actor, journal.next_clock(), journal.next_clock)
    registered = next((item for item in original_ids if item.get("role") == "driver"), None)
    need(registered, "registered_driver_original", "driver")
    closed_slot = check_original_slots([self_inv], registered, "driver", journal.fd)[0][1]
    self_inv.update(cut="pre_close", observer=journal.actor, original_ids=original_ids, barrier_ref=journal.tip)
    pre_ref = journal.append("writer_inventory", self_inv, begin=self_inv["enum_call"]["begin_ns"])
    original, close = journal.close_writer(run)
    handoff = DriverOriginal("driver_custody", journal.actor, journal.boot, journal.operand, journal.next_clock)
    record_post_close(handoff, pre_ref, closed_slot, original, close, {"driver": journal.actor}, terminal, original_ids)
    seal_custody(custody, b"".join(raw for raw, _ in handoff.pending))


def fork_exec(image_fd, root_fd, holder_in, holder_out, reader_in, reader_out):
    """Launch the already verified holder image with the exact inherited fd table."""
    import fcntl
    import resource
    mapping = {6: root_fd, 10: holder_in, 11: holder_out, 12: reader_in, 13: reader_out}
    limit = resource.getrlimit(resource.RLIMIT_NOFILE)[1]
    if limit == resource.RLIM_INFINITY:
        limit = int(Path("/proc/sys/fs/nr_open").read_text())
    equal("holder_worktree", str(ROOT), os.getcwd())
    pid = os.fork()
    if pid:
        return pid
    try:
        # All sources survive collisions in the fixed target set. Slot 7 disappears at exec.
        staged = {target: fcntl.fcntl(source, fcntl.F_DUPFD_CLOEXEC, 14)
                  for target, source in {**mapping, 7: image_fd}.items()}
        for target, source in staged.items():
            os.dup2(source, target, inheritable=target != 7)
        os.closerange(0, 6)
        os.closerange(8, 10)
        os.closerange(14, limit)
    except BaseException:
        os._exit(125)
    try:
        os.execve(7, ["b4-fixture-holder"], {})
    except BaseException:
        os._exit(126)


def enrolled_target(pid, registered):
    if pid not in registered:
        raise Refusal("BLOCKED", "unregistered_target", sorted(registered), pid)


def helper_handle(registered, reader_birth, driver_birth, next_clock):
    """Retain the independently opened pidfd only after checking both parked projections."""
    import select
    helper = registered["birth"]
    pid = helper["pid"]
    parent = reader_birth["pid"]
    equal("helper_parent", parent, registered["ppid"])
    equal("helper_reader_birth", reader_birth, birth(parent))
    children = Path(f"/proc/{parent}/task/{parent}/children").read_bytes().split()
    enrolled_target(pid, {int(child) for child in children})

    def projection():
        inventory = census("helper", helper, next_clock(), next_clock)
        proc = Path(f"/proc/{pid}")
        fields = (proc / "stat").read_bytes().rsplit(b") ", 1)[1].split()
        return dict(birth=birth(pid), exe=file_stat((proc / "exe").stat()),
                    mntns_ino=(proc / "ns/mnt").stat().st_ino, pidns_ino=(proc / "ns/pid").stat().st_ino,
                    ppid=int(fields[1]), slots=inventory["slots"])

    before = projection()
    equal("helper_before_pidfd", registered, before)
    begin = next_clock()
    fd = os.pidfd_open(pid, 0)
    try:
        end = next_clock()
        opened = dict(op="pidfd_open", object="helper", cut="handle", begin_clock=begin, end_clock=end,
                      begin_ns=begin["m1"], end_ns=end["m0"], rc=fd, errno=None)
        after = projection()
        equal("helper_after_pidfd", before, after)
        poll = select.poll()
        poll.register(fd, select.POLLIN)
        begin = next_clock()
        events = poll.poll(0)
        end = next_clock()
        checked = dict(op="poll", object="helper", cut="handle", begin_clock=begin, end_clock=end,
                       begin_ns=begin["m1"], end_ns=end["m0"], rc=len(events), errno=None)
        if events:
            raise Refusal("BLOCKED", "helper_pidfd_live", [], events)
        return fd, dict(observer=driver_birth, role="helper", birth=helper, proc_before=before,
                        proc_after=after, pidfd_number=fd, open_call=opened, poll_call=checked)
    except BaseException:
        os.close(fd)
        raise


class ParkObservations:
    def __init__(self, journal, run, manifest, holder_pid, closed_driver, pipes=None):
        self.journal = journal
        self.run = run
        self.manifest = manifest
        self.holder_pid = holder_pid
        self.pipes = pipes
        self.run_start_ns = self.run_deadline_ns = None
        self.closed_driver = closed_driver
        self.live = {"driver": journal.actor}
        self.handles = {}
        self.terminal = {}
        self.current_close = {}
        self.originals = {}
        self.owner_pins = {}
        self.earlier_inventories = []
        self.closed = set()
        self.gate = None
        self.previous = {}

    def principal_rows(self, role):
        rows, _, _ = owner_original(self.run, role, self.journal)
        for row, _ in rows:
            equal("principal_actor", self.live[role], row["actor"])
        return rows

    def resolve(self, ref, kind):
        rows = self.principal_rows(ref["writer"])
        row = ref_lookup({canonical(q): r for r, q in rows}, ref)
        equal("barrier_row_kind", kind, row["kind"])
        return row["data"]

    def register(self, role, parent, observed, image):
        target = observed["pid"]
        check_birth(observed)
        parent_pid = self.live[parent]["pid"]
        if role == "holder":
            equal("holder_fork_return", self.holder_pid, target)
        children = Path(f"/proc/{parent_pid}/task/{parent_pid}/children").read_bytes()
        enrolled_target(target, {int(n) for n in children.split()})
        equal("enrolled_image", self.manifest["images"][image]["file"]["sha256"], observed["exe_sha256"])
        equal("parked_birth", observed, birth(target))
        self.live[role] = observed
        if role in ("holder", "reader", "subject"):
            self.handles[role] = bound_principal_handle(role, observed, self.journal)

    def retired(self, role, waiter):
        rows = self.principal_rows(waiter)
        terms = [(r["data"], ref) for r, ref in rows if r["kind"] == "terminal" and r["data"]["role"] == role]
        reaps = [r["data"] for r, _ in rows if r["kind"] == "reap" and r["data"]["role"] == role]
        need(terms or None, role + "_terminal", role)
        need(reaps or None, role + "_reap", role)
        equal("terminal_and_reap_counts", [1, 1], [len(terms), len(reaps)])
        term, ref = terms[0]
        enrolled = self.live[role]
        handle = self.resolve(term["identity_ref"], "handle")["birth"]
        # A subject pidfd remains bound across exec.
        for k in ("pid", "start_ticks", "uid", "gid"):
            equal("terminal_registered_" + k, enrolled[k], handle[k])
        wait_observations(enrolled["pid"], term, ref, reaps[0])
        self.terminal[role] = dict(role=role, birth=handle, ref=ref)
        if role in self.handles:
            os.close(self.handles.pop(role)["pidfd"])
        del self.live[role]

    def enroll_writer(self, role, inventories):
        if role == "driver":
            fd = self.journal.fd
            st = os.fstat(fd)
            pin = dict(dev=st.st_dev, ino=st.st_ino, mnt_id=fd_mount(fd))
        else:
            directory = private_dir(self.run, role)
            try:
                _, observed = read_leaf(directory, "events.jsonl", STREAM_MAX, 0o600)
                st = os.fstat(directory)
                self.owner_pins[role] = [st.st_dev, st.st_ino, observed["stat"]["dev"], observed["stat"]["ino"],
                                         observed["mnt_id"]]
            finally:
                os.close(directory)
            pin = dict(dev=observed["stat"]["dev"], ino=observed["stat"]["ino"], mnt_id=observed["mnt_id"])
        for earlier in self.earlier_inventories:
            check_original_slots(earlier, pin)
        matches = writable_slots(inventories, pin)
        equal("writer_owner", [role], [k for k, _ in matches])
        self.originals[role] = dict(**pin, number=matches[0][1]["number"], role=role)

    def original_ids(self, gate_present=False):
        journals = [pin for role, pin in sorted(self.originals.items()) if role not in self.closed]
        return journals + ([gate_identity(self.gate)] if gate_present else [])

    def checkpoint(self, frame):
        checkpoint = frame["operands"]["checkpoint_ref"]
        data = self.resolve(checkpoint, "checkpoint")
        equal("reader_checkpoint", "start", data["cut"])
        rows = self.principal_rows("reader")
        syncs = [r["data"]["call"] for r, q in rows if r["kind"] == "native" and q["seq"] > checkpoint["seq"]
                 and r["data"]["call"]["op"] == "fsync"]
        equal("checkpoint_sync_count", 2, len(syncs))
        for call in syncs:
            one_call(call, "fsync")
            equal("checkpoint_sync_rc", 0, call["rc"])
        registered = frame["operands"]["registration"]
        equal("checkpoint_helper", self.helper_projection, registered)
        self.run_start_ns, self.run_deadline_ns = checkpoint_budget(rows, checkpoint)
        self.pipes.deadline = self.run_deadline_ns
        self.checkpoint_ref = checkpoint

    def arm_deadline(self):
        # The reader may be appending. Inspect only a bounded, complete prefix.
        directory = private_dir(self.run, "reader")
        try:
            fd = os.open("events.jsonl", os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW, dir_fd=directory)
            try:
                st = os.fstat(fd)
                pin = self.originals["reader"]
                equal("arm_original", [pin["dev"], pin["ino"], pin["mnt_id"]], [st.st_dev, st.st_ino, fd_mount(fd)])
                require(st.st_size <= STREAM_MAX, "journal_bytes", STREAM_MAX, st.st_size)
                raw = os.pread(fd, st.st_size, 0)
            finally:
                os.close(fd)
        finally:
            os.close(directory)
        complete = raw[:raw.rfind(b"\n") + 1]
        rows = verified_stream(complete, "reader")
        arms = [r for r, _ in rows if r["kind"] == "resume" and r["data"]["purpose"] == "arm_after_sleep"]
        if not arms:
            return None
        equal("arm_count", 1, len(arms))
        row = arms[0]
        equal("arm_session", [self.journal.boot, self.journal.operand["run_nonce"], self.journal.operand["stimulus_nonce"]],
              [row[k] for k in ("boot", "run_nonce", "stimulus_nonce")])
        arm = row["data"]
        equal("arm_resume", [self.live["subject"]["pid"], 24, 0, None],
              [arm["target_tid"], arm["request"], arm["resume_rc"], arm["resume_errno"]])
        equal("arm_interval", [row["from_ns"], row["through_ns"]], [arm["resume_begin_ns"], arm["resume_end_ns"]])
        return checked_deadline(arm["resume_begin_ns"], self.run_start_ns)

    def helper_registration(self, role, ref, registered):
        equal("helper_handle_writer", role, ref["writer"])
        h = self.resolve(ref, "handle")
        equal("helper_handle_owner", self.live[role], h["observer"])
        equal("helper_handle_role", "helper", h["role"])
        equal("helper_handle_birth", registered["birth"], h["birth"])
        for side in ("proc_before", "proc_after"):
            equal("helper_" + side, registered, h[side])
        one_call(h["open_call"], "pidfd_open")
        one_call(h["poll_call"], "poll")
        equal("helper_handle_open", uint(h["pidfd_number"]), h["open_call"]["rc"])
        equal("helper_handle_live", 0, h["poll_call"]["rc"])
        return h

    def __call__(self, parked):
        entered = {role: f for role, f in parked.items() if self.previous.get(role) is not f}
        self.previous = dict(parked)
        if not entered:  # Reader exited. Holder is still at its original pre_release park.
            return
        for role, frame in entered.items():
            cut = frame["barrier"]
            fields = frame.get("operands", {})
            if cut == "pre_reader_create":
                self.register("holder", "driver", fields["owner"], "holder")
                self.gate = fields
                closed_cut = [census(target, enrolled, self.journal.next_clock(), self.journal.next_clock)
                              for target, enrolled in sorted(self.live.items())]
                check_original_slots(closed_cut, self.closed_driver)
                check_gate_writers({inv["target_role"]: inv for inv in closed_cut}, self.gate, True)
                departure_clock = self.journal.next_clock()
                for inv in closed_cut:
                    inv.update(cut="pre_reader_create", observer=self.journal.actor, original_ids=self.original_ids(True),
                               barrier_ref=self.closed_driver["ref"])
                    self.journal.append("writer_inventory", inv, begin=inv["enum_call"]["begin_ns"],
                                        through=departure_clock["m0"], clock=departure_clock)
                self.earlier_inventories.append(closed_cut)
                self.journal.reopen(self.run, self.closed_driver)
            elif cut == "reader_spawned":
                self.register("reader", "holder", fields["reader"]["birth"], "reader")
                equal("reader_barrier_fd", 10, fields["blocked_fd"])
                equal("reader_fd_map", [3, 4, 5, 6, 7, 10, 11], [target for _, target in fields["fd_map"]])
            elif cut == "writer_open" and role == "reader":
                parent = self.live["reader"]["pid"]
                children = Path(f"/proc/{parent}/task/{parent}/children").read_bytes().split()
                equal("reader_child_count", 1, len(children))
                self.register("helper", "reader", birth(int(children[0])), "launcher")
            elif cut == "helper_gated":
                keys(fields, {"helper", "handle_ref", "observed", "syscall_nr", "blocked_fd"}, "helper_gated")
                check_clock(fields["observed"])
                registered = fields["helper"]
                equal("gated_helper_birth", self.live["helper"], registered["birth"])
                equal("helper_gate_read", [0, 3], [fields["syscall_nr"], fields["blocked_fd"]])
                self.helper_registration("reader", fields["handle_ref"], registered)
                forks = [r["data"]["call"] for r, _ in self.principal_rows("reader")
                         if r["kind"] == "native" and r["data"]["call"]["op"] == "fork"
                         and r["data"]["call"]["object"] == "helper"]
                equal("helper_fork_count", 1, len(forks))
                one_call(forks[0], "fork")
                equal("helper_fork_pid", registered["birth"]["pid"], forks[0]["rc"])
                fd, record = helper_handle(registered, self.live["reader"], self.journal.actor, self.journal.next_clock)
                self.handles["helper"] = dict(pidfd=fd, birth=registered["birth"])
                self.handles["helper"]["ref"] = self.journal.append("handle", record, begin=record["open_call"]["begin_ns"],
                    through=record["poll_call"]["end_ns"], clock=record["poll_call"]["end_clock"])
                self.helper_projection = registered
                self.reader_helper_ref = fields["handle_ref"]
                self.handles["helper"]["owner_ref"] = self.reader_helper_ref
            elif cut == "awaiting_checkpoint":
                keys(fields, {"registration", "pidfd_number", "recheck_ref"}, "awaiting_checkpoint")
                reg = self.helper_projection
                h = self.helper_registration("holder", fields["recheck_ref"], reg)
                self.holder_helper_fd = h["pidfd_number"]
                equal("holder_registered_pidfd", self.holder_helper_fd, fields["pidfd_number"])
                equal("holder_registration", dict(pid=reg["birth"]["pid"], start_ticks=reg["birth"]["start_ticks"],
                      ppid=reg["ppid"], exe_dev=reg["exe"]["dev"], exe_ino=reg["exe"]["ino"],
                      pipe=reg["slots"][0], pidns_ino=reg["pidns_ino"], mntns_ino=reg["mntns_ino"]), fields["registration"])
            elif cut == "helper_stopped":
                self.checkpoint(frame)
            elif cut == "pre_gate_permit":
                equal("permit_checkpoint", self.checkpoint_ref, fields["checkpoint_ref"])
                equal("permit_reader_handle", self.reader_helper_ref, fields["reader_handle_ref"])
                equal("permit_holder_handle", self.holder_helper_fd, fields["pidfd_number"])
                equal("driver_registered_handle", self.handles["helper"]["ref"], fields["driver_handle_ref"])
                reader_handle = self.resolve(fields["reader_handle_ref"], "handle")
                equal("reader_registered_handle", self.live["helper"], reader_handle["birth"])
                self.resolve(fields["checkpoint_ref"], "checkpoint")
            elif cut == "awaiting_ack":
                rows = self.principal_rows("holder")
                writes = [r["data"] for r, _ in rows if r["kind"] == "gate" and r["data"]["action"] == "write"]
                closes = [r["data"] for r, _ in rows if r["kind"] == "gate" and r["data"]["action"] == "close"
                          and r["data"]["end"] == "write"]
                equal("permit_handoff_count", [1, 1], [len(writes), len(closes)])
                one_call(writes[0]["call"], "write")
                one_call(closes[0]["call"], "close")
                equal("permit_handoff_rc", [1, 0], [writes[0]["call"]["rc"], closes[0]["call"]["rc"]])
                transfer_order("permit_before_close", writes[0]["call"], closes[0]["call"])
            elif cut == "child_initial_stop":
                self.register("subject", "reader", fields["registration"], "launcher")
                tid = self.live["subject"]["pid"]
                task = fields["task"]
                equal("child_birth_join", [tid] * 3, [fields["wait_tid"], task["proc_tid"], task["status_tgid"]])
                equal("child_parent_tracer", [self.live["reader"]["pid"]] * 2,
                      [task["stat_ppid"], task["status_tracer_pid"]])
                equal("child_handle", self.live["subject"], self.resolve(fields["handle_ref"], "handle")["birth"])
                self.handles["subject"]["owner_ref"] = fields["handle_ref"]
                self.handles["subject"]["exec_digest"] = self.manifest["images"]["subject"]["file"]["sha256"]
            elif cut == "child_pre_exec":
                self.retired("helper", "reader")
                self.resolve(fields["exec_entry_ref"], "exec_entry")
            elif cut == "child_post_exec":
                old = self.live["subject"]
                observed = birth(old["pid"])
                for k in ("pid", "start_ticks", "uid", "gid", "cred_source"):
                    equal("exec_birth_" + k, old[k], observed[k])
                equal("subject_exe", self.manifest["images"]["subject"]["file"]["sha256"], observed["exe_sha256"])
                equal("exec_former_tid", old["pid"], fields["former_tid"])
                self.resolve(fields["exec_event_ref"], "exec_event")
                self.live["subject"] = observed
            elif cut == "pre_close":
                self.retired("subject" if role == "reader" else "reader", role)
                self.current_close[role] = OwnerClose(self.run, role, frame, self.journal, self.live,
                                                      self.original_ids(), self.terminal.values())
                return
            elif cut == "writer_close":
                self.current_close.pop(role).finish(self.run, frame, self.journal)
                self.closed.add(role)
                return

        observed = {role: census(role, enrolled, self.journal.next_clock(), self.journal.next_clock)
                    for role, enrolled in sorted(self.live.items())}
        holder = parked["holder"]["barrier"]
        reader = parked.get("reader", {}).get("barrier")
        if "driver" not in self.originals:
            self.enroll_writer("driver", observed.values())
        for role, frame in entered.items():
            if frame["barrier"] == "writer_open":
                self.enroll_writer(role, observed.values())
        for role, original in self.originals.items():
            check_original_slots(observed.values(), original, role, original["number"])
        before_permit = holder in ("pre_reader_create", "reader_spawned", "writer_open",
                                   "awaiting_checkpoint", "pre_gate_permit")
        check_gate_writers(observed, self.gate, before_permit)
        readers = [(role, slot["number"]) for role, inv in observed.items() for slot in inv["slots"]
                   if (slot["target_stat_dev"], slot["target_stat_ino"]) == (self.gate["pipe_dev"], self.gate["pipe_ino"])
                   and slot["fdinfo_flags"] & os.O_ACCMODE == os.O_RDONLY]
        expected_reads = []
        if holder == "pre_reader_create":
            expected_reads = [("holder", self.gate["read_fd"])]
        elif reader == "pre_helper_create":
            expected_reads = [("reader", 3)]
        elif reader in ("helper_gated", "writer_open", "helper_stopped"):
            expected_reads = [("helper", 3)]
        equal("gate_readers", expected_reads, readers)
        self.earlier_inventories.append(list(observed.values()))
        if reader in ("helper_gated", "helper_pre_clone"):
            slots = observed["helper"]["slots"]
            equal("helper_image_slots", [3, 4] if reader == "helper_gated" else [4], [s["number"] for s in slots])
            if reader == "helper_gated":
                equal("helper_pipe_identity", [self.gate["pipe_dev"], self.gate["pipe_ino"], os.O_RDONLY],
                      [slots[0]["target_stat_dev"], slots[0]["target_stat_ino"], slots[0]["fdinfo_flags"] & os.O_ACCMODE])
            pinned_stat = self.manifest["images"]["subject"]["file"]["stat"]
            equal("helper_image_slot", [pinned_stat["dev"], pinned_stat["ino"]],
                  [slots[-1]["target_stat_dev"], slots[-1]["target_stat_ino"]])
        if reader in ("child_pre_exec", "child_post_exec"):
            slots = observed["subject"]["slots"]
            equal("subject_exec_slots", [(4, True)] if reader == "child_pre_exec" else [],
                  [(s["number"], s["cloexec"]) for s in slots])
            if slots:
                expected = self.manifest["images"]["subject"]["file"]["stat"]
                equal("subject_image_slot", [expected["dev"], expected["ino"]],
                      [slots[0]["target_stat_dev"], slots[0]["target_stat_ino"]])
        if reader == "child_post_exec" and holder == "ack_listening":
            self.pipes.arm_observer = self.arm_deadline
        if reader in ("pre_release", "held_entry") and reader == holder:
            self.pipes.deadline = need(self.arm_deadline(), "arm_after_sleep", "successful arm resume")
            self.pipes.arm_observer = None
            check_clock(parked["reader"]["clock"])
            clock_distance(parked["reader"]["clock"], parked["holder"]["clock"])
            subject = self.live["subject"]
            proc = Path(f"/proc/{subject['pid']}")
            equal("shared_cut_birth", subject, birth(subject["pid"]))
            state = (proc / "stat").read_bytes().rsplit(b") ", 1)[1].split()[0]
            equal("shared_cut_state", "t", state.decode("ascii"))
            raw, call = timed_native(self.journal.next_clock, "read", "subject_syscall", reader,
                                     lambda: (proc / "syscall").read_bytes(), len)
            words = raw.split()
            if len(words) < 2 or words[0] == b"running":
                raise Refusal("BLOCKED", "stopped_syscall_operands", "syscall number and argument", call)
            pair = [int(word, 0) for word in words[:2]]
            self.journal.append("native", {"call": call}, begin=call["begin_ns"], through=call["end_ns"],
                                clock=call["end_clock"])
            if reader == "held_entry":
                reg = self.resolve(parked["holder"]["operands"]["registration_ref"], "registration")
                equal("held_fixture_slot", [reg["fd"]["slot"]], observed["subject"]["slots"])
                args = parked["reader"]["operands"]
                for side, peer in (("reader", "holder"), ("holder", "reader")):
                    sock = self.resolve(parked[side]["operands"]["peer_socket_ref"], "peer_socket")
                    equal("held_peer", [self.live[peer][k] for k in ("pid", "uid", "gid")],
                          [sock[k] for k in ("peer_pid", "peer_uid", "peer_gid")])
                equal("held_syscall", [3, reg["fd"]["slot"]["number"], reg["tid"]],
                      [args["proc_syscall_nr"], args["proc_syscall_arg0"], args["wait_tid"]])
                equal("held_driver_syscall", [3, reg["fd"]["slot"]["number"]], pair)
            else:
                check = self.resolve(parked["reader"]["operands"]["release_check_ref"], "release_check")
                equal("pre_release_subject", subject["pid"], check["proc_tid"])
                equal("pre_release_driver_syscall", [check["syscall_nr"], check["fd_number"]], pair)
                for field, kind in (("consume_ref", "consumed"), ("consume_durable_ref", "consume_durable"),
                                    ("response_ref", "response_sent")):
                    self.resolve(parked["holder"]["operands"][field], kind)
            equal("shared_cut_birth_after", subject, birth(subject["pid"]))
        cut = entered.get("reader", entered.get("holder"))["barrier"]
        if cut == "pre_reader_create":
            cut = "writer_reopen"
        barrier = self.journal.tip
        end = self.journal.next_clock()
        for role, inv in observed.items():
            inv.update(cut=cut, observer=self.journal.actor, barrier_ref=barrier,
                       original_ids=self.original_ids(before_permit or bool(readers)))
            if role in parked:
                frame = parked[role]
                inv["owner_inventory"] = dict(slots=frame["self_inventory"], enum_call=frame["enum_call"])
            enum = inv["enum_call"]
            self.journal.append("writer_inventory", inv, begin=enum["begin_ns"],
                                through=end["m0"] if role == "driver" else enum["end_ns"],
                                clock=end if role == "driver" else enum["end_clock"])


def cleanup_cutoff(trigger, peer_disarms):
    """Take over the earliest observed disarm. The takeover has no fresh budget."""
    start = uint(trigger)
    limit = uint(start + 2_000_000_000)
    for row in peer_disarms:
        equal("disarm_kind", "disarm", row["kind"])
        data = row["data"]
        earlier = uint(data["start_ns"])
        cleanup = uint(earlier + 2_000_000_000)
        equal("cleanup_duration", cleanup, data["cleanup_deadline_ns"])
        if row.get("writer") == "driver":
            origin = data["supervision_origin"]
            if origin == "local_trigger":
                require(data["supervision_deadline_ns"] is None, "supervision_deadline", None, data["supervision_deadline_ns"])
            else:
                require(origin in ("claim_open", "reader_checkpoint"), "supervision_origin",
                        ["claim_open", "reader_checkpoint"], origin)
                cleanup = min(cleanup, uint(data["supervision_deadline_ns"]))
        start, limit = min(start, earlier), min(limit, cleanup)
    return start, limit


class Takeover:
    """Read only verified same-session prefixes. An adoption can shorten the cutoff."""
    def __init__(self, run, original, journal, trigger, cause, absolute_limit=None, bootstrap=False, *, pins=None, owners=None):
        self.run = run
        self.original = original
        self.journal = journal
        self.start, self.deadline = cleanup_cutoff(trigger, [])
        self.absolute_limit = absolute_limit
        self.origin = ("local_trigger" if absolute_limit is None else
                       "claim_open" if bootstrap else "reader_checkpoint")
        if absolute_limit is not None:
            self.deadline = min(absolute_limit, self.deadline)
        self.cause = cause
        self.rows = {}
        self.faults = {}
        self.seen = set()
        self.pins = pins or {}
        self.owners = owners or {}
        self.verified = {}
        self.accounted = {}

    def observe(self):
        for role in ("holder", "reader"):
            try:
                rows = []
                try:
                    owner_original(self.run, role, self.original, retained=rows, pinned=self.pins.get(role))
                finally:
                    previous = self.rows.get(role, [])
                    if rows:
                        for (_, old), (_, current) in zip(previous, rows):
                            equal("takeover_prefix", old, current)
                        require(len(rows) >= len(previous), "takeover_prefix_length", len(previous), len(rows))
                        self.rows[role] = rows
                self.faults.pop(role, None)
                self.verified[role] = rows
            except (OSError, Refusal) as exc:
                if (isinstance(exc, Refusal) and exc.cut == "principal_original_empty" and self.rows.get(role)):
                    exc = Refusal("FAIL", "takeover_prefix_length", len(self.rows[role]), 0)
                self.faults[role] = (dict(cut=exc.cut, actual=exc.actual, disposition=exc.disposition)
                                     if isinstance(exc, Refusal) else dict(operation="read_original", errno=exc.errno))
                self.verified[role] = rows if isinstance(exc, Refusal) and exc.cut == "torn_final_row" else []

    def owner_reaped(self, role, child, cut, now):
        found = []
        eligible = {k: v for k, v in self.verified.items() if k in self.pins and k in self.owners and v}
        for writer in eligible:
            try:
                if now() >= self.deadline:
                    return None
                pair = owner_wait_pair(role, child, writer, eligible, self.owners, cut, self.deadline)
                if pair is None:
                    continue
                terminal, reap = pair
                rows, _, _ = owner_original(self.run, writer, self.original, reap, through=reap, pinned=self.pins[writer])
            except OSError:
                continue
            except Refusal as exc:
                if exc.disposition == "BLOCKED" or exc.cut == "leaf_stat":
                    continue
                raise
            equal("reopened_terminal", terminal, rows[terminal["seq"] - 1][1])
            equal("reopened_reap_terminal", terminal, rows[-1][0]["data"]["terminal_ref"])
            end = now()
            if end >= self.deadline:
                return None
            found.append(dict(role=role, birth=child["birth"], ref=terminal, reap_ref=reap,
                              reconciliation_cut_ns=cut, through_ns=end))
        require(len(found) <= 1, "duplicate_owner_pair", 1, found)
        return found[0] if found else None

    def publish_disarm(self):
        self.journal.append("disarm", dict(cause_ref=self.cause, start_ns=self.start,
                            cleanup_deadline_ns=uint(self.start + 2_000_000_000),
                            supervision_origin=self.origin, supervision_deadline_ns=self.absolute_limit))

    def acquire(self, child, *, before_observe=None, observe=None):
        if child in self.seen:
            return self.deadline
        self.seen.add(child)
        if before_observe:
            publish_before_eof(self.publish_disarm, before_observe)
        (observe or self.observe)()
        return self.inherit(before_observe is None)

    def inherit(self, publish=False):
        for role, error in self.faults.items():
            if error.get("disposition") == "FAIL" and error.get("cut") != "leaf_stat":
                raise Refusal("FAIL", "takeover_original", "same-session verified prefix", dict(role=role, error=error))
        initial_start = self.start
        for rows in self.rows.values():
            for row, ref in rows:
                if row["kind"] != "disarm":
                    continue
                start, limit = cleanup_cutoff(row["data"]["start_ns"], [row])
                self.deadline = min(self.deadline, limit)
                if start < self.start:
                    self.start = start
                    self.cause = ref
        if publish or self.start < initial_start:
            self.publish_disarm()
        return self.deadline


def sourced_counts(originals, complete=()):
    counts = {}
    for key, role, kind in (("held_entries", "reader", "held_close"), ("consumed", "holder", "consumed"),
                            ("release_resumes", "reader", "resume"), ("close_successes", "reader", "close_return"),
                            ("exits", "reader", "terminal")):
        rows = originals.get(role, [])
        matches = []
        for row, ref in rows:
            if row["kind"] != kind:
                continue
            data = row["data"]
            if kind == "resume" and (data["purpose"] != "release_close" or data["resume_rc"] != 0):
                continue
            if kind == "close_return" and (data["stop"]["is_error"] or data["stop"]["rval"] != 0):
                continue
            if kind == "terminal" and (data["role"], data["si_code"], data["si_status"]) != ("subject", 1, 0):
                continue
            matches.append(ref)
        counts[key] = dict(source=role, refs=matches, value=len(matches) if matches or role in complete else None,
                           from_ns=min((r["from_ns"] for r, _ in rows), default=None),
                           through_ns=max((r["through_ns"] for r, _ in rows), default=None))
        # A surviving principal may have verified a missing peer's original.
        # Keep its qualified interval and Ref, including a covered zero.
        if not counts[key]["refs"] and role not in complete:
            for records in originals.values():
                for row, q in records:
                    if row["kind"] != "shutdown":
                        continue
                    counter = row["data"]["counts"].get(key, {})
                    if (type(counter.get("count")) is int and counter.get("ref") and
                            counter.get("from_ns") is not None and counter.get("through_ns") is not None):
                        if counts[key]["value"] is None or counter["count"] > counts[key]["value"]:
                            counts[key] = dict(source=counter["source"], refs=[counter["ref"], q],
                                               value=counter["count"] or None, from_ns=counter["from_ns"],
                                               through_ns=counter["through_ns"], interval_count=counter["count"])
    return counts


def owner_wait_pair(role, child, writer, originals, owners, cut, deadline):
    """Resolve the wait owner's evidence against the independently registered task."""
    rows = originals[writer]
    owner = owners[writer]
    initial = child["birth"]
    pid = initial["pid"]
    if role == "holder" or role == "reader" and writer != "holder":
        return None
    terms = [(r, q) for r, q in rows if r["kind"] == "terminal" and r["data"]["role"] == role]
    for row, ref in rows:
        if row["kind"] in ("terminal", "reap") and row["tid"] == pid:
            equal("owner_wait_role", role, row["data"]["role"])
    if not terms:
        return None
    term, _ = unique_witness("owner_terminal", terms)
    identity = term["data"]["identity_ref"]
    check_ref(identity)
    source = identity["writer"]
    if source not in owners or not originals.get(source) or source not in (writer, "reader"):
        return None
    source_rows = originals[source]
    seq = identity["seq"]
    if not 0 < seq <= len(source_rows):
        return None
    binding, q = source_rows[seq - 1]
    equal("owner_identity_ref", q, identity)
    equal("owner_identity_session", [term[k] for k in ("boot", "run_nonce", "stimulus_nonce")],
          [binding[k] for k in ("boot", "run_nonce", "stimulus_nonce")])
    equal("owner_identity_actor", owners[source], binding["actor"])
    if binding["kind"] == "handle":
        handle = binding
    elif role == "subject" and source == "reader" and binding["kind"] == "open_return":
        handles = [r for r, _ in source_rows[:seq-1] if r["kind"] == "handle" and r["data"]["role"] == role]
        if not handles:
            return None
        equal("owner_handle_count", 1, len(handles))
        handle, = handles
    else:
        return None
    equal("owner_registered_handle", [role, initial, owners[source], owners[source]],
          [handle["data"]["role"], handle["data"]["birth"], handle["actor"], handle["data"]["observer"]])
    if source == "reader" and child.get("owner_ref"):
        equal("registered_owner_ref", child["owner_ref"], source_rows[handle["seq"] - 1][1])
    task = term["subject"]
    if task is None:
        return None
    equal("registered_task", {k:v for k,v in initial.items() if k != "exe_sha256"},
          {k:v for k,v in task.items() if k != "exe_sha256"})
    if task != initial or binding["kind"] == "open_return":
        if role != "subject":
            equal("registered_image", initial, task)
        if not child.get("exec_digest"):
            return None
        equal("owner_exec_image", child["exec_digest"], task["exe_sha256"])
        transitions = [r for r, _ in originals.get("reader", []) if r["kind"] == "exec_event" and r["tid"] == pid]
        if not transitions:
            return None
        equal("owner_exec_count", 1, len(transitions))
        exec_row, = transitions
        data = exec_row["data"]
        stop = data["stop"]
        equal("owner_exec_event", [owners["reader"], task, pid, task["exe_sha256"], 4, pid, pid, (4<<16)|(5<<8)|127],
              [exec_row["actor"], exec_row["subject"], data["former_tid"], data["image"]["sha256"],
               stop["event_code"], stop["wait_tid"], stop["event_msg"], stop["raw_wait_status"]])
        require(handle["through_ns"] <= exec_row["from_ns"] <= exec_row["through_ns"] <= term["from_ns"],
                "owner_exec_order", handle["through_ns"], [exec_row["from_ns"], term["from_ns"]])
        if binding["kind"] == "open_return":
            equal("owner_open_task", [task, pid], [binding["subject"], binding["tid"]])
            require(exec_row["seq"] < seq, "owner_generation_order", exec_row["seq"], seq)
    if source == writer:
        require(seq < term["seq"], "owner_identity_sequence", term["seq"], identity)
    require(binding["through_ns"] <= term["from_ns"], "owner_identity_order", binding["through_ns"], term["from_ns"])
    for row, _ in rows:
        if row["kind"] in ("terminal", "reap") and (row["data"]["role"] == role or row["tid"] == pid):
            equal("owner_wait_source", writer + "_control", row["source"])
    t, r = wait_sequence(rows, role, task, owner, cutoff=min(cut, deadline))
    if t and r:
        return t[1], r[1]
    return None


def terminal_status(term):
    import signal
    code, status = term["si_code"], term["si_status"]
    require(type(code) is int and code in (1, 2, 3), "terminal_code", [1, 2, 3], code)
    low, high = (0, 255) if code == os.CLD_EXITED else (1, signal.NSIG - 1)
    require(type(status) is int and low <= status <= high, "terminal_status", [low, high], status)


def reconcile_reap(term, raw, call):
    equal("adopted_reap_pid", term["si_pid"], call["rc"])
    terminal_status(term)
    require(type(raw) is int and 0 <= raw <= 65535, "adopted_reap_status", "raw terminal status", raw)
    if os.WIFEXITED(raw):
        observed = [os.CLD_EXITED, os.WEXITSTATUS(raw)]
    elif os.WIFSIGNALED(raw):
        observed = [os.CLD_DUMPED if os.WCOREDUMP(raw) else os.CLD_KILLED, os.WTERMSIG(raw)]
    else:
        observed = dict(nonterminal_raw_status=raw)
    equal("adopted_reap_status", [term["si_code"], term["si_status"]], observed)
    status = term["si_status"]
    expected_raw = status << 8 if term["si_code"] == os.CLD_EXITED else status | (0x80 if os.WCOREDUMP(raw) else 0)
    equal("adopted_raw_status", expected_raw, raw)


def reap_terminal(journal, role, term, ref, deadline, cut):
    """A zero return consumes no child. Preserve each pending call and the absolute cutoff."""
    import time
    last = None
    while time.monotonic_ns() < deadline:
        pid = term["si_pid"]
        (got, raw), last = timed_native(journal.next_clock, "waitpid", role, cut,
                                        lambda: os.waitpid(pid, os.WNOHANG), lambda value: value[0])
        if got:
            row = dict(role=role, terminal_ref=ref, wait_owner=journal.actor, waitpid_call=last, raw_status=raw)
            journal.append("reap", row, begin=last["begin_ns"], through=last["end_ns"], clock=last["end_clock"])
            reconcile_reap(term, raw, last)
            require(last["end_ns"] <= deadline, "reap_deadline", deadline, last)
            return row
        journal.append("native", {"call": last}, begin=last["begin_ns"], through=last["end_ns"], clock=last["end_clock"])
        left = deadline - time.monotonic_ns()
        if left > 0:
            time.sleep(min(left, 1_000_000) / 1_000_000_000)
    raise Refusal("BLOCKED", role + "_reap", "positive waitpid", dict(terminal=term, ref=ref, last_call=last,
                                                                    cutoff=deadline))


class AdoptedKernel:
    """Native observations used by the bounded adoption loop."""
    def __init__(self):
        import time
        self.parent = os.getpid()
        self.now = time.monotonic_ns
        self.sleep = time.sleep

    def parent_ticks(self, target):
        fields = Path(f"/proc/{target}/stat").read_bytes().rsplit(b") ", 1)[1].split()
        return int(fields[1]), int(fields[19])

    def bound_pid(self, fd):
        with open(f"/proc/self/fdinfo/{fd}", "rb") as info:
            return next((int(line.split()[1]) for line in info if line.startswith(b"Pid:")), None)

    def ready(self, fd):
        import select
        poll = select.poll()
        poll.register(fd, select.POLLIN)
        return poll.poll(0)

    def signal_kill(self, fd):
        import signal
        signal.pidfd_send_signal(fd, signal.SIGKILL)

    def terminal(self, fd):
        return os.waitid(os.P_PIDFD, fd, os.WEXITED | os.WNOWAIT | os.WNOHANG)

    def reap(self, target):
        return os.waitpid(target, os.WNOHANG)


def drain_adopted(journal, registered, takeover, holder_pid=None, *, kernel=None):
    """Drain directly adopted, pidfd-bound children without continuing a stopped task."""
    import signal
    kernel = AdoptedKernel() if kernel is None else kernel
    deadline = takeover.deadline
    pending = dict(registered)
    sent = set()
    last = {}
    terminals = {}
    def reconcile():
        nonlocal deadline
        if not takeover.pins:
            return
        takeover.observe()
        deadline = takeover.inherit()
        cut = kernel.now()
        for role, child in list(pending.items()):
            if kernel.now() >= deadline:
                break
            pair = takeover.owner_reaped(role, child, cut, kernel.now)
            if pair:
                takeover.accounted[role] = terminals[role] = pair
                del pending[role]

    while pending and kernel.now() < deadline:
        reconcile()
        for role, child in list(pending.items()):
            if kernel.now() >= deadline:
                break
            target = child["birth"]["pid"]
            try:
                parent, ticks = kernel.parent_ticks(target)
            except FileNotFoundError:
                last[role] = dict(op="stat", errno=2)
                continue
            if parent != kernel.parent:
                # The nearest living subreaper still owns this wait.
                continue
            newly_adopted = target not in takeover.seen
            deadline = takeover.acquire(target)
            if newly_adopted and takeover.pins:
                reconcile()
                if role not in pending:
                    continue
            if kernel.now() >= deadline:
                break
            equal("adopted_start", child["birth"]["start_ticks"], ticks)
            fd = child["pidfd"]
            equal("adopted_pidfd_binding", target, kernel.bound_pid(fd))
            events = kernel.ready(fd)
            if not events and role in ("helper", "subject") and role not in sent:
                sent.add(role)
                before = journal.next_clock()
                if before["m1"] >= deadline:
                    break
                rc, err = 0, None
                try:
                    kernel.signal_kill(fd)
                except OSError as exc:
                    rc, err = -1, exc.errno
                after = journal.next_clock()
                call = dict(op="pidfd_send_signal", object=role, cut="takeover", begin_clock=before, end_clock=after,
                            begin_ns=before["m1"], end_ns=after["m0"], rc=rc, errno=err)
                journal.append("kill", dict(role=role, identity_ref=child["ref"], signal=int(signal.SIGKILL),
                                             call=call), begin=call["begin_ns"], through=call["end_ns"], clock=after)
                last[role] = call
                continue
            if not events:
                continue
            if role in terminals:
                ref = terminals[role]["ref"]
            else:
                before = journal.next_clock()
                if before["m1"] >= deadline:
                    break
                try:
                    result = kernel.terminal(fd)
                    rc, err = 0, None
                except OSError as exc:
                    result, rc, err = None, -1, exc.errno
                after = journal.next_clock()
                wait = dict(op="waitid", object=role, cut="takeover", begin_clock=before, end_clock=after,
                            begin_ns=before["m1"], end_ns=after["m0"], rc=rc, errno=err)
                last[role] = wait
                if result and result.si_pid:
                    equal("adopted_wait_pid", target, result.si_pid)
                if rc < 0:
                    continue
                if not result or result.si_pid == 0 or result.si_code == os.CLD_TRAPPED:
                    journal.append("native", {"call": wait}, begin=wait["begin_ns"], through=wait["end_ns"], clock=after)
                    last[role] = dict(call=wait, si_pid=result.si_pid if result else 0,
                                      si_code=result.si_code if result else 0, si_status=result.si_status if result else 0)
                    continue
                terminal_status(dict(si_code=result.si_code, si_status=result.si_status))
                ref = journal.append("terminal", dict(role=role, identity_ref=child["ref"], wait_owner=journal.actor,
                                                      waitid_call=wait, si_pid=result.si_pid, si_status=result.si_status,
                                                      si_code=result.si_code), begin=wait["begin_ns"],
                                     through=wait["end_ns"], clock=after)
                terminals[role] = dict(role=role, birth=child["birth"], ref=ref,
                                       si_pid=result.si_pid, si_code=result.si_code, si_status=result.si_status)
                require(wait["end_ns"] <= deadline, "terminal_deadline", deadline, dict(wait=wait, **terminals[role]))
            before = journal.next_clock()
            if before["m1"] >= deadline:
                break
            try:
                reaped, status = kernel.reap(target)
                err = None
            except OSError as exc:
                reaped, status, err = -1, None, exc.errno
            after = journal.next_clock()
            wait = dict(op="waitpid", object=role, cut="takeover", begin_clock=before, end_clock=after,
                        begin_ns=before["m1"], end_ns=after["m0"], rc=reaped, errno=err)
            last[role] = wait
            if reaped <= 0:
                if reaped == 0:
                    journal.append("native", {"call": wait}, begin=wait["begin_ns"], through=wait["end_ns"], clock=after)
                break
            journal.append("reap", dict(role=role, terminal_ref=ref, wait_owner=journal.actor,
                                         waitpid_call=wait, raw_status=status), begin=wait["begin_ns"],
                           through=wait["end_ns"], clock=after)
            reconcile_reap(terminals[role], status, wait)
            require(wait["end_ns"] <= deadline, "reap_deadline", deadline, wait)
            del pending[role]
        if holder_pid is not None:
            drain_unknown_children(journal, takeover, {c["birth"]["pid"] for c in pending.values()},
                                   holder_pid, once=True)
            deadline = takeover.deadline
        if pending:
            left = deadline - kernel.now()
            if left > 0:
                kernel.sleep(min(left, 1_000_000) / 1_000_000_000)
    for role, child in pending.items():
        tip = journal.tip
        fields = dict(role=role, birth=child["birth"], identity_ref=child["ref"], last_call=last.get(role),
                      terminal=terminals.get(role), cutoff=deadline)
        missing = missing_data(role + "_reap", "takeover", "bound terminal and reap", fields, tip, "B4")
        missing.update(operation="wait", source="driver", unknown_from_ns=takeover.start, unknown_through_ns=deadline,
                       known_fields=[dict(field=k, value=v) for k, v in fields.items()])
        journal.append("missing", missing)
    return terminals


def timed_native(next_clock, op, target, cut, operation, result_code):
    begin = next_clock()
    try:
        value = operation()
    except OSError as exc:
        end = next_clock()
        call = dict(op=op, object=target, cut=cut, begin_clock=begin, end_clock=end,
                    begin_ns=begin["m1"], end_ns=end["m0"], rc=-1, errno=exc.errno)
        raise Refusal("BLOCKED", cut, op, call) from exc
    end = next_clock()
    call = dict(op=op, object=target, cut=cut, begin_clock=begin, end_clock=end,
                begin_ns=begin["m1"], end_ns=end["m0"], rc=result_code(value), errno=None)
    return value, call


def establish_subreaper(journal):
    import ctypes
    import signal
    signal.signal(signal.SIGCHLD, signal.SIG_DFL)
    libc = ctypes.CDLL(None, use_errno=True)
    def prctl(option, arg):
        rc = libc.prctl(option, arg, 0, 0, 0)
        if rc == -1:
            raise OSError(ctypes.get_errno(), "prctl")
        return rc
    setting = ctypes.c_int()
    calls = []
    for op, option, arg in (("PR_SET_CHILD_SUBREAPER", 36, 1),
                            ("PR_GET_CHILD_SUBREAPER", 37, ctypes.byref(setting))):
        _, call = timed_native(journal.next_clock, "prctl", op, "setup", lambda: prctl(option, arg), int)
        calls.append((op, call))
    for op, call in calls:
        journal.append("setup", dict(role="driver", op=op, requested=1, observed=setting.value, call=call),
                       begin=call["begin_ns"], through=call["end_ns"], clock=call["end_clock"])
    equal("driver_subreaper", 1, setting.value)
    pid = os.getpid()
    equal("prior_trial_children", [], Path(f"/proc/{pid}/task/{pid}/children").read_bytes().split())


def claim_files(dfd, journal):
    """Bound unscored bootstrap from the sole exclusive claim open."""
    try:
        run = private_dir(dfd, "run", create=True)
    except FileExistsError:
        run = private_dir(dfd, "run")
    try:
        operand_bytes = framed(journal.operand)
        flags = os.O_WRONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_CREAT | os.O_EXCL
        fd, opened = timed_native(journal.next_clock, "openat", "claimed", "claim_open",
                                  lambda: os.open("claimed", flags, 0o600, dir_fd=run), int)
        try:
            count, wrote = timed_native(journal.next_clock, "write", "claimed", "claim_write",
                                        lambda: os.write(fd, operand_bytes), int)
            if count != len(operand_bytes):
                raise Refusal("BLOCKED", "claim_write", len(operand_bytes), wrote)
            _, sync = timed_native(journal.next_clock, "fsync", "claimed", "claim_file_sync",
                                   lambda: os.fsync(fd), lambda _: 0)
            claim_stat = file_stat(os.fstat(fd))
        finally:
            os.close(fd)
        _, dir_sync = timed_native(journal.next_clock, "fsync", "run", "claim_dir_sync",
                                   lambda: os.fsync(run), lambda _: 0)
        exclusive_leaf(run, "operand.json", operand_bytes)
        for role in ("ipc", "reader", "holder"):
            os.close(private_dir(run, role, create=True))
        fd = os.open("commands.jsonl", flags | os.O_APPEND, 0o600, dir_fd=run)
        try:
            journal.attach(fd)
            os.fsync(run)
            journal.append("claim", dict(operand_ref=dict(path="run/operand.json", bytes=len(operand_bytes),
                                                          sha256=sha(operand_bytes)),
                                         claim_stat=claim_stat, open_call=opened, write_call=wrote,
                                         file_sync=sync, dir_sync=dir_sync, launch_count_before=len(journal.launches)),
                           begin=opened["begin_ns"], through=dir_sync["end_ns"], clock=dir_sync["end_clock"])
        except BaseException:
            os.close(fd)
            journal.fd = None
            raise
        return run, uint(opened["begin_ns"] + 10_000_000_000)
    except BaseException:
        os.close(run)
        raise


def wait_principal(role, observations, deadline):
    import select
    import time
    journal = observations.journal
    child = observations.handles[role]
    target = child["birth"]["pid"]
    poll = select.poll()
    poll.register(child["pidfd"], select.POLLIN)
    remaining = deadline - time.monotonic_ns()
    if remaining <= 0 or not poll.poll((remaining + 999_999) // 1_000_000):
        raise Refusal("BLOCKED", role + "_exit", deadline, time.monotonic_ns())
    if role == "reader":
        # The parked holder consumes this wait only after the driver releases it.
        return
    if time.monotonic_ns() >= deadline:
        raise Refusal("BLOCKED", "holder_terminal", deadline, time.monotonic_ns())
    value, wait = timed_native(journal.next_clock, "waitid", role, "terminal",
                               lambda: os.waitid(os.P_PIDFD, child["pidfd"], os.WEXITED | os.WNOWAIT | os.WNOHANG),
                               lambda _: 0)
    if not value or value.si_pid == 0:
        raise Refusal("BLOCKED", "holder_terminal", child["birth"], dict(call=wait, si_pid=0, cutoff=deadline))
    equal("holder_terminal_pid", target, value.si_pid)
    term = dict(role=role, identity_ref=child["ref"], wait_owner=journal.actor, waitid_call=wait,
                si_pid=value.si_pid, si_status=value.si_status, si_code=value.si_code)
    ref = journal.append("terminal", term, begin=wait["begin_ns"], through=wait["end_ns"], clock=wait["end_clock"])
    observations.terminal[role] = dict(role=role, ref=ref, birth=child["birth"])
    require(wait["end_ns"] <= deadline, "terminal_deadline", deadline, term)
    reap = reap_terminal(journal, role, term, ref, deadline, "reap")
    del observations.live[role]
    wait_observations(target, term, ref, reap)


def temporary_close(journal, run, stage_holder_image):
    inv = census("driver", journal.actor, journal.next_clock(), journal.next_clock)
    st = os.fstat(journal.fd)
    identity = dict(role="driver", number=journal.fd, dev=st.st_dev, ino=st.st_ino, mnt_id=fd_mount(journal.fd))
    slot = check_original_slots([inv], identity, "driver", journal.fd)[0][1]
    inv.update(observer=journal.actor, cut="pre_close", barrier_ref=journal.tip, original_ids=[identity])
    pre = journal.append("writer_inventory", inv, begin=inv["enum_call"]["begin_ns"])
    original, close = journal.close_writer(run)
    record_post_close(journal, pre, slot, original, close, {"driver": journal.actor}, [], [identity])
    record_named_seal(journal, run, original)
    return original, stage_holder_image()


def bound_principal_handle(role, enrolled, journal):
    import select
    pid = enrolled["pid"]
    def projection():
        inv = census(role, enrolled, journal.next_clock(), journal.next_clock)
        proc = Path(f"/proc/{pid}")
        fields = (proc / "stat").read_bytes().rsplit(b") ", 1)[1].split()
        return dict(birth=birth(pid), exe=file_stat((proc / "exe").stat()),
                    pidns_ino=(proc / "ns/pid").stat().st_ino, mntns_ino=(proc / "ns/mnt").stat().st_ino,
                    ppid=int(fields[1]), slots=inv["slots"])
    before = projection()
    handle, opened = timed_native(journal.next_clock, "pidfd_open", role, "handle", lambda: os.pidfd_open(pid), int)
    try:
        after = projection()
        equal("pidfd_birth", before, after)
        p = select.poll()
        p.register(handle, select.POLLIN)
        events, polled = timed_native(journal.next_clock, "poll", role, "handle", lambda: p.poll(0), len)
        if events:
            raise Refusal("BLOCKED", "principal_liveness", [], events)
        data = dict(role=role, birth=enrolled, observer=journal.actor, proc_before=before, proc_after=after,
                    pidfd_number=handle, open_call=opened, poll_call=polled)
        ref = journal.append("handle", data, begin=opened["begin_ns"], through=polled["end_ns"],
                             clock=polled["end_clock"])
        return dict(birth=enrolled, ref=ref, pidfd=handle)
    except BaseException:
        os.close(handle)
        raise


def measurement_predecessors(read, issued_review, observations):
    def original(stage, parent, name, limit):
        path = f"{parent}/{name}" if parent else name
        return predecessor_file(stage, path, lambda: read(stage, parent, name, limit))

    implementation = decode_row(original("implementation_review", "review", "implementation.json", ROW_LIMIT - 1))
    for field in ("bytes", "sha256"):
        equal("issued_review_" + field, issued_review.get(field), observations["implementation_review"][0][field])
    equal("implementation_decision", "ACCEPTED", implementation.get("decision"))
    need(implementation.get("date"), "implementation_date", "dated acceptance")
    projected = original("design", None, "design.txt", ROW_LIMIT - 1)
    review = decode_row(original("design_review", "review", "design.json", ROW_LIMIT - 1))
    prepared = original("prepare", "build", "manifest.json", ROW_LIMIT - 1)
    controls_raw = original("controls", "controls", "results.json", STREAM_MAX)
    return implementation, projected, review, prepared, controls_raw


def measurement_inputs(dfd, issued_review):
    """Resolve the four predecessor originals before any exclusive or process operation."""
    import itertools
    sequence = itertools.count(1)
    measured = {}
    projection_calls = {}
    def observe(op, path, operation, result_code):
        value, call = timed_native(lambda: sample(next(sequence)), op, path, "preflight", operation, result_code)
        projection_calls[op, path] = call
        return value
    design, manifest, manifest_pin = checked_manifest(dfd, measured=measured, observe=observe)
    observations = {}

    def read(stage, parent, name, limit):
        directory = private_dir(dfd, parent) if parent else os.dup(dfd)
        path = f"{parent}/{name}" if parent else name
        def pread(fd, size):
            begin = sample(next(sequence))
            error = None
            try:
                data = os.pread(fd, size, 0)
                rc = len(data)
            except OSError as exc:
                data, rc, error = b"", -1, exc.errno
            end = sample(next(sequence))
            call.update(op="pread", object=path, cut="preflight",
                        begin_ns=begin["m1"], end_ns=end["m0"],
                        begin_clock=begin, end_clock=end, rc=rc, errno=error)
            one_call(call)
            if rc != size:
                raise Refusal("BLOCKED", "preflight_short_read", size, call)
            return data
        call = {}
        try:
            raw, pin = read_leaf(directory, name, limit, 0o600, pread=pread)
        finally:
            os.close(directory)
        observations[stage] = pin, call
        return raw

    implementation, projected, review, prepared, controls_raw = measurement_predecessors(read, issued_review, observations)
    equal("manifest_readback", manifest_pin["sha256"], sha(prepared))
    equal("review_readback", manifest["design_review"]["sha256"], observations["design_review"][0]["sha256"])
    equal("reviewed_design_decision", "ACCEPTED", review["decision"])
    bindings = need(implementation.get("bindings"), "implementation_bindings", "predecessors")
    pins = []
    for stage in ("design", "design_review", "prepare", "controls"):
        binding = need(bindings.get(stage), "implementation_binding", stage)
        actual, call = observations[stage]
        for field in ("bytes", "sha256"):
            expected = binding.get(field)
            observed = actual[field]
            equal(stage + "_" + field, expected, observed)
            pin = dict(stage=stage, item=field, producer=stage, decision=implementation["decision"],
                       expected_source="review/implementation.json", actual_source=call["object"],
                       expected=expected, actual=observed, read_call=call,
                       comparison=dict(predicate="equality", source="readback", field=field,
                                       expected=expected, actual=observed))
            if (stage, field) == ("design", "sha256"):
                pin["design_bytes_hex"] = projected.hex()
            if (stage, field) == ("prepare", "sha256"):
                pin["custody_table"] = custody_table()
            pins.append(pin)
    design_projection(projected.hex(), review["design"], observations["design"][0])
    equal("design_preflight_read", sha(design), sha(projected))
    chain = Chain("controls", controls=True)
    decoded = [chain.accept(hexbytes(item)) for item in load_canonical(controls_raw)]
    actual_names = [(r["data"]["stage"], r["data"]["item"]) for r, _ in decoded
                    if r["kind"] == "stage_pin" and owner(r["control_owner"]) == BASELINE]
    inventory, pairs = frozen_inventory(projected, manifest, actual_names)
    names = list(inventory)
    validate_results(decoded, [r["data"] for r, _ in decoded if r["kind"] == "case_result"], set(pairs), projected)
    operand = dict(schema_version=1, domain=DOMAIN, run_nonce=os.urandom(32).hex(),
                   stimulus_nonce=os.urandom(32).hex(), pin_chain=fixture_directories(manifest),
                   bindings={stage: {field: pin[field] for field in ("bytes", "sha256")}
                             for stage, (pin, _) in observations.items()})
    # Compare each prepared manifest projection to the independently reopened and
    # checked inventory. Its expected source is the bytes bound by implementation review.
    reviewed_pins = named_pins(decode_row(prepared))
    observed_pins = named_pins(measured)
    for stage in ("prepare", "design_review"):
        call = observations[stage][1]
        projection_calls[call["op"], call["object"]] = call
    for (stage, item), expected in reviewed_pins.items():
        if stage == "design" or expected is None:
            continue
        observed = observed_pins[(stage, item)]
        equal("stage_pin", expected, observed)
        call = projection_calls[projection_origin(stage, item)]
        pins.append(dict(stage=stage, item=item, producer="prepare", decision=manifest["decision"],
                         expected_source="build/manifest.json", actual_source=call["object"],
                         expected=expected, actual=observed, read_call=call,
                         comparison=dict(predicate="equality", source="manifest", field=item,
                                         expected=expected, actual=observed)))
    original_pin = {field: bindings["controls"][field] for field in ("bytes", "sha256")}
    actual = operand["bindings"]["controls"]
    call = observations["controls"][1]
    pins.append(dict(stage="controls", item="original", producer="controls", decision=implementation["decision"],
                     expected_source="review/implementation.json", actual_source=call["object"],
                     expected=original_pin, actual=actual, read_call=call,
                     comparison=dict(predicate="equality", source="readback", field="original",
                                     expected=original_pin, actual=actual)))
    def add_fact(stage, item, expected, observed, source, call, decision, issuer):
        equal(stage + "_" + item, expected, observed)
        data = dict(stage=stage, item=item, producer=stage, decision=decision, expected_source=issuer,
                    actual_source=source, read_call=call, expected=expected, actual=observed,
                    comparison=dict(predicate="equality", source="readback", field=item,
                                    expected=expected, actual=observed))
        if (stage, item) == ("authority", "authority_anchor"):
            data["authority_anchor"] = observed
        pins.append(data)

    impl_info, impl_call = observations["implementation_review"]
    for field in ("bytes", "sha256"):
        add_fact("implementation_review", field, issued_review[field], impl_info[field],
                 impl_call["object"], impl_call, "ACCEPTED", "fixed_measurement_operand")

    def day(clock):
        import datetime
        sec = uint(clock["r"]) // 1_000_000_000
        return datetime.datetime.fromtimestamp(sec, tz=datetime.UTC).date().isoformat()

    dates = dict(design_review=review["date"], prepare=day(manifest["commands"][-1]["end_clock"]),
                 controls=day(decoded[-1][0]["clock"]), implementation_review=implementation["date"])
    decisions = dict(design_review=review["decision"], prepare=manifest["decision"], controls="COMPLETED",
                     implementation_review=implementation["decision"])
    for stage, expected_decision in (("design_review", "ACCEPTED"), ("prepare", "COMPLETED"),
                                     ("controls", "COMPLETED"), ("implementation_review", "ACCEPTED")):
        call = observations[stage][1]
        date = dates[stage]
        require(isinstance(date, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date),
                "stage_date", "YYYY-MM-DD", date)
        if stage == "design_review":
            expected_date = "2026-12-16"
        elif stage == "implementation_review":
            expected_date = decode_row(read(stage, "review", "implementation.json", ROW_LIMIT - 1))["date"]
            equal("issued_review_readback", issued_review["sha256"], observations[stage][0]["sha256"])
        else:
            # The dated reviewer binds the observed predecessor original and may
            # also give the date directly. The authenticated original supplies its clock.
            expected_date = bindings[stage].get("date", date)
        add_fact(stage, "date", expected_date, date, call["object"], call, decisions[stage], "issued_binding")
        add_fact(stage, "decision", expected_decision, decisions[stage], call["object"], call,
                 decisions[stage], "issued_binding")
    require(list(dates.values()) == sorted(dates.values()), "predecessor_date_order", sorted(dates.values()), dates)

    authority = "b4-w3-preparatory-authorization.md"
    evidence_dir = os.open(EVIDENCE, DIRECTORY)
    try:
        begin = sample(next(sequence))
        raw_authority, _ = read_leaf(evidence_dir, authority, ROW_LIMIT - 1, 0o600)
        end = sample(next(sequence))
    finally:
        os.close(evidence_dir)
    authority_call = dict(op="read_file", object=authority, cut="preflight", begin_clock=begin, end_clock=end,
                          begin_ns=begin["m1"], end_ns=end["m0"], rc=len(raw_authority), errno=None)
    for field, expected, pattern in (
            ("actor", "lunarpulse_", r"^\| Actor \| Owner `([^`]+)`"),
            ("date", "2026-12-15T08:14:47.702Z", r"^\| UTC \| ([^ ]+)"),
            ("scope", "one bounded fixture measurement", r"^1\. \*\*D3\(a\) — ([^*]+)\*\* under existing permissions:"),
            ("authority_anchor", "1582309940456849501", r"^\| Channel / anchor \| .*message \*\*([0-9]+)\*\*")):
        match = re.search(pattern, raw_authority.decode("utf-8"), re.MULTILINE)
        observed = match[1] if match else None
        add_fact("authority", field, expected, observed, authority, authority_call, "AUTHORIZED", "adopted_design")
    pin_names(names, sorted((pin["stage"], pin["item"]) for pin in pins))
    driver = DriverOriginal("driver", birth(os.getpid()), Path("/proc/sys/kernel/random/boot_id").read_text().strip(),
                            operand, lambda: sample(next(sequence)))
    for pin in pins:
        call = pin["read_call"]
        ref = driver.append("stage_pin", pin, begin=call["begin_ns"], through=call["end_ns"], clock=call["end_clock"])
        if (pin["stage"], pin["item"]) == ("controls", "original"):
            controls_ref = ref
    from types import SimpleNamespace
    source = SimpleNamespace(rows=[bytes.fromhex(item) for item in load_canonical(controls_raw)],
                             refs=[ref for _, ref in decoded])
    control_copy(driver, source, controls_ref)
    equal("staged_r9_map", pairs, journal_r9(b"".join(raw for raw, _ in driver.pending)))
    return operand, driver, manifest


def principal_refusal(row):
    """Replay a refusal in a verified C original, including the failed builder or write."""
    import errno
    data = row["data"]
    predicate = data["predicate"]
    if (row["kind"] == "missing" and data["class"] == "B2" and
            predicate in ("parked_operands", "complete_parked_frame", "bootstrap_known_fields",
                          "bootstrap_comparison") and data["operation"] in ("encode_park", "write")):
        fields = {}
        equal("parked_refusal_source", row["writer"], data["source"])
        for item in data["known_fields"]:
            name = item["field"]
            require(name not in fields, "duplicate_known_field", "unique field", name)
            fields[name] = item["value"]
        for name in ("barrier", "capacity", "encoded_bytes", "requested_bytes"):
            need(fields.get(name), "parked_refusal_operand", name)
        require("errno" in fields, "parked_refusal_operand", "errno", fields)
        identifier(fields["barrier"])
        capacity, used, request = (uint(fields[k]) for k in ("capacity", "encoded_bytes", "requested_bytes"))
        require(used <= capacity, "parked_encoded_length", capacity, used)
        if data["operation"] == "encode_park":
            equal("encoder_syscall_result", [None, None], [data["native_rc"], data["errno"]])
            error = fields.get("errno")
            require((error == errno.E2BIG and request > capacity - used) or
                    (error == errno.EILSEQ and request == 1), "parked_encoder_failure", "failed append", fields)
            raise Refusal("BLOCKED", "parked_frame_encode", "complete encoding", data)
        if type(data["native_rc"]) is int and data["native_rc"] > 0:
            equal("parked_write_operands", ["complete_parked_frame", used, None, None],
                  [predicate, request, fields["errno"], data["errno"]])
            require(data["native_rc"] < request, "parked_short_count", request, data)
            raise Refusal("BLOCKED", "parked_frame_short_write", request, data)
    raise Refusal("FAIL" if row["kind"] == "violation" else "BLOCKED", predicate, data["expected"], data)


def driver_shutdown(observations, deadline):
    journal = observations.journal
    originals, tips = {}, {}
    gaps, counterexamples = [], []

    def retain(problem, source, ref=None, interval=None):
        group = counterexamples if problem.disposition == "FAIL" else gaps
        group.append(dict(source=source, ref=ref, interval=interval, predicate=problem.cut,
                          expected=problem.expected, actual=problem.actual))

    complete = []
    for role in ("reader", "holder"):
        rows = originals[role] = []
        verified = False
        try:
            owner_original(observations.run, role, journal, retained=rows)
            verified = True
        except OSError as exc:
            retain(Refusal("BLOCKED", "owner_original", "readable original", dict(role=role, errno=exc.errno)), role)
        except Refusal as exc:
            retain(exc, role, rows[-1][1] if rows else None)
        if rows:
            tips[role] = rows[-1][1]
        shutdown_count = sum(r["kind"] == "shutdown" for r, _ in rows)
        if shutdown_count != 1:
            retain(Refusal("FAIL" if shutdown_count else "BLOCKED", role + "_shutdown_count", 1, shutdown_count), role)
        if verified and shutdown_count == 1 and not any(
                r["kind"] in ("missing", "peer_loss") for r, _ in rows):
            complete.append(role)
        for row, ref in rows:
            try:
                loss_accounting(row)
            except Refusal as exc:
                retain(exc, role, ref)
            data = row["data"]
            if row["kind"] == "peer_loss":
                retain(Refusal("BLOCKED", "lost_coverage", "continuous coverage", data), role, ref,
                       [data["last_live"], data["detected"]])
            elif row["kind"] in ("violation", "missing"):
                try:
                    principal_refusal(row)
                except Refusal as exc:
                    retain(exc, role, ref, [data["unknown_from_ns"], data["unknown_through_ns"]])
    all_rows = [r for rows in originals.values() for r, _ in rows]
    for role, rows in originals.items():
        for row, ref in rows:
            if row["kind"] != "peer_loss":
                continue
            try:
                replay_peer_loss(row, all_rows, observations.run_start_ns)
            except Refusal as exc:
                retain(exc, role, ref, [row["data"]["last_live"], row["data"]["detected"]])
    counts = sourced_counts(originals, complete)
    for key, count in counts.items():
        if count["value"] != 1:
            status = ("FAIL" if count["value"] is not None and
                      (count["value"] > 1 or count["source"] in complete) else "BLOCKED")
            retain(Refusal(status, "shutdown_" + key, 1, count), count["source"],
                   interval=[count["from_ns"], count["through_ns"]])
    shuts = [(r["data"], q) for r, q in originals["reader"] if r["kind"] == "shutdown"]
    shutdown, ref = shuts[-1] if shuts else ({}, None)
    for name in ("fd_recheck", "name_recheck"):
        if shutdown.get(name) is None:
            retain(Refusal("BLOCKED", name, "reader fixture recheck", None), "reader", ref)
    if gaps or counterexamples:
        raise Refusal("FAIL" if counterexamples else "BLOCKED", "shutdown_evidence",
                      "complete covered shutdown", dict(unknown_intervals=gaps, counterexamples=counterexamples,
                                                       counts=counts, source_tips=tips))
    end = journal.next_clock()
    on_time = end["m1"] <= deadline
    journal.append("shutdown", dict(cut="on_time" if on_time else "late", source_tips={**tips, "driver": journal.tip}, counts=counts,
                                    uncovered=[], fd_recheck=shutdown["fd_recheck"], name_recheck=shutdown["name_recheck"],
                                    wait_refs=[entry["ref"] for _, entry in sorted(observations.terminal.items())],
                                    gate_disposition="permit_closed", kill_disposition="unissued", end_ns=end["m1"]),
                   clock=end)
    return on_time


def drain_unknown_children(journal, takeover, known_pids, holder_pid, once=False):
    """Inspect adopted zombies without assigning an unproved role or signalling a numeric PID."""
    import time
    deadline = takeover.deadline
    while time.monotonic_ns() < deadline:
        begin = journal.next_clock()
        try:
            result = os.waitid(os.P_ALL, 0, os.WEXITED | os.WNOWAIT | os.WNOHANG)
        except ChildProcessError:
            return
        end = journal.next_clock()
        if not result or result.si_pid == 0 or result.si_pid in known_pids:
            if once:
                return
            left = deadline - end["m1"]
            if left > 0:
                time.sleep(min(left, 1_000_000) / 1_000_000_000)
            continue
        pid = result.si_pid
        wait = dict(op="waitid", object="adopted_child", cut="takeover", begin_clock=begin, end_clock=end,
                    begin_ns=begin["m1"], end_ns=end["m0"], rc=0, errno=None)
        origin = journal.append("native", {"call": wait}, begin=wait["begin_ns"], through=wait["end_ns"], clock=end)
        # Preserve the returned WNOWAIT values before inspecting inherited disarms.
        known = dict(si_pid=pid, si_code=result.si_code, si_status=result.si_status, wait_ref=origin)
        evidence = missing_data("full_adopted_birth", "takeover", "bound birth", known, origin, "B4")
        evidence.update(operation="waitid", source="driver", native_rc=wait["rc"])
        journal.append("missing", evidence)
        deadline = takeover.acquire(pid)
        require(wait["end_ns"] <= deadline, "adopted_wait_deadline", deadline, dict(call=wait, **known))
        if time.monotonic_ns() >= deadline:
            break
        proc = Path(f"/proc/{pid}")
        def identity():
            raw = (proc / "stat").read_bytes()
            fields = raw.rsplit(b") ", 1)[1].split()
            return [int(raw.split(b" ", 1)[0]), int(fields[1]), int(fields[19]), (proc / "ns/pid").stat().st_ino]
        before = identity()
        equal("adopted_real_parent", [pid, os.getpid()], before[:2])
        equal("adopted_namespace", Path("/proc/self/ns/pid").stat().st_ino, before[3])
        if time.monotonic_ns() >= deadline:
            break
        fd, call = timed_native(journal.next_clock, "pidfd_open", "adopted_child", "takeover",
                                lambda: os.pidfd_open(pid, 0), int)
        try:
            equal("adopted_identity_across_open", before, identity())
            q = journal.append("native", {"call": call}, begin=call["begin_ns"], through=call["end_ns"],
                               clock=call["end_clock"])
            role = "holder" if pid == holder_pid else "pending_child"
            actual = dict(pid=pid, ppid=before[1], start_ticks=before[2], pidns_ino=before[3],
                          wait_ref=origin, pidfd_ref=q, si_pid=pid, si_code=result.si_code, si_status=result.si_status)
            evidence = missing_data("full_adopted_birth", "takeover", "registered birth", actual, q, "B4")
            evidence.update(source="driver", operation="waitid", known_fields=[
                dict(field=k, value=v) for k, v in actual.items()])
            identity_ref = journal.append("missing", evidence)
            if time.monotonic_ns() >= deadline:
                break
            value, call = timed_native(journal.next_clock, "waitid", role, "takeover",
                                       lambda: os.waitid(os.P_PIDFD, fd, os.WEXITED | os.WNOWAIT | os.WNOHANG),
                                       lambda _: 0)
            if not value or value.si_pid == 0:
                raise Refusal("BLOCKED", "adopted_terminal", before, dict(call=call, si_pid=0, cutoff=deadline))
            equal("adopted_terminal", [pid, result.si_code, result.si_status],
                  [value.si_pid, value.si_code, value.si_status])
            ref = journal.append("terminal", dict(role=role, identity_ref=identity_ref, wait_owner=journal.actor,
                                                  waitid_call=call, si_pid=pid, si_code=value.si_code,
                                                  si_status=value.si_status),
                                 begin=call["begin_ns"], through=call["end_ns"], clock=call["end_clock"])
            require(call["end_ns"] <= deadline, "terminal_deadline", deadline, dict(call=call, **known))
            reap_terminal(journal, role, known, ref, deadline, "takeover")
        finally:
            os.close(fd)
        if once:
            return
    if once:
        return
    evidence = missing_data("adoption_coverage", "takeover", "all adopted children accounted",
                            dict(cutoff=deadline, scope="P_ALL", owner_reaped=[
                                pair["reap_ref"] for pair in takeover.accounted.values()]), journal.tip, "B4")
    evidence.update(source="driver", operation="waitid", unknown_through_ns=deadline)
    journal.append("missing", evidence)


class CleanupJournal:
    """Keep actual cleanup outcomes inspectable on stderr if the command original is lost."""

    def __init__(self, journal, available):
        self.original = journal
        self.available = available
        self.wait_refs = []
        self.kill_attempted = False
        self.actor = journal.actor
        self.next_clock = journal.next_clock

    @property
    def tip(self):
        return self.original.tip

    def append(self, kind, data, **origin):
        if kind == "kill":
            self.kill_attempted = True
        if self.available:
            try:
                ref = self.original.append(kind, data, **origin)
                if kind in ("terminal", "reap"):
                    self.wait_refs.append(ref)
                return ref
            except (OSError, Refusal) as failure:
                self.available = False
                print(canonical(dict(cut="cleanup_append", last_good=self.tip,
                                     failure=str(failure))).decode(), file=sys.stderr)
        print(canonical(dict(outside_original=True, kind=kind, data=data, origin=origin,
                             last_good=self.tip)).decode(), file=sys.stderr)
        return None


def driver_refusal_data(failure, tip, trigger, through):
    if failure.cut == "pre_writer_violation":
        frame = failure.actual["frame"]
        reason = dict(frame["data"], last_good=tip, last_cursor=tip["cursor_end"],
                      known_fields=[*frame["data"]["known_fields"],
                                    dict(field="received_frame", value=failure.actual)])
    else:
        reason = missing_data(failure.cut, "driver_disarm", failure.expected, failure.actual,
                              tip, "F6" if failure.disposition == "FAIL" else "B4")
        reason.update(source="driver", operation=failure.cut, unknown_from_ns=trigger, unknown_through_ns=through)
        if isinstance(failure.actual, dict) and {"departure_ref", "departure_ns"} <= failure.actual.keys():
            reason["known_fields"] = [dict(field=k, value=failure.actual[k]) for k in ("departure_ref", "departure_ns")]
    if failure.cut in ("barrier_peer_loss", "barrier_deadline") and isinstance(failure.actual, dict):
        reason["known_fields"] = [dict(field=k, value=v) for k, v in sorted(failure.actual.items())]
    if failure.cut in PARKED_VARIANTS or failure.cut == "parked_frame_capacity":
        reason["class"] = "B2"
        reason["known_fields"] = [dict(field=k, value=v) for k, v in sorted(failure.actual.items())]
    return reason


def disarm_trial(run, original, observations, failure, deadline, closed, close_barriers):
    clock = original.next_clock()
    effective = observations.pipes.deadline if observations else deadline
    trigger = min(clock["m1"], effective, deadline)
    if original.fd is None and closed and not original.poisoned:
        try:
            original.reopen(run, closed)
        except (OSError, Refusal) as exc:
            print(canonical(dict(cut="command_reopen", failure=str(exc), last_good=original.tip)).decode(),
                  file=sys.stderr)
    journal = CleanupJournal(original, original.fd is not None and not original.poisoned)
    reason = driver_refusal_data(failure, journal.tip, trigger, clock["m1"])
    ref = journal.append("violation" if failure.disposition == "FAIL" else "missing", reason, clock=clock)
    bootstrap = observations is None or observations.run_deadline_ns is None
    owners = {} if observations is None else {
        role: observations.live.get(role) or observations.terminal.get(role, {}).get("birth")
        for role in ("holder", "reader")}
    takeover = Takeover(run, original, journal, trigger, ref, deadline, bootstrap,
                        pins=observations.owner_pins if observations else None,
                        owners={k:v for k,v in owners.items() if v})
    try:
        # Publish the local cutoff before a parked role can see barrier EOF.
        takeover.acquire("entry", before_observe=close_barriers)
        if observations:
            handles = {k: v for k, v in observations.handles.items() if k not in observations.terminal}
            drain_adopted(journal, handles, takeover, observations.holder_pid)
            drain_unknown_children(journal, takeover, {child["birth"]["pid"] for child in handles.values()},
                                   observations.holder_pid)
    except (Refusal, OSError) as exc:
        problem = exc if isinstance(exc, Refusal) else Refusal("BLOCKED", "cleanup_native", "native success",
                                                                failure_operands("cleanup_native", exc))
        kind = "violation" if problem.disposition == "FAIL" else "missing"
        evidence = missing_data(problem.cut, "cleanup", problem.expected, problem.actual, journal.tip,
                                "F6" if kind == "violation" else "B4")
        evidence.update(source="driver", operation=problem.cut)
        journal.append(kind, evidence)
        raise
    finally:
        takeover.observe()
        counts = sourced_counts(takeover.rows)
        exited = takeover.accounted.get("subject")
        if exited:
            ref = exited["ref"]
            terminal = takeover.rows[ref["writer"]][ref["seq"] - 1][0]
            counts["exits"] = dict(source=ref["writer"], refs=[ref], value=1,
                                   from_ns=terminal["from_ns"], through_ns=terminal["through_ns"])
        end = original.next_clock()
        source_tips = {role: rows[-1][1] for role, rows in takeover.rows.items() if rows}
        partial = []
        for role in ("reader", "holder"):
            tip = source_tips.get(role)
            fields = dict(role=role, last_good=tip, read_failure=takeover.faults.get(role),
                          owner_reaped=[pair for pair in takeover.accounted.values() if pair["ref"]["writer"] == role])
            gap = missing_data("shutdown_coverage", "cleanup", "covered final interval", fields, journal.tip)
            gap.update(source=role, operation="read_original", unknown_from_ns=(
                max(r["through_ns"] for r, _ in takeover.rows[role]) if tip else None), unknown_through_ns=end["m1"])
            partial.append(journal.append("missing", gap))
        rechecks = {}
        for name in ("fd_recheck", "name_recheck"):
            checks = [r["data"][name] for r, _ in takeover.rows.get("reader", []) if r["kind"] == "shutdown"]
            rechecks[name] = next((value for value in reversed(checks) if value is not None), None)
            if rechecks[name] is None:
                missing = missing_data(name, "cleanup", "reader fixture recheck", None, journal.tip)
                missing.update(source="driver", operation="read_original", unknown_from_ns=trigger,
                               unknown_through_ns=end["m1"])
                partial.append(journal.append("missing", missing))
        journal.append("shutdown", dict(cut="bootstrap_blocked" if bootstrap else "cleanup", source_tips={**source_tips, "driver": journal.tip},
                                        counts=counts, uncovered=partial, **rechecks,
                                        wait_refs=journal.wait_refs + [pair[k] for pair in takeover.accounted.values()
                                                                      for k in ("ref", "reap_ref")],
                                        gate_disposition="unknown",
                                        kill_disposition="attempted" if journal.kill_attempted else "unissued_by_driver",
                                        end_ns=end["m1"]), clock=end)
        if journal.available:
            os.fsync(original.fd)
            os.fsync(run)


def seal_partial_close(journal, run, failure):
    """Preserve the available final original or its last good prefix on a refusal."""
    import fcntl
    if fcntl.fcntl(9, fcntl.F_GET_SEALS) & fcntl.F_SEAL_SEAL:
        return
    if os.fstat(9).st_size:
        flags = fcntl.F_SEAL_WRITE | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_GROW | fcntl.F_SEAL_SEAL
        fcntl.fcntl(9, fcntl.F_ADD_SEALS, flags)
        equal("partial_custody_seals", flags, fcntl.fcntl(9, fcntl.F_GET_SEALS))
        return
    custody = DriverOriginal("driver_custody", journal.actor, journal.boot, journal.operand, journal.next_clock)
    final = dict(last_good=journal.tip)
    if journal.fd is not None and not journal.poisoned:
        try:
            final["original"], final["close_call"] = journal.close_writer(run)
        except (Refusal, OSError) as exc:
            final["close_failure"] = str(exc)
    if journal.fd is None:
        try:
            final["self_inventory"] = census("driver", journal.actor, journal.next_clock(), journal.next_clock)
        except (OSError, Refusal) as exc:
            final["inventory_failure"] = str(exc)
    partial = missing_data("final_inventory", "post_close", "complete final custody", final, journal.tip)
    partial.update(source="driver", operation="final_close")
    ref = custody.append("missing", partial)
    reason = missing_data(failure.cut, "post_close", failure.expected, failure.actual, ref,
                          "F6" if failure.disposition == "FAIL" else "B4")
    reason.update(source="driver", operation="final_close")
    custody.append("violation" if failure.disposition == "FAIL" else "missing", reason)
    seal_custody(9, b"".join(raw for raw, _ in custody.pending))


def finalize_driver(observations, deadline, custody):
    journal = observations.journal
    on_time = driver_shutdown(observations, deadline)
    seal_final_close(journal, observations.run, observations.original_ids(), list(observations.terminal.values()), custody)
    completion = journal.next_clock()["m1"]
    print(canonical(dict(stage="final_custody", sealed=True, end_ns=completion,
                         run_deadline_ns=deadline, shutdown_on_time=on_time)).decode())
    return 0 if on_time and completion <= deadline else 2


def reviewed_trial(dfd, operand, journal, manifest):
    import contextlib
    try:
        run, deadline = claim_files(dfd, journal)
    except (Refusal, OSError, ValueError, KeyError, TypeError, KeyboardInterrupt) as exc:
        report_prelaunch_shutdown("claim", exc)
        raise
    closed = observations = None
    releases = contextlib.ExitStack()
    with contextlib.ExitStack() as lifetime:
        lifetime.callback(os.close, run)
        lifetime.callback(releases.close)
        def trial():
            nonlocal closed, observations
            establish_subreaper(journal)
            # Release fds forwarded into the holder immediately on fork return.
            with contextlib.ExitStack() as child_ends:
                inputs, outputs, inherited = {}, {}, {}
                for role in ("holder", "reader"):
                    child_in, driver_out = os.pipe2(os.O_CLOEXEC)
                    child_ends.callback(os.close, child_in)
                    releases.callback(os.close, driver_out)
                    driver_in, child_out = os.pipe2(os.O_CLOEXEC)
                    child_ends.callback(os.close, child_out)
                    lifetime.callback(os.close, driver_in)
                    inputs[role], outputs[role] = driver_out, driver_in
                    inherited[role] = (child_in, child_out)
                def staging_call(op, target, operation, result_code):
                    value, call = timed_native(journal.next_clock, op, target, "holder_image_staging",
                                               operation, result_code)
                    journal.append("native", {"call": call}, begin=call["begin_ns"],
                                   through=call["end_ns"], clock=call["end_clock"])
                    return value

                def stage_holder_image():
                    build = staging_call("openat", "build", lambda: private_dir(dfd, "build"), int)
                    try:
                        image = staging_call("openat", "build/holder", lambda: os.open(
                            "holder", os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=build), int)
                        child_ends.callback(staging_call, "close", "build/holder", lambda: os.close(image), lambda _: 0)
                        with os.fdopen(image, "rb", closefd=False) as binary:
                            actual = dict(stat=file_stat(os.fstat(image)), mnt_id=fd_mount(image),
                                          bytes=os.fstat(image).st_size, sha256=hashlib.file_digest(binary, "sha256").hexdigest())
                        compare_stage_file("holder_exec_pin", manifest["images"]["holder"]["file"], actual)
                        return image
                    finally:
                        staging_call("close", "build", lambda: os.close(build), lambda _: 0)

                pipes = BarrierPipes(outputs, inputs, deadline)
                closed, image = temporary_close(journal, run, stage_holder_image)
                pipes.remaining()
                pid, call = timed_native(journal.next_clock, "fork", "holder", "holder_create",
                                         lambda: fork_exec(image, dfd, *inherited["holder"], *inherited["reader"]), int)
                journal.launches.append(pid)
                observations = ParkObservations(journal, run, manifest, pid, closed, pipes)
                journal.append("native", {"call": call}, begin=call["begin_ns"], through=call["end_ns"],
                               clock=call["end_clock"])
            def end_ack_wait():
                pipes.deadline = observations.run_deadline_ns
            service_barriers(pipes, observations, lambda role: wait_principal(role, observations, observations.run_deadline_ns),
                             end_ack_wait)
            closed = None
            return finalize_driver(observations, observations.run_deadline_ns, 9)
        def refuse(failure):
            try:
                absolute = observations.run_deadline_ns if observations and observations.run_deadline_ns is not None else deadline
                disarm_trial(run, journal, observations, failure, absolute, closed or journal.closed_original, releases.close)
            finally:
                seal_partial_close(journal, run, failure)
        try:
            return supervised_trial(trial, refuse)
        finally:
            if observations:
                for child in observations.handles.values():
                    os.close(child["pidfd"])
            if journal.fd is not None:
                os.close(journal.fd)
                journal.fd = None


def failure_operands(cut, exc):
    if isinstance(exc, Refusal):
        return dict(operation=exc.cut, target=cut, expected=exc.expected, actual=exc.actual,
                    disposition=exc.disposition)
    tb = exc.__traceback__
    while tb and tb.tb_next:
        tb = tb.tb_next
    fn = tb.tb_frame if tb else None
    values = {}
    if fn:
        for name in ("op", "role", "target", "pid", "fd", "name", "item", "field", "stage", "cut", "deadline"):
            value = fn.f_locals.get(name)
            if type(value) in (int, str):
                values[name] = value
    return dict(operation=values.get("op", fn.f_code.co_name if fn else cut),
                target=getattr(exc, "filename", None) or values.get("target") or values.get("role") or cut,
                line=tb.tb_lineno if tb else None, values=values, error=type(exc).__name__,
                errno=getattr(exc, "errno", None), detail=str(exc))


def report_prelaunch_shutdown(cut, failure):
    # Competing callers have no custody over the spent claim's original.
    import time
    data = dict(cut=cut, source_tips={}, counts=sourced_counts({}), uncovered=[failure_operands(cut, failure)],
                fd_recheck=None, name_recheck=None, wait_refs=[], gate_disposition="unissued_by_driver",
                kill_disposition="unissued_by_driver", end_ns=time.monotonic_ns())
    print(canonical(dict(outside_original=True, kind="shutdown", data=data)).decode(), file=sys.stderr)


def measure_once(dfd):
    try:
        raw_length = need(os.getenv("D3A_REVIEW_BYTES"), "issued_review_length", "issued implementation review length")
        require(re.fullmatch(r"[1-9][0-9]{0,6}", raw_length), "issued_review_length", "positive decimal", raw_length)
        issued = dict(bytes=int(raw_length), sha256=digest(need(os.getenv("D3A_REVIEW_SHA256"),
                                                                "issued_review_sha256", "issued review digest")))
        operand, driver, manifest = measurement_inputs(dfd, issued)
        equal("prior_launch_count", 0, len(driver.launches))
        operand["custody_identity"] = custody_slot(9)
    except (Refusal, OSError, ValueError, KeyError, TypeError, KeyboardInterrupt) as exc:
        report_prelaunch_shutdown("preflight", exc)
        raise
    return reviewed_trial(dfd, operand, driver, manifest)


def main(argv):
    os.umask(0o077)
    try:
        if len(argv) != 2 or argv[0] not in ("prepare", "controls", "measure-once", "verify"):
            raise Refusal("BLOCKED", "stage", "fixture stage and fixed root", None)
        equal("worktree", str(ROOT), os.getcwd())
        equal("journal_path", str(JOURNAL), argv[1])
        fd = os.open(JOURNAL, DIRECTORY)
        try:
            equal("journal_owner", os.getuid(), os.fstat(fd).st_uid)
            equal("journal_mode", 0o700, stat.S_IMODE(os.fstat(fd).st_mode))
            return {"prepare": prepare, "controls": controls, "measure-once": measure_once,
                    "verify": verify_stage}[argv[0]](fd) or 0
        finally:
            os.close(fd)
    except Refusal as exc:
        print(canonical(dict(disposition=exc.disposition, cut=exc.cut,
                             expected=exc.expected, actual=exc.actual)).decode(), file=sys.stderr)
        return 2
    except OSError as exc:
        print(canonical(dict(disposition="BLOCKED", operation=argv[:1], errno=exc.errno)).decode(),
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
