import ast
import contextlib
from dataclasses import replace
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "observe.py"
spec = importlib.util.spec_from_file_location("b4_observe", SCRIPT)
g4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g4)


def compact(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True).encode()


def line(obj):
    return compact(obj) + b"\n"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


BOOT = "12345678-0000-4000-8000-000000000001"
NONCE = "c" * 64
GENESIS = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
# Frozen LF byte pins from the synthetic reader's two cuts.
FIRST = "c7500c9d80a9252ee892e7d343932a97c953da0492cacbbd424b4c96846ca7e3"
SECOND = "0d640106f9e1839a05b08455b325bccf9a340c390bdc4804ea6a61357fd3cb57"

# Independently held, post-birth synthetic stop registration. No registration constructor
# takes proposed journal or ACK bytes. UTF-8 encoding order is immaterial for this packet.
EXPECTED = dict(schema_version=1, campaign="fixture", pm="a"*64, pd="b"*64, index=7,
                boot=BOOT, observer_pid=11, observer_start=91, subject_pid=22,
                subject_start=92, tid=23, edge="provider.fragment", phase="entry", syscall=1,
                fd_identity={"netns": 15, "cookie": 24}, stimulus_nonce=NONCE, seq=2,
                previous=FIRST, proof=SECOND, stop_ns=120, deadline_ns=140)
RECEIPT = g4.ExpectedReceipt(compact(EXPECTED), 124, 126)
SEALS = (g4.SourceSeal(FIRST, "kernel-1", 50, 52, 0, 0, "fragments", 3, 90, 100, 103),
         g4.SourceSeal(SECOND, "kernel-1", 52, 56, 0, 0, "fragments", 5, 100, 120, 123))


def samples():
    before = dict(schema_version=1, campaign="fixture", id="LV05", stimulus="verify-reservations",
                  pm="a"*64, pd="b"*64, index=7, boot=BOOT, observer_pid=11, observer_start=91,
                  subject_pid=22, subject_start=92, tid=23, phase="entry", edge="provider.fragment",
                  syscall=1, fd_identity={"cookie": 24, "netns": 15}, stimulus_nonce=NONCE,
                  cut="before", seq=1, previous=GENESIS, stop_ns=100, deadline_ns=115, subject_seq=1,
                  source="kernel-1", cursor_start=50, cursor_end=52, loss_start=0, loss_end=0,
                  counter="fragments", count=3, clock="CLOCK_MONOTONIC",
                  executable_sha256="d"*64, namespace=15)
    after = dict(before, cut="after", seq=2, subject_seq=2, previous=FIRST, stop_ns=120,
                 deadline_ns=140, cursor_start=52, cursor_end=56, count=5)
    return before, after


def history():
    return b"".join(map(line, samples()))


def candidate():
    # Bytes proposed by the caller. Never pass this object into the receiver.
    obj = samples()[1]
    for field in ("id", "stimulus", "cut", "subject_seq", "source", "cursor_start", "cursor_end",
                  "loss_start", "loss_end", "counter", "count", "clock", "executable_sha256", "namespace"):
        del obj[field]
    return compact(dict(obj, proof=sha(line(samples()[1]))))


class Receiver:
    """Serial isolated test state. There is no issuer, transport, or resume callback."""
    def __init__(self, *outstanding):
        self.slots = outstanding

    def pending(self):
        return self.slots

    def take(self, expected):
        if len(self.slots) == 1 and self.slots[0] is expected:
            self.slots = ()
            return True
        return False


