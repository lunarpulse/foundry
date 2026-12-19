"""Offline D3(a) byte/proof, capacity, and verifier input comparisons."""
import ast
import copy
import re
import importlib.util
import itertools
import os
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("d3a_parent", ROOT / "scripts/b4/d3a/parent.py")
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)


def emitter_body(role, name):
    source = (ROOT / f"scripts/b4/d3a/{role}.c").read_text()
    definition = re.search(r"^[\w *]+\b" + name + r"\([^;{}]*\)\s*\{", source, re.M)
    return source[definition.end():].split("\n}", 1)[0]


def render_emission(body, flags, value):
    """Interpret the literal writes and braced Boolean branches in a C emission block."""
    token = re.compile(r'\s*(?:if\s*\(([^()]*)\)\s*\{|(else)\s*\{|(\})|(\w+)\(([^;]+)\);)')
    active = [True]
    last = None
    parts = []
    pos = 0
    while body[pos:].strip():
        match = token.match(body, pos)
        if match is None:
            raise AssertionError("unsupported C emission: " + body[pos:pos + 60])
        pos = match.end()
        condition, alternate, close, fn, args = match.groups()
        if condition:
            terms = [term.strip() for term in condition.split("&&")]
            branch = all((not flags[t[1:]]) if t.startswith("!") else flags[t] for t in terms)
            active.append(active[-1] and branch)
        elif alternate:
            active.append(active[-1] and not last)
        elif close:
            last = active.pop()
        elif active[-1]:
            dest, expr = args.split(",", 1)
            if dest not in ("b", "&b"):
                raise AssertionError(dest)
            parts.append(ast.literal_eval(expr).encode("ascii") if fn == "LIT" else d.canonical(value(fn, expr)))
    if active != [True]:
        raise AssertionError("unclosed C branch")
    return b"".join(parts)


def wire_operands():
    ack = d.control_packet()
    gen = d.genesis("reader")
    slot = dict(number=3, fdinfo_ino=7, fdinfo_mnt_id=4, fdinfo_flags=os.O_CLOEXEC, cloexec=True,
                target_stat_dev=1, target_stat_ino=7, target_mode=0o100600)
    ack["fd"] = dict(generation_ref=gen, slot=slot)
    common = {key: ack[key] for key in ("boot", "challenge", "deadline_ns", "domain", "held", "holder",
              "reader", "run_nonce", "schema_version", "stimulus_nonce", "subject", "tid")}
    response = dict(common, kind="consumed", ack_sha256=d.sha(d.canonical(ack)), registration=ack["reg"],
                    consume=d.genesis("holder"), consume_durable=dict(d.genesis("holder"), seq=2), consumed_ns=99)
    return ack, response


class OfflineFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.design = (d.JOURNAL / "design.txt").read_bytes()
        manifest = d.decode_row((d.JOURNAL / "build/manifest.json").read_bytes())
        inventory, cls.pairs = d.frozen_inventory(cls.design, manifest)
        cls.names = list(inventory)

    def refusal(self, disposition, cut, fn, *args):
        with self.assertRaises(d.Refusal) as raised:
            fn(*args)
        error = raised.exception
        self.assertEqual((disposition, cut), (error.disposition, error.cut))
        return error

    def test_design_binding(self):
        self.assertEqual(d.sha(self.design), d.DESIGN_SHA256)
        self.assertEqual(len(self.design.splitlines()), 426)
        fd = os.open(d.JOURNAL, d.DIRECTORY)
        try:
            raw, _, acceptance, _ = d.accepted_design(fd)
            self.assertEqual(raw, self.design)
            self.assertEqual(acceptance["decision"], "ACCEPTED")
        finally:
            os.close(fd)

    def test_predecessor_refusals_at_preflight(self):
        import tempfile
        from unittest.mock import patch
        stages = ("design_review", "prepare", "controls", "implementation_review")
        paths = {stage: d.projection_origin(stage, "bytes")[1] for stage in stages}
        review_raw = (d.JOURNAL / paths["design_review"]).read_bytes()
        impl = dict(date="2026-12-16", decision="ACCEPTED")
        with tempfile.TemporaryDirectory(dir=d.JOURNAL) as scratch:
            root = Path(scratch)
            for name in ("review", "build", "controls"):
                (root / name).mkdir(mode=0o700)
            def install(path, raw):
                (root / path).write_bytes(raw)
                (root / path).chmod(0o600)
            install("design.txt", self.design)
            inputs = dict(design_review=review_raw, prepare=d.framed({"decision": "COMPLETED"}),
                          controls=d.canonical([]), implementation_review=d.framed(impl))
            for stage, raw in inputs.items():
                install(paths[stage], raw)
            fd = os.open(root, d.DIRECTORY)
            def issued(raw):
                return dict(bytes=len(raw), sha256=d.sha(raw))
            try:
                for stage, path in paths.items():
                    with self.subTest(stage=stage):
                        (root / path).unlink()
                        # Early reads use the real checked_manifest. Later reads start
                        # immediately after that already-verified prepare boundary.
                        if stage in ("design_review", "prepare"):
                            live = self.refusal("BLOCKED", "predecessor_open", d.measurement_inputs, fd, {})
                        else:
                            with patch.object(d, "checked_manifest", return_value=(self.design, {}, {})):
                                live = self.refusal("BLOCKED", "predecessor_open", d.measurement_inputs,
                                                    fd, issued(inputs["implementation_review"]))
                        control = self.refusal("BLOCKED", "predecessor_open", d.prerequisite_control,
                                               "missing_predecessor." + stage)
                        self.assertEqual((path, live.actual), (control.expected, control.actual["comparison"]))
                        install(path, inputs[stage])
                design_review = d.decode_row(review_raw)
                del design_review["date"]
                install(paths["design_review"], d.framed(design_review))
                live = self.refusal("BLOCKED", "review_date", d.measurement_inputs, fd, {})
                control = self.refusal("BLOCKED", "review_date", d.prerequisite_control, "missing_acceptance.design")
                self.assertEqual((live.expected, live.actual), (control.expected, control.actual["comparison"]))
                install(paths["design_review"], review_raw)
                del impl["date"]
                raw = d.framed(impl)
                install(paths["implementation_review"], raw)
                with patch.object(d, "checked_manifest", return_value=(self.design, {}, {})):
                    live = self.refusal("BLOCKED", "implementation_date", d.measurement_inputs, fd, issued(raw))
                control = self.refusal("BLOCKED", "implementation_date", d.prerequisite_control,
                                       "missing_acceptance.implementation")
                self.assertEqual((live.expected, live.actual), (control.expected, control.actual["comparison"]))
            finally:
                os.close(fd)

    def test_missing_claim_reopens_at_completion_check(self):
        for field, op in d.CLAIM_CALLS.items():
            with self.subTest(field=field):
                exc = self.refusal("BLOCKED", "claim_completion", d.prerequisite_control,
                                   "missing_claim." + field.removesuffix("_call"))
                partial = exc.actual["comparison"]["claim"]
                self.assertEqual([field], exc.actual["comparison"]["missing"])
                self.assertEqual(set(d.CLAIM_CALLS) - {field}, set(partial) & d.CLAIM_CALLS.keys())
                size = partial["operand_ref"]["bytes"]
                complete = dict(partial)
                t = 1 + 2 * list(d.CLAIM_CALLS).index(field)
                complete[field] = dict(d.synthetic_call(op, "run" if field == "dir_sync" else "claimed", t,
                                           {"open_call": 6, "write_call": size}.get(field, 0)),
                                       cut="claim_" + field.removesuffix("_call"))
                d.claim_completions(complete, size)
                driver = d.Synthetic("driver")
                driver.append("claim", complete)
                row = d.decode_row(driver.data())
                del row["data"][field]
                outcome = d.verify_original_bytes({"driver": d.framed(row)})
                original = next(r for r in outcome["row_decisions"] if r["predicate"] == "original_driver")
                self.assertEqual(("BLOCKED", exc.cut, exc.actual["comparison"]),
                                 (original["disposition"], original["reason"], original["actual"]))
        partial["write_call"]["rc"] += 1
        self.refusal("FAIL", "claim_completion", d.claim_completions, partial, size)

    def test_missing_journal_uses_file_open(self):
        import errno
        import tempfile
        with tempfile.TemporaryDirectory(dir=d.JOURNAL) as scratch:
            fd = os.open(scratch, d.DIRECTORY)
            try:
                for writer in ("driver", "reader", "holder"):
                    leaf = "commands.jsonl" if writer == "driver" else "events.jsonl"
                    def read():
                        return d.read_leaf(fd, leaf, d.STREAM_MAX, 0o600)
                    missing = self.refusal("BLOCKED", "open_read", d.journal_access, writer, read)
                    injected = self.refusal("BLOCKED", "open_read", d.prerequisite_control,
                                            "missing_journal." + writer)
                    self.assertEqual((writer, {"errno": errno.ENOENT}), (missing.expected, missing.actual))
                    self.assertEqual((missing.expected, missing.actual), (injected.expected, injected.actual["comparison"]))
                    stream = d.Synthetic(writer)
                    stream.append("native", dict(call=d.synthetic_call("read", "fixture", 1, 1)))
                    d.exclusive_leaf(fd, leaf, stream.data())
                    self.assertEqual(stream.refs[-1], d.verified_stream(d.journal_access(writer, read)[0], writer)[-1][1])
                    os.unlink(leaf, dir_fd=fd)
            finally:
                os.close(fd)

    def test_partial_origin_clock_reopens_with_known_readings(self):
        reader = d.Synthetic("reader")
        reader.append("native", dict(call=d.synthetic_call("read", "fixture", 2, 1)), through=4)
        row = d.decode_row(reader.data())
        row["clock"] = d.synthetic_clock(4, 4)
        d.origin_clocks(d.verified_stream(d.framed(row), "reader"))
        for field in ("m0", "r", "b", "m1"):
            partial = copy.deepcopy(row)
            del partial["clock"][field]
            live = self.refusal("BLOCKED", "clock", d.verified_stream, d.framed(partial), "reader")
            control = self.refusal("BLOCKED", "clock", d.prerequisite_control, "missing_clock." + field)
            self.assertEqual(dict(sample=partial["clock"], missing=[field]), live.actual)
            self.assertEqual(live.actual, control.actual["comparison"])
        clock = dict(row["clock"], m1=row["clock"]["m0"] + 5_000_001)
        del clock["r"]
        self.refusal("FAIL", "clock_bracket", d.check_clock, clock)

    def test_syscall_info_result_in_reopened_clone_return(self):
        control = self.refusal("BLOCKED", "PTRACE_GET_SYSCALL_INFO", d.prerequisite_control, "missing_capability")
        stop = control.actual["comparison"]
        self.assertNotIn("info_len", stop)
        self.assertEqual(1, stop["entry_ref"]["seq"])
        self.assertEqual(3, control.actual["last_good"]["seq"])
        for present in (False, True):
            stream = d.Synthetic("reader")
            stream.append("birth_stop", dict(task={}, observed_child_pid=17,
                          stop=dict(wait_tid=17, event_code=128, raw_wait_status=0x80057f), stop_ns=3))
            native = dict(stop, info_len=33) if present else stop
            stream.append("clone_return", dict(creator=d.synthetic_birth("launcher", 16), stop_ns=4,
                          child_pid_from_return=17, stop=native))
            rows = d.verify_original_bytes({"reader": stream.data()})["row_decisions"]
            result = next(r for r in rows if r["predicate"] == "clone_result")
            self.assertEqual("PASS" if present else "BLOCKED", result["disposition"])
            if not present:
                self.assertEqual(control.cut, result["reason"])
                self.assertEqual(stop, result["actual"][-1]["value"])

    def test_unreturned_call_supervised_at_writer_close(self):
        from unittest.mock import patch
        failure = self.refusal("BLOCKED", "barrier_deadline", d.partial_control, "unreturned_call")
        seen = failure.actual
        self.assertIsNone(seen["completion"])
        begin = seen["last_begin"]
        wait_ms = (seen["cutoff"] - begin["begin_ns"] + 999_999) // 1_000_000
        self.assertEqual(begin["begin_ns"] + wait_ms * 1_000_000, seen["comparison"])
        self.assertEqual(("close", "events.jsonl", 4), (begin["op"], begin["object"], begin["begin_ns"]))
        self.assertTrue({"rc", "errno", "end_ns", "end_clock"}.isdisjoint(begin))
        completion = dict(rc=0, errno=None, end_ns=5, end_clock=d.synthetic_clock(5, 5))
        role, frame = d.await_close_completion(begin, completion, seen["last_good"], seen["cutoff"])
        self.assertEqual(("reader", "writer_close", {**begin, **completion}), (role, frame["barrier"], frame["close_call"]))
        with patch("time.monotonic_ns", return_value=seen["comparison"]):
            live = self.refusal("BLOCKED", "barrier_deadline", d.BarrierPipes({}, {}, seen["cutoff"]).receive)
        self.assertEqual((live.expected, live.actual), (failure.expected, seen["comparison"]))
        self.refusal("FAIL", "native_call", d.one_call, begin)

    def test_disarmed_resume_in_release_authority_decision(self):
        rejected = self.refusal("FAIL", "disarmed_resume", d.accounting_control, "unauthorized_continuation")
        issue = rejected.actual["comparison"]["resume"]
        self.assertEqual(("trace_step", 24, 0), (issue["purpose"], issue["request"], issue["resume_rc"]))
        for disarmed in (False, True):
            reader = d.Synthetic("reader")
            q = reader.append("stop", dict(stop=dict(wait_tid=17, raw_wait_status=0x857f, event_code=0), stop_ns=6))
            if disarmed:
                reader.append("disarm", dict(cause_ref=q, start_ns=10, cleanup_deadline_ns=2_000_000_010))
            reader.append("resume", dict(issue, stop_ref=q))
            rows = d.verify_original_bytes({"reader": reader.data()})["row_decisions"]
            result = next(r for r in rows if r["predicate"] == "release_authority")
            self.assertEqual("FAIL" if disarmed else "PASS", result["disposition"])
            if disarmed:
                self.assertEqual(rejected.cut, result["reason"])
                self.assertEqual(reader.refs[-2], result["actual"]["disarm_ref"])
        subject = d.synthetic_birth("subject", 17)
        reader = d.Synthetic("reader")
        q = reader.append("disarm", dict(cause_ref=d.genesis("reader"), start_ns=10,
                                        cleanup_deadline_ns=2_000_000_010))
        event = reader.append("exit_event", dict(stop=dict(wait_tid=17, raw_wait_status=0x6057f,
                              event_code=6, event_msg=9), stop_ns=11),
                              subject=subject, begin=11, through=11)
        reader.append("resume", dict(issue, purpose="exit_only", request=7, stop_ref=event),
                      subject=subject, begin=12, through=13)
        rows = d.verified_stream(reader.data(), "reader")
        d.check_release_authority(rows, [])
        resume = rows[-1][0]["data"]
        for key, value in (("stop_ref", q), ("request", 24)):
            with self.subTest(key=key):
                original = resume[key]
                resume[key] = value
                self.refusal("FAIL", "disarmed_resume", d.check_release_authority, rows, [])
                resume[key] = original

    def test_canonical_bytes(self):
        for malformed in (b'{"b":0,"a":1}', b'{"a": 1}', b'{"a":-0}', b'{"a":0.0}',
                          b'{"a":true,"a":true}', b'{"a":{"b":1,"b":2}}',
                          b'{"a":"\\u0061"}', b'{"a":"\\n"}', b'{}\r', b'{}\n\n'):
            with self.subTest(malformed=malformed), self.assertRaises(d.Refusal):
                d.decode_row(malformed + b"\n")
        self.refusal("BLOCKED", "torn_final_row", d.decode_row, b"{}")
        self.assertEqual({"a": [True, None, 3]}, d.decode_row(b'{"a":[true,null,3]}\n'))

    def test_stop_json_emission_paths(self):
        body = emitter_body("reader", "stop_json")
        ref = d.genesis("reader")
        operands = {"s->info.arch": 0xc000003e, "s->info.entry.args[0]": 3, "entry": ref,
                    "s->event": 0, "s->event_msg": 0, "s->info_len": 80, "s->info.instruction_pointer": 4198402,
                    "s->info.entry.nr": 3, "s->info.op": 1, "(unsigned)s->status": 34175,
                    "s->info.exit.rval": 0, "site": "subject_close", "s->tid": 41}
        for bits in itertools.product((False, True), repeat=5):
            flags = dict(zip(("syscall", "held", "entry", "message", "s->info.exit.is_error"), bits))
            with self.subTest(flags=flags):
                raw = render_emission(body, flags, lambda fn, expr: operands[expr])
                stop = d.load_canonical(raw)
                self.assertEqual(flags["syscall"] and flags["held"], "arg0" in stop)
                self.assertEqual(flags["syscall"] and flags["entry"], "entry_ref" in stop)
                if flags["syscall"] and flags["held"]:
                    wrong = raw.replace(b'"arch":3221225534,"arg0":3', b'"arg0":3,"arch":3221225534')
                    self.refusal("FAIL", "encoding", d.load_canonical, wrong)

    def test_wire_packet_emission_both_directions(self):
        body = emitter_body("holder", "wire_packet")
        body = body[body.index('LIT(b,"{");'):body.index("    if (b->error")]
        ack, response = wire_operands()
        origins = dict(zip(("r->binding.boot", "r->challenge", "limit", "&t->held", "&r->binding.holder",
                            "&r->binding.reader", "r->binding.run", "r->binding.stimulus", "&r->binding.subject",
                            "r->tid", "&r->registration", "&t->arm", "&t->durable", "&r->generation,&r->slot",
                            "t->fsynced_ns", "t->stop_ns", "t->ack_hash", "&t->consume", "&t->consume_durable",
                            "t->consumed_ns"),
                           [ack[k] for k in ("boot", "challenge", "deadline_ns", "held", "holder", "reader",
                            "run_nonce", "stimulus_nonce", "subject", "tid", "reg", "arm", "durable", "fd",
                            "fsynced_ns", "stop_ns")] + [response[k] for k in
                            ("ack_sha256", "consume", "consume_durable", "consumed_ns")]))
        for reply, expected in ((False, ack), (True, response)):
            origins['response ? "consumed" : "ack"'] = expected["kind"]
            raw = render_emission(body, {"response": reply}, lambda fn, expr: origins[expr])
            packet = dict(length=len(raw), hex=raw.hex(), sha256=d.sha(raw))
            self.assertEqual(expected, d.packet_bytes(packet, expected["kind"]))
            self.refusal("FAIL", "packet_digest", d.packet_bytes, dict(packet, sha256=d.sha(raw + b"x")), expected["kind"])

    def test_receipt_publication_from_c_payloads(self):
        receipt_body = emitter_body("holder", "receipt_json").split(";", 1)[1]
        publish = emitter_body("holder", "publish_receipt")
        sync_body = publish.rsplit("b = payload_buffer();", 1)[1].split("if (emit_enrolled", 1)[0]
        for role, marker_kind, receipt_kind, send_kind in (("reader", "held_close", "durable", "ack_sent"),
                                                          ("holder", "consumed", "consume_durable", "response_sent")):
            stream = d.Synthetic(role)
            gen = d.genesis(role)
            def row(kind, data):
                ref = stream.append(kind, data)
                return d.decode_row(stream.rows[-1]), ref
            if role == "holder":
                marker_data = dict(ack_received_ref=gen, ack_sha256=d.sha(b"packet"), challenge=d.sha(b"challenge"),
                                   checked_ns=1, deadline_ns=100, held_ref=gen, received_ns=1, registration_ref=gen)
            else:
                task = dict(proc_tid=41, stat_pid=41, stat_ppid=12, stat_start_ticks=141, stat_state="t",
                            status_tgid=41, status_tracer_pid=12, pidns_ino=9, mntns_ino=11, pidfd_live=True)
                slot = dict(number=3, fdinfo_ino=7, fdinfo_mnt_id=4, fdinfo_flags=os.O_CLOEXEC, cloexec=True,
                            target_stat_dev=1, target_stat_ino=7, target_mode=0o100600)
                image_stat = dict(dev=1, gid=1000, ino=6, mode=0o100700, mtime_nsec=4, mtime_sec=7,
                                  nlink=1, size=8, uid=1000)
                marker_data = dict(exe=dict(bytes=8, mnt_id=4, sha256=d.sha(b"subject!"), stat=image_stat),
                                   fd=dict(generation_ref=gen, slot=slot), proc_syscall_arg0=3, proc_syscall_nr=3,
                                   registration_ref=gen, stop=dict(arch=0xc000003e, arg0=3, event_code=0, info_len=80,
                                   ip=4198402, nr=3, op=1, raw_wait_status=34175, site_id="subject_close", wait_tid=41),
                                   stop_ns=1, task=task)
            marker = row(marker_kind, marker_data)
            n = marker[1]["through_len"]
            origin = dict(writer=role, path=f"run/{role}/events.jsonl", dev=1, ino=7, mnt_id=4, dir_dev=1,
                          dir_ino=6, offset=0, ref=marker[1], length=n, sha256=marker[1]["through_sha256"])
            def call(op, target, cut, t, rc):
                return dict(d.synthetic_call(op, target, t, rc), cut=cut)
            args = {'append,"write","events.jsonl",consume ? "consumed" : "held_close"':
                        call("write", "events.jsonl", marker_kind, 1, n),
                    '&r->file_sync,"fsync","events.jsonl",cut': call("fsync", "events.jsonl", receipt_kind, 3, 0),
                    '&r->dir_sync,"fsync",ref->writer,cut': call("fsync", role, receipt_kind, 5, 0),
                    '&r->readback.read_call,"pread","events.jsonl",cut': call("pread", "events.jsonl", receipt_kind, 7, n),
                    'pin,ref': origin, 'r->dir_sync.end.m0': 6, 'r->readback.read_call.end.m0': 8,
                    'r->readback.actual.length': n, 'r->readback.actual.digest': origin["sha256"]}
            raw = render_emission(receipt_body, {"consume": role == "holder"}, lambda fn, expr: args[expr])
            receipt = row(receipt_kind, d.load_canonical(raw))
            receipt_size = len(stream.rows[-1])
            natives = []
            for i, target in enumerate(("events.jsonl", role)):
                args = {'&syncs[i],"fsync",i ? j->tip.writer : "events.jsonl",kind':
                        call("fsync", target, receipt_kind, 11 + i * 2, 0),
                        '&append,"write","events.jsonl",kind': call("write", "events.jsonl", receipt_kind, 9, receipt_size)}
                raw = render_emission(sync_body, {"i == 0": i == 0}, lambda fn, expr: args[expr])
                natives.append(row("native", d.load_canonical(raw)))
            ack, response = wire_operands()
            if role == "holder":
                response.update(consume=marker[1], consume_durable=receipt[1], consumed_ns=6)
            else:
                ack.update(held=marker[1], durable=receipt[1], fsynced_ns=6)
            packet = d.canonical(response if role == "holder" else ack)
            data = dict(held_ref=marker[1], io=call("sendmsg", "socket", send_kind, 15, len(packet)),
                        packet=dict(length=len(packet), hex=packet.hex(), sha256=d.sha(packet)),
                        peer_socket_ref=gen, registration_ref=gen, sent_ns=15)
            if role == "holder":
                data["consume_ref"] = marker[1]
            sent = row(send_kind, data)
            rows = [marker, receipt, *natives, sent]
            observed = d.receipt_durability(rows, marker, receipt, sent, 18)
            self.assertEqual([n, 0, 0, n, receipt_size, 0, 0, len(packet)], [c["rc"] for c in observed])
            for cut, bad in (("receipt_operation", call("write", "events.jsonl", receipt_kind, 9, receipt_size - 1)),
                             ("receipt_order", call("write", "events.jsonl", receipt_kind, 7, receipt_size))):
                changed = copy.deepcopy(rows)
                changed[2][0]["data"]["receipt_append_call"] = bad
                self.refusal("FAIL", cut, d.receipt_durability, changed, marker, receipt, sent, 18)

    def test_manifest_projection_sources(self):
        observed = {}
        def observe(op, path, operation, result_code):
            value = operation()
            observed[op, path] = result_code(value)
            return value
        fd = os.open(d.JOURNAL, d.DIRECTORY)
        try:
            projections = {}
            _, manifest, _ = d.checked_manifest(fd, measured=projections, observe=observe)
        finally:
            os.close(fd)
        expected, actual = d.named_pins(manifest), d.named_pins(projections)
        for (stage, item), frozen in expected.items():
            if frozen is None or stage == "design":
                continue
            with self.subTest(stage=stage, item=item):
                self.assertEqual(frozen, actual[stage, item])
                op, path = d.projection_origin(stage, item)
                if stage not in ("recipe", "rubric"):  # supplied by the separate preflight predecessor read
                    self.assertIn((op, path), observed)
        pin = d.stage_data("elf", "subject.bytes", actual["elf", "subject.bytes"])
        pin["actual_source"] = "build/subject"
        pin["read_call"] = dict(d.synthetic_call("pread", "build/subject", 1, pin["actual"]), cut="preflight")
        for source, status in (("build/subject", "PASS"), ("build/reader", "FAIL")):
            driver = d.Synthetic("driver")
            driver.append("stage_pin", dict(pin, read_call=dict(pin["read_call"], object=source)))
            outcome = d.verify_original_bytes({"driver": driver.data()})
            result, = [r for r in outcome["row_decisions"] if r["predicate"] == "elf.subject.bytes"]
            self.assertEqual(status, result["disposition"])
            pair = next(r["value"] for r in result["actual"] if r["predicate"] == "pin_source_call")
            self.assertEqual(source, pair[1])

    def test_partial_handoff_copy_before_decode(self):
        fd = os.memfd_create("fixture-offline-prefix", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
        try:
            identity = d.custody_slot(fd)
            stream = d.Synthetic("driver_custody")
            stream.append("native", {"call": d.synthetic_call("read", "fixture", 1)})
            raw = stream.data() + b'{"actor"'
            # Model an interrupted writer directly. The normal producer validates
            # complete rows before it writes its own successful handoff.
            self.assertEqual(len(raw), os.write(fd, raw))
            copies, observed = [], {}
            self.refusal("BLOCKED", "torn_final_row", d.final_custody, fd, identity, copies, observed)
            self.assertEqual(0, observed["seals"])
            self.assertEqual(len(raw), observed["size"])
            self.refusal("FAIL", "driver_custody_seals", d.check_handoff_seals, observed)
            self.assertEqual(raw, b"".join(bytes.fromhex(c["bytes_hex"]) for c in copies))
            self.assertEqual(d.sha(raw), copies[0]["sha256"])
        finally:
            os.close(fd)

    def test_alias_file_range(self):
        image = b"abcd"
        pin = dict(stat=dict(dev=2, ino=4), sha256=d.sha(image), bytes=4)
        selected = dict(dev=2, ino=4, file_offset=0, start=4096, end=8192, perms="r--p")
        alias = dict(selected, start=8192, end=12288)
        reviewed = dict(offset=1, length=2, hex="6263")
        d.literal_join(4097, selected, [alias], pin, reviewed, image)
        for cut, mutation in (("alias_backing", dict(ino=5)), ("alias_range", dict(start=4098)),
                              ("alias_overlap", dict(file_offset=4096)), ("writable_alias", dict(perms="rw-p"))):
            self.refusal("FAIL", cut, d.literal_join, 4097, selected, [dict(alias, **mutation)], pin, reviewed, image)

    def test_birth_control_positive_transcript(self):
        result = d.birth_control(None)
        self.assertEqual("PASS", result["disposition"])
        predicates = [operand["predicate"] for row in result["decisions"] for operand in row["actual"]]
        for cut in ("attachment_setup", "interrupt_stop", "execution_before_attach", "syscall_site_ip", "birth_handle", "first_child_resume_stop", "birth_exec_image"):
            self.assertIn(cut, predicates)

    def test_missing_creator_keeps_returned_birth_contradictions(self):
        for variant, cut in (("wrong_stop_kind", "initial_event"), ("wrong_clone_return", "clone_return")):
            error = self.refusal("FAIL", cut, lambda: d.birth_control(variant, omit="birth_event"))
            self.assertIn(("birth_event", "BLOCKED"), [(r["reason"], r["disposition"]) for r in error.actual["decisions"]])

    def test_returned_error_requires_subject_reap(self):
        variant = "release_close_returned_error"
        state = self.refusal("BLOCKED", "PTRACE_SYSCALL", d.exchange_control, variant).actual
        self.assertEqual(d.required_counts(("B1", variant)), d.replay_release_effect(variant, state))
        rows = bytes.fromhex(state["reader_original"]).splitlines(keepends=True)
        self.assertEqual("reap", d.decode_row(rows[-1])["kind"])
        self.refusal("BLOCKED", "subject_reap", d.replay_release_effect, variant,
                     dict(state, reader_original=b"".join(rows[:-1]).hex()))

    def test_late_poll_replay_rejects_missing_disarm(self):
        err = self.refusal("FAIL", "poll_call", d.exchange_control, "final_live_poll_at_deadline")
        state = err.actual
        self.assertEqual(dict(consumed=1, release_calls=0, release_resumes=0),
                         d.replay_release_effect("final_live_poll_at_deadline", state))
        raw = bytes.fromhex(state["reader_original"])
        without_disarm = b"".join(raw.splitlines(keepends=True)[:-1])
        self.refusal("BLOCKED", "spent_disarm", d.replay_release_effect, "final_live_poll_at_deadline",
                     dict(state, reader_original=without_disarm.hex()))

    def test_source_binding_across_mount_namespaces(self):
        pin = dict(bytes=7, sha256=d.sha(b"example"), mnt_id=2190,
                   stat=dict(dev=1, ino=2, mode=0o100600, nlink=1, mtime_sec=3, mtime_nsec=4))
        for mount in (2189, 2190):
            observed = dict(pin, mnt_id=mount)
            note = d.compare_stage_file("source_binding", pin, observed)
            self.assertEqual(dict(comparison="observed_not_compared_across_stages",
                                  prepare=2190, run=mount), note)
        for field in ("bytes", "sha256", *pin["stat"]):
            with self.subTest(field=field):
                changed = copy.deepcopy(observed)
                if field in pin["stat"]:
                    changed["stat"][field] += 1
                elif field == "sha256":
                    changed[field] = d.sha(b"changed")
                else:
                    changed[field] += 1
                self.refusal("FAIL", "source_binding", d.compare_stage_file,
                             "source_binding", pin, changed)

    def test_fixture_nlink_first_preflight_refusal(self):
        from unittest.mock import patch
        original = d.file_pin
        def sample(path):
            pin = original(path)
            if path == d.ROOT / d.FIXTURE:
                self.assertEqual(1, pin["stat"]["nlink"])
                pin["stat"]["nlink"] = 2
            return pin
        fd = os.open(d.JOURNAL, d.DIRECTORY)
        try:
            with patch.object(d, "file_pin", side_effect=sample):
                actual = self.refusal("FAIL", "fixture_binding", d.checked_manifest, fd)
            self.assertNotEqual(actual.expected, actual.actual)
        finally:
            os.close(fd)

    def test_earlier_execution_with_later_file_evidence(self):
        refused = self.refusal("FAIL", "execution_before_attach", d.birth_control, "executed_before_attach")
        rows = refused.actual["reader_rows"]
        by_kind = {r["kind"]:r for r in rows}
        seize = next(r for r in rows if r["kind"] == "setup" and r["data"]["op"] == "PTRACE_SEIZE")
        self.assertLess(by_kind["exec_event"]["through_ns"], seize["from_ns"])
        suffix = ["exec_entry","exec_event","open_return","held_close","ack_sent","close_return","exit_entry"]
        positions = [by_kind[k]["cursor_end"] for k in suffix if by_kind[k]["source"] == "reader_wait"]
        self.assertEqual(sorted(set(positions)), positions)
        stamps = [by_kind[k]["seq"] for k in suffix]
        self.assertEqual(sorted(stamps), stamps)

    def test_row_bytes_boundaries(self):
        good = b'{"a":"' + b"a" * (d.ROW_LIMIT - 10) + b'"}\n'
        self.assertEqual(d.ROW_LIMIT - 1, len(good))
        self.assertEqual(d.ROW_LIMIT - 10, len(d.decode_row(good)["a"]))
        self.refusal("FAIL", "row_bytes", d.decode_row, good[:-3] + b'a"}\n')

    def test_stream_excess_preserves_measured_bound(self):
        stream = d.Chain("reader")
        raw = b"x" * (d.STREAM_MAX + 1)
        exc = self.refusal("FAIL", "journal_bytes", stream.accept, raw)
        self.assertEqual(len(raw), exc.actual)
        self.assertEqual(0, stream.seq)

    def test_chain_row_and_prefix(self):
        s = d.Synthetic("driver")
        first = s.append("native", {"call": d.synthetic_call("read", "fixture", 1)})
        s.append("native", {"call": d.synthetic_call("read", "fixture", 2)})
        last = s.append("native", {"call": d.synthetic_call("read", "fixture", 3)})
        rows = d.verified_stream(s.data(), "driver")
        self.assertEqual(first["proof"], d.sha(s.rows[0]))
        self.assertEqual(last["through_sha256"], d.sha(s.data()))
        self.assertNotEqual(last["previous"], rows[-1][0]["prior_prefix_sha256"])
        for item in ("previous", "prior_prefix_sha256", "seq", "prefix_len", "schema_version"):
            row = dict(rows[-1][0])
            row[item] = True if item == "schema_version" else 7
            self.refusal("FAIL", item, d.verified_stream,
                         b"".join(s.rows[:2]) + d.framed(row), "driver")

    def test_clock_inclusive_limits(self):
        a = d.synthetic_clock(10, 1)
        b = d.synthetic_clock(100, 2)
        b["m1"] += 5_000_000
        d.check_clock(b)
        b["m1"] += 1
        self.refusal("FAIL", "clock_bracket", d.check_clock, b)
        b = d.synthetic_clock(100, 2)
        b["b"] += 10_000_000
        d.clock_distance(a, b)
        b["b"] += 1
        self.refusal("FAIL", "clock_distance", d.clock_distance, a, b)

    def test_deadline_pending_and_completed(self):
        for arm, start in ((100, 0), (10_000_000_000, 0)):
            limit = d.checked_deadline(arm, start)
            self.assertEqual(1, d.deadline_check(limit - 1, arm, start, "release", True))
            for delta, issued in itertools.product((0, 1), (False, True)):
                exc = self.refusal("FAIL" if issued else "BLOCKED", "release", d.deadline_check,
                                   limit + delta, arm, start, "release", issued)
                self.assertEqual(limit + delta, exc.actual["now"])
        self.refusal("FAIL", "u64", d.checked_deadline, d.U64_MAX, 0)

    def test_checkpoint_budget_uses_reader_origin(self):
        ref = d.genesis("reader")
        origin = 200
        start = dict(kind="start", from_ns=origin, data=dict(run_start_ns=origin,
                     run_deadline_ns=10_000_000_200))
        checkpoint = dict(kind="checkpoint", from_ns=origin, data=dict(cut="start", original=dict(ref=ref)))
        rows = [(start, ref), (checkpoint, dict(ref, seq=1))]
        self.assertEqual((origin, 10_000_000_200), d.checkpoint_budget(rows, rows[1][1]))
        checkpoint["from_ns"] += 1
        self.refusal("FAIL", "checkpoint_origin", d.checkpoint_budget, rows)
        self.refusal("BLOCKED", "reader_checkpoint", d.checkpoint_budget, rows[:1])

    def test_boundary_replay_rejects_substituted_operands(self):
        for variant, key in (("distance.equal", "first"), ("release_minus1", "arm_ns")):
            observation = d.control_operation(("F5", variant), [], {}, None, {})
            self.assertEqual(d.specified_cut(("F5", variant)), d.boundary_cut(observation))
            changed = copy.deepcopy(observation)
            if key == "first":
                changed["operands"][key]["b"] += 10
            else:
                changed["operands"][key] += 10
            self.refusal("FAIL", "bound_replay", d.boundary_cut, changed)

    def test_bootstrap_disarm_precedes_barrier_eof(self):
        from unittest.mock import patch
        log = d.Synthetic("driver")
        claim_open, trigger = 7, 10_000_000_000
        limit = claim_open + 10_000_000_000
        opened = d.synthetic_call("openat", "claimed", claim_open, 6)
        claim = log.append("claim", dict(operand_ref={}, claim_stat={}, open_call=opened,
                    write_call=d.synthetic_call("write", "claimed", 10, 1),
                    file_sync=d.synthetic_call("fsync", "claimed", 12), dir_sync=d.synthetic_call("fsync", "run", 14),
                    launch_count_before=0))
        takeover = d.Takeover(None, None, log, trigger, claim, absolute_limit=limit, bootstrap=True)
        seen = []
        def barrier_eof():
            seen.append(d.decode_row(log.rows[-1])["data"])
        with patch.object(takeover, "observe"):
            self.assertEqual(limit, takeover.acquire("entry", before_observe=barrier_eof))
        self.assertEqual([dict(start_ns=trigger, cleanup_deadline_ns=trigger+2_000_000_000, cause_ref=claim,
                               supervision_origin="claim_open", supervision_deadline_ns=limit)], seen)
        self.assertEqual((trigger, limit), d.cleanup_cutoff(trigger, [d.decode_row(log.rows[-1])]))
        row, = [r for r in d.verify_original_bytes({"driver": log.data()})["row_decisions"]
                if r["predicate"] == "teardown_bounds"]
        self.assertEqual(("BLOCKED", "disarmed_coverage"), (row["disposition"], row["reason"]))
        self.assertEqual(2, len(log.rows))
        scored = d.Takeover(None, None, log, 10, d.genesis("driver"), absolute_limit=25)
        self.assertEqual(25, scored.deadline)
        scored.publish_disarm()
        self.assertEqual((10, 25), d.cleanup_cutoff(10, [d.decode_row(log.rows[-1])]))

    def test_shutdown_preserves_both_refusal_streams(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        journals = {role: d.Synthetic(role) for role in ("reader", "holder")}
        for role, kind in (("reader", "missing"), ("holder", "violation")):
            j = journals[role]
            data = d.missing_data(role + "_observation", "cleanup", 1, 2, d.genesis(role))
            data.update(unknown_from_ns=10, unknown_through_ns=20)
            j.append(kind, data)
        def read(run, role, journal, *, retained):
            retained.extend(d.verified_stream(journals[role].data(), role))
        with patch.object(d, "owner_original", side_effect=read):
            failure = self.refusal("FAIL", "shutdown_evidence", d.driver_shutdown,
                                   SimpleNamespace(journal=None, run=None), 100)
        evidence = failure.actual
        self.assertIn((journals["reader"].refs[0], [10, 20]),
                      [(v["ref"], v["interval"]) for v in evidence["unknown_intervals"]])
        self.assertEqual([journals["holder"].refs[0]], [v["ref"] for v in evidence["counterexamples"]])

    def test_shutdown_prefix_with_unverified_suffix(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        def incomplete(run, role, journal, *, retained):
            retained.append((dict(kind="shutdown", from_ns=10, through_ns=12, loss_start=0, loss_end=0,
                             data=dict(counts={}, fd_recheck=None, name_recheck=None)), d.genesis(role)))
            raise d.Refusal("BLOCKED", "torn_final_row", "framed suffix", 1)
        with patch.object(d, "owner_original", side_effect=incomplete):
            problem = self.refusal("BLOCKED", "shutdown_evidence", d.driver_shutdown,
                                   SimpleNamespace(journal=None, run=None), 100)
        self.assertEqual([], problem.actual["counterexamples"])
        for count in problem.actual["counts"].values():
            self.assertIsNone(count["value"])

    def test_sampled_departure_on_original_writers_refusal(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        journal = SimpleNamespace(actor=d.synthetic_birth("driver", 11), next_clock=lambda: d.synthetic_clock(20, 9))
        pre = d.genesis("driver")
        slot = dict(number=4, fdinfo_flags=os.O_WRONLY, target_stat_dev=1, target_stat_ino=2,
                    fdinfo_mnt_id=3, fdinfo_ino=2, target_mode=0o100600)
        inventory = dict(target_role="driver", slots=[slot], slot_count=1, list_sha256=d.sha(d.canonical([slot])))
        original = dict(writer="driver", ref=pre, dev=1, ino=2, mnt_id=3)
        with patch.object(d, "census", return_value=inventory):
            problem = self.refusal("FAIL", "original_writers", d.record_post_close, journal, pre, slot, original,
                                   d.synthetic_call("close", "commands", 5), {"driver": journal.actor}, [], [])
        self.assertEqual(pre, problem.actual["departure_ref"]["barrier_ref"])
        self.assertEqual(20, problem.actual["departure_ns"])
        self.assertEqual([["driver", slot]], problem.actual["observed"])

    def test_startup_refusal_emitted_key_order(self):
        source = emitter_body("holder", "start_principal")
        groups = re.findall(r'\(const char \*\[\]\)\{([^}]+)\}', source)
        self.assertEqual(2, len(groups))
        for group in groups:
            names = re.findall(r'"([a-z_]+)"', group)
            self.assertEqual(sorted(set(names)), names)
        helper = emitter_body("holder", "startup_conflict")
        self.assertIn("quoted(&e,names[k])", helper)
        self.assertIn("quoted(&a,names[k])", helper)
        for emitter in ("bootstrap_violation", "refusal_data", "field_value"):
            body = emitter_body("holder", emitter)
            names = re.findall(r'\\"([a-z_]+)\\":', body)
            self.assertTrue(names, emitter)
            self.assertEqual(sorted(set(names)), names, emitter)

    def test_frozen_map_expansions(self):
        self.assertEqual(len(self.pairs), len(set(self.pairs)))
        for i in range(len(self.names)):
            for side in ("actual", "expected"):
                self.assertIn(("B1", f"missing_pin.{i}.{side}"), self.pairs)
        self.assertEqual(12, sum(v.startswith("writer_slot.") for _, v in self.pairs))
        self.assertEqual(16, sum(v.startswith("expire.") for _, v in self.pairs))
        self.assertIn(("B2", "final_departure_sample_absent"), self.pairs)
        self.assertIn(("F6", "source_chunk_label_shared"), self.pairs)
        self.assertNotIn(d.BASELINE, self.pairs)

    def verify_r9_refusal(self, disposition, cut, commands):
        result = d.verify_original_bytes({"driver": commands})
        self.assertEqual(disposition, result["dispositions"]["R9"])
        row, = [item for item in result["row_decisions"] if item["row"] == "R9"]
        self.assertEqual((disposition, cut), (row["disposition"], row["reason"]))
        return row

    def test_impl1_baseline_name(self):
        raw = d.synthetic_r9_input(self.design, self.names, "baseline_name")
        exc = self.verify_r9_refusal("FAIL", "baseline_pin_names", raw)
        self.assertNotEqual(exc["expected"][0], exc["actual"][0])
        self.assertEqual(exc["expected"][1:], exc["actual"][1:])

    def test_impl1_projection_absent(self):
        raw = d.synthetic_r9_input(self.design, self.names, "absent_projection")
        exc = self.verify_r9_refusal("BLOCKED", "design_projection", raw)
        self.assertEqual({"bytes": len(self.design), "sha256": d.DESIGN_SHA256}, exc["expected"])
        self.assertIsNone(exc["actual"])

    def test_impl1_projection_digest(self):
        raw = d.synthetic_r9_input(self.design, self.names, "wrong_projection")
        exc = self.verify_r9_refusal("FAIL", "design_projection_digest", raw)
        self.assertEqual(len(self.design), exc["actual"]["bytes"])
        self.assertEqual(exc["actual"]["sha256"], d.sha(bytes.fromhex(exc["actual"]["design_bytes_hex"])))
        self.assertNotEqual(d.DESIGN_SHA256, exc["actual"]["sha256"])

    def test_impl2_lookup_absent(self):
        raw = d.synthetic_r9_input(self.design, self.names, "unavailable_ref")
        exc = self.verify_r9_refusal("BLOCKED", "evidence_lookup", raw)
        d.check_ref(exc["expected"])
        d.check_ref(exc["actual"]["result"])
        self.assertFalse(exc["actual"]["found"])

    def test_impl2_result_multiplicity(self):
        raw = d.synthetic_r9_input(self.design, self.names, "duplicate_pair")
        exc = self.verify_r9_refusal("FAIL", "result_multiplicity", raw)
        self.assertEqual(("B1", "denied_fd"), exc["expected"]["pair"])
        self.assertEqual(2, len(set(exc["actual"]["copied"])))
        self.assertEqual(2, len({ref["proof"] for _, ref in exc["actual"]["original"]}))

    def test_r9_copy_positive_input(self):
        raw = d.synthetic_r9_input(self.design, self.names)
        self.assertEqual(set(self.pairs), set(d.journal_r9(raw)))

    def test_r9_absent_result(self):
        raw = d.synthetic_r9_input(self.design, self.names, "absent_pair")
        exc = self.refusal("BLOCKED", "expected_pair_coverage", d.journal_r9, raw)
        self.assertEqual([("B1", "denied_fd")], exc.expected)

    def test_r2_departure_absent(self):
        inv = dict(kind="missing", through_ns=999, data=dict(predicate="driver_self_inventory.through_ns",
                   expected="departure_ns", actual=None, known_fields=[["departure_ref", d.genesis("driver")]]))
        self.refusal("BLOCKED", "departure_order", d.departure, inv)

    def test_r2_handoff_absent(self):
        self.refusal("BLOCKED", "final_handoff_absent", d.final_custody, None, [1, 2, 3])

    def test_verify_synthetic_absent_streams_and_precedence(self):
        outcome = d.verify_original_bytes({}, None, None)
        self.assertEqual(outcome["dispositions"]["R10"], "PENDING")
        self.assertEqual({"BLOCKED"}, {outcome["dispositions"][f"R{i}"] for i in range(1, 10)})
        for order in (["BLOCKED", "FAIL"], ["FAIL", "BLOCKED"]):
            self.assertEqual("FAIL", d.verdict(order))

    def test_sealed_handoff_and_separate_verify_stage(self):
        import contextlib
        import io
        import tempfile
        with tempfile.TemporaryDirectory(dir=d.JOURNAL) as tree:
            dfd = os.open(tree, d.DIRECTORY)
            fd = os.memfd_create("d3a-offline-test", os.MFD_ALLOW_SEALING | os.MFD_CLOEXEC)
            try:
                identity = d.custody_slot(fd)
                journal = d.Synthetic("driver_custody")
                reason = d.missing_data("driver_self_inventory.through_ns", "post_close", "departure",
                                        None, d.genesis("driver_custody"))
                journal.append("missing", reason)
                journal.append("missing", reason)
                d.seal_custody(fd, journal.data())
                copied, rows = d.final_custody(fd, identity)
                self.assertEqual(2, len(rows))
                self.assertEqual(journal.data(), bytes.fromhex(copied["bytes_hex"]))
                run = d.private_dir(dfd, "run", True)
                try:
                    d.exclusive_leaf(run, "operand.json", d.framed(dict(custody_identity=identity)))
                    command = d.Synthetic("driver")
                    command.append("native", {"call": d.synthetic_call("read", "fixture", 1)})
                    d.exclusive_leaf(run, "commands.jsonl", command.data())
                    for writer in ("reader", "holder"):
                        sub = d.private_dir(run, writer, True)
                        try:
                            stream = d.Synthetic(writer)
                            stream.append("native", dict(call=d.synthetic_call("read", writer, 1, 1)))
                            d.exclusive_leaf(sub, "events.jsonl", stream.data())
                            if writer == "reader":
                                os.chmod("events.jsonl", 0o640, dir_fd=sub)
                        finally:
                            os.close(sub)
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(2, d.verify_stage(dfd, fd))
                        first, seal = d.read_leaf(run, "verdict.json", d.ROW_LIMIT, 0o600)
                        self.assertEqual(2, d.verify_stage(dfd, fd))
                        second, second_seal = d.read_leaf(run, "verdict.json", d.ROW_LIMIT, 0o600)
                    self.assertEqual((first, seal), (second, second_seal))
                    decoded = d.decode_row(first)
                    self.assertEqual("PENDING", decoded["dispositions"]["R10"])
                    rows = {r["predicate"]:r for r in decoded["row_decisions"]}
                    self.assertEqual(("FAIL", "leaf_mode"), (rows["original_reader"]["disposition"], rows["original_reader"]["reason"]))
                    self.assertEqual("PASS", rows["original_holder"]["disposition"])
                finally:
                    os.close(run)
            finally:
                os.close(fd)
                os.close(dfd)

    def test_spent_claim_survives_competing_opener(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir=d.JOURNAL) as staging:
            sequence = itertools.count(1)
            operand = dict(run_nonce=d.sha(b"run"), stimulus_nonce=d.sha(b"stimulus"))
            journal = d.DriverOriginal("driver", d.synthetic_birth("driver", 11),
                                       "00000000-0000-4000-8000-000000000001", operand,
                                       lambda: d.synthetic_clock(t := next(sequence), t))
            directory = os.open(staging, d.DIRECTORY)
            try:
                run, limit = d.claim_files(directory, journal)
                try:
                    original = d.read_leaf(run, "claimed", d.ROW_LIMIT)
                    raw, _ = d.read_leaf(run, "commands.jsonl", d.STREAM_MAX)
                    claim = d.verified_stream(raw, "driver")[-1][0]["data"]
                    self.assertEqual(limit, claim["open_call"]["begin_ns"] + 10_000_000_000)
                    self.assertEqual(d.framed(operand), original[0])
                    self.refusal("BLOCKED", "claim_open", d.claim_files, directory, journal)
                    self.assertEqual(original, d.read_leaf(run, "claimed", d.ROW_LIMIT))
                finally:
                    os.close(journal.fd)
                    os.close(run)
            finally:
                os.close(directory)

    def test_late_adopted_notification_retained(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        journal = Mock(actor=d.synthetic_birth("driver", 11))
        journal.next_clock.side_effect = [d.synthetic_clock(t,t) for t in (10,12)]
        journal.append.return_value = d.genesis("driver")
        takeover = Mock(deadline=30, start=1)
        takeover.acquire.return_value = 11
        info = SimpleNamespace(si_pid=17, si_code=os.CLD_EXITED, si_status=5)
        with patch("time.monotonic_ns", return_value=10), patch.object(os, "waitid", return_value=info), \
                patch.object(os, "pidfd_open") as opening:
            exc = self.refusal("FAIL", "adopted_wait_deadline", d.drain_unknown_children,
                               journal, takeover, set(), 13)
        opening.assert_not_called()
        partial = journal.append.call_args.args[1]["actual"]
        self.assertEqual([17, os.CLD_EXITED, 5], [partial[k] for k in ("si_pid", "si_code", "si_status")])
        self.assertEqual((11, 12), (exc.expected, exc.actual["call"]["end_ns"]))

    def test_reap_pending_and_terminal_status(self):
        from unittest.mock import Mock, patch
        journal = Mock(actor=d.synthetic_birth("driver", 11))
        term = dict(si_pid=17, si_code=os.CLD_EXITED, si_status=5)
        for raw, matches in ((5 << 8, True), (9, False)):
            journal.reset_mock()
            journal.next_clock.side_effect = [d.synthetic_clock(t,t) for t in range(10,14)]
            with patch("time.monotonic_ns", return_value=10), patch("time.sleep"), \
                    patch.object(os, "waitpid", side_effect=[(0,0), (17,raw)]):
                args = journal, "helper", term, d.genesis("driver"), 20, "takeover"
                if matches:
                    self.assertEqual(raw, d.reap_terminal(*args)["raw_status"])
                else:
                    self.refusal("FAIL", "adopted_reap_status", d.reap_terminal, *args)
            self.assertEqual(["native","reap"], [c.args[0] for c in journal.append.call_args_list])
            self.assertEqual(0, journal.append.call_args_list[0].args[1]["call"]["rc"])

    def test_temporary_close_departure_precedes_staging(self):
        from unittest.mock import Mock, patch
        journal = Mock(fd=7, tip=d.genesis("driver"), actor=d.synthetic_birth("driver", 11))
        journal.close_writer.return_value = ("original", "close result")
        order = []
        with patch.object(d, "census", return_value={"enum_call":{"begin_ns":1}}), \
                patch.object(os, "fstat"), patch.object(d, "fd_mount", return_value=1), \
                patch.object(d, "check_original_slots", return_value=[("driver","slot")]), \
                patch.object(d, "record_post_close", side_effect=lambda *a: order.append("departure")), \
                patch.object(d, "record_named_seal", side_effect=lambda *a: order.append("seal")):
            d.temporary_close(journal, 3, lambda: order.append("stage"))
        self.assertEqual(["departure","seal","stage"], order)

    def test_takeover_inherits_earlier_cutoff(self):
        early = dict(kind="disarm", data=dict(start_ns=20, cleanup_deadline_ns=2_000_000_020))
        self.assertEqual((20, 2_000_000_020), d.cleanup_cutoff(30, [early]))
        early["data"]["cleanup_deadline_ns"] += 1
        self.refusal("FAIL", "cleanup_duration", d.cleanup_cutoff, 30, [early])

    def test_disarm_published_between_entry_and_adoption(self):
        import tempfile
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory(dir=d.JOURNAL) as tree:
            directory = os.open(tree, d.DIRECTORY)
            source = d.Synthetic("reader")
            evidence = d.Synthetic("driver")
            peer = d.private_dir(directory, "reader", True)
            try:
                q = source.append("native", dict(call=d.synthetic_call("read", "status", 2)))
                envelope = d.decode_row(source.rows[0])
                context = SimpleNamespace(boot=envelope["boot"], operand=envelope)
                handoff = d.Takeover(directory, context, evidence, 30, d.genesis("driver"))
                d.exclusive_leaf(peer, "events.jsonl", source.data())
                self.assertEqual(2_000_000_030, handoff.acquire("entry"))
                source.append("disarm", dict(cause_ref=q, start_ns=20, cleanup_deadline_ns=2_000_000_020))
                with open(Path(tree, "reader/events.jsonl"), "ab") as original:
                    original.write(source.rows[-1])
                    original.write(b"{")
                self.assertEqual(2_000_000_020, handoff.acquire(16))
                published = d.decode_row(evidence.rows[-1])["data"]
                self.assertEqual(source.refs[-1], published["cause_ref"])
                self.assertEqual(2_000_000_020, published["cleanup_deadline_ns"])
            finally:
                os.close(peer)
                os.close(directory)

    def test_shutdown_counts_on_partial_sources(self):
        reader = d.Synthetic("reader")
        held = reader.append("native", dict(call=d.synthetic_call("read", "held", 1)))
        reader.append("close_return", dict(stop=dict(entry_ref=held, rval=0, is_error=False), stop_ns=10,
                                           task=dict(proc_tid=14), fd=dict(number=0), handle_ref=held,
                                           lookup_call=d.synthetic_call("stat", "fd/0", 12, -1, 2)))
        counts = d.sourced_counts(dict(reader=d.verified_stream(reader.data(), "reader")))
        self.assertEqual([reader.refs[-1]], counts["close_successes"]["refs"])
        self.assertEqual(1, counts["close_successes"]["value"])
        self.assertIsNone(counts["release_resumes"]["value"])
        self.assertIsNone(counts["consumed"]["through_ns"])

    def test_loss_order_from_original_operands(self):
        def row(writer, kind, **fields):
            return dict(writer=writer, kind=kind, data=fields, loss_end=0)
        release = row("reader", "resume", purpose="release_close", resume_begin_ns=10,
                      resume_end_ns=20, resume_rc=0)
        peer = row("reader", "peer_loss", detected=15, last_live=9)
        rows = [row("reader", "resume", purpose="arm_after_sleep", resume_begin_ns=1),
                release, peer, row("reader", "disarm", start_ns=15)]
        overlapping = d.release_history(rows, 0)
        self.assertEqual(("unknown", 1), (overlapping["ordering"], overlapping["counts"]["release_resumes"]))
        peer["data"].update(detected=25, last_live=21)
        self.assertEqual("release_observed", d.release_history(rows, 0)["ordering"])
        peer["data"].update(detected=8, last_live=7)
        self.refusal("FAIL", "known_release_veto", d.release_history, rows, 0)
        release["data"].update(resume_end_ns=None, resume_rc=None)
        self.assertIsNone(d.release_history(rows, 0)["counts"]["release_resumes"])

    def test_late_shutdown_preserves_sealed_handoff(self):
        import contextlib
        import fcntl
        import io
        from types import SimpleNamespace
        from unittest.mock import patch
        source = d.Synthetic("driver_custody")
        for _ in range(2):
            source.append("missing", d.missing_data("final_inventory", "post_close", "slots", None,
                                                   d.genesis("driver_custody")))
        obs = SimpleNamespace(journal=SimpleNamespace(next_clock=lambda: d.synthetic_clock(21, 1)),
                              run=None, original_ids=list, terminal={})
        fd = os.memfd_create("offline-late", os.MFD_ALLOW_SEALING | os.MFD_CLOEXEC)
        try:
            with patch.object(d, "driver_shutdown", return_value=False), patch.object(
                    d, "seal_final_close", side_effect=lambda *args: d.seal_custody(args[-1], source.data())
            ), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(2, d.finalize_driver(obs, 20, fd))
            self.assertTrue(fcntl.fcntl(fd, fcntl.F_GET_SEALS) & fcntl.F_SEAL_SEAL)
            self.assertEqual(source.data(), os.pread(fd, len(source.data()), 0))
        finally:
            os.close(fd)

    def test_r9_rejects_matching_false_cut_and_counts(self):
        # Exercise the semantic comparison after owner and copy validation.
        raw = (d.JOURNAL / "controls/results.json").read_bytes()
        pair = ("F5", "final_live_poll_at_deadline")
        chain = d.Chain("controls", controls=True)
        rows = []
        for item in d.load_canonical(raw):
            row, ref = chain.accept(bytes.fromhex(item))
            if d.owner(row["control_owner"]) in (d.BASELINE, pair):
                rows.append((row, ref))
        result, ref = rows[-1]
        self.assertEqual("case_result", result["kind"])
        for changes, cut in ((dict(cut="response_recv"), "specified_control_cut"),
                             (dict(actual_counts={}, expected_counts={}), "replayed_counts")):
            data = dict(result["data"], **changes)
            altered = [*rows[:-1], (dict(result, data=data), ref)]
            self.refusal("FAIL", cut, d.validate_results, altered, [data], {pair}, self.design)

    def test_named_seal_preserves_observation_on_replacement(self):
        import tempfile
        from unittest.mock import Mock
        source = d.Synthetic("reader")
        ref = source.append("native", dict(call=d.synthetic_call("read", "public", 1)))
        with tempfile.TemporaryDirectory(dir=d.JOURNAL) as tree:
            directory = os.open(tree, d.DIRECTORY)
            try:
                d.exclusive_leaf(directory, "events.jsonl", source.data())
                raw, pin = d.read_leaf(directory, "events.jsonl", d.STREAM_MAX)
                parent = os.fstat(directory)
                origin = dict(writer="reader", path="run/reader/events.jsonl", ref=ref, offset=0,
                              dir_dev=parent.st_dev, dir_ino=parent.st_ino, dev=pin["stat"]["dev"],
                              ino=pin["stat"]["ino"], mnt_id=pin["mnt_id"], length=len(raw), sha256=d.sha(raw))
                journal = Mock()
                clock = itertools.count(1)
                journal.next_clock.side_effect = lambda: d.synthetic_clock(t := next(clock), t)
                self.assertEqual(pin, d.record_named_seal(journal, directory, origin))
                d.exclusive_leaf(directory, "replacement", raw)
                os.replace("replacement", "events.jsonl", src_dir_fd=directory, dst_dir_fd=directory)
                self.refusal("FAIL", "opened_identity", d.record_named_seal, journal, directory, origin)
                observed = journal.append.call_args.args[1]
                self.assertNotEqual(origin["ino"], observed["opened_stat"]["ino"])
                self.assertEqual((len(raw), d.sha(raw)), (observed["actual_length"], observed["actual_sha256"]))
            finally:
                os.close(directory)

    def test_installed_controls_copy(self):
        from types import SimpleNamespace
        raw = (d.JOURNAL / "controls/results.json").read_bytes()
        chain = d.Chain("controls", controls=True)
        source = SimpleNamespace(rows=[], refs=[])
        driver = d.Synthetic("driver")
        for encoded in d.load_canonical(raw):
            framed = bytes.fromhex(encoded)
            row, ref = chain.accept(framed)
            source.rows.append(framed)
            source.refs.append(ref)
            if row["kind"] != "stage_pin" or d.owner(row["control_owner"]) != d.BASELINE:
                continue
            stage, item = row["data"]["stage"], row["data"]["item"]
            val = row["data"]["actual"]
            if stage == "design":
                val = len(self.design) if item == "bytes" else d.sha(self.design)
            if (stage, item) == ("controls", "original"):
                val = dict(bytes=len(raw), sha256=d.sha(raw))
            pin = d.stage_data(stage, item, val)
            if (stage, item) == ("design", "sha256"):
                pin["design_bytes_hex"] = self.design.hex()
            q = driver.append("stage_pin", pin)
            if (stage, item) == ("controls", "original"):
                pin_ref = q
        d.control_copy(driver, source, pin_ref)
        self.assertEqual(self.pairs, d.journal_r9(driver.data()))

    def test_origin_order_for_deferred_samples(self):
        first = {"clock": d.synthetic_clock(11, 1)}
        last = {"clock": d.synthetic_clock(22, 2)}
        d.origin_clocks([(last, None), (first, None), (last, None)])
        last["clock"]["m0"] = last["clock"]["m1"] = 1
        self.refusal("FAIL", "monotonic_regression", d.origin_clocks, [(last, None), (first, None)])

    def test_exit_selected_across_exec_and_pid_reuse(self):
        bind = dict(boot="00000000-0000-4000-8000-000000000001", run_nonce=d.sha(b"run"),
                    stimulus_nonce=d.sha(b"stimulus"))
        subject = d.synthetic_birth("launcher", 101)
        helper = d.synthetic_birth("launcher", 102)
        journal = d.Chain("reader")
        def event(birth):
            seq = journal.seq + 1
            row = dict(**bind, **journal.links(), kind="exit_event", schema_version=1, domain=d.DOMAIN,
                       actor=d.synthetic_birth("reader", 100), subject=birth, tid=birth["pid"], task_seq=1,
                       source="reader_wait", cursor_start=journal.cursors.get("reader_wait", (0, 0))[0],
                       cursor_end=journal.cursors.get("reader_wait", (0, 0))[0]+1, loss_start=0, loss_end=0,
                       clock=d.synthetic_clock(seq, seq), from_ns=seq, through_ns=seq,
                       data=dict(stop_ns=seq, stop=dict(wait_tid=birth["pid"], event_code=6, event_msg=0,
                                                        raw_wait_status=(6 << 16) | (5 << 8) | 0x7f)))
            return journal.accept(d.framed(row))
        stop, ref = event(helper)
        # resume_data emits both clocks and native endpoints. log_wait shares
        # the control cursor but advances only the selected account sequence.
        begin, end = d.synthetic_clock(2, 2), d.synthetic_clock(3, 3)
        import re
        reader = (ROOT / "scripts/b4/d3a/reader.c").read_text()
        holder = (ROOT / "scripts/b4/d3a/holder.c").read_text()
        body = reader.split("static void resume_data(", 1)[1].split("\n}", 1)[0]
        operands = {"&io->begin": begin, "&io->end": end, "purpose": "exit_only", "request": 7,
                    "io->begin.m1": begin["m1"], "io->end.m0": end["m0"], "io->rc": 0,
                    "stop": ref, "tid": helper["pid"]}
        data = {}
        for line in body.splitlines():
            if "if (release_check)" in line:
                continue
            key = re.search(r'\\"(\w+)\\":', line)
            if key:
                field = key[1]
                if field == "resume_errno":
                    self.assertIn('else { LIT(b,"null"); }', body)
                    data[field] = None
                else:
                    value = re.search(r'(?:clock_json|ref_json|i64_json|u64_json|quoted)\(b,([^)]*)\)', line)
                    data[field] = operands[value[1]]
        bootstrap = reader.split("static int bootstrap_step(", 1)[1].split("static int wait_stop(", 1)[0]
        self.assertIn("&m->children[stop->tid == m->r.helper ? 0 : 1]", bootstrap)
        self.assertIn('log_wait(&m->run.exchange.stream,account,"resume"', bootstrap)
        attribution = holder.split("static int log_wait(", 1)[1].split("static bool scheduled_exit(", 1)[0]
        self.assertIn("task.subject = c->birth;", attribution)
        self.assertIn("task.task_seq = c->task_sequence;", attribution)
        envelope = dict(stop, **journal.links())
        envelope.update(kind="resume", clock=end, from_ns=begin["m1"], through_ns=end["m0"],
                        source="reader_control", cursor_start=0, cursor_end=0, data=data)
        def emitted(birth):
            tid = birth["pid"]
            sequence = journal.task_sequences.get((birth["start_ticks"], tid), 0) + 1
            return d.framed(dict(envelope, subject=birth, tid=tid, task_seq=sequence))
        wrong = d.decode_row(emitted(subject))
        self.refusal("FAIL", "exit_continuation_task", d.exit_continuation, [(wrong, None)], stop, ref)
        corrected = journal.accept(emitted(helper))
        events = [(stop, ref), event(dict(subject, exe_sha256=d.sha(b"subject"))),
                  event(dict(subject, start_ticks=999))]
        d.exit_continuation([corrected], stop, d.registered_exit(events, bind, helper))
        for i, enrolled in enumerate((helper, subject, events[2][0]["subject"])):
            self.assertEqual(events[i][1], d.registered_exit(events, bind, enrolled))
        self.refusal("FAIL", "exit_event_count", d.registered_exit, events + [events[1]], bind, subject)

    def test_gate_bearing_inventory_cuts(self):
        gate = dict(pipe_dev=8, pipe_ino=90)
        pin = dict(role="holder", dev=2, ino=3, number=7, mnt_id=5)
        gate_pin = dict(kind="gate_pipe", dev=8, ino=90)
        cuts = {s["cut"] for s in d.custody_table() if s["gate_reader"] or s["gate_writer"]}
        self.assertEqual({"pre_reader_create", "writer_reopen", "pre_helper_create", "writer_open",
                          "helper_gated", "awaiting_checkpoint", "helper_stopped", "pre_gate_permit", "awaiting_ack"}, cuts)
        from types import SimpleNamespace
        state = SimpleNamespace(originals={"holder": pin}, closed=set(), gate=gate)
        self.assertEqual([pin, gate_pin], d.ParkObservations.original_ids(state, True))
        self.assertEqual([pin], d.ParkObservations.original_ids(state, False))
        self.assertEqual([pin], d.inventory_journals([pin, gate_pin], gate, True))
        for entries, present in (([pin], True), ([pin, gate_pin], False),
                                 ([pin, dict(gate_pin, ino=91)], True), ([pin, gate_pin, gate_pin], True)):
            self.refusal("FAIL", "inventory_gate_identity", d.inventory_journals, entries, gate, present)

    def test_parked_frame_bounds(self):
        import fcntl
        from unittest.mock import patch
        cap = 16384
        with patch.object(fcntl, "fcntl", return_value=8192) as capacity:
            error = self.refusal("BLOCKED", "parked_frame_capacity", d.BarrierPipes,
                                 {"holder": 4}, {}, 100)
            capacity.assert_called_once_with(4, fcntl.F_GETPIPE_SZ)
            self.assertEqual(dict(role="holder", capacity=8192, required=cap), error.actual)
        # The C width proof maximizes each literal independently. A real enum access
        # word is O_RDONLY (one digit), even when its inode uses twenty digits.
        wide = d.U64_MAX
        slots = [dict(number=wide-15+n, fdinfo_ino=wide, fdinfo_mnt_id=wide, target_stat_ino=wide,
                      fdinfo_flags=wide & ~3, target_mode=0o40700, target_stat_dev=wide, cloexec=False)
                 for n in range(16)]
        enums = [[s["number"], os.O_RDONLY, wide, wide, wide, wide//2, wide//2, wide//2, wide//2]
                 for s in slots[-3:]]
        clock = dict.fromkeys(d.CLOCK, wide)
        birth = dict(d.synthetic_birth("launcher", wide), uid=wide, gid=wide, start_ticks=wide)
        exe = dict.fromkeys("dev gid ino mode nlink size uid".split(), wide)
        exe.update(mtime_nsec=d.I64_MIN, mtime_sec=d.I64_MIN)
        ref = {k:(wide if type(v) is int else v) for k,v in d.genesis("reader").items()}
        projection = dict(birth=birth, exe=exe, mntns_ino=wide, pidns_ino=wide, ppid=wide, slots=slots)
        operands = dict(blocked_fd=wide, handle_ref=ref, helper=projection, observed=clock, syscall_nr=d.I64_MIN)
        frame = dict(d.parked_sample(), barrier="helper_gated", clock=clock, self_inventory=slots,
                     enum_call=dict(enumerators=enums), operands=operands)
        raw = d.framed(frame)
        self.assertGreater(len(raw), 10000)
        self.assertLessEqual(len(raw), 10688)
        self.assertEqual(("reader", frame), d.injected_entrance([raw]).receive())
        # Fill the decoder's opaque operand area to test wire length independently
        # of the writer's arithmetic and the narrower enumerator words.
        operands["fill"] = ""
        fixed = len(d.framed(frame))
        for size in (10688, cap, cap+1):
            operands["fill"] = "x" * (size-fixed)
            raw = d.framed(frame)
            self.assertEqual(size, len(raw))
            pipe = d.injected_entrance([raw[:cap], raw[cap:]])
            if size <= cap:
                self.assertEqual(("reader", frame), pipe.receive())
            else:
                error = self.refusal("BLOCKED", "parked_frame_size", pipe.receive)
                self.assertEqual((size, cap, True),
                                 tuple(error.actual[k] for k in ("buffered_bytes", "capacity", "complete")))

    def test_parked_frame_two_reads(self):
        first = d.parked_sample()
        second = dict(first, barrier="helper_stopped")
        raw = d.framed(first)
        pipe = d.injected_entrance([raw[:27], raw[27:] + d.framed(second)])
        self.assertEqual(("reader", first), pipe.receive())
        self.assertEqual(("reader", second), pipe.receive())
        partial = b"x" * d.PARKED_FRAME_CAP + b"y"
        pipe = d.injected_entrance([partial[:-1], partial[-1:], b""])
        torn = self.refusal("BLOCKED", "parked_frame_torn", pipe.receive)
        self.assertEqual((len(partial), d.sha(partial), True, False),
                         tuple(torn.actual[k] for k in ("buffered_bytes", "prefix_sha256", "over_capacity", "complete")))

        import errno
        import select
        from unittest.mock import Mock
        pipe = d.injected_entrance([])
        pipe.read = Mock(side_effect=[b"{", BrokenPipeError(errno.EPIPE, "pipe")])
        torn = self.refusal("BLOCKED", "parked_frame_torn", pipe.receive)
        self.assertEqual((1, errno.EPIPE, d.sha(b"{")),
                         tuple(torn.actual[k] for k in ("buffered_bytes", "errno", "prefix_sha256")))
        pipe = d.injected_entrance([b"{"])
        pipe.poll.poll = Mock(side_effect=[[(7, select.POLLIN)], [(7, select.POLLHUP)]])
        loss = self.refusal("BLOCKED", "barrier_peer_loss", pipe.receive)
        self.assertEqual((1, select.POLLHUP), (loss.actual["buffered_bytes"], loss.actual["event"]))

    def wait_original(self, *, fatal=False, code=1, unresolved=False, pending_error=None, raw_status=None):
        source = d.Synthetic("reader")
        task = d.synthetic_birth("launcher", 16)
        role = "helper"
        if raw_status is None:
            raw_status = 9 if fatal else 0
        handle = source.append("handle", dict(role=role, birth=task, observer=source.actor, pidfd_number=9,
                               proc_before=task, proc_after=task, open_call=d.synthetic_call("pidfd_open", role, 1, 9),
                               poll_call=d.synthetic_call("poll", role, 3)), through=4)
        def append(kind, data, when, source_name="reader_control"):
            end = when + 1
            for value in data.values():
                if isinstance(value, dict) and "end_clock" in value:
                    value["end_clock"] = d.synthetic_clock(end, source.chain.seq + 1)
            if kind == "native" and data["call"]["cut"] == "terminal" and pending_error:
                data["call"].update(pending_error)
            return source.append(kind, data, subject=task, source=source_name, begin=when, through=end)
        if fatal:
            source.append("disarm", dict(start_ns=5, cleanup_deadline_ns=2_000_000_005, cause_ref=handle))
            append("kill", dict(role=role, identity_ref=handle, signal=9,
                                call=d.synthetic_call("pidfd_send_signal", role, 6)), 6)
            event = append("exit_event", dict(stop_ns=9, stop=dict(event_code=6, wait_tid=16, event_msg=raw_status,
                           raw_wait_status=(6<<16)|(5<<8)|127)), 8, "reader_wait")
            append("resume", dict(purpose="exit_only", stop_ref=event, target_tid=16, request=7, resume_rc=0,
                                  resume_errno=None, resume_begin_ns=10, resume_end_ns=11,
                                  begin_clock=d.synthetic_clock(10,10), end_clock=d.synthetic_clock(11,11)), 10)
            append("native", dict(call=dict(d.synthetic_call("waitid", role, 12), cut="terminal")), 12)
        term = append("terminal", dict(role=role, wait_owner=source.actor, si_pid=16, si_code=code,
                      si_status=raw_status >> 8 if code == 1 else raw_status & 127, identity_ref=dict(handle, seq=100) if unresolved else handle,
                      waitid_call=dict(d.synthetic_call("waitid", role, 14), cut="terminal")), 14)
        if fatal:
            append("native", dict(call=dict(d.synthetic_call("waitpid", role, 16), cut="reap")), 16)
        append("reap", dict(role=role, wait_owner=source.actor, terminal_ref=term, raw_status=raw_status,
                            waitpid_call=dict(d.synthetic_call("waitpid", role, 18, 16), cut="reap")), 18)
        return source, dict(birth=task, pidfd=8, ref=d.genesis("driver"), owner_ref=handle)

    def test_terminal_trapped_then_terminal(self):
        def decision(raw, predicate):
            result = d.verify_original_bytes({"reader": raw})
            return next(r for r in result["row_decisions"] if r["predicate"] == predicate)
        for code, pending_error, reason in (
                (2, None, None), (4, None, "terminal_code"), (2, {"rc": 1541}, "wait_call_binding"),
                (2, {"errno": 4}, "success_errno"), (2, {"object": "1541"}, "wait_task_binding"),
                (2, {"begin_clock": d.synthetic_clock(1541, 12)}, "wait_call_clocks")):
            stream, _ = self.wait_original(fatal=True, code=code, pending_error=pending_error)
            outcome = decision(stream.data(), "fatal_helper_wait")
            self.assertEqual("FAIL" if reason else "PASS", outcome["disposition"], outcome)
            if reason:
                self.assertEqual(reason, outcome["reason"])
        for code, raw in ((1, 3 << 8), (3, 0x80 | 11)):
            stream, _ = self.wait_original(fatal=True, code=code, raw_status=raw)
            outcome = decision(stream.data(), "fatal_helper_wait")
            self.assertEqual("PASS", outcome["disposition"], outcome)
        i = next(i for i, raw in enumerate(stream.rows) if d.decode_row(raw)["kind"] == "native")
        pending = d.decode_row(stream.rows[i])
        pending["data"]["si_code"] = 4
        outcome = decision(b"".join(stream.rows[:i]) + d.framed(pending), "original_reader")
        self.assertEqual(("FAIL", "native_fields"), (outcome["disposition"], outcome["reason"]))

    def adoption_trial(self, fault=None):
        from unittest.mock import Mock, patch
        from types import SimpleNamespace
        source, child = self.wait_original(unresolved=fault == "unresolved")
        driver = d.Synthetic("driver")
        driver.tip = d.genesis("driver")
        raw = b"".join(source.rows[:-1]) if fault == "missing_reap" else source.data()
        if fault in ("wrong_status", "wrong_ref"):
            row = d.decode_row(source.rows[-1])
            if fault == "wrong_status":
                row["data"]["raw_status"] = 9
            else:
                row["data"]["terminal_ref"]["through_sha256"] = d.sha(b"another prefix")
            raw = b"".join(source.rows[:-1]) + d.framed(row)
        if fault == "suffix":
            raw += b"{"
        context = d.decode_row(source.rows[0])
        original = SimpleNamespace(boot=context["boot"], operand=context)
        directory = os.open(d.JOURNAL, d.DIRECTORY)
        try:
            st = os.fstat(directory)
            pin = [st.st_dev, st.st_ino, 2, 3, 4]
            takeover = d.Takeover(directory, original, driver, 30, d.genesis("driver"), 100,
                                  pins={"reader":pin}, owners={"reader":source.actor})
            def principal(fd, role):
                if role == "holder" or fault == "unreadable":
                    raise FileNotFoundError(2, role)
                return os.dup(directory)
            kernel = d.LossKernel(11, {"helper":child}, {}, [])
            kernel.parent_ticks = Mock(side_effect=FileNotFoundError)
            with patch.object(d, "private_dir", side_effect=principal), patch.object(
                    d, "read_leaf", return_value=(raw, dict(stat=dict(dev=2, ino=3), mnt_id=4, sha256=d.sha(raw)))):
                result = d.drain_adopted(driver, {"helper":child}, takeover, kernel=kernel)
            return result, kernel, driver, source, takeover
        finally:
            os.close(directory)

    def test_adoption_owner_reaped(self):
        for fault in (None, "suffix"):
            result, kernel, driver, source, takeover = self.adoption_trial(fault)
            self.assertEqual(source.refs[-2:], [result["helper"][k] for k in ("ref", "reap_ref")])
            kernel.parent_ticks.assert_not_called()
            self.assertEqual([], driver.rows)
            if fault:
                self.assertEqual("torn_final_row", takeover.faults["reader"]["cut"])

        for role, birth in (("reader", source.actor), ("helper", result["helper"]["birth"])):
            driver.append("handle", dict(role=role, birth=birth, observer=driver.actor,
                          pidfd_number=8, proc_before=birth, proc_after=birth,
                          open_call=d.synthetic_call("pidfd_open", role, 1, 8),
                          poll_call=d.synthetic_call("poll", role, 3)))
        driver.append("disarm", dict(start_ns=30, cleanup_deadline_ns=2_000_000_030, cause_ref=driver.refs[-1],
                                     supervision_origin="local_trigger", supervision_deadline_ns=None))
        gap = d.missing_data("shutdown_coverage", "cleanup", "covered final interval",
                             {"owner_reaped": [result["helper"]]}, driver.refs[-1])
        gap["source"] = "reader"
        gap_ref = driver.append("missing", gap)
        driver.append("shutdown", dict(cut="cleanup", source_tips={"reader": source.refs[-1]}, counts={},
                      uncovered=[gap_ref], fd_recheck=None, name_recheck=None, wait_refs=source.refs[-2:],
                      gate_disposition="unknown", kill_disposition="unissued_by_driver", end_ns=99))
        decisions = d.verify_original_bytes({"reader": source.data() + b"{", "driver": driver.data()})["row_decisions"]
        by_name = {row["predicate"]: row for row in decisions}
        self.assertEqual("PASS", by_name["adoption_coverage"]["disposition"])
        self.assertEqual("BLOCKED", by_name["original_reader"]["disposition"])

    def test_adoption_owner_reap_absent(self):
        for fault in ("missing_reap", "unreadable", "unresolved"):
            with self.subTest(fault=fault):
                result, kernel, driver, _, takeover = self.adoption_trial(fault)
                self.assertEqual({}, takeover.accounted)
                self.assertEqual({}, result)
                kernel.parent_ticks.assert_called()
                row, = [d.decode_row(raw) for raw in driver.rows]
                self.assertEqual(("missing", "helper_reap"), (row["kind"], row["data"]["predicate"]))

        for fault, cut in (("wrong_ref", "terminal_ref"), ("wrong_status", "adopted_reap_status")):
            self.refusal("FAIL", cut, self.adoption_trial, fault)

    def test_barrier_transcript(self):
        # A tuple is an arrival batch. The holder cannot advance after listener
        # release until the reader receives its byte, or after either held park.
        H, R = "holder", "reader"
        trace = []
        arrivals = iter([
            (H, "pre_reader_create"), (R, "pre_helper_create"), (H, "reader_spawned"),
            (H, "writer_open"), (R, "writer_open"), (R, "helper_gated"),
            (H, "awaiting_checkpoint"), (R, "helper_stopped"), (H, "pre_gate_permit"),
            (H, "awaiting_ack"), (R, "helper_pre_clone"), (R, "child_initial_stop"),
            (R, "child_pre_exec"), (R, "child_post_exec"), (H, "ack_listening"),
            (R, "held_entry"), (H, "held_entry"), (H, "pre_release"), (R, "pre_release"),
            (R, "pre_close"), (R, "writer_close"), (H, "pre_close"), (H, "writer_close")])
        class Transcript:
            def receive(self):
                role, name = next(arrivals)
                trace.append(("receive", role, name))
                return role, {"barrier": name}

            def release(self, role):
                trace.append(("release", role))

            def retire(self, role):
                trace.append(("retire", role))

        def observe(parked):
            trace.append(("observe", tuple(parked.get(role, {}).get("barrier") for role in (H, R))))
        d.service_barriers(Transcript(), observe, lambda role: trace.append(("exit", role)))
        self.assertIsNone(next(arrivals, None))
        for cut, released in ((("writer_open", "pre_helper_create"), R),
                              (("writer_open", "writer_open"), R),
                              (("writer_open", "helper_gated"), H),
                              (("awaiting_checkpoint", "helper_gated"), R),
                              (("awaiting_checkpoint", "helper_stopped"), H)):
            self.assertEqual(("release", released), trace[trace.index(("observe", cut)) + 1])
        for cut in (("ack_listening", "child_post_exec"), ("held_entry", "held_entry")):
            i = trace.index(("observe", cut))
            self.assertEqual([("release", H), ("release", R)], trace[i + 1:i + 3])
        self.assertLess(trace.index(("exit", R)), trace.index(("receive", H, "pre_close")))
        self.assertEqual(("exit", H), trace[-1])
        self.assertEqual(23, sum(item[0] == "release" for item in trace))

    def test_close_departure_selects_driver_for_each_owner(self):
        session = dict(boot="boot", run_nonce="run", stimulus_nonce="stimulus")
        births = {role: d.synthetic_birth(role, n) for n, role in enumerate(
            ("driver", "reader", "holder", "helper", "subject"), 100)}
        driver = births["driver"]

        def row(kind, writer, data):
            return dict(**session, kind=kind, actor=births[writer], writer=writer, data=data, through_ns=20)

        for owner, roles in (("reader", ("driver", "holder", "reader")), ("holder", ("driver", "holder"))):
            index = {}
            def save(r):
                ref = dict(d.genesis(r["writer"]), seq=len(index) + 1)
                index[d.canonical(ref)] = r
                return ref

            def inventory(role, slots):
                return dict(target_role=role, target_birth=births[role], slots=slots,
                            slot_count=len(slots), list_sha256=d.sha(d.canonical(slots)))
            slot = dict(number=8, target_stat_dev=1, target_stat_ino=2, fdinfo_mnt_id=3,
                        fdinfo_flags=os.O_APPEND | os.O_WRONLY)
            pre = save(row("writer_inventory", owner, dict(inventory(owner, [slot]), cut="pre_close")))
            selector = dict(barrier_ref=pre, observer_birth=driver, endpoint="driver_self_inventory.through_ns")
            post = dict(original=dict(writer=owner, dev=1, ino=2, mnt_id=3, ref=pre), closed_slot=slot,
                        pre_inventory_ref=pre, observer_birth=driver, writer_birth=births[owner],
                        departure_ref=selector, close_call=d.synthetic_call("close", owner, 4),
                        live_inventory_refs=[], terminal_refs=[])
            targets = {}
            for role in roles:
                payload = dict(inventory(role, []), observer=driver, cut="post_close", barrier_ref=pre,
                               enum_call=d.synthetic_call("enumerate_fd", role, 9), departure_ref=selector)
                if role == owner:
                    enumerators = [[i, 0, 4, 20+i, 5, 6, 1, 2, 3] for i in range(3)]
                    slots = [dict(number=i, fdinfo_flags=0, target_mode=0o40500, target_stat_dev=4,
                                  target_stat_ino=20+i, fdinfo_mnt_id=5) for i in range(3)]
                    payload["owner_inventory"] = dict(slots=slots, enum_call=dict(enumerators=enumerators))
                targets[role] = row("writer_inventory", "driver", payload)
                targets[role]["through_ns"] = 11 if role == "driver" else 20
                post["live_inventory_refs"].append(dict(role=role, birth=births[role], ref=save(targets[role])))
            for role in sorted(set(births) - set(roles)):
                ref = save(row("handle", owner, dict(birth=births[role])))
                term = save(row("terminal", owner, dict(role=role, si_pid=births[role]["pid"], identity_ref=ref,
                                                        waitid_call=d.synthetic_call("waitid", role, 1))))
                post["terminal_refs"].append(dict(role=role, birth=births[role], ref=term))
            args = row("post_close", "driver", post), index, driver, roles
            self.assertEqual(11, d.close_barrier(*args))
            raw_slots = targets[owner]["data"]["owner_inventory"]["slots"]
            for flags in (os.O_RDONLY, os.O_WRONLY):
                raw_slots.append(dict(slot, number=9, fdinfo_flags=flags))
                error = self.refusal("FAIL", "writer_close_self_inventory", d.close_barrier, *args)
                self.assertEqual((selector, 11), (error.actual["departure_ref"], error.actual["departure_ns"]))
                self.assertEqual([raw_slots[-1]], error.expected["residual"])
                raw_slots.pop()
            duplicate = save(copy.deepcopy(targets["driver"]))
            self.refusal("FAIL", "departure_inventory_multiplicity", d.close_barrier, *args)
            del index[d.canonical(duplicate)]
            post["close_call"]["rc"] = 1
            self.refusal("FAIL", "writer_close_rc", d.close_barrier, *args)
            post["close_call"]["rc"] = 0
            targets[owner]["data"]["enum_call"] = d.synthetic_call("enumerate_fd", owner, 12)
            self.refusal("FAIL", "departure_order", d.close_barrier, *args)
            targets[owner]["data"]["enum_call"] = d.synthetic_call("enumerate_fd", owner, 9)
            post["live_inventory_refs"].append(post["live_inventory_refs"][0])
            self.refusal("FAIL", "inventory_multiplicity", d.close_barrier, *args)

    def test_peer_credentials_each_direction(self):
        reg = {"reader": d.synthetic_birth("reader", 14), "holder": d.synthetic_birth("holder", 15)}
        for receiver, actual in (("reader", reg["holder"]), ("holder", reg["reader"])):
            peer = dict(registered_birth=actual, **{"peer_" + k: actual[k] for k in ("pid", "uid", "gid")})
            msg = dict(cred_count=1, rights_count=0, other_count=0, msg_flags=0,
                       **{"scm_" + k: actual[k] for k in ("pid", "uid", "gid")})
            d.peer_credentials(peer, msg, reg, receiver)
            for bad_sock, bad_msg in ((True, False), (False, True), (True, True)):
                sock, packet = copy.deepcopy(peer), copy.deepcopy(msg)
                if bad_sock:
                    sock["peer_gid"] += 1
                if bad_msg:
                    packet["scm_gid"] += 1
                self.refusal("FAIL", "peer_credentials" if bad_sock else "scm_credentials",
                             d.peer_credentials, sock, packet, reg, receiver)


class MatrixComparison(unittest.TestCase):
    """Each frozen pair must have a complete matching result in the closed original."""
    cache = None

    @classmethod
    def inputs(cls):
        if cls.cache is None:
            raw = d.load_canonical((d.JOURNAL / "controls/results.json").read_bytes())
            chain = d.Chain("controls", controls=True)
            index = {}
            groups = {}
            for item in raw:
                row, ref = chain.accept(d.hexbytes(item))
                pair = d.owner(row["control_owner"])
                if row["kind"] == "case_result":
                    groups.setdefault(pair, []).append((row["data"], ref))
                index[d.canonical(ref)] = row
            cls.cache = groups, index
        return cls.cache


def matrix_test(pair):
    def check(test):
        groups, index = test.inputs()
        test.assertEqual(1, len(groups.get(pair, [])), pair)
        result, ref = groups[pair][0]
        test.assertEqual(pair, (result["case_id"], result["variant"]))
        test.assertEqual(d.expected_path(pair), result["expected_path"])
        test.assertEqual(result["expected_path"], result["actual_path"], (pair, result["cut"]))
        for k in ("gate", "counts", "unknowns"):
            test.assertEqual(result["expected_" + k], result["actual_" + k], pair)
        test.assertEqual(d.specified_cut(pair), result["cut"], pair)
        test.assertEqual(0, result["case_rc"], pair)
        for target in result["evidence_rows"]:
            row = index[d.canonical(target)]
            test.assertLess(target["seq"], ref["seq"])
            test.assertIn(d.owner(row["control_owner"]), (pair, d.BASELINE))
    return check


class AdapterComparison(unittest.TestCase):
    """Exercise the injected comparator, independently of the stage-original test."""
    @classmethod
    def setUpClass(cls):
        manifest = d.decode_row((d.JOURNAL / "build/manifest.json").read_bytes())
        pins = d.named_pins(manifest)
        cls.names = list(pins)
        cls.values = {k: d.synthetic_pin(k, value) for k, value in pins.items()}
        cls.budget = d.capacity_control()


def adapter_test(pair):
    def check(test):
        try:
            result = d.control_operation(pair, test.names, test.values, d.genesis("controls"), test.budget)
            test.assertEqual(d.specified_cut(pair), d.boundary_cut(result))
            observed = "PASS"
        except d.Refusal as exc:
            observed = exc.disposition
            test.assertEqual(d.specified_cut(pair), exc.cut)
            if observed == "FAIL":
                test.assertIsNotNone(exc.actual)
        except NotImplementedError:
            test.fail(f"Offline adapter unavailable for {pair}")
        test.assertEqual(d.expected_path(pair), observed, pair)
    return check


def load_tests(loader, tests, pattern):
    manifest = d.decode_row((d.JOURNAL / "build/manifest.json").read_bytes())
    design = (d.JOURNAL / "design.txt").read_bytes()
    _, pairs = d.frozen_inventory(design, manifest)
    suite = unittest.TestSuite(loader.loadTestsFromTestCase(OfflineFixture))
    for case, variant in pairs:
        name = f"test_{case}__{variant.replace('.', '__')}"
        setattr(MatrixComparison, name, matrix_test((case, variant)))
        suite.addTest(MatrixComparison(name))
    for case, variant in pairs:
        name = f"test_adapter_{case}__{variant.replace('.', '__')}"
        setattr(AdapterComparison, name, adapter_test((case, variant)))
        suite.addTest(AdapterComparison(name))
    return suite
