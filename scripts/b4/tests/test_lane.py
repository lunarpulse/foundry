"""Public selector specimens and disposable offline preparation fixtures."""
import contextlib
import dataclasses
import errno
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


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


TEMPLATES = SCRIPT.parents[2] / "docs/acceptance/b4/w2"


class OfflineFixture(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(dir="/tmp"))
        self.addCleanup(shutil.rmtree, self.root)

    def cli(self, *args):
        proc = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *map(str, args)],
                              cwd=self.root, capture_output=True)
        self.assertEqual(proc.stderr, b"")
        return proc.returncode, json.loads(proc.stdout)


class TaskRepoTest(OfflineFixture):
    def setUp(self):
        super().setUp()
        self.repo = self.root / "destination"
        self.pack = self.root / "fixture.pack"
        self.expect = self.root / "expect.json"

    def fixture(self, toml=None, extra=None, author="Fixture", subject="fixture"):
        source = self.root / "source"
        source.mkdir()
        empty = self.root / "empty"
        empty.mkdir()
        env = dict(PATH=os.defpath, HOME=str(empty), GIT_CONFIG_NOSYSTEM="1",
                   GIT_CONFIG_GLOBAL="/dev/null", GIT_TEMPLATE_DIR=str(empty),
                   GIT_AUTHOR_NAME=author, GIT_COMMITTER_NAME="Fixture",
                   GIT_AUTHOR_EMAIL="fixture@invalid", GIT_COMMITTER_EMAIL="fixture@invalid")
        def git(*argv, raw=b""):
            return subprocess.run(["git", *argv], input=raw, capture_output=True, check=True,
                                  env=env, cwd=source).stdout

        git("init")
        manifest = b'[package]\nname = "demo"\nversion = "0.1.0"\n[dependencies]\n'
        lock = b'version = 3\n'
        files = {"Cargo.toml": toml if toml is not None else manifest,
                 "Cargo.lock": lock, "src/main.rs": b"fn main() {}\n"}
        files.update(extra or {})
        for name, raw in files.items():
            path = source / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(raw)
        git("add", ".")
        git("commit", "-m", subject)
        base = git("rev-parse", "HEAD").decode().strip()
        self.pack.write_bytes(git("pack-objects", "--revs", "--stdout", raw=b"HEAD\n"))
        items = []
        for line in git("rev-list", "--objects", "HEAD").splitlines():
            oid = line.split()[0].decode()
            items.append(dict(type=git("cat-file", "-t", oid).decode().strip(), sha1=oid))
        members = [dict(path=name, mode="100644", blob_sha1=git("rev-parse", "HEAD:" + name).decode().strip())
                   for name in files]
        raw = self.pack.read_bytes()
        self.e = dict(pack=dict(sha256=sha(raw), bytes=len(raw)),
                      objects=dict(count=len(items), types=items), base=base, members=members,
                      package=dict(name="demo", version="0.1.0", dependencies=0),
                      lock=dict(bytes=len(lock), sha256=sha(lock)))
        self.expect.write_bytes(doc(self.e))

    def args(self):
        return ["verify-task-repo", "--repo", str(self.repo), "--pack", str(self.pack),
                "--expect", str(self.expect)]

    def refusal(self, reason, created=False, receipt_name="refused.json"):
        code, data = self.cli(*self.args())
        self.assertEqual((code, data["result"]), (3, "refused"))
        self.assertEqual(data["reasons"], [reason])
        if created:
            self.assertEqual(data["receipt"], dict(name=receipt_name, collision=receipt_name != "refused.json"))
            self.assertEqual(json.loads((self.repo / receipt_name).read_bytes()), data)
        elif "field" in data:
            self.assertEqual(set(data), {"result", "reasons", "field"})
        else:
            self.assertEqual(data["steps"], [])
        return data

    def test_verified_frozen_steps(self):
        self.fixture()
        code, r = self.cli(*self.args())
        self.assertEqual((code, r["result"], r["reasons"]), (0, "verified", []))
        self.assertEqual(r["expect"], self.e)
        checks = ("expectation repo_path pack_file pack_bytes pack_sha256 repo_create git_environment "
                  "version init index-pack pack_name installed_pack installed_bytes verify-pack objects "
                  "checkout rev-parse head status clean fsck fsck_empty ls-tree members package lock").split()
        self.assertEqual(r["checks"], dict.fromkeys(checks, True))
        self.assertEqual(r["measured"]["input_sha256"], self.e["pack"]["sha256"])
        self.assertEqual(r["measured"]["installed_sha256"], self.e["pack"]["sha256"])
        self.assertEqual(stat.S_IMODE(self.repo.stat().st_mode), 0o700)
        g = ["git", "-C", str(self.repo)]
        self.assertEqual([s["argv"] for s in r["steps"] if s["role"] == "frozen"],
                         [["git", "init", str(self.repo)], g + ["index-pack", "--stdin", "--strict"],
                          g + ["checkout", "--detach", self.e["base"]], g + ["fsck", "--strict"],
                          g + ["ls-tree", "-r", "--full-tree", self.e["base"]]])
        self.assertEqual([s["name"] for s in r["steps"]],
                         ["version", "init", "index-pack", "verify-pack", "checkout",
                          "rev-parse", "status", "fsck", "ls-tree"])
        self.assertEqual([s["name"] for s in r["steps"] if s["role"] == "verifier"],
                         ["version", "verify-pack", "rev-parse", "status"])
        common = {"name", "role", "argv", "exit", "stdout_bytes", "stderr_bytes",
                  "stdout_sha256", "stderr_sha256"}
        extracts = {"version": "version", "index-pack": "pack_name", "verify-pack": "object_count",
                    "rev-parse": "head"}
        for step in r["steps"]:
            name = step["name"]
            extra = {extracts[name]} if name in extracts else set()
            if name == "checkout" and "commit" in step:
                self.assertEqual(step["commit"], self.e["base"])
                extra.add("commit")
            self.assertEqual(set(step), common | extra)
            self.assertEqual(step["exit"], 0)
        steps = {s["name"]: s for s in r["steps"]}
        self.assertEqual(steps["verify-pack"]["object_count"], self.e["objects"]["count"])
        self.assertEqual(steps["rev-parse"]["head"], self.e["base"])
        self.assertRegex(steps["index-pack"]["pack_name"], r"^[0-9a-f]{40}$")
        ancestors = [p.stat() for p in reversed(self.repo.parents)]
        self.assertEqual(r["measured"]["repo_ancestors"],
                         [dict(st_dev=s.st_dev, st_ino=s.st_ino, st_uid=s.st_uid, st_mode=s.st_mode)
                          for s in ancestors])
        for field in ("pack", "lock", "package"):
            self.assertEqual(r["measured"][field], self.e[field])
        self.assertEqual(r["measured"]["installed_pack"], self.e["pack"])
        self.assertCountEqual(r["measured"]["members"], self.e["members"])
        self.assertCountEqual(r["measured"]["objects"]["types"], self.e["objects"]["types"])

    def test_empty_template_before_write(self):
        self.expect = TEMPLATES / "w2-task-repo-expect.template.json"
        before = list(self.root.iterdir())
        code, data = self.cli(*self.args())
        self.assertEqual((code, data), (3, dict(result="refused", reasons=["record_schema"], field="pack.bytes")))
        self.assertEqual(list(self.root.iterdir()), before)

    def test_malformed_expectations_before_write(self):
        self.fixture()
        for change, reason in (({"base": None}, "object_id"),
                               ({"pack": dict(self.e["pack"], bytes=True)}, "record_schema"),
                               ({"objects": dict(self.e["objects"], count=1)}, "object_count"),
                               ({"members": self.e["members"] * 2}, "duplicate_member")):
            with self.subTest(change=change):
                self.expect.write_bytes(doc(dict(self.e, **change)))
                self.refusal(reason)
                self.assertFalse(self.repo.exists())

    def test_malformed_member_paths_before_write(self):
        self.fixture()
        for path in ("/absolute", "src/../lib", "a//b", "a/"):
            with self.subTest(path=path):
                self.e["members"][2]["path"] = path
                self.expect.write_bytes(doc(self.e))
                self.refusal("member_path")
                self.assertFalse(self.repo.exists())

    def test_flipped_pack(self):
        self.fixture()
        raw = bytearray(self.pack.read_bytes())
        raw[-1] ^= 1
        self.pack.write_bytes(raw)
        self.refusal("pack_sha256")
        self.assertFalse(self.repo.exists())
        self.e["pack"]["sha256"] = sha(raw)
        self.expect.write_bytes(doc(self.e))
        r = self.refusal("index-pack", created=True)
        self.assertNotEqual(r["steps"][-1]["exit"], 0)

    def test_existing_repo(self):
        self.fixture()
        self.repo.mkdir()
        self.refusal("repo_exists")
        self.assertEqual(list(self.repo.iterdir()), [])

    def test_repo_symlink_ancestor(self):
        self.fixture()
        alias = self.root / "alias"
        alias.symlink_to(self.root)
        self.repo = alias / "destination"
        self.refusal("repo_path")
        self.assertFalse(self.repo.exists())

    def test_pack_symlinks(self):
        self.fixture()
        original = self.pack
        self.pack = self.root / "link"
        self.pack.symlink_to(original)
        self.refusal("regular_file")
        alias = self.root / "alias"
        alias.symlink_to(self.root)
        self.pack = alias / original.name
        self.refusal("pack_file")
        self.assertFalse(self.repo.exists())

    def test_foreign_owner(self):
        self.fixture()
        try:
            os.chown(self.pack, os.getuid() + 1, -1)
        except OSError as error:
            if error.errno not in (errno.EINVAL, errno.EPERM, errno.EACCES):
                raise
            self.skipTest(f"sandbox cannot assign a foreign UID ({error.strerror})")
        self.refusal("pack_owner")
        self.assertFalse(self.repo.exists())

    def test_wrong_base(self):
        self.fixture()
        tree = next(o["sha1"] for o in self.e["objects"]["types"] if o["type"] == "tree")
        for base in ("0" * 40, tree):
            with self.subTest(base=base):
                self.e["base"] = base
                self.expect.write_bytes(doc(self.e))
                self.refusal("base_commit")
                self.assertFalse(self.repo.exists())

    def test_status_and_child_environment(self):
        self.fixture()
        real_run = subprocess.run
        calls = []
        def intercept(argv, **kwargs):
            env = kwargs["env"]
            empty = self.repo / ".git" / "b4-empty"
            self.assertEqual(env, dict(
                PATH=os.defpath, LC_ALL="C", HOME=str(empty), XDG_CONFIG_HOME=str(empty),
                GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_ATTR_NOSYSTEM="1",
                GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0",
                GIT_CEILING_DIRECTORIES=str(self.repo.parent), GC_AUTOMATIC="0", GIT_CONFIG_COUNT="3",
                GIT_CONFIG_KEY_0="init.templateDir", GIT_CONFIG_VALUE_0=str(empty),
                GIT_CONFIG_KEY_1="core.hooksPath", GIT_CONFIG_VALUE_1=str(empty),
                GIT_CONFIG_KEY_2="gc.auto", GIT_CONFIG_VALUE_2="0"))
            if "--version" in argv:
                self.assertEqual(kwargs["cwd"], self.repo.parent)
                self.assertFalse(self.repo.exists())
            else:
                self.assertEqual(list(empty.iterdir()), [])
            calls.append(argv)
            result = real_run(argv, **kwargs)
            if "checkout" in argv:
                (self.repo / "unexpected").touch()
            return result
        buf = io.StringIO()
        with mock.patch.dict(os.environ, GIT_DIR="ignored", GIT_TRACE="1"), \
             mock.patch.object(lane.subprocess, "run", side_effect=intercept), contextlib.redirect_stdout(buf):
            self.assertEqual(lane.main(self.args()), 3)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["reasons"], ["clean"])
        self.assertEqual(data["steps"][-1]["stdout_sha256"], sha(b"?? unexpected\n"))
        self.assertEqual(calls, [step["argv"] for step in data["steps"]])
        self.assertEqual(json.loads((self.repo / "refused.json").read_bytes()), data)

    def test_index_uses_measured_bytes(self):
        self.fixture()
        original = self.pack.read_bytes()
        real_run = subprocess.run
        def intercept(argv, **kwargs):
            if "--version" in argv:
                self.pack.write_bytes(b"replaced after measurement")
            if "index-pack" in argv:
                self.assertEqual(kwargs["input"], original)
            return real_run(argv, **kwargs)
        buf = io.StringIO()
        with mock.patch.object(lane.subprocess, "run", side_effect=intercept), contextlib.redirect_stdout(buf):
            self.assertEqual(lane.main(self.args()), 0)
        self.assertEqual(json.loads(buf.getvalue())["measured"]["installed_pack"], self.e["pack"])

    def test_git_version_refusal_precedes_creation(self):
        self.fixture()
        marker = "VersionMarkerX9"
        cases = [(0, (marker + "\n").encode()), (2, b"git version 2.47.0\n"),
                 (0, b"git version 1234.2\n"), (0, b"git version 1.2.3.4\n"),
                 (0, b"git version 2.47.0." + b"x" * 32 + b"\n"),
                 (0, b"git version 2.47.0\x1b\n"), (0, b"git version 2.47.0\nextra\n")]
        for code, output in cases:
            with self.subTest(code=code, output=output):
                def intercept(argv, **kwargs):
                    self.assertEqual(argv, ["git", "--version"])
                    return subprocess.CompletedProcess(argv, code, output, b"")
                r = self.intercepted(intercept)
                self.assertEqual(r["reasons"], ["version"])
                self.assertIs(r["checks"]["version"], False)
                self.assertNotIn("git_version", r["measured"])
                step, = r["steps"]
                self.assertEqual((step["exit"], step["stdout_sha256"]), (code, sha(output)))
                self.assertNotIn("version", step)
                self.assertNotIn(marker, json.dumps(r))
                self.assertFalse(self.repo.exists())

    def test_git_version_with_platform_suffix(self):
        self.fixture()
        version = "git version 2.47.0.windows.1"
        real_run = subprocess.run
        def intercept(argv, **kwargs):
            if "--version" in argv:
                return subprocess.CompletedProcess(argv, 0, (version + "\n").encode(), b"")
            return real_run(argv, **kwargs)
        r = self.intercepted(intercept, 0)
        self.assertIs(r["checks"]["version"], True)
        self.assertEqual((r["measured"]["git_version"], r["steps"][0]["version"]), (version, version))

    def test_wrong_member_mode(self):
        self.fixture()
        self.e["members"][2]["mode"] = "100755"
        self.expect.write_bytes(doc(self.e))
        self.refusal("members", created=True)

    def test_missing_tree_member(self):
        self.fixture()
        self.e["members"].append(dict(self.e["members"][2], path="missing.rs"))
        self.expect.write_bytes(doc(self.e))
        self.refusal("members", created=True)

    def test_unexpected_tree_member(self):
        self.fixture(extra={"extra.rs": b"// extra\n"})
        self.e["members"].pop()
        self.expect.write_bytes(doc(self.e))
        self.refusal("members", created=True)

    def test_dependency(self):
        self.fixture(toml=b'[package]\nname="demo"\nversion="0.1.0"\n[dependencies]\na="1"\n')
        r = self.refusal("package", created=True)
        self.assertEqual(r["measured"]["package"]["dependencies"], 1)

    def test_workspace(self):
        self.fixture(toml=b'[package]\nname="demo"\nversion="0.1.0"\n[workspace]\nmembers=["WorkspaceMarker"]\n')
        r = self.refusal("package_workspace", created=True)
        self.assertNotIn("WorkspaceMarker", json.dumps(r))
        receipt = self.repo / "refused.json"
        self.assertTrue(receipt.is_file())
        self.assertNotIn(b"WorkspaceMarker", receipt.read_bytes())

    def test_target_dependency(self):
        self.fixture(toml=b'[package]\nname="demo"\nversion="0.1.0"\n[target.unix.dependencies]\na="1"\n')
        r = self.refusal("package", created=True)
        self.assertEqual(r["measured"]["package"]["dependencies"], 1)

    def test_lock_hash(self):
        self.fixture()
        self.e["lock"]["sha256"] = sha(b"other")
        self.expect.write_bytes(doc(self.e))
        self.refusal("lock", created=True)

    def test_preserve_member_at_receipt_name(self):
        original = {"refused.json": b"first member", "refused-1.json": b"second member"}
        self.fixture(extra=original)
        self.e["members"].pop()
        self.expect.write_bytes(doc(self.e))
        r = self.refusal("members", created=True, receipt_name="refused-2.json")
        self.assertEqual(r["receipt"], dict(name="refused-2.json", collision=True))
        for name, raw in original.items():
            self.assertEqual((self.repo / name).read_bytes(), raw)

    def intercepted(self, handler, exit_code=3):
        with mock.patch.object(lane.subprocess, "run", side_effect=handler):
            return self.run_lane(exit_code)

    def run_lane(self, exit_code=3):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(lane.main(self.args()), exit_code)
        return json.loads(buf.getvalue())

    def test_required_member_modes_before_write(self):
        self.fixture()
        for item in self.e["members"][:2]:
            for mode in ("100755", "120000", "000000"):
                with self.subTest(path=item["path"], mode=mode):
                    item["mode"] = mode
                    self.expect.write_bytes(doc(self.e))
                    self.refusal("members")
                    self.assertFalse(self.repo.exists())
            item["mode"] = "100644"

    def test_inconsistent_empty_lock_before_write(self):
        self.fixture()
        self.e["lock"]["bytes"] = 0
        self.expect.write_bytes(doc(self.e))
        self.refusal("lock")
        self.assertFalse(self.repo.exists())

    def test_operand_spelling_before_file_access(self):
        for i in (2, 4, 6):
            for path in ("relative", "//tmp/p", "/tmp/p/", "/tmp/./p", "/tmp/../tmp/p"):
                with self.subTest(flag=self.args()[i-1], path=path):
                    args = self.args()
                    args[i] = path
                    buf = io.StringIO()
                    with mock.patch.object(lane.os, "open", side_effect=AssertionError("opened")), \
                         contextlib.redirect_stdout(buf):
                        self.assertEqual(lane.main(args), 3)
                    self.assertEqual(json.loads(buf.getvalue())["reasons"], ["path"])
                    self.assertFalse(self.repo.exists())

    def test_malformed_whole_toml(self):
        self.fixture(toml=b'[package]\nname="demo"\nversion="0.1.0"\n\r[dependencies]\n')
        self.refusal("record_schema", created=True)

    def test_wrong_typed_inventory(self):
        self.fixture()
        # Keep the member reference schema-valid after swapping two existing IDs.
        items = self.e["objects"]["types"]
        tree = next(o for o in items if o["type"] == "tree")
        member = self.e["members"][2]
        blob = next(o for o in items if o["sha1"] == member["blob_sha1"])
        tree["type"], blob["type"] = blob["type"], tree["type"]
        member["blob_sha1"] = tree["sha1"]
        self.expect.write_bytes(doc(self.e))
        self.refusal("objects", created=True)

    def test_installed_bytes_after_index(self):
        self.fixture()
        real_run = subprocess.run
        def intercept(argv, **kwargs):
            run = real_run(argv, **kwargs)
            if "index-pack" in argv:
                pack, = (self.repo / ".git/objects/pack").glob("*.pack")
                altered = bytearray(pack.read_bytes())
                altered[-1] ^= 1
                pack.chmod(0o600)
                pack.write_bytes(altered)
            return run
        r = self.intercepted(intercept)
        self.assertTrue(r["checks"]["pack_sha256"])
        self.assertEqual(r["steps"][-1]["name"], "index-pack")
        self.assertIs(r["checks"]["installed_bytes"], False)
        self.assertEqual(r["reasons"], ["installed_bytes"])
        self.assertNotEqual(r["measured"]["installed_sha256"], r["measured"]["input_sha256"])
        self.assertEqual(json.loads((self.repo / "refused.json").read_bytes()), r)

    def test_wrong_measured_head_and_nonempty_fsck(self):
        self.fixture()
        real_run = subprocess.run
        for step, output, reason in (("rev-parse", b"0" * 40 + b"\n", "head"),
                                     ("fsck", b"extra line\n", "fsck_empty")):
            with self.subTest(step=step):
                self.repo = self.root / step
                def intercept(argv, **kwargs):
                    run = real_run(argv, **kwargs)
                    if step in argv:
                        run.stdout = output
                    return run
                r = self.intercepted(intercept)
                self.assertEqual(r["reasons"], [reason])
                self.assertEqual(r["steps"][-1]["stdout_bytes"], len(output))
                self.assertIs(r["checks"][reason], False)

    def test_quoted_member_equal_and_unequal(self):
        name = 'tab\tand"quote'
        self.fixture(extra={name: b"quoted"})
        code, r = self.cli(*self.args())
        self.assertEqual(code, 0)
        self.assertIn(name, [m["path"] for m in r["measured"]["members"]])
        self.repo = self.root / "different"
        self.e["members"][-1]["path"] = name + "x"
        self.expect.write_bytes(doc(self.e))
        self.refusal("members", created=True)

    def test_fifo_pack_before_write(self):
        self.fixture()
        self.pack = self.root / "fifo"
        os.mkfifo(self.pack)
        self.refusal("regular_file")
        self.assertFalse(self.repo.exists())

    def test_pack_changed_between_stat_and_open(self):
        self.fixture()
        real_open = os.open
        def intercept(path, flags, *args, **kwargs):
            if path == self.pack.name:
                self.pack.rename(self.root / "original")
                self.pack.write_bytes(b"replacement")
            return real_open(path, flags, *args, **kwargs)
        buf = io.StringIO()
        with mock.patch.object(os, "open", side_effect=intercept), contextlib.redirect_stdout(buf):
            self.assertEqual(lane.main(self.args()), 3)
        self.assertEqual(json.loads(buf.getvalue())["reasons"], ["file_changed"])
        self.assertFalse(self.repo.exists())

    def test_writable_ancestor(self):
        self.fixture()
        (self.root / "parent").mkdir()
        self.repo = self.root / "parent" / "destination"
        self.root.chmod(0o777)
        self.refusal("ancestor_mode")
        self.assertFalse(self.repo.exists())

    def test_leaf_substitution_at_initial_open(self):
        self.fixture()
        original = self.root / "original"
        real_open = os.open
        def intercept(name, flags, *args, **kwargs):
            if name == self.repo.name:
                self.repo.rename(original)
                self.repo.mkdir(mode=0o700)
            return real_open(name, flags, *args, **kwargs)
        with mock.patch.object(os, "open", side_effect=intercept):
            r = self.run_lane()
        self.assertEqual(r["reasons"], ["destination_changed"])
        self.assertIs(r["checks"]["repo_create"], False)
        self.assertNotIn("receipt", r)
        self.assertEqual(list(original.iterdir()), [])
        self.assertEqual(list(self.repo.iterdir()), [])
        self.assertEqual(list(self.root.rglob("refused*.json")), [])

    def test_initial_open_requires_private_leaf_mode(self):
        self.fixture()
        previous = os.umask(0o200)
        try:
            r = self.run_lane()
        finally:
            os.umask(previous)
        self.assertEqual(r["reasons"], ["destination_changed"])
        self.assertNotIn("receipt", r)
        self.assertEqual(stat.S_IMODE(self.repo.stat().st_mode), 0o500)
        self.repo.chmod(0o700)
        self.assertEqual(list(self.repo.iterdir()), [])

    def test_initial_rewalk_rejects_replaced_ancestor_with_same_leaf(self):
        self.fixture()
        for restore_parent in (False, True):
            with self.subTest(restore_parent=restore_parent):
                ancestor = self.root / f"ancestor-{restore_parent}"
                parent = ancestor / "parent"
                parent.mkdir(parents=True)
                self.repo = parent / "destination"
                moved = ancestor.with_suffix(".moved")
                real_open = os.open
                def intercept(name, flags, *args, **kwargs):
                    fd = real_open(name, flags, *args, **kwargs)
                    if name == self.repo.name:
                        ancestor.rename(moved)
                        ancestor.mkdir()
                        moved_parent = moved / parent.name
                        if restore_parent:
                            moved_parent.rename(parent)
                            self.assertTrue(os.path.samestat(os.fstat(fd), self.repo.stat()))
                        else:
                            parent.mkdir()
                            self.assertTrue(os.path.samestat(os.fstat(fd), (moved_parent / name).stat()))
                    return fd
                with mock.patch.object(os, "open", side_effect=intercept):
                    r = self.run_lane()
                self.assertEqual(r["reasons"], ["destination_changed"])
                self.assertIs(r["checks"]["repo_create"], False)
                self.assertNotIn("receipt", r)
                if restore_parent:
                    self.assertEqual(list(moved.iterdir()), [])
                    self.assertEqual(list(self.repo.iterdir()), [])
                else:
                    self.assertEqual(list(parent.iterdir()), [])
                    self.assertEqual(list((moved / parent.name / self.repo.name).iterdir()), [])
                self.assertEqual(list(self.root.rglob("refused*.json")), [])

    def test_required_receipt_open_fails(self):
        self.fixture()
        mkdir, open_file = os.mkdir, os.open
        attempted = []
        def fail_setup(name, *args, **kwargs):
            if name == ".git":
                raise OSError(errno.EACCES, "fixture")
            return mkdir(name, *args, **kwargs)
        def fail_receipt(name, *args, **kwargs):
            if name == "refused.json":
                attempted.append(name)
                raise OSError(errno.EACCES, "fixture")
            return open_file(name, *args, **kwargs)
        with mock.patch.object(os, "mkdir", side_effect=fail_setup), \
             mock.patch.object(os, "open", side_effect=fail_receipt):
            r = self.run_lane()
        self.assertEqual(attempted, ["refused.json"])
        self.assertEqual(r["reasons"], ["git_environment", "receipt_failed"])
        self.assertNotIn("receipt", r)
        self.assertEqual(list(self.repo.iterdir()), [])

    def test_checkout_git_fails_to_start_at_missing_cwd(self):
        self.fixture()
        parent = self.root / "parent"
        parent.mkdir()
        self.repo = parent / "destination"
        moved = self.root / "moved"
        real_run = subprocess.run
        missing = []
        def intercept(argv, **kwargs):
            if "checkout" in argv:
                parent.rename(moved)
                parent.mkdir()
            try:
                return real_run(argv, **kwargs)
            except FileNotFoundError as error:
                missing.append(Path(error.filename))
                raise
        r = self.intercepted(intercept)
        self.assertEqual(missing, [self.repo])
        self.assertEqual(r["reasons"], ["destination_changed"])
        self.assertEqual((r["steps"][-1]["name"], r["steps"][-1]["exit"]), ("checkout", None))
        self.assertEqual(list(parent.iterdir()), [])
        original = moved / self.repo.name
        self.assertEqual(list(original.iterdir()), [original / ".git"])
        self.assertEqual(len(list((original / ".git/objects/pack").glob("*.pack"))), 1)

    def test_leaf_changed_at_final_check(self):
        self.fixture()
        original = self.root / "original"
        measure = lane.byte_pin
        def intercept(raw):
            if raw == b"version = 3\n":  # Last measurement, after the lock read.
                self.repo.rename(original)
                self.repo.mkdir()
            return measure(raw)
        buf = io.StringIO()
        with mock.patch.object(lane, "byte_pin", side_effect=intercept), contextlib.redirect_stdout(buf):
            self.assertEqual(lane.main(self.args()), 3)
        r = json.loads(buf.getvalue())
        self.assertEqual((r["checks"]["lock"], r["reasons"]), (True, ["destination_changed"]))
        self.assertEqual(list(self.repo.iterdir()), [])
        self.assertEqual((original / "Cargo.lock").read_bytes(), b"version = 3\n")
        self.assertFalse((original / "refused.json").exists())

    def test_ancestor_becomes_writable(self):
        self.fixture()
        real_run = subprocess.run
        def intercept(argv, **kwargs):
            run = real_run(argv, **kwargs)
            if "init" in argv:
                self.root.chmod(0o777)
            return run
        r = self.intercepted(intercept)
        self.assertEqual(r["reasons"], ["ancestor_mode"])
        self.assertEqual([step["name"] for step in r["steps"]], ["version", "init"])
        self.assertEqual(list(self.repo.iterdir()), [self.repo / ".git"])

    def test_receipt_disclosure(self):
        author, subject, note, unknown, diagnostic = (
            "FixtureAuthorMarker", "FixtureSubjectMarker", "FixtureNoteMarker",
            "FixtureUnknownMarker", "FixtureDiagnosticMarker")
        markers = (author, subject, note, unknown, diagnostic)
        self.fixture(author=author, subject=subject)
        self.e["_comment"] = {"base": note}
        self.e["members"][0]["_comment"] = {"path": note}
        real_run = subprocess.run
        for case in ("verified", "unknown", "list", "package", "stderr"):
            with self.subTest(case=case):
                self.repo = self.root / case
                e = dict(self.e)
                if case == "unknown":
                    e[unknown] = note
                if case == "list":
                    e["members"] = [*e["members"], unknown]
                if case == "package":
                    e["package"] = dict(e["package"], version="free text " + note)
                self.expect.write_bytes(doc(e))
                def intercept(argv, **kwargs):
                    run = real_run(argv, **kwargs)
                    if "checkout" in argv:
                        self.assertIn(subject.encode(), run.stderr)
                    if case == "stderr" and "fsck" in argv:
                        run.returncode = 1
                        run.stderr = diagnostic.encode()
                    return run
                r = self.intercepted(intercept, 0 if case == "verified" else 3)
                for marker in (*markers, "_comment"):
                    self.assertNotIn(marker, json.dumps(r))
                failures = {"unknown": ("expectation", "record_schema"), "list": ("members", "record_schema"),
                            "package": ("package.version", "package_field")}
                if case in failures:
                    field, reason = failures[case]
                    self.assertEqual(r, dict(result="refused", field=field, reasons=[reason]))
                    self.assertFalse(self.repo.exists())
                elif case == "stderr":
                    self.assertEqual(r["reasons"], ["fsck"])
                    self.assertEqual(r["steps"][-1]["stderr_sha256"], sha(diagnostic.encode()))
                    receipt = self.repo / "refused.json"
                    self.assertTrue(receipt.is_file())
                    raw = receipt.read_bytes()
                    self.assertEqual(json.loads(raw), r)
                    for marker in markers:
                        self.assertNotIn(marker.encode(), raw)
                else:
                    self.assertEqual(list(self.repo.glob("refused*.json")), [])

    def test_unconfirmed_text_in_pre_and_post_creation_refusals(self):
        self.fixture()
        marker = "MARKER-X9"
        for field in ("path", "version"):
            for created in (False, True):
                with self.subTest(field=field, created=created):
                    self.repo = self.root / f"{field}-{created}"
                    e = json.loads(doc(self.e))
                    if field == "path":
                        e["members"][2]["path"] += marker
                    else:
                        e["package"]["version"] += "+" + marker
                    if created:
                        tree = next(obj for obj in e["objects"]["types"] if obj["type"] == "tree")
                        tree["type"] = "tag"
                    else:
                        e["pack"]["sha256"] = sha(b"different")
                    self.expect.write_bytes(doc(e))
                    r = self.refusal("objects" if created else "pack_sha256", created)
                    self.assertNotIn(marker, json.dumps(r))
                    public = r["expect"]
                    for item, original in zip(public["members"], e["members"], strict=True):
                        self.assertNotIn("path", item)
                        self.assertEqual(item["path_sha256"], sha(original["path"].encode()))
                    for key in ("name", "version"):
                        self.assertNotIn(key, public["package"])
                        self.assertEqual(public["package"][key + "_sha256"], sha(e["package"][key].encode()))
                    if created:
                        receipt = self.repo / "refused.json"
                        self.assertTrue(receipt.is_file())
                        self.assertNotIn(marker.encode(), receipt.read_bytes())
                    else:
                        self.assertFalse(self.repo.exists())

    def test_package_refusal_publishes_only_confirmed_member_paths(self):
        self.fixture()
        self.e["package"]["version"] = "0.1.0+MARKER-X9"
        self.expect.write_bytes(doc(self.e))
        r = self.refusal("package", created=True)
        self.assertEqual(r["expect"]["members"], self.e["members"])
        for block, version in (("expect", self.e["package"]["version"]), ("measured", "0.1.0")):
            self.assertEqual(r[block]["package"], dict(dependencies=0, name_sha256=sha(b"demo"),
                                                       version_sha256=sha(version.encode())))
        self.assertNotIn("MARKER-X9", json.dumps(r))
        receipt = self.repo / "refused.json"
        self.assertTrue(receipt.is_file())
        self.assertNotIn(b"MARKER-X9", receipt.read_bytes())

    def test_leaf_mode_changed_after_receipt_close(self):
        self.fixture()
        self.e["package"]["version"] = "0.1.0+MARKER-X9"
        self.expect.write_bytes(doc(self.e))
        fdopen = os.fdopen

        @contextlib.contextmanager
        def change_after_close(fd, mode, **kwargs):
            with fdopen(fd, mode, **kwargs) as stream:
                yield stream
            if mode == "w":
                self.repo.chmod(0o755)

        with mock.patch.object(os, "fdopen", change_after_close):
            r = self.run_lane()
        self.assertEqual(stat.S_IMODE(self.repo.stat().st_mode), 0o755)
        receipt = self.repo / "refused.json"
        raw = receipt.read_bytes()
        self.assertEqual(r["reasons"], ["package"])
        self.assertEqual(r["receipt"], dict(name=receipt.name, collision=False))
        self.assertEqual(json.loads(raw), r)
        self.assertNotIn("MARKER-X9", json.dumps(r))
        self.assertNotIn(b"MARKER-X9", raw)

    def test_leaf_mode_changed_after_receipt_open(self):
        self.fixture()
        self.e["package"]["version"] = "0.1.0+MARKER-X9"
        self.expect.write_bytes(doc(self.e))
        open_file = os.open

        def change_after_open(name, flags, *args, **kwargs):
            fd = open_file(name, flags, *args, **kwargs)
            if name == "refused.json" and flags & os.O_EXCL:
                self.repo.chmod(0o755)
            return fd

        with mock.patch.object(os, "open", change_after_open):
            r = self.run_lane()
        self.assertEqual(r["reasons"], ["package", "destination_changed"])
        self.assertNotIn("receipt", r)
        receipt = self.repo / "refused.json"
        self.assertEqual(r["receipt_reserved"], dict(name=receipt.name, collision=False))
        self.assertEqual(receipt.read_bytes(), b"")
        self.assertNotIn("MARKER-X9", json.dumps(r))