class JournalTests(unittest.TestCase):
    def test_complete_and_dropped_ack(self):
        # Discard the ACK. The source continued to the independently held final cursor.
        reading = g4.read_journal(history(), SEALS)
        self.assertIsNone(reading.reason)
        self.assertEqual(reading.delta(NONCE), 2)
        self.assertEqual([(p.seq, p.proof, p.cursor_end, p.count) for p in reading.prefix],
                         [(1, FIRST, 52, 3), (2, SECOND, 56, 5)])
        with self.assertRaises(g4.Refusal):
            g4.check_candidate(None, history(), SEALS, Receiver(RECEIPT))
        self.assertEqual(g4.read_journal(history(), SEALS), reading)

    def test_gap_and_absent_coverage(self):
        first, last = map(line, samples())
        for journal, seals, prefix_len in (
                (first, SEALS, 1), (first + last[:-1], SEALS, 1), (last, SEALS, 0),
                (last + first, SEALS, 0), (first + first, SEALS, 1),
                (history(), None, 0), (history(), (), 0), (history(), (None, SEALS[1]), 0),
                (history(), SEALS[:1], 1), (history(), (SEALS[0], None), 1)):
            with self.subTest(prefix=prefix_len, seals=seals):
                reading = g4.read_journal(journal, seals)
                self.assertIsNotNone(reading.reason)
                self.assertIsNone(reading.delta(NONCE))
                self.assertEqual(len(reading.prefix), prefix_len)
                if prefix_len:
                    self.assertEqual((reading.prefix[0].count, reading.prefix[0].cursor_end), (3, 52))
                with self.assertRaises(g4.Refusal):
                    g4.check_candidate(candidate(), journal, seals, Receiver(RECEIPT))
        # A later torn append disqualifies the tip, retaining the earlier complete interval.
        reading = g4.read_journal(history() + b"{", SEALS)
        self.assertIsNotNone(reading.reason)
        self.assertEqual(reading.delta(NONCE), 2)

    def test_closed_schema_and_exact_bytes(self):
        first, after = map(line, samples())
        missing_field = samples()[1]
        del missing_field["deadline_ns"]
        for raw in (line(missing_field), after[:-1], after[:-1] + b"\r\n", after + b"\n",
                    after.replace(b'"tid":23', b'"tid":23,"tid":23'),
                    after.replace(b'"cookie":24', b'"cookie":24,"cookie":24'),
                    after.replace(b'"count":5', b'"count":5.0'), after.replace(b'120', b'NaN'),
                    after.replace(b'"index":7', b'"index":true'), after.replace(b'"tid":23', b'"tid":[]'),
                    line(dict(samples()[1], extra=1)), line(dict(samples()[1], campaign="\x01")),
                    line(dict(samples()[1], fd_identity={"cookie": 1})),
                    line(dict(samples()[1], subject_seq=1 << 64)), b'\xff\n'):
            # Even a re-pinned malformed specimen must fail grammar or framing checks.
            with self.subTest(raw=raw[:40]):
                seals = (SEALS[0], replace(SEALS[1], proof=sha(raw)))
                self.assertIsNotNone(g4.read_journal(first + raw, seals).reason)
        for raw in (after[:-1] + b" \n", after.replace(b'"index":7', b'"index": 7')):
            self.assertEqual(g4.read_journal(first + raw, SEALS).reason, "pin_changed")
        self.assertEqual(g4.read_journal(history(), (SEALS[0], replace(SEALS[1],
                         proof=sha(after[:-1])))).reason, "pin_changed")

    def test_repinned_inconsistent_chain_or_interval(self):
        first, after = samples()
        for changes in (dict(previous=GENESIS), dict(previous=SECOND), dict(seq=3), dict(subject_seq=1),
                        dict(subject_seq=3), dict(stimulus_nonce="f"*64), dict(cut="before"),
                        dict(observer_start=90), dict(subject_start=91, subject_seq=1),
                        dict(executable_sha256="b"*64), dict(namespace=8), dict(clock="REALTIME"),
                        dict(subject_pid=25, subject_seq=1), dict(tid=25, subject_seq=1),
                        dict(fd_identity={"netns": 15, "cookie": 25}), dict(syscall=44),
                        dict(edge="provider.connect"), dict(phase="exit"), dict(index=8),
                        dict(campaign="fixture2"), dict(pm="e"*64), dict(pd=None),
                        dict(id="LV06", stimulus="verify-settlements"), dict(stop_ns=102),
                        dict(stop_ns=123, deadline_ns=123)):
            raw = line(dict(after, **changes))
            with self.subTest(changes=changes):
                reading = g4.read_journal(line(first) + raw,
                                          (SEALS[0], replace(SEALS[1], proof=sha(raw))))
                self.assertIsNotNone(reading.reason)
                self.assertIsNone(reading.delta(NONCE))
                self.assertEqual(len(reading.prefix), 1)

    def test_source_cursor_loss_and_counts(self):
        first, after = samples()
        for changes in (dict(source="kernel-2"), dict(cursor_start=53), dict(cursor_start=51),
                        dict(cursor_end=51), dict(loss_end=1), dict(loss_start=1, loss_end=1),
                        dict(count=2), dict(count=8), dict(counter="posts")):
            with self.subTest(changes=changes):
                raw = line(dict(after, **changes))
                # The external source itself reports a gap, loss, switch or contradiction.
                external = replace(SEALS[1], proof=sha(raw), **changes)
                reading = g4.read_journal(line(first) + raw, (SEALS[0], external))
                self.assertIsNotNone(reading.reason)
                self.assertIsNone(reading.delta(NONCE))
                self.assertEqual(reading.prefix[-1].count, 3)
        # The retained bytes look continuous, but the external observation disagrees.
        for changes in (dict(cursor_start=49), dict(loss_end=1), dict(source="other"),
                        dict(count=6), dict(from_ns=101), dict(through_ns=119), dict(fsynced_ns=119)):
            with self.subTest(changes=changes):
                self.assertIsNone(g4.read_journal(history(), (SEALS[0], replace(
                    SEALS[1], **changes))).delta(NONCE))

    def test_late_fsync_keeps_measured_count(self):
        seals = (SEALS[0], replace(SEALS[1], fsynced_ns=140))
        reading = g4.read_journal(history(), seals)
        self.assertEqual((reading.reason, reading.delta(NONCE)), ("deadline", 2))
        with self.assertRaisesRegex(g4.Refusal, "deadline"):
            g4.check_candidate(candidate(), history(), seals, Receiver(RECEIPT))

    def test_interleaved_subjects_and_previous_record_not_prefix(self):
        a, b = samples()
        # Two thread sequences (1,1,2,2) within the same reader sequence (1,2,3,4).
        other = dict(a, tid=29, stimulus_nonce="e"*64, seq=2, previous=FIRST,
                     stop_ns=110, deadline_ns=119, cursor_start=52, cursor_end=53, count=0)
        second = sha(line(other))
        b.update(seq=3, previous=second, cursor_start=53)
        third = sha(line(b))
        last = dict(other, cut="after", seq=4, subject_seq=2, previous=third,
                    stop_ns=130, deadline_ns=145, cursor_start=56, cursor_end=57)
        seals = (SEALS[0], g4.SourceSeal(second, "kernel-1", 52, 53, 0, 0, "fragments", 0, 100, 110, 111),
                 replace(SEALS[1], proof=third, cursor_start=53, from_ns=110),
                 g4.SourceSeal(sha(line(last)), "kernel-1", 56, 57, 0, 0, "fragments", 0, 120, 130, 131))
        prefix = line(a) + line(other) + line(b)
        reading = g4.read_journal(prefix + line(last), seals)
        self.assertIsNone(reading.reason)
        self.assertEqual((reading.delta(NONCE), reading.delta(other["stimulus_nonce"])), (2, 0))
        raw = line(dict(last, previous=sha(prefix)))
        reading = g4.read_journal(prefix + raw, seals[:3] + (replace(seals[3], proof=sha(raw)),))
        self.assertEqual(reading.reason, "journal_link")
        self.assertEqual(reading.delta(NONCE), 2)
        self.assertIsNone(reading.delta(other["stimulus_nonce"]))


