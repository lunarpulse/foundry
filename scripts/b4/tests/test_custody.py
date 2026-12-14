import ast
import contextlib
import errno
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import pty
import select
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import termios
import threading
import time
import unittest
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "custody.py"
spec = importlib.util.spec_from_file_location("b4_custody", SCRIPT)
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def binding():
    h = c.sha(b"SYNTHETIC")
    return dict(index=0, claim_prefix=h, acceptance=h, pd=h, pm=h, terms_sha256=h, post_sha256=h,
                body_description=dict(dev=1, ino=2, len=3, seals=c.SEALS))


def mapping(prev):
    h = c.sha(b"SYNTHETIC")
    grant = dict(grant_id="fixture", provider="fixture", model="fixture", origin="https://example.invalid",
                 disclosure="admitted-task-checkout-and-tool-results", expires_at="2099-01-01T00:00:00Z",
                 max_calls=2, max_input_tokens=1, max_output_tokens=1, input_microusd_per_token=1,
                 output_microusd_per_token=1, max_cost_microusd=5)
    terms = dict(installation_id="fixture", database_id="fixture", order_id="fixture", lifecycle=1,
                 max_attempts=1, operator_ceiling_microusd=5)
    entry = dict(index=0, eligible=True, terms=terms, grant=grant, request_key="fixture", root="/fixture",
                 db="/fixture/product.sqlite", session_file="/view", terms_file="/terms", terms_sha256=h,
                 post_sha256=h, receipt_sha256=h)
    return dict(predecessor=prev, pm=h, max_orders=1, entries=[entry], resolves=[])


