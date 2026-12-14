import contextlib
import fcntl
import importlib.util
import os
from pathlib import Path
import signal
import tempfile
import unittest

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