class ExecutableTest(OfflineFixture):
    def setUp(self):
        super().setUp()
        self.exe = self.root / "artifact"
        self.raw = b"fixture executable identity\n"
        self.exe.write_bytes(self.raw)

    def describe(self, path, checksum=None):
        return self.cli("describe-executable", "--path", path, "--source-commit", "A" * 40,
                        "--expect-sha256", checksum or sha(self.raw))

    def test_match(self):
        code, r = self.describe(self.exe)
        st = self.exe.stat()
        self.assertEqual((code, r["matches"], r["path"], r["source_commit"]), (0, True, str(self.exe), "A"*40))
        for k, v in dict(st_dev=st.st_dev, st_ino=st.st_ino, uid=st.st_uid, mode=stat.S_IMODE(st.st_mode),
                         size=len(self.raw), sha256=sha(self.raw)).items():
            self.assertEqual(r[k], v)

    def test_mismatch(self):
        code, r = self.describe(self.exe, sha(b"wrong"))
        self.assertEqual((code, r["matches"], r["sha256"]), (3, False, sha(self.raw)))

    def test_symlink(self):
        alias = self.root / "alias"
        alias.symlink_to(self.exe)
        self.assertEqual(self.describe(alias)[0], 3)
        parent = self.root / "parent"
        parent.symlink_to(self.root)
        self.assertEqual(self.describe(parent / self.exe.name)[0], 3)

    def test_directory(self):
        self.assertEqual(self.describe(self.root)[0], 3)

    def test_missing(self):
        self.assertEqual(self.describe(self.root / "absent")[0], 3)

    def test_unreadable_file(self):
        self.exe.chmod(0)
        if os.access(self.exe, os.R_OK):
            self.skipTest("fixture process can read mode-000 files")
        self.assertEqual(self.describe(self.exe)[0], 3)