class CustodyTests(unittest.TestCase):
    def test_strict_json(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":1e2}', b'{"a":NaN}', b'{}\xff', b'{"a":"\\ud800"}'):
            with self.subTest(raw=raw), self.assertRaises(c.Refusal):
                c.decode(raw)
        with self.assertRaises(c.Refusal):
            c.integer(True)

    def test_byte_domains(self):
        data = {"kind": "publish", "records": [dict(pin={"path": "/p", "chain": c.sha(b"")}, sha256=c.sha(b"x"))]}
        raw = c.compact(dict(schema_version=1, seq=1, previous=c.sha(b""), prefix_len=0, campaign="a", data=data))
        self.assertEqual(c.chain(raw + b"\n", "a", c.registry_schema), ([data], c.sha(raw + b"\n")))
        for wrong in (raw, raw + b"\r\n", raw + b"\n" + raw + b"\n"):
            with self.assertRaises(c.Refusal):
                c.chain(wrong, "a", c.registry_schema)

    def test_journal_cas(self):
        with tempfile.TemporaryDirectory() as path, contextlib.ExitStack() as stack:
            parent = os.open(path, os.O_DIRECTORY)
            stack.callback(os.close, parent)
            fd = os.open("ticket", c.NEW | os.O_RDWR | os.O_APPEND, 0o600, dir_fd=parent)
            stack.callback(os.close, fd)
            j = c.Journal(fd, parent, "fixture", c.ticket_schema)
            t = c.Ticket(j, binding())
            t.cas("allocated", "provisioning")
            j.append(dict(binding=t.binding, state="provisioned", method_calls=1, method_transactions=1,
                          receipt_digest=c.sha(b"fixture"), refusal_reason=None), t.tip)
            t.child_exit()
            t.cas("provisioned", "issued")
            with self.assertRaises(c.Refusal):
                t.cas("provisioned", "issued")
            t.cas("issued", "closed")
            with self.assertRaises(c.Refusal):
                t.cas("issued", "dispatch-started")
            self.assertEqual(len(j.inspect()[0]), 5)

    def test_head_and_spent_slot(self):
        a, b, d, w, r = (c.sha(bytes([i])) for i in range(5))
        auth = c.Authority()
        auth.publish([(a, a, mapping("GENESIS"))])
        auth.claim(0, a, a)
        auth.publish([(b, b, mapping(a)), (d, d, mapping(a))])
        with self.assertRaises(c.Refusal):
            auth.selected(0, a, a)
        m = mapping(a)
        m["resolves"] = [b, d]
        auth.publish([(w, w, m)])
        auth.publish([(r, r, mapping(b))])
        self.assertEqual(auth.head, w)
        with self.assertRaisesRegex(c.Refusal, "consumed"):
            auth.claim(0, w, w)

    def test_pin_walk(self):
        with tempfile.TemporaryDirectory(dir=SCRIPT.parent) as path:
            p = Path(path) / "operand"
            p.touch(mode=0o600)
            with c.opened(str(p)) as (_, pin):
                with c.opened(str(p), expected=pin):
                    pass
                p.rename(p.with_suffix(".old"))
                p.touch(mode=0o600)
                with self.assertRaisesRegex(c.Refusal, "pin_changed"), c.opened(str(p), expected=pin):
                    pass
            p.unlink()
            p.symlink_to(p.with_suffix(".old"))
            with self.assertRaises((c.Refusal, OSError)), c.opened(str(p)):
                pass
            with self.assertRaises(c.Refusal), c.opened(str(p.parent) + "/../operand"):
                pass

    def test_body(self):
        raw = b"SYNTHETIC PUBLIC BODY"
        with c.sealed_body(raw, c.sha(raw)) as (fd, pin):
            self.assertEqual(pin, c.body_description(fd))
            self.assertEqual(pin["seals"], fcntl.fcntl(fd, fcntl.F_GET_SEALS))
            self.assertFalse(os.get_inheritable(fd))
            alias = os.dup(fd)
            try:
                os.lseek(fd, 2, os.SEEK_SET)
                self.assertEqual(c.read_fd(alias, 8192), raw)
                self.assertEqual(os.lseek(alias, 0, os.SEEK_CUR), 2)
                with self.assertRaises(OSError):
                    os.write(alias, b"!")
            finally:
                os.close(alias)
        with self.assertRaises(c.Refusal), c.sealed_body(b"X" * 8193, c.sha(b"X" * 8193)):
            pass

    def test_leased_view(self):
        # Existing tmpfs; only the fresh fixture directory is created and removed.
        for parent in ("/tmp", "/dev/shm", "/run/user/" + str(os.geteuid())):
            try:
                d = tempfile.TemporaryDirectory(dir=parent)
            except OSError:
                continue
            with d as path, contextlib.ExitStack() as stack:
                fd = os.open(path, os.O_DIRECTORY)
                stack.callback(os.close, fd)
                try:
                    c.tmpfs(fd)
                except c.Refusal:
                    continue
                guard = c.LeaseGuard()
                with guard.installed(), c.leased_view(fd, "view", b"SYNTHETIC", guard) as view:
                    self.assertEqual(os.fstat(view).st_mode & 0o777, 0o400)
                    guard.check(view)
                    with self.assertRaises(OSError):
                        os.open("view", os.O_WRONLY | os.O_NONBLOCK, dir_fd=fd)
                self.assertFalse((Path(path) / "view").exists())
                with guard.installed(), self.assertRaisesRegex(c.Refusal, "view_lease_lost"):
                    with c.leased_view(fd, "view", b"SYNTHETIC", guard):
                        signal.raise_signal(signal.SIGIO)
                return
        self.fail("requires writable tmpfs")

    def test_lock_decode(self):
        with tempfile.TemporaryFile() as f:
            c.lock(f.fileno(), fcntl.F_OFD_SETLK)
            fd = os.open(f"/proc/self/fd/{f.fileno()}", os.O_RDONLY)
            try:
                self.assertEqual(c.lock(fd, fcntl.F_OFD_GETLK), (fcntl.F_WRLCK, os.SEEK_SET, 0, 1, -1))
            finally:
                os.close(fd)

    def test_money(self):
        g = mapping("GENESIS")["entries"][0]["grant"]
        self.assertEqual(c.bounds(g, 9), (2, 4, 5))
        for change in ({"max_cost_microusd": 4}, {"max_calls": True}, {"max_calls": 3},
                       {"max_input_tokens": 2**32}, {"input_microusd_per_token": c.U32}):
            with self.assertRaises(c.Refusal):
                c.bounds(g | change, 9)

    def test_argv_and_private_headers(self):
        self.assertEqual(c.render("serve", dict(F="/f", DB="/r/db", BIND="127.0.0.1:9")),
                         ["/f", "serve", "--product", "--db", "/r/db", "--bind", "127.0.0.1:9"])
        self.assertEqual(c.get_target("GET-E", dict(O="a/b", J="?")), "/b3/orders/a%2Fb/runs/%3F/evaluation")
        args = ["127.0.0.1:9", "/api/product/execution", "SYNTHETIC", "SYNTHETIC", 1]
        raw = c.header_block(*args)
        self.assertEqual(raw.index(b"\r\n\r\n"), len(raw)-4)
        for value in ("x\rX", "x\nX", "x\r\n\r\nX"):
            args[2] = value
            with self.assertRaises(c.Refusal):
                c.header_block(*args)

    def test_decision(self):
        row = dict.fromkeys(reversed(c.COST.split()), 0)
        self.assertEqual(c.cost_display(row), b'{"call_count":0,"delivered_count":0,"known_microusd":0,'
                                            b'"held_microusd":0,"uncertain_calls":0}')
        with self.assertRaises(c.Refusal):
            c.cost_display(row | {"held_microusd": True})

    def test_gates(self):
        for args, reason in (([], "action_required"), (["issue"], "packet_required"),
                             (["arm", "--packet", c.sha(b"")], "key_store_required")):
            with self.assertRaisesRegex(c.Refusal, reason):
                c.arguments(args)
        for verb, missing in (("issue", "owner_acceptance_required"), ("human-decision", "owner_decision_required"),
                              ("export-accounting", "accounting_witness_required")):
            with self.assertRaisesRegex(c.Refusal, missing):
                c.gate(verb, reader=True, coverage=True)
        with self.assertRaisesRegex(c.Refusal, "reader_required"):
            c.require_reader()
        with self.assertRaisesRegex(c.Refusal, "replay_proof_required"):
            c.gate("replay-approval", reader=True, coverage=True, decision=True)

    def test_totals_unknown(self):
        data = dict(index=0, phase="after", stimulus_nonce=c.sha(b"x"), registry_prefix=c.sha(b""),
                    ticket_prefix=c.sha(b""), allocation=dict.fromkeys(c.TOTAL_FIELDS, None),
                    cumulative=dict.fromkeys(c.TOTAL_FIELDS, 0))
        c.totals_schema(data)
        data["allocation"]["attempts"] = False
        with self.assertRaises(c.Refusal):
            c.totals_schema(data)


W2 = SCRIPT.parents[2] / "docs/acceptance/b4/w2"
TEMPLATE = W2 / "w2-broker-config.template.json"
VALUES = W2 / "w2-broker-values.synthetic.json"


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.out = self.root / "output"
        self.data = json.loads(VALUES.read_bytes())
        self.config = self.data["config"]
        self.policy = self.config["policy"]

    def operand(self, name, value):
        path = self.root / name
        path.write_bytes(c.compact(value))
        return path

    def cli(self, *args):
        run = subprocess.run([c.PYTHON, "-I", "-B", SCRIPT, *args], capture_output=True, check=False)
        self.assertEqual(run.stderr, b"")
        return run.returncode, c.decode(run.stdout)

    def render(self, template=TEMPLATE, values=VALUES):
        return self.cli("render-config", "--template", template, "--values", values, "--out", self.out)

    def refused_render(self, field, value):
        obj = self.data
        *parents, name = field.split(".")
        for parent in parents:
            obj = obj[parent]
        obj[name] = value
        self.assertEqual(self.render(values=self.operand("values", self.data))[0], 2)
        self.assertFalse(self.out.exists())

    def test_render_deterministic_and_receipt(self):
        rc, receipt = self.render()
        self.assertEqual(rc, 0)
        raw = self.out.read_bytes()
        expected = json.dumps(self.config, sort_keys=True, separators=(",", ":")).encode() + b"\n"
        self.assertEqual(raw, expected)
        self.assertEqual(stat.S_IMODE(self.out.stat().st_mode), 0o600)
        self.assertEqual(receipt["sha256"], c.sha(raw))
        self.assertEqual([receipt[k] for k in ("H", "NxH", "G", "U", "margin")], [17, 34, 40, 39, 5])
        fields = {k: [None, v] for k, v in self.data.items() if k != "config"}
        fields.update({"config." + k: [None, v] for k, v in self.config.items() if k != "policy"})
        fields.update({"config.policy." + k: [None, v] for k, v in self.policy.items()})
        self.assertEqual(receipt["fields"], fields)
        self.out.unlink()
        self.assertEqual(self.render(), (0, receipt))
        self.assertEqual(self.out.read_bytes(), raw)

    def test_null(self):
        self.refused_render("config.policy.provider", None)

    def test_unknown_value(self):
        self.refused_render("config.other", 1)

    def test_wrong_type(self):
        self.refused_render("config.policy.max_calls", True)

    def test_negative(self):
        self.refused_render("config.policy.max_output_tokens", -1)

    def test_expiry(self):
        for value in ("2099-02-30T00:00:00Z", "2099-01-01T00:00:00+00:00", "20990101Z"):
            with self.subTest(value=value):
                self.refused_render("config.policy.expires_at", value)

    def test_origin_path(self):
        self.refused_render("config.policy.origin", "https://example.invalid/path")

    def test_origin_userinfo(self):
        self.refused_render("config.policy.origin", "https://u@example.invalid")

    def test_origin_components(self):
        for suffix in ("?", "#", ":443", "/"):
            with self.subTest(suffix=suffix):
                self.refused_render("config.policy.origin", "https://example.invalid" + suffix)

    def test_endpoint(self):
        for path in ("/synthetic/../escape", "/synthetic?q", "/synthetic#f", "//example.invalid", "relative"):
            with self.subTest(path=path):
                self.refused_render("config.path", path)

    def test_model_space(self):
        self.refused_render("config.policy.model", "synthetic model")

    def test_absolute_path_characters(self):
        for field in ("audit_db", "token_counter"):
            original = self.config[field]
            for tail in ("audit?check", "counter#v1", "a b", "a%20b", r"a\b", "café",
                         "a~b", "a@b", "a:b", "a/", "a//b"):
                with self.subTest(field=field, tail=tail):
                    self.config[field] = "/synthetic/" + tail
                    rc, result = self.render(values=self.operand("values", self.data))
                    self.assertEqual((rc, result["reason"]), (2, "path"))
                    self.assertFalse(self.out.exists())
            self.config[field] = original
        self.assertEqual(self.render(values=self.operand("values", self.data))[0], 0)
        self.assertEqual(c.decode(self.out.read_bytes())["audit_db"], "/synthetic/audit.sqlite")

    def test_synthetic_flag(self):
        self.refused_render("synthetic", 1)
        del self.data["synthetic"]
        self.assertEqual(self.render(values=self.operand("values", self.data))[0], 2)
        self.assertFalse(self.out.exists())

    def test_synthetic_destination(self):
        self.refused_render("config.policy.origin", "https://example.com")

    def test_strict_headroom(self):
        self.refused_render("operator_ceiling_microusd", 34)
        self.data["operator_ceiling_microusd"] = 39
        self.refused_render("config.policy.max_cost_microusd", 34)

    def test_missing_operator_limit(self):
        del self.data["operator_ceiling_microusd"]
        self.assertEqual(self.render(values=self.operand("values", self.data))[0], 2)
        self.assertFalse(self.out.exists())

    def test_template_as_values(self):
        rc, result = self.render(values=TEMPLATE)
        self.assertEqual((rc, result["reason"]), (2, "synthetic_required"))
        self.assertFalse(self.out.exists())

    def test_template_version(self):
        fields = json.loads(TEMPLATE.read_bytes())
        self.assertEqual(next(iter(fields)), "schema_version")
        del fields["schema_version"]
        for metadata in ({}, {"schema_version": 2}, {"schema_version": True}, {"schema_version": "1"},
                         {"schema_version": 1, "extra": None}):
            with self.subTest(metadata=metadata):
                rc, result = self.render(template=self.operand("form", fields | metadata))
                self.assertEqual((rc, result["reason"]), (2, "template_shape"))
                self.assertFalse(self.out.exists())

    def test_template_cells(self):
        for edit in (dict(value="filled"), dict(_comment=0), dict(type="boolean"), dict(extra=None)):
            with self.subTest(edit=edit):
                form = json.loads(TEMPLATE.read_bytes())
                form["config"]["policy"]["provider"].update(edit)
                self.assertEqual(self.render(template=self.operand("form", form))[0], 2)
                self.assertFalse(self.out.exists())

    def test_template_missing_or_extra_fields(self):
        form = json.loads(TEMPLATE.read_bytes())
        cell = form["config"].pop("path")
        self.assertEqual(self.render(template=self.operand("form", form))[0], 2)
        form["config"].update(path=cell, unused=cell)
        self.assertEqual(self.render(template=self.operand("form", form))[0], 2)
        self.assertFalse(self.out.exists())

    def test_existing_output(self):
        self.out.write_bytes(b"original")
        self.assertEqual(self.render()[0], 2)
        self.assertEqual(self.out.read_bytes(), b"original")

    def test_symlink_output(self):
        target = self.root / "absent"
        self.out.symlink_to(target)
        self.assertEqual(self.render()[0], 2)
        self.assertFalse(target.exists())
        self.out.unlink()
        self.out.symlink_to(self.root, target_is_directory=True)
        self.out = self.out / "absent"
        self.assertEqual(self.render()[0], 2)
        self.assertFalse(target.exists())

    def compare(self, operand):
        return self.cli("compare-policy", "--config", self.operand("config", self.config), "--policy", operand)

    def test_policy_equal(self):
        for value in (self.policy, self.config):
            rc, result = self.compare(self.operand("other", value))
            self.assertEqual(rc, 0)
            self.assertEqual(result["policy"], dict.fromkeys(self.policy, "equal"))

    def test_decoded_object_equality(self):
        reordered = dict(reversed(self.policy.items()))
        rc, _ = self.compare(self.operand("other", reordered))
        self.assertEqual(rc, 0)

    def test_policy_difference(self):
        rc, result = self.compare(self.operand("other", self.policy | dict(model="different-model")))
        self.assertEqual(rc, 3)
        self.assertEqual(result["policy"]["model"], "different")
        self.assertNotIn("different-model", str(result))

    def test_comparison_requires_whole_policy(self):
        for different in ({"policy": self.policy}, self.policy | {"extra": None},
                          {k: v for k, v in self.policy.items() if k != "model"}):
            with self.subTest(keys=sorted(different)):
                self.assertEqual(self.compare(self.operand("other", different))[0], 2)

    def test_null_approved_provider(self):
        self.policy["provider"] = None
        for operand in (self.policy, dict(policy=self.policy, request={})):
            with self.subTest(operand=operand):
                rc, result = self.compare(self.operand("other", operand))
                self.assertEqual((rc, result), (2, dict(schema_version=1, status="refused", reason="string")))

    def test_frame_request_shape(self):
        for request in ({}, None, {"provider": None}, {"provider": "bad provider"}):
            with self.subTest(request=request):
                rc, result = self.compare(self.operand("other", dict(policy=self.policy, request=request)))
                self.assertEqual((rc, result["reason"]), (2, "request_shape"))

    def test_candidate_field_types(self):
        policy = self.policy | {"max_calls": True}
        frame = dict(policy=policy, request={"provider": self.policy["provider"]})
        for operand in (policy, self.config | {"policy": policy}, frame):
            with self.subTest(operand=operand):
                rc, result = self.compare(self.operand("other", operand))
                self.assertEqual((rc, result["reason"]), (2, "integer_range"))
        rc, result = self.compare(self.operand("other", self.config | {"disable_thinking": 1}))
        self.assertEqual((rc, result["reason"]), (2, "boolean"))

    def test_provider_difference(self):
        rc, result = self.compare(self.operand("other", self.policy | dict(provider="other")))
        self.assertEqual((rc, result["policy"]["provider"]), (3, "different"))
        request = dict(policy=self.policy, request=dict(provider="other"))
        rc, result = self.compare(self.operand("other", request))
        self.assertEqual((rc, result["request_provider"]), (3, "different"))

    def test_nonregular_comparison(self):
        os.mkfifo(self.out)
        self.assertEqual(self.compare(self.out)[0], 2)

    def test_symlink_comparison(self):
        self.out.symlink_to(self.operand("other", self.policy))
        self.assertEqual(self.compare(self.out)[0], 2)

    def test_invalid_json_comparison(self):
        self.out.write_bytes(b'{"a":1,"a":2}')
        self.assertEqual(self.compare(self.out)[0], 2)

    def test_policy_template_refused(self):
        rc, result = self.cli("compare-policy", "--config", TEMPLATE, "--policy", TEMPLATE)
        self.assertEqual((rc, result["reason"]), (2, "config_shape"))

    def layout(self):
        self.audit = self.root / "private" / "new" / "audit"
        self.audit.parents[1].mkdir(mode=0o700)
        self.socket_path = self.root / "absent" / "broker.sock"
        self.counter = self.root / "counter"
        self.counter.write_bytes(b"#!/bin/sh\nprintf '1\\n'\n")
        self.counter.chmod(0o700)
        return [str(p) for p in (self.audit, self.socket_path, self.counter)]

    def simulated_preflight(self, residual_s, suspend_s=0):
        paths = self.layout()
        btime, boottime = 1_700_000_000, 170
        clocks = [(btime + boottime + residual_s) * 10**9, (boottime - suspend_s) * 10**9, boottime * 10**9]
        with mock.patch.object(c.time, "clock_gettime_ns", side_effect=clocks), \
             mock.patch.object(c, "boot_id", return_value="synthetic-boot"), \
             mock.patch("builtins.open", mock.mock_open(read_data=f"btime {btime}\n")):
            return c.preflight(*paths)

    def test_preflight_layout(self):
        report = self.simulated_preflight(residual_s=5)
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["clock"]["difference_ns"], 5 * 10**9)
        self.assertFalse(report["socket"]["exists"])
        self.assertEqual(report["audit"]["ancestor"]["path"], str(self.audit.parents[1]))
        self.assertEqual(report["counter"]["sha256"], c.sha(self.counter.read_bytes()))
        self.assertEqual(report["counter"]["size"], self.counter.stat().st_size)
        self.assertFalse(self.audit.parent.exists())
        self.assertFalse(self.socket_path.parent.exists())

    def test_clock_disagreement(self):
        report = self.simulated_preflight(residual_s=-6)
        self.assertEqual((report["status"], report["reason"]), ("refused", "clock_disagreement"))
        self.assertEqual(report["clock"]["difference_ns"], 6 * 10**9)

    def test_clock_suspend(self):
        report = self.simulated_preflight(residual_s=1, suspend_s=12)
        self.assertEqual(report["status"], "ok")
        clock = report["clock"]
        self.assertEqual(clock["boot_id"], "synthetic-boot")
        self.assertEqual(clock["suspend_ns"], 12 * 10**9)
        self.assertEqual(clock["difference_ns"], 10**9)
        self.assertEqual(clock["monotonic_difference_ns"], 13 * 10**9)

    def test_clock_operands(self):
        audit, sock, counter = self.layout()
        rc, result = self.cli("preflight", "--audit-location", audit, "--socket", sock, "--counter", counter)
        clock = result["clock"]
        boot_epoch = clock["realtime_ns"] - clock["boottime_ns"]
        mono_epoch = clock["realtime_ns"] - clock["monotonic_ns"]
        self.assertTrue(clock["boot_id"])
        self.assertEqual(clock["boot_epoch_ns"], boot_epoch)
        self.assertEqual(clock["monotonic_epoch_ns"], mono_epoch)
        self.assertEqual(clock["suspend_ns"], clock["boottime_ns"] - clock["monotonic_ns"])
        self.assertEqual(clock["monotonic_difference_ns"], abs(mono_epoch - clock["btime_ns"]))
        self.assertEqual(clock["difference_ns"], abs(boot_epoch - clock["btime_ns"]))
        self.assertEqual(rc, 0 if clock["difference_ns"] <= 5 * 10**9 else 2)

    def test_audit_ancestor_mode(self):
        paths = self.layout()
        self.audit.parents[1].chmod(0o755)
        with self.assertRaisesRegex(c.Refusal, "audit_ancestor"):
            c.preflight(*paths)

    def test_existing_socket_path(self):
        paths = self.layout()
        self.socket_path.parent.mkdir()
        self.socket_path.touch()
        with self.assertRaisesRegex(c.Refusal, "socket_occupied"):
            c.preflight(*paths)

    def test_counter_group_writable(self):
        paths = self.layout()
        self.counter.chmod(0o720)
        with self.assertRaisesRegex(c.Refusal, "counter_mode"):
            c.preflight(*paths)

    def test_counter_no_execute(self):
        paths = self.layout()
        self.counter.chmod(0o600)
        with self.assertRaisesRegex(c.Refusal, "counter_mode"):
            c.preflight(*paths)

    def test_counter_symlink(self):
        paths = self.layout()
        self.out.symlink_to(self.counter)
        with self.assertRaises(OSError):
            c.preflight(*paths[:2], str(self.out))

    def test_ancestor_symlink(self):
        paths = self.layout()
        self.socket_path.parent.symlink_to(self.root)
        with self.assertRaises(OSError):
            c.preflight(*paths)

    def assert_import_refusal(self, body, line, kind):
        source = (body + '\nif __name__ == "__main__": pass\n').encode()
        with self.assertRaises(c.BrokerImportRefusal) as caught:
            c.check_broker_ast(source)
        self.assertEqual((str(caught.exception), caught.exception.line, caught.exception.statement),
                         ("broker_import_side_effect", line, kind))

    def test_broker_import_open(self):
        self.assert_import_refusal('open("example")', 1, "Expr")

    def test_broker_import_socket(self):
        self.assert_import_refusal("import socket\ns = socket.socket()", 2, "Assign")

    def test_broker_import_environ(self):
        self.assert_import_refusal("import os\ne = os.environ", 2, "Assign")

    def test_broker_import_second_if(self):
        self.assert_import_refusal('if __name__ == "__main__": pass', 1, "If")

    def test_broker_import_unknown_module(self):
        self.assert_import_refusal("import ctypes", 1, "Import")

    def test_broker_import_class_decorator(self):
        self.assert_import_refusal("@decorate\nclass C: pass", 2, "ClassDef")

    def test_reviewed_broker_import(self):
        broker, digest = c.offline_broker()
        self.assertEqual(digest, c.BROKER_SHA256)
        self.assertTrue(callable(broker.handle))
        c.check_broker_ast(b'if "__main__" == __name__: arbitrary_guard_body()')

    def test_broker_from_import_refusals(self):
        for statement in ("from json import tool", "from json import JSONDecoder", "from os import sep",
                          "from functools import partial, wraps", "from . import x",
                          "from .functools import partial", "from functools import partial as p",
                          "from functools import *", "from functools import _private",
                          "from pathlib import PurePath", "from pathlib import Path as P"):
            with self.subTest(statement=statement):
                self.assert_import_refusal(statement, 1, "ImportFrom")

    def test_broker_from_import_members(self):
        for statement in ("from functools import partial", "from pathlib import Path", "from contextlib import closing",
                          "from urllib.parse import urlsplit"):
            with self.subTest(statement=statement):
                c.check_broker_ast((statement + '\nif __name__ == "__main__": pass\n').encode())

    def test_broker_from_imports_match_source(self):
        tree = ast.parse(Path(c.BROKER_SOURCE).read_bytes())
        pairs = {
            (node.module, alias.name)
            for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
            for alias in node.names
        }
        self.assertEqual(pairs, c.BROKER_FROM_IMPORTS)

    def test_broker_digest_before_and_after_load(self):
        raw = Path(c.BROKER_SOURCE).read_bytes()
        changed = raw + b"\n"
        for reads in ([changed], [raw, changed]):
            with self.subTest(reads=len(reads)), mock.patch.object(c, "preparation_bytes", side_effect=reads), \
                 self.assertRaisesRegex(c.Refusal, "^broker_source_changed$"):
                c.offline_broker()

    def test_harness_writes_all_observations(self):
        config = self.operand("config", self.config)
        rc, result = self.cli("verify-broker-contract", "--config", config, "--vectors-out", self.out)
        self.assertEqual((rc, result["count"], result["first_mismatch"]), (0, 13, None))
        rows = [c.decode(line) for line in self.out.read_bytes().splitlines()]
        self.assertEqual(len(rows), 13)
        self.assertEqual({r["name"] for r in rows}, VECTOR_NAMES)
        self.assertTrue(all(r["pass"] and r["expected"] == r["observed"] for r in rows))
        self.assertEqual(stat.S_IMODE(self.out.stat().st_mode), 0o600)

    def test_harness_requires_synthetic(self):
        self.policy["origin"] = "https://example.com"
        rc, result = self.cli("verify-broker-contract", "--config", self.operand("config", self.config),
                              "--vectors-out", self.out)
        self.assertEqual((rc, result.get("reason")), (2, "synthetic_config_required"))
        self.assertFalse(self.out.exists())

    def test_legacy_cli_refusals(self):
        for args, reason in (([], "action_required"), (["arm", "--packet", "00", "--key-store", "x"], "digest")):
            rc, result = self.cli(*args)
            self.assertEqual((rc, result["reason"]), (2, reason))

    def test_vector_manifest(self):
        manifest = {name: expected for name, _, expected in c.broker_vectors(self.policy)}
        self.assertEqual(manifest.keys(), VECTOR_NAMES)
        for name in ("legacy", "openai_minimal", "openai_details"):
            self.assertEqual(manifest[name], dict(boundary="handle", usage=dict(input_tokens=2, output_tokens=1),
                                                  actual_microusd=7, audit=[7]))

    def check_vector(self, name):
        _, _, counter = self.layout()
        local = self.config | dict(token_counter=counter, audit_db=str(self.root / "audit.sqlite"))
        _, reply, expected = next(v for v in c.broker_vectors(self.policy) if v[0] == name)
        # The three outer refusals must occur even without a broker.
        broker = None if name in ("endpoint", "relative_counter", "missing_counter") else c.offline_broker()[0]
        self.assertEqual(c.observe_vector(broker, local, name, reply), expected)