class CandidateTests(unittest.TestCase):
    def test_consistent_replacement_cannot_supply_its_own_binding(self):
        before, after = samples()
        before["subject_start"] = after["subject_start"] = 94
        after["previous"] = sha(line(before))
        raw = compact(dict(json.loads(candidate()), subject_start=94,
                           previous=after["previous"], proof=sha(line(after))))
        changed = line(before) + line(after)
        self.assertEqual(g4.read_journal(changed, SEALS).reason, "pin_changed")
        # Even a separately sealed second birth cannot use the first stopped tuple.
        other_seals = (replace(SEALS[0], proof=after["previous"]),
                       replace(SEALS[1], proof=sha(line(after))))
        self.assertIsNone(g4.read_journal(changed, other_seals).reason)
        with self.assertRaisesRegex(g4.Refusal, "packet_binding"):
            g4.check_candidate(raw, changed, other_seals, Receiver(RECEIPT))

    def test_single_use(self):
        held = Receiver(RECEIPT)
        self.assertIsNone(g4.check_candidate(candidate(), history(), SEALS, held))
        with self.assertRaises(g4.Refusal):
            g4.check_candidate(candidate(), history(), SEALS, held)

    def test_independent_binding(self):
        for changes in (dict(boot="12345678-0000-4000-8000-000000000002"),
                        dict(observer_pid=12), dict(observer_start=92), dict(subject_pid=21),
                        dict(subject_start=93), dict(tid=21), dict(stop_ns=121), dict(deadline_ns=141),
                        dict(pm="d"*64), dict(pd=None), dict(previous=SECOND), dict(proof=FIRST),
                        dict(phase="exit"), dict(edge="provider.connect"), dict(stimulus_nonce="f"*64),
                        dict(seq=1), dict(index=8), dict(fd_identity={"dev": 15, "ino": 24})):
            raw = compact(dict(json.loads(candidate()), **changes))
            with self.subTest(changes=changes), self.assertRaises(g4.Refusal):
                g4.check_candidate(raw, history(), SEALS, Receiver(RECEIPT))
            # Even an agreeing packet/slot cannot override the independent journal.
            with self.assertRaises(g4.Refusal):
                g4.check_candidate(raw, history(), SEALS, Receiver(replace(RECEIPT, binding=raw)))
        with self.assertRaises(g4.Refusal):
            g4.check_candidate(candidate(), history(), SEALS, Receiver(
                replace(RECEIPT, binding=compact(dict(EXPECTED, subject_start=93)))))

    def test_ambiguous_late_or_lost(self):
        for held in (None, Receiver(), Receiver(RECEIPT, RECEIPT),
                     Receiver(replace(RECEIPT, received_ns=122)),
                     Receiver(replace(RECEIPT, received_ns=127)),
                     Receiver(replace(RECEIPT, received_ns=140, checked_ns=140)),
                     Receiver(replace(RECEIPT, checked_ns=140))):
            with self.subTest(held=held), self.assertRaises(g4.Refusal):
                g4.check_candidate(candidate(), history(), SEALS, held)
        with patch.object(Receiver, "take", return_value=False), self.assertRaises(g4.Refusal):
            g4.check_candidate(candidate(), history(), SEALS, Receiver(RECEIPT))

    def test_packet_schema(self):
        for raw in (None, candidate() + b"\n", b" " + candidate(), b"x"*4097,
                    compact(dict(EXPECTED, extra=1)), compact(dict(EXPECTED, pd="F"*64)),
                    compact(dict(EXPECTED, syscall=None)), compact(dict(EXPECTED, edge="new.edge")),
                    compact(dict(EXPECTED, phase="birth")), compact(dict(EXPECTED, tid=True)),
                    compact(dict(EXPECTED, fd_identity={"dev": 1, "ino": True})),
                    compact(dict(EXPECTED, proof=None)), candidate().replace(b'"seq":2', b'"seq":2,"seq":2')):
            with self.subTest(), self.assertRaises(g4.Refusal):
                g4.check_candidate(raw, history(), SEALS, Receiver(RECEIPT))


