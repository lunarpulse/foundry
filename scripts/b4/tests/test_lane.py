"""In-memory public specimens. Only test_public_process invokes a child (lane CLI)."""
import dataclasses
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "lane.py"
spec = importlib.util.spec_from_file_location("b4_public_lane", SCRIPT)
lane = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lane)

replace = dataclasses.replace
fields = dataclasses.asdict
MANIFEST = "/fixture/campaign/manifest.json"
ARGV = [MANIFEST, "7", "read-evaluation"]
BOOT = "11111111-2222-3333-4444-555555555555"


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def doc(obj):
    return encode(obj) + b"\n"


class FixtureConsumer:
    """Independently seeded single-slot ledger for serial tests. No enrollment API."""

    def __init__(self, registration):
        self._registration = registration

    def pending(self):
        return self._registration

    def take(self, reg):
        if reg is not self._registration or reg is None:
            return False
        self._registration = None
        return True


class SelectorTest(unittest.TestCase):
    def setUp(self):
        self.entry = lane.Entry(7, "/fixture/slots/seven", "/fixture/slots/seven/product.sqlite",
                                "I7", "D7", 24007, "issuer", "source7", "/fixture/E/allocations/7")
        self.manifest = dict(schema_version=1, campaign="fixture", mode="fixture",
                             campaign_root="/fixture/campaign", evidence_root="/fixture/E",
                             entries=[fields(self.entry)])
        self.raw = doc(self.manifest)
        self.pin = lane.ManifestCheckpoint(MANIFEST, sha(b"fixture inode chain"), sha(self.raw),
                                           "fixture", "/fixture/E", self.entry)
        self.birth = lane.Birth(BOOT, 123, 456)
        self.prev = (b"public admission\n", b"public result\n")
        self.reg = lane.Registration(self.pin, self.birth, "read-evaluation", sha(b"proposal"),
                                     sha(b"campaign nonce"), sha(b"action nonce"),
                                     tuple(map(sha, self.prev)), self.entry.root + "/ipc/control.sock",
                                     lane.Birth(BOOT, 101, 290))
        self.message = dict(schema_version=1, action="read-evaluation", campaign="fixture",
                            pd=self.reg.pd, pm=self.pin.pm, index=7, root=self.entry.root,
                            nonce=self.reg.nonce, stimulus_nonce=self.reg.stimulus_nonce,
                            operands=list(map(sha, self.prev)))
        self.routing = {k: v for k, v in self.message.items() if k not in ("action", "operands")}
        self.routing.update(socket=self.reg.socket, service_pid=101, service_start=290)
        self.consumer = FixtureConsumer(self.reg)

    def request(self, **changes):
        args = dict(argv=ARGV, manifest_bytes=self.raw, opened_chain=self.pin.chain,
                    routing_bytes=doc(self.routing), request_bytes=doc(self.message), caller=self.birth,
                    predecessor_bytes=self.prev, consumer=self.consumer)
        args.update(changes)
        return lane.fixture_request(**args)

    def deny(self, **changes):
        with self.assertRaises(lane.Refusal):
            self.request(**changes)
        self.assertIs(self.consumer.pending(), self.reg)

    def test_public_vocabulary_and_uint32(self):
        self.assertEqual(set(lane.ROWS.values()),
                         {f"LV{i:02}" for i in range(1, 14)} | {f"DQ{i:02}" for i in range(1, 9)})
        for action in (*lane.ROWS, "rehearse"):
            self.assertEqual(lane.parse([MANIFEST, "4294967295", action]),
                             lane.Selector(MANIFEST, 4294967295, action))
        self.assertEqual(lane.parse([MANIFEST, "0", "issue"]).index, 0)
        for val in ("", " 7", "+7", "7.0", "007", "-1", "4294967296", "9" * 120, "７"):
            self.deny(argv=[MANIFEST, val, "issue"])
        for val in ("validate", "LV09", "read-evaluation.absent", "Issue", "issue ", "issue\n"):
            self.deny(argv=[MANIFEST, "7", val])
        for val in ("manifest.json", "/manifest.json", "/a/./manifest.json", "/a//manifest.json",
                    "/a/../manifest.json", "/a/manifest.json/", "/a/x", "/a\0/manifest.json"):
            self.deny(argv=[val, "7", "issue"])
        self.deny(argv=ARGV + ["--pd"])
        self.deny(argv=ARGV[:2])

    def test_public_process(self):
        # A nonexistent path suffices, even for every well-formed selector.
        cases = [([], "action_required"), (ARGV + ["caller-proof"], "argument"),
                 ([MANIFEST, "01", "issue"], "index"), ([MANIFEST, "7", "arm"], "action_required"),
                 (["relative", "7", "issue"], "path")]
        for action in (*lane.ROWS, "rehearse"):
            reason = "reader_required" if action in lane.PREPARATION else "bound_context_required"
            cases.append(([MANIFEST, "7", action], reason))
        for action in ("prepare-store", "admit-local"):
            for pd in ("null", self.reg.pd):
                cases.append(([MANIFEST, "7", action, pd], "argument"))
        for args, reason in cases:
            with self.subTest(args=args):
                proc = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *args],
                                      capture_output=True, env={}, cwd="/", timeout=2, close_fds=True)
                self.assertEqual((proc.returncode, proc.stderr), (2, b""))
                self.assertEqual(proc.stdout, doc(dict(reason=reason, schema_version=1,
                                                       status="refused")))

    def test_exact_request_one_use(self):
        self.assertEqual(self.request(), encode(self.message))
        self.assertIsNone(self.consumer.pending())
        with self.assertRaisesRegex(lane.Refusal, "^bound_context_required$"):
            self.request()

    def test_missing_consumer_and_lost_consume(self):
        self.deny(consumer=None)

        class LostRace(FixtureConsumer):
            def take(self, reg):
                return False

        self.deny(consumer=LostRace(self.reg))

    def test_current_registration(self):
        self.deny(argv=["/fixture/other/manifest.json", *ARGV[1:]])
        self.deny(argv=[MANIFEST, "0", ARGV[2]])
        self.deny(argv=[*ARGV[:2], "execute-once"])
        self.deny(opened_chain=sha(b"replaced"))
        self.deny(manifest_bytes=self.raw[:-1])
        for change in ({"pid": 124}, {"start": 455}, {"boot": BOOT.replace("1", "a")},
                       {"pid": True}):
            self.deny(caller=replace(self.birth, **change))
        for change in ({"root": "/elsewhere"}, {"db": "/elsewhere/product.sqlite"},
                       {"receipt_issuer": "other"}, {"database_id": "old"}, {"index": True}):
            checkpoint = replace(self.pin, selected=replace(self.entry, **change))
            self.deny(consumer=FixtureConsumer(replace(self.reg, checkpoint=checkpoint)))

    def test_routing_is_data_only(self):
        for change in ({"schema_version": True}, {"service_start": 289}, {"service_pid": True},
                       {"socket": "/elsewhere/control.sock"}, {"action": ARGV[2]}, {"pd": None},
                       {"root": "/fixture/other"}, {"stimulus_nonce": sha(b"old")}):
            self.deny(routing_bytes=doc(dict(self.routing, **change)))
        self.deny(routing_bytes=doc(self.message))
        self.deny(routing_bytes=doc(self.routing), consumer=None)
        self.deny(routing_bytes=doc(self.routing).replace(b'"index":7', b'"index":7,"index":7'))

    def test_changed_or_malformed_manifest_even_if_hashed(self):
        entry = fields(self.entry)
        other = fields(lane.Entry(8, "/fixture/slots/eight", "/fixture/slots/eight/product.sqlite",
                                  "I8", "D8", 24008, "issuer", "source8", "/fixture/E/allocations/8"))
        for change in ({"mode": "real"}, {"schema_version": True}, {"entries": []},
                       {"campaign_root": "/elsewhere"}, {"evidence_root": "/fixture/campaign/E"},
                       {"extra": 1}, {"entries": [entry, entry]},
                       {"entries": [entry, dict(other, database_id=entry["database_id"])]},
                       {"entries": [dict(entry, allocation_evidence="/fixture/E/allocations/0")]},
                       {"entries": [dict(entry, port=0)]}, {"entries": [dict(entry, index=True)]}):
            raw = doc(dict(self.manifest, **change))
            pin = replace(self.pin, pm=sha(raw))
            with self.assertRaises(lane.Refusal):
                lane.fixture_selection(lane.parse(ARGV), raw, pin.chain, pin)
        raw = doc(dict(self.manifest, entries=[other, entry]))
        pin = replace(self.pin, pm=sha(raw))
        self.assertEqual(lane.fixture_selection(lane.parse(ARGV), raw, pin.chain, pin),
                         self.entry.root)
        raw = self.raw.replace(b'"index":7', b'"index":0,"index":7')
        with self.assertRaises(lane.Refusal):
            lane.fixture_selection(lane.parse(ARGV), raw, pin.chain, replace(pin, pm=sha(raw)))

    def test_request_exact_fields_bytes_and_predecessor_order(self):
        for changes in ({"schema_version": True}, {"index": True}, {"index": 7.0},
                        {"index": "7"}, {"pd": None}, {"root": "/fixture/slots/other"},
                        {"pm": sha(b"old")}, {"nonce": sha(b"old campaign")},
                        {"stimulus_nonce": sha(b"old stimulus")}, {"extra": "ignored"},
                        {"operands": []}, {"operands": list(reversed(self.reg.operands))}):
            self.deny(request_bytes=doc(dict(self.message, **changes)))
        for key in self.message:
            self.deny(request_bytes=doc({k: v for k, v in self.message.items() if k != key}))
        for raw in (doc(self.message).replace(b'"index":7', b'"index":7,"index":7'),
                    b"{}", b"\xff", b"x" * 4097):
            self.deny(request_bytes=raw)
        self.deny(predecessor_bytes=(self.prev[0][:-1], self.prev[1]))
        self.deny(predecessor_bytes=self.prev[::-1])

    def test_never_build_preparation_or_unmapped_control(self):
        for action in lane.PREPARATION:
            for pd in (None, self.reg.pd):
                with self.assertRaisesRegex(lane.Refusal, "^reader_required$"):
                    self.request(argv=[MANIFEST, "7", action],
                                 request_bytes=doc(dict(self.message, action=action, pd=pd)))
        for action in (lane.ROWS.keys() - lane.CONTROL) | {"rehearse"}:
            self.deny(argv=[MANIFEST, "7", action])
        self.assertIs(self.consumer.pending(), self.reg)

    def test_control_reply(self):
        receipt = b'{"public":1}\n'
        reply = dict(schema_version=1, action="read-evaluation", stimulus_nonce=self.reg.stimulus_nonce,
                     status="ok", reason=None, proof=sha(receipt))
        def check(msg, retained):
            lane.check_reply(doc(msg), ARGV[2], self.reg.stimulus_nonce, retained)
        check(reply, receipt)
        for retained in (receipt[:-1], None):
            with self.assertRaises(lane.Refusal):
                check(reply, retained)
        for change in ({"schema_version": True}, {"action": "issue"}, {"extra": 1},
                       {"stimulus_nonce": sha(b"stale")}, {"proof": None},
                       {"status": "refused", "reason": "unknown", "proof": None}):
            with self.assertRaises(lane.Refusal):
                check(dict(reply, **change), receipt)
        with self.assertRaisesRegex(lane.Refusal, "^inspection_only$"):
            check(dict(reply, status="refused", reason="inspection_only", proof=None), None)

    def test_replay_raw_bytes(self):
        stored = b'{"ok": true}'
        original = dict(approval=stored + b"\n", evaluation=b"{}", retrospective=b"{}\n")
        lane.compare_replay(stored, original, original.copy())
        for changed in (dict(original, approval=stored), dict(original, evaluation=b"{ }"),
                        dict(original, retrospective=b"{}"), dict(original, approval=None)):
            with self.assertRaises(lane.Refusal):
                lane.compare_replay(stored, original, changed)
        with self.assertRaises(lane.Refusal):
            lane.compare_replay(stored + b"\n", original, original)


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.action = "read-evaluation"
        self.stimulus = "read-evaluation.absent"
        self.pm, self.nonce = sha(b"manifest"), sha(b"control")
        self.start, first = self.cut("before", 2, 1)
        self.end, last = self.cut("after", 4, 0)
        self.interval = lane.Interval("fixture", self.pm, 7, self.action, self.stimulus,
                                      self.nonce, first, last, lane.COUNTERS, lane.COUNTERS)

    def cut(self, phase, seq, held):
        # Independent immutable fixture records from the two sources.
        counts = {name: 0 for name in lane.COUNTERS}
        counts["held_microusd"] = held
        data = dict(index=7, phase=phase, stimulus_nonce=self.nonce, registry_prefix=sha(b"registry"),
                    ticket_prefix=sha(b"ticket"), allocation=counts, cumulative=counts)
        def snapshot(history):
            return doc(dict(schema_version=1, campaign="fixture", seq=seq, previous=sha(history),
                            prefix_len=len(history), data=data))
        reader, custody = snapshot(b"reader-prefix"), snapshot(b"custody-prefix")
        event = doc(dict(phase=phase, seq=seq, name=self.stimulus))
        receipt = doc(dict(schema_version=1, action=phase, id="LV09", stimulus=self.stimulus,
                           pm=self.pm, index=7, stimulus_nonce=self.nonce, seq=seq, proof=sha(event)))
        return lane.Sample(receipt, event, reader, custody), lane.Cut(seq, sha(event),
                                                                      sha(reader), sha(custody))

    def compare(self, **changes):
        args = dict(interval=self.interval, before=self.start, after=self.end)
        args.update(changes)
        return lane.counter_deltas(**args)

    def test_measured_zero_and_signed_level_change(self):
        delta = self.compare()
        for scope in lane.SCOPES:
            self.assertEqual(delta[scope]["contacts"], 0)
            self.assertEqual(delta[scope]["held_microusd"], -1)

    def test_missing_samples_partial_coverage_and_null(self):
        for change in (dict(before=None), dict(after=None),
                       dict(after=None, interval=replace(self.interval, after=None)),
                       dict(before=replace(self.start, custody_totals=None))):
            self.assertTrue(all(x is None for counts in self.compare(**change).values()
                                for x in counts.values()))
        delta = self.compare(interval=replace(self.interval, allocation_coverage=lane.COUNTERS - {"posts"}))
        self.assertIsNone(delta["allocation"]["posts"])
        self.assertEqual(delta["cumulative"]["posts"], 0)
        delta = self.changed_counts("posts", None)
        self.assertIsNone(delta["allocation"]["posts"])
        self.assertEqual(delta["cumulative"]["posts"], 0)

    def changed_counts(self, key, value):
        data = json.loads(self.end.custody_totals)
        data["data"]["allocation"][key] = value
        raw = doc(data)
        cut = replace(self.interval.after, custody_totals_sha=sha(raw))
        return self.compare(interval=replace(self.interval, after=cut),
                            after=replace(self.end, custody_totals=raw))

    def test_mismatch_and_noninteger_samples(self):
        for val in (1, True, "0", 0.0, -1, 1 << 63):
            with self.assertRaises(lane.Refusal):
                self.changed_counts("contacts", val)
        with self.assertRaises(lane.Refusal):
            self.changed_counts("unexpected", 0)
        with self.assertRaises(lane.Refusal):
            self.compare(after=replace(self.end, reader_totals=self.end.reader_totals[:-1]))

    def test_separate_brackets_and_context(self):
        for change in ({"before": self.end, "after": self.start},
                       {"after": replace(self.end, event=self.start.event)},
                       {"after": replace(self.end, receipt=self.end.receipt[:-1])},
                       {"after": replace(self.end, custody_totals=self.start.custody_totals)},
                       {"interval": replace(self.interval, stimulus="read-evaluation.no-bearer")},
                       {"interval": replace(self.interval, campaign="other")},
                       {"interval": replace(self.interval, index=8)},
                       {"interval": replace(self.interval, stimulus_nonce=sha(b"old"))},
                       {"interval": replace(self.interval, after=self.interval.before)}):
            with self.assertRaises(lane.Refusal):
                self.compare(**change)
        receipt = json.loads(self.end.receipt)
        for change in ({"id": "LV10"}, {"action": "before"}, {"proof": sha(b"other")},
                       {"index": True}, {"seq": 4.0}, {"extra": 1}):
            with self.assertRaises(lane.Refusal):
                self.compare(after=replace(self.end, receipt=doc(dict(receipt, **change))))

    def test_native_outcomes_survive_measurement(self):
        cmd = lane.CommandObservation(self.pm, 7, self.stimulus, self.nonce, 3, "http", 404)
        for kind, value in (("http", 200), ("http", 401), ("http", 404), ("exit", 0), ("exit", 2),
                            ("signal", 9), ("timeout", None), ("unknown", None)):
            self.assertEqual(lane.command_outcome(self.interval, replace(cmd, kind=kind, value=value)),
                             (kind, value))
        self.assertEqual(lane.command_outcome(self.interval, None), ("unknown", None))
        for change in ({"seq": 2}, {"seq": 4}, {"stimulus": self.action}, {"index": True},
                       {"value": True}, {"value": 99}, {"kind": "timeout"}, {"kind": "pass"}):
            with self.assertRaises(lane.Refusal):
                lane.command_outcome(self.interval, replace(cmd, **change))

    def test_human_restart_and_denial_commands_have_separate_intervals(self):
        for action, steps in (("human-decision", ("result", "grant", "approve")),
                              ("replay-readonly", ("restart", "approval")),
                              ("read-evaluation", ("no-bearer", "absent"))):
            for step in steps:
                name = f"{action}.{step}"
                nonce = sha(name.encode())
                interval = replace(self.interval, action=action, stimulus=name, stimulus_nonce=nonce)
                cmd = lane.CommandObservation(self.pm, 7, name, nonce, 3, "exit", 0)
                self.assertEqual(lane.command_outcome(interval, cmd), ("exit", 0))
                with self.assertRaises(lane.Refusal):
                    lane.command_outcome(interval, replace(cmd, stimulus_nonce=self.nonce))
                with self.assertRaises(lane.Refusal):
                    lane.command_outcome(replace(interval, stimulus=action), replace(cmd, stimulus=action))