VECTOR_NAMES = {"legacy", "openai_minimal", "openai_details", "duplicate", "mixed", "noninteger", "negative",
                "over_cap", "config_type", "endpoint", "relative_counter", "missing_counter", "malformed_frame"}


def vector_test(name):
    def test(self):
        self.check_vector(name)
    return test


for vector_name in sorted(VECTOR_NAMES):
    setattr(PreparationTests, "test_vector_" + vector_name, vector_test(vector_name))


class CustodianPreparationTests(unittest.TestCase):
    marker = b"synthetic-not-a-key-2d"
    member = "SYNTHETIC_MEMBER"
    pd = c.sha(b"SYNTHETIC-PACKET")

    def setUp(self):
        # As in test_pin_walk, /tmp itself cannot pass the private ancestor check.
        self.root = Path(tempfile.mkdtemp(dir=SCRIPT.parent))
        self.addCleanup(shutil.rmtree, self.root)
        self.store = str(self.root / "store")
        self.counter = str(self.root / "counter")
        self.probe = str(self.root / "probe")
        self.clean_env = {"PATH": "/usr/bin:/bin"}

    def write(self, path, raw):
        with os.fdopen(os.open(path, os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600), "wb") as f:
            f.write(raw)

    def env_line(self):
        return self.member.encode() + b"=" + self.marker + b"\n"

    def cli(self, *args, env=None, timeout=12):
        return subprocess.run([c.PYTHON, "-I", "-B", SCRIPT, *args], input=b"", capture_output=True,
                              env=self.clean_env if env is None else env, timeout=timeout)

    def receipt(self, run, code):
        self.assertEqual(run.returncode, code)
        self.assertFalse(run.stderr)
        self.assertFalse(self.marker in run.stdout)
        result = c.decode(run.stdout)
        self.assertTrue(run.stdout == c.compact(result) + b"\n")
        return result

    def refused(self, run, reason):
        self.assertEqual(self.receipt(run, 2), dict(schema_version=1, status="refused", reason=reason))

    def test_key_store_env_positive(self):
        path = str(self.root / "synthetic-members")
        raw = self.env_line()
        self.write(path, raw)
        self.assertTrue(c.key_store_parser("env", self.member)(raw).encode() == self.marker)
        self.assertEqual(c.check_key_store(path, "env", self.member),
                         dict(schema_version=1, status="ok", path=path, format="env",
                              member=self.member, bytes=len(raw), mode="0600", uid=os.geteuid()))
        value = "a=b"
        for ending in (b"", b"\n"):
            with self.subTest(final_lf=bool(ending)):
                raw = self.member.encode() + b"=" + value.encode() + ending
                self.assertTrue(c.key_store_parser("env", self.member)(raw) == value)

    def test_key_store_raw_positive(self):
        path = str(self.root / "synthetic-value")
        self.write(path, self.marker)
        self.assertTrue(c.key_store_parser("raw")(self.marker).encode() == self.marker)
        self.assertEqual(c.check_key_store(path, "raw"),
                         dict(schema_version=1, status="ok", path=path, format="raw",
                              member=None, bytes=len(self.marker), mode="0600", uid=os.geteuid()))

    def test_key_store_unknown_field(self):
        for raw in (b"OTHER=" + self.marker, self.env_line() + b"OTHER=" + self.marker):
            with self.assertRaisesRegex(c.Refusal, "^unknown_field$"):
                c.parse_env_member(raw, self.member)

    def test_key_store_duplicate_field(self):
        with self.assertRaisesRegex(c.Refusal, "^duplicate_field$"):
            c.parse_env_member(self.env_line() * 2, self.member)

    def test_key_store_format_grammar(self):
        name = self.member.encode()
        raw = self.env_line()
        cases = {"blank line": raw + b"\n", "comment": b"#comment\n" + raw, "export": b"export " + raw,
                 "double quotes": name + b'="' + self.marker + b'"', "single quotes": name + b"='synthetic'",
                 "space before equals": name + b" =" + self.marker, "space after equals": name + b"= " + self.marker,
                 "CR": raw[:-1] + b"\r\n", "control": raw[:-1] + b"\x01", "non-ASCII": raw[:-1] + b"\xff",
                 "empty file": b"", "4097 bytes": b"SYNTHETIC" * 455 + b"XX",
                 "empty value": name + b"=", "oversize value": name + b"=" + b"SYNTHETIC-" * 103}
        for label, data in cases.items():
            with self.subTest(case=label), self.assertRaisesRegex(c.Refusal, "^key_format$"):
                self.write(self.store, data)
                c.check_key_store(self.store, "env", self.member)
        with self.subTest(case="two lines in raw"), self.assertRaisesRegex(c.Refusal, "^key_format$"):
            c.parse_raw_value((self.marker + b"\n") * 2)
        with self.subTest(case="missing trailing newline allowed"):
            self.assertTrue(c.parse_env_member(raw[:-1], self.member).encode() == self.marker)
            self.assertTrue(c.parse_raw_value(self.marker).encode() == self.marker)
        for member in ("", "mixedCase", "9BAD", "A" * 65, "Å"):
            with self.subTest(case="member not matching NAME", member=member), self.assertRaisesRegex(
                    c.Refusal, "^key_format$"):
                c.key_store_parser("env", member)
        for size in (1, 1024, 1025):
            value = (b"SYNTHETIC-" * 103)[:size]
            for reader, data in ((c.parse_raw_value, value), (c.key_store_parser("env", self.member),
                                                               name + b"=" + value)):
                with self.subTest(size=size):
                    if size <= 1024:
                        self.assertTrue(reader(data).encode() == value)
                    else:
                        with self.assertRaisesRegex(c.Refusal, "^key_format$"):
                            reader(data)

    def test_key_store_symlink_refused(self):
        leaf, ancestor = self.root / "leaf", self.root / "ancestor"
        leaf.symlink_to(self.store)
        ancestor.symlink_to(self.root)
        for format, member, raw in (("raw", None, self.marker), ("env", self.member, self.env_line())):
            self.write(self.store, raw)
            for path in (leaf, ancestor / "store"):
                with self.subTest(format=format, link=str(path)), self.assertRaises(OSError):
                    c.check_key_store(str(path), format, member)

    def test_key_store_mode_refused(self):
        self.write(self.store, b"invalid synthetic format\n")
        for mode in (0o644, 0o400, 0o666, 0o700):
            os.chmod(self.store, mode)
            with self.subTest(mode=oct(mode)), mock.patch.object(c, "read_fd", side_effect=AssertionError), \
                 self.assertRaisesRegex(c.Refusal, "^file_identity$"):
                c.check_key_store(self.store, "env", self.member)

    def test_key_store_owner_refused(self):
        directory = self.root / "foreign"
        directory.mkdir(mode=0o700)
        self.write(directory / "store", self.marker)
        uid = max(os.geteuid(), os.stat("/").st_uid) + 1
        try:
            os.chown(directory, uid, -1)
        except OSError as exc:
            if exc.errno not in (errno.EPERM, errno.EACCES, errno.EINVAL):
                raise
            self.skipTest(f"foreign directory UID assignment unavailable ({exc.strerror})")
        self.addCleanup(os.chown, directory, os.geteuid(), -1)
        with self.assertRaisesRegex(c.Refusal, "^directory_identity$"):
            c.check_key_store(str(directory / "store"), "raw")

    def test_key_store_unreadable_mode_refused(self):
        args = ("check-key-store", "--path", self.store, "--format", "raw")
        self.write(self.store, self.marker)
        os.chmod(self.store, 0)
        self.refused(self.cli(*args, timeout=3), "file_identity")
        os.unlink(self.store)
        os.mkfifo(self.store, 0o600)
        self.refused(self.cli(*args, timeout=3), "file_identity")
        os.unlink(self.store)
        os.mkdir(self.store, 0o700)
        self.refused(self.cli(*args, timeout=3), "file_identity")

    def test_key_store_size_refused(self):
        for size in (0, 4097):
            self.write(self.store, (b"SYNTHETIC-" * 410)[:size])
            with self.subTest(size=size), mock.patch.object(c, "read_fd", side_effect=AssertionError), \
                 self.assertRaisesRegex(c.Refusal, "^key_format$"):
                c.check_key_store(self.store, "raw")
        self.write(self.store, self.marker)
        bounded_read = c.read_fd

        def grow_then_read(fd, limit, *, reason):
            self.write(self.store, (b"SYNTHETIC-" * 410)[:4097])
            return bounded_read(fd, limit, reason=reason)

        with mock.patch.object(c, "read_fd", side_effect=grow_then_read), self.assertRaisesRegex(
                c.Refusal, "^key_format$"):
            c.check_key_store(self.store, "raw")

    def test_check_key_store_cli(self):
        cmd = ["check-key-store", "--path", self.store, "--format"]
        env_args = ["env", "--member", self.member]
        for flags, raw in ((env_args, self.env_line()), (["raw"], self.marker)):
            self.write(self.store, raw)
            self.assertEqual(self.receipt(self.cli(*cmd, *flags), 0),
                             c.check_key_store(self.store, flags[0], self.member if flags == env_args else None))
        for flags in (["env"], ["raw", "--member", "X"], ["unknown"], ["json"]):
            self.refused(self.cli(*cmd, *flags), "key_format")
        self.refused(self.cli("check-key-store"), "argument")
        self.refused(self.cli("check-key-store", "--format", "raw"), "argument")
        self.refused(self.cli("check-key-store", "--path", "relative", "--format", "json"), "path")
        for raw, reason in ((self.env_line() * 2, "duplicate_field"), (b"OTHER=" + self.marker, "unknown_field"),
                            (b"", "key_format")):
            self.write(self.store, raw)
            self.refused(self.cli(*cmd, *env_args), reason)
        os.chmod(self.store, 0o644)
        self.refused(self.cli(*cmd, *env_args), "file_identity")
        self.refused(self.cli(*cmd, "json"), "file_identity")
        os.unlink(self.store)
        self.write(self.probe, self.marker)
        os.symlink(self.probe, self.store)
        self.refused(self.cli(*cmd, "raw"), "io_unavailable")
        self.refused(self.cli(*cmd, "json"), "io_unavailable")
        self.refused(self.cli(*cmd, "raw", env=self.clean_env | {"PYTHONPATH": ""}), "tracing_detected")
        self.refused(self.cli("check-key-store", "--path", "relative", "--format", "raw"), "path")
        inner = self.root / "writable"
        inner.mkdir()
        inner.chmod(0o770)
        self.refused(self.cli("check-key-store", "--path", inner / "store", "--format", "raw"), "directory_identity")

    @contextlib.contextmanager
    def terminal(self):
        master, slave = pty.openpty()
        try:
            yield master, slave
        finally:
            os.close(slave)
            os.close(master)

    def terminal_read(self, data):
        with self.terminal() as (master, slave):
            original = termios.tcgetattr(slave)
            result = []
            def read():
                try:
                    result.append(c.concealed_input(slave))
                except c.Refusal as exc:
                    result.append(exc)
            thread = threading.Thread(target=read, daemon=True)
            thread.start()
            deadline = time.monotonic() + 2
            while termios.tcgetattr(slave)[3] & termios.ECHO and time.monotonic() < deadline:
                time.sleep(0.005)
            mask = termios.ECHO | termios.ECHOE | termios.ECHOK | termios.ECHONL
            self.assertEqual(termios.tcgetattr(slave)[3] & mask, 0)
            os.write(master, data + b"\n")
            thread.join(2)
            self.assertFalse(thread.is_alive())
            self.assertEqual(termios.tcgetattr(slave), original)
            self.assertFalse(select.select([master], [], [], 0.05)[0])
            return result.pop()

    def test_concealed_input_reads_without_echo(self):
        self.assertTrue(self.terminal_read(self.marker) == self.marker.decode())

    def test_concealed_input_refuses_non_terminal(self):
        r, w = os.pipe()
        try:
            with mock.patch.object(termios, "tcgetattr", side_effect=AssertionError) as get, \
                 mock.patch.object(termios, "tcsetattr", side_effect=AssertionError) as set_attrs, \
                 self.assertRaisesRegex(c.Refusal, "^owner_terminal_required$"):
                c.concealed_input(r)
            get.assert_not_called()
            set_attrs.assert_not_called()
        finally:
            os.close(r)
            os.close(w)

    def test_concealed_input_grammar(self):
        for data in (b"", (b"SYNTHETIC-" * 103)[:1025], self.marker + b"\x01"):
            with self.subTest(length=len(data)):
                result = self.terminal_read(data)
                self.assertIsInstance(result, c.Refusal)
                self.assertEqual(result.args, ("key_format",))

    def test_concealed_input_eof_restores_terminal(self):
        master, slave = pty.openpty()
        self.addCleanup(os.close, slave)
        with os.fdopen(master, "rb", buffering=0) as peer:
            original = termios.tcgetattr(slave)
            read = os.read

            def hangup(fd, size):
                peer.close()
                data = read(fd, size)
                self.assertEqual(data, b"")
                return data

            with mock.patch.object(os, "read", side_effect=hangup), \
                 mock.patch.object(termios, "tcsetattr", wraps=termios.tcsetattr) as set_attrs, \
                 self.assertRaisesRegex(c.Refusal, "^key_format$"):
                c.concealed_input(slave)
            self.assertEqual(set_attrs.call_args.args, (slave, termios.TCSANOW, original))

        # Linux rejects tcgetattr after hangup. Exercise the same EOF branch on
        # a live terminal so every restored attribute can be read back.
        with self.terminal() as (_, slave):
            original = termios.tcgetattr(slave)
            with mock.patch.object(os, "read", return_value=b""), self.assertRaisesRegex(c.Refusal, "^key_format$"):
                c.concealed_input(slave)
            self.assertEqual(termios.tcgetattr(slave), original)

    def test_concealed_input_restores_on_refusal(self):
        with self.terminal() as (_, slave):
            original = termios.tcgetattr(slave)
            with mock.patch.object(os, "read", side_effect=OSError(errno.EIO, "synthetic")), self.assertRaises(OSError):
                c.concealed_input(slave)
            self.assertEqual(termios.tcgetattr(slave), original)
            with mock.patch.object(termios, "tcsetattr", side_effect=termios.error(errno.EPERM, "synthetic")), \
                 self.assertRaisesRegex(c.Refusal, "^owner_terminal_required$"):
                c.concealed_input(slave)
            self.assertEqual(termios.tcgetattr(slave), original)

    def test_broker_child_environment_exact(self):
        self.assertFalse("FOUNDRY_PROVIDER_KEY" in os.environ)
        parent = os.environ.copy()
        env = c.broker_child_environment(self.marker.decode())
        self.assertEqual(sorted(env), ["FOUNDRY_PROVIDER_KEY", "PATH"])
        self.assertEqual(env["PATH"], "/usr/bin:/bin")
        self.assertTrue(env["FOUNDRY_PROVIDER_KEY"].encode() == self.marker)
        self.assertTrue(parent == os.environ.copy())

    def test_child_separation(self):
        self.assertFalse("FOUNDRY_PROVIDER_KEY" in os.environ)
        # Linux exposes the exec-time environment here, before CPython's locale coercion.
        code = """
import hashlib, json, os, sys
with open('/proc/self/environ', 'rb') as f:
    names = sorted(pair.partition(b'=')[0].decode() for pair in f.read().split(b'\\0') if pair)
value = os.environ.get('FOUNDRY_PROVIDER_KEY')
print(json.dumps([names, value is not None and hashlib.sha256(value.encode()).hexdigest() == sys.argv[1]]))
"""
        for env, names, match in ((c.broker_child_environment(self.marker.decode()), ["FOUNDRY_PROVIDER_KEY", "PATH"],
                                   True), (self.clean_env, ["PATH"], False)):
            run = subprocess.run([c.PYTHON, "-I", "-B", "-c", code, c.sha(self.marker)], env=env,
                                 capture_output=True, check=True, timeout=2)
            self.assertFalse(run.stderr)
            self.assertEqual(json.loads(run.stdout), [names, match])
            self.assertFalse("FOUNDRY_PROVIDER_KEY" in os.environ)

    def arm_at_terminal(self, path, env=None):
        with self.terminal() as (master, slave):
            run = subprocess.run([c.PYTHON, "-I", "-B", SCRIPT, "arm", "--packet", self.pd, "--key-store", path],
                                 stdin=slave, stdout=slave, stderr=subprocess.PIPE, timeout=3,
                                 env=self.clean_env if env is None else env)
            output = bytearray()
            while select.select([master], [], [], 0)[0]:
                output.extend(os.read(master, 4096))
            self.assertFalse(self.marker in output or self.marker in run.stderr)
            self.assertEqual(run.returncode, 2)
            self.assertFalse(run.stderr)
            return bytes(output)

    def arm_receipt(self, reason):
        return c.compact(dict(schema_version=1, status="refused", reason=reason)) + b"\r\n"

    def test_tracing_detected(self):
        with mock.patch.dict(os.environ, self.clean_env, clear=True):
            self.assertFalse(c.tracing_active())
            original = sys.gettrace()
            try:
                sys.settrace(lambda *args: None)
                self.assertTrue(c.tracing_active())
            finally:
                sys.settrace(original)
            self.assertFalse(c.tracing_active())
            with mock.patch.object(sys, "getprofile", return_value=lambda *args: None):
                self.assertTrue(c.tracing_active())
            for name in ("PYTHONINSPECT", "PYTHONVERBOSE", "PYTHONSTARTUP", "PYTHONPATH",
                         "PYTHONBREAKPOINT", "PYTHONHOME"):
                with self.subTest(name=name), mock.patch.dict(os.environ, {name: ""}):
                    self.assertTrue(c.tracing_active())
        path = "/synthetic/store"
        self.assertEqual(self.arm_at_terminal(path, self.clean_env | {"PYTHONINSPECT": "1"}),
                         self.arm_receipt("tracing_detected"))
        self.assertEqual(self.arm_at_terminal(path), self.arm_receipt("reader_required"))

    def test_arm_at_private_terminal(self):
        self.write(self.store, self.env_line())
        os.utime(self.store, ns=(1, time.time_ns()))
        before = os.stat(self.store).st_atime_ns
        self.assertEqual(self.arm_at_terminal(self.store), self.arm_receipt("reader_required"))
        self.assertEqual(os.stat(self.store).st_atime_ns, before)

    def test_tracing_detected_python_trace(self):
        self.write(self.store, self.marker)
        os.utime(self.store, ns=(1, time.time_ns()))
        before = os.stat(self.store).st_atime_ns
        self.assertEqual(self.arm_at_terminal(self.store, self.clean_env | {"PYTHONTRACE": "1"}),
                         self.arm_receipt("tracing_detected"))
        self.assertEqual(os.stat(self.store).st_atime_ns, before)

    def test_arm_refuses_without_terminal(self):
        self.refused(self.cli("arm", "--packet", self.pd, "--key-store", self.store), "owner_acceptance_required")

    def test_arm_path_only_argv(self):
        args = ("arm", "--packet", self.pd, "--key-store")
        prefix = str(self.root) + "/"
        limit = prefix + "a" * (256 - len(os.fsencode(prefix)))
        for suffix in (":", "?", "#", "~", "é", " ", "=", "//store", "/", "/./store", "/../store"):
            with self.subTest(suffix=suffix):
                self.refused(self.cli(*args, self.store + suffix), "argument")
        self.refused(self.cli(*args, limit + "a"), "argument")
        self.refused(self.cli(*args, limit), "owner_acceptance_required")

    @contextlib.contextmanager
    def fixture_campaign(self):
        campaign = mock.Mock(spec=["key_reference", "fixture", "verified_prerequisites", "confirm_supervised_service",
                                   "controller_receipt", "hand_to_issued_child_once", "key_format", "key_member"])
        campaign.verified_prerequisites.return_value = dict(reader=True, coverage=True, owner=True, directory=True,
                                                            preflight=True)
        campaign.controller_receipt.return_value = {"status": "synthetic"}
        reader = mock.Mock()
        reader.bind_controller.side_effect = lambda pd: contextlib.nullcontext(campaign)
        campaign.fixture = True
        with mock.patch.dict(os.environ, self.clean_env, clear=True), mock.patch.object(os, "isatty", return_value=True):
            yield campaign, reader

    def test_campaign_selects_pinned_store(self):
        with self.fixture_campaign() as (campaign, reader):
            for format, raw in (("env", self.env_line()), ("raw", self.marker),
                                (None, b"SYNTHETIC-B4-NONFORWARDING\n")):
                with self.subTest(format=format):
                    campaign.key_format = format
                    campaign.key_member = self.member if format == "env" else None
                    self.write(self.store, raw)
                    with c.opened(self.store) as (_, pin):
                        campaign.key_reference = pin
                    self.assertEqual(c.arm_controller(self.pd, self.store, reader), {"status": "synthetic"})
                    campaign.hand_to_issued_child_once.assert_called_once()
                    value, = campaign.hand_to_issued_child_once.call_args.args
                    self.assertTrue(value.encode() == (self.marker if format else raw.rstrip(b"\n")))
                    campaign.hand_to_issued_child_once.reset_mock()
            campaign.key_reference = dict(pin, chain=c.sha(b"stale"))
            with self.assertRaisesRegex(c.Refusal, "^pin_changed$"):
                c.arm_controller(self.pd, self.store, reader)
            campaign.fixture = False
            with mock.patch.object(c, "key_store_open", side_effect=AssertionError), \
                 self.assertRaisesRegex(c.Refusal, "^owner_acceptance_required$"):
                c.arm_controller(self.pd, self.store, reader)
            campaign.hand_to_issued_child_once.assert_not_called()

    @contextlib.contextmanager
    def assert_refused_before_store_open(self, reason):
        with mock.patch.object(c.os, "open", wraps=os.open) as recorder:
            with self.assertRaisesRegex(c.Refusal, f"^{reason}$"):
                yield
        for call in recorder.call_args_list:
            name, flags = call.args[:2]
            if os.path.basename(name) == os.path.basename(self.store):
                self.assertFalse(flags & os.O_ACCMODE == os.O_RDONLY and
                                 not flags & (os.O_PATH | os.O_DIRECTORY))

    def test_arm_fixture_store_0400_refused_before_open(self):
        self.write(self.store, b"SYNTHETIC-B4-NONFORWARDING\n")
        os.chmod(self.store, 0o400)
        with self.fixture_campaign() as (campaign, reader):
            campaign.key_format = None
            with c.opened(self.store, metadata=True) as (_, pin):
                campaign.key_reference = pin
            with self.assert_refused_before_store_open("file_identity"):
                c.arm_controller(self.pd, self.store, reader)
            campaign.hand_to_issued_child_once.assert_not_called()

    def test_arm_pinned_store_mode_changed(self):
        self.write(self.store, self.marker)
        with self.fixture_campaign() as (campaign, reader):
            campaign.key_format = "raw"
            campaign.key_member = None
            for mode, reason in ((0o600, "pin_changed"), (0o400, "file_identity")):
                with self.subTest(pinned_mode=mode):
                    os.chmod(self.store, mode)
                    with c.opened(self.store, metadata=True) as (_, pin):
                        campaign.key_reference = pin
                    os.chmod(self.store, 0o400)
                    with self.assert_refused_before_store_open(reason):
                        c.arm_controller(self.pd, self.store, reader)
            campaign.hand_to_issued_child_once.assert_not_called()

    def test_opened_mode_before_open(self):
        self.write(self.store, self.marker)
        with c.opened(self.store, metadata=True) as (_, pin):
            pass
        os.chmod(self.store, 0o400)
        with self.assert_refused_before_store_open("file_identity"), c.opened(self.store, modes=(0o600,)):
            pass
        with c.opened(self.store) as (fd, _):
            self.assertTrue(c.read_fd(fd, 128) == self.marker)
        with self.assert_refused_before_store_open("pin_changed"), c.opened(self.store, modes=(0o600,), expected=pin):
            pass

    def test_opened_default_mode_outside_custody_set_before_pin(self):
        self.write(self.store, self.marker)
        with c.opened(self.store, metadata=True) as (_, pin):
            pass
        for mode, expected, reason in ((0o644, pin, "file_identity"),
                                       (0o400, pin, "pin_changed"),
                                       (0o644, None, "file_identity")):
            with self.subTest(mode=oct(mode), pinned=expected is not None):
                os.chmod(self.store, mode)
                with self.assert_refused_before_store_open(reason), c.opened(self.store, expected=expected):
                    pass

    probe_data = b"SYNTHETIC-PROBE!!"

    def install_counter(self, program, mode=0o700):
        self.write(self.probe, self.probe_data)
        self.write(self.counter, program)
        os.chmod(self.counter, mode)

    def qualify(self, cap=20, path=None):
        return self.cli("qualify-counter", "--counter", path or self.counter, "--max-input", str(cap),
                        "--probe", self.probe)

    def test_qualify_counter_positive(self):
        program = b"#!/bin/sh\nprintf x >&2\nwc -c\n"
        self.install_counter(program)
        for mode in (0o700, 0o500):
            os.chmod(self.counter, mode)
            result = self.receipt(self.qualify(), 0)
            elapsed = result.pop("max_elapsed_ms")
            self.assertIs(type(elapsed), int)
            self.assertGreaterEqual(elapsed, 0)
            self.assertEqual(result, dict(schema_version=1, status="ok", counter=self.counter, sha256=c.sha(program),
                                          bytes=len(program), mode=f"{mode:04o}", uid=os.geteuid(),
                                          probe_sha256=c.sha(self.probe_data), probe_bytes=17, result=17,
                                          max_input=20, within_cap=True, runs=2, stderr_bytes=2))

    def test_qualify_counter_over_cap(self):
        self.install_counter(b"#!/bin/sh\nwc -c\n")
        self.refused(self.qualify(10), "counter_output")

    def test_qualify_counter_garbage(self):
        for body, reason in (("echo '17 tokens'", "counter_output"), ("echo 017", "counter_output"),
                             ("echo 0", "counter_output"), ("echo 10000000000", "counter_output"),
                             ("true", "counter_output"), ("exit 1", "counter_exit"),
                             ("exec sleep 6", "counter_timeout")):
            with self.subTest(body=body):
                self.install_counter(("#!/bin/sh\n" + body + "\n").encode())
                self.refused(self.qualify(), reason)

    def test_qualify_counter_nondeterministic(self):
        self.install_counter(b'#!/bin/sh\nif test -f "$0.seen"; then echo 2; else touch "$0.seen"; echo 1; fi\n')
        self.refused(self.qualify(), "counter_nondeterministic")

    def test_qualify_counter_mode(self):
        self.install_counter(b'#!/bin/sh\ntouch "$0.ran"\necho 1\n')
        for mode in (0o644, 0o755, 0o777, 0o4700, 0o2700, 0o1700):
            with self.subTest(mode=oct(mode)):
                os.chmod(self.counter, mode)
                self.refused(self.qualify(), "counter_mode")
        os.chmod(self.counter, 0o700)
        link = self.root / "alias"
        link.symlink_to(self.counter)
        self.refused(self.qualify(path=link), "io_unavailable")
        link.unlink()
        link.symlink_to(self.root)
        self.refused(self.qualify(path=link / "counter"), "io_unavailable")
        link.unlink()
        os.link(self.counter, link)
        self.refused(self.qualify(), "counter_mode")
        self.assertFalse(list(self.root.glob("*.ran")))

    def test_qualify_counter_env(self):
        self.install_counter(b"""#!/usr/bin/env -S /usr/bin/python3 -I -B
with open('/proc/self/environ', 'rb') as source:
    entries = source.read().rstrip(b'\\0').split(b'\\0')
assert b'PATH=/usr/bin:/bin' in entries
print(len(entries))
""")
        self.assertEqual(self.receipt(self.qualify(1), 0)["result"], 1)

    def test_counter_operand_bounds(self):
        self.install_counter(b"#!/bin/sh\necho 1\n")
        self.refused(self.cli("qualify-counter", "--counter", self.counter, "--max-input", "20"), "argument")
        for cap in (0, -1, 65537, "1.2"):
            self.refused(self.qualify(cap), "integer_range")
        self.refused(self.qualify(path="relative"), "path")
        for size in (0, 65537):
            self.write(self.probe, (b"SYNTHETIC-" * 6554)[:size])
            self.refused(self.qualify(), "length")
        self.install_counter(b'#!/bin/sh\nchmod 0500 "$0"\necho 1\n')
        self.refused(self.qualify(), "counter_changed")

    def test_counter_unreadable_mode_refused(self):
        args = ("qualify-counter", "--counter", self.counter, "--max-input", "20", "--probe", self.probe)
        self.install_counter(b"#!/bin/sh\necho 1\n", mode=0o100)
        self.refused(self.cli(*args, timeout=3), "counter_mode")
        os.unlink(self.counter)
        os.mkfifo(self.counter, 0o600)
        self.refused(self.cli(*args, timeout=3), "counter_mode")