class PublicTests(unittest.TestCase):
    path = "/fixture/campaign/manifest.json"

    def refusal(self, argv, reason):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(g4.main(argv), 2)
        self.assertEqual(out.getvalue().encode(),
                         line(dict(schema_version=1, status="refused", reason=reason)))

    def test_closed_vocabulary(self):
        lane = ast.parse((SCRIPT.parent / "lane.py").read_bytes())
        verbs = next(ast.literal_eval(n.value) for n in lane.body if isinstance(n, ast.Assign)
                     and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "ROWS")
        self.assertEqual(g4.ROWS, {row: verb for verb, row in verbs.items()})
        for row, verb in g4.ROWS.items():
            for stimulus in (verb, *g4.QUALIFIED.get(row, ())):
                for action in ("arm", "before", "after", "verify"):
                    self.refusal([self.path, "4294967295", action, row, stimulus], "reader_required")
        good = [self.path, "7", "arm", "LV05", "verify-reservations"]
        for argv, reason in (([], "argument"), (good[:-1], "argument"), (good + ["proof"], "argument"),
                             (["/fixture/../manifest.json", *good[1:]], "path"),
                             (["manifest.json", *good[1:]], "path"),
                             ([self.path, "01", *good[2:]], "index"),
                             ([self.path, "4294967296", *good[2:]], "index"),
                             (good[:2] + ["release"] + good[3:], "action_required"),
                             (good[:3] + ["LV5", good[-1]], "stimulus"),
                             (good[:4] + ["verify-settlements"], "stimulus"),
                             (good[:4] + [good[-1] + ".test"], "stimulus"),
                             (good[:3] + ["DQ01", "rehearse"], "stimulus")):
            self.refusal(argv, reason)

    def test_cli_has_no_effect_path(self):
        # After ordinary interpreter/module startup, audit each public main invocation.
        # The hook only records events during main and is permanently inert afterwards.
        events = []
        active = False

        def audit(event, args):
            if active:
                events.append(event)

        sys.addaudithook(audit)
        argv = [self.path, "7", "arm", "LV05", "verify-reservations"]
        try:
            with patch.object(g4, "read_journal", side_effect=AssertionError), \
                 patch.object(g4, "check_candidate", side_effect=AssertionError):
                for args, reason in ((argv, "reader_required"), (argv + ["test"], "argument")):
                    active = True
                    self.refusal(args, reason)
                    active = False
        finally:
            active = False
        self.assertEqual(events, [])
        for args, reason in ((argv, "reader_required"), (argv + ["test"], "argument")):
            child = subprocess.run(["/usr/bin/python3", "-I", "-B", str(SCRIPT), *args],
                                   cwd="/", env={}, close_fds=True, capture_output=True, timeout=2)
            self.assertEqual((child.returncode, child.stdout, child.stderr),
                             (2, line(dict(schema_version=1, status="refused", reason=reason)), b""))

    def test_parent_components(self):
        pins = {
            "lane.py": "3a7776f3c0a6dc8fa64b3705f4bdebe922d7e4990a9201d81f0cc5b8a28aaa0a",
            "custody.py": "e136c8d9255b73ae741c4b322499c901c1860cb15e5c43be95dbeddb3891bdcb",
            "tests/test_lane.py": "54d4e21adf0b2ea231b61d599033e401653a65818ab17c345e5925ea8e18d6ac",
            "tests/test_custody.py": "0c7a121cdbed268a0169c44f302f644aa2120475bf0e7d2d46ac788d4abcbbcf",
            "tests/host_checks.py": "a5f21be1e8d93500c3e559707fc3450c3dccb807172a4d8d2b39cf7bfa7ca359",
            "tests/offline.sh": "4ff0d8a5045be2283ccd45a4fb0cc431fbb8cb07154f0539a343c651be79f3df",
        }
        for name, pin in pins.items():
            with self.subTest(name=name):
                self.assertEqual(sha((SCRIPT.parent / name).read_bytes()), pin)
