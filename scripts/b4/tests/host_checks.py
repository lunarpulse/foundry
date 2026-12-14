"""Parent-run transport/crash component checks. Inputs are fresh synthetic fixtures."""
import contextlib
import fcntl
import importlib.util
import os
from pathlib import Path
import signal
import socket
import sys
import tempfile
from textwrap import dedent
import time
import unittest

spec = importlib.util.spec_from_file_location("custody", Path(__file__).resolve().parents[1] / "custody.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


@contextlib.contextmanager
def child_handle():
    """Reap only our own fork. pid cannot be recycled until waitpid."""
    pid = os.fork()
    if not pid:
        try:
            yield 0
        except BaseException:
            os._exit(111)
        os._exit(0)
    try:
        yield pid
    except BaseException:
        os.kill(pid, signal.SIGKILL)
        os.waitpid(pid, 0)
        raise
    _, status = os.waitpid(pid, 0)
    if status:
        raise AssertionError("fixture child exit " + str(status))


class HostChecks(unittest.TestCase):
    def test_exec_slots(self):
        raw = b"SYNTHETIC-EXEC"
        with tempfile.TemporaryFile("a+b") as t:
            flags = fcntl.fcntl(t, fcntl.F_GETFL)
            fcntl.fcntl(t, fcntl.F_SETFL, flags | os.O_APPEND)
            c.lock(t.fileno(), fcntl.F_OFD_SETLK)
            left, right = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
            with left, right, c.sealed_body(raw, c.sha(raw)) as (fd, _), child_handle() as pid:
                if not pid:
                    c.install_exec_slots({3: t.fileno(), 4: left.fileno(), 5: fd})
                    check_slots = dedent("""
                        import fcntl, os, socket, stat
                        assert fcntl.fcntl(3, fcntl.F_GETFL) & os.O_APPEND
                        assert stat.S_ISSOCK(os.fstat(4).st_mode)
                        assert os.pread(5, 64, 0) == b'SYNTHETIC-EXEC'
                        assert set(os.listdir('/proc/self/fd')) <= set(map(str, range(7)))
                        with socket.socket(fileno=4) as inherited:
                            assert inherited.type == socket.SOCK_SEQPACKET
                    """)
                    os.execve(c.PYTHON, [c.PYTHON, "-I", "-c", check_slots], {})

    def test_credentials_and_rights(self):
        with tempfile.TemporaryDirectory() as path:
            name = path + "/fixture.sock"
            parent = os.getpid()
            start = c.start_ticks(parent)
            deadline = time.monotonic_ns() + 2_000_000_000
            with c.private_listener(name) as listener, child_handle() as pid:
                if not pid:
                    listener.close()
                    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as sock:
                        sock.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
                        sock.connect(name)
                        c.peer(sock, parent, start)
                        obj, fds = c.receive(sock, parent, start, deadline, rights=1)
                        self.assertEqual(obj, {"schema_version": 1})
                        self.assertFalse(os.get_inheritable(fds[0]))
                        os.lseek(fds[0], 2, os.SEEK_SET)
                        c.send(sock, {"fd": fds[0]}, deadline)
                        c.receive(sock, parent, start, deadline)
                        os.close(fds[0])
                else:
                    with listener.accept()[0] as sock, c.sealed_body(b"ABC", c.sha(b"ABC")) as (fd, _):
                        child_start = c.start_ticks(pid)
                        c.peer(sock, pid, child_start)
                        c.send(sock, {"schema_version": 1}, deadline, fd)
                        reply, _ = c.receive(sock, pid, child_start, deadline)
                        # x86_64 SYS_kcmp; own descendant only.
                        self.assertEqual(c.ctypes.CDLL(None).syscall(312, parent, pid, 0, fd, reply["fd"]), 0)
                        self.assertEqual(os.lseek(fd, 0, os.SEEK_CUR), 2)
                        c.send(sock, {"done": 1}, deadline)

    def test_real_sendfile(self):
        raw = b"SYNTHETIC BODY"
        with socket.socket() as server, c.sealed_body(raw, c.sha(raw)) as (fd, pin):
            server.bind(("127.0.0.1", 0))
            port = server.getsockname()[1]
            self.assertNotEqual(port, 17723)
            server.listen(1)
            with child_handle() as pid:
                if not pid:
                    server.close()
                    c.install_exec_slots({5: fd})
                    result = c.local_request(f"127.0.0.1:{port}", "/api/product/execution", "SYNTHETIC",
                                             time.monotonic_ns()+2_000_000_000, service="SYNTHETIC",
                                             body=(5, pin, c.sha(raw)))
                    self.assertEqual(result, {"status": 200, "bytes": 2})
                else:
                    with server.accept()[0] as sock, sock.makefile("rb") as stream:
                        self.assertEqual(stream.readline(), b"POST /api/product/execution HTTP/1.1\r\n")
                        while stream.readline(4096) not in (b"", b"\r\n"):
                            pass
                        self.assertEqual(stream.read(len(raw)), raw)
                        sock.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK")

    def test_process_crash_cuts(self):
        for transition in ("allocated", "provisioning", "issued", "dispatch-started", "closed"):
            for cut in ("before", "torn", "after"):
                with self.subTest(transition=transition, cut=cut), tempfile.TemporaryDirectory() as path:
                    parent = os.open(path, os.O_DIRECTORY)
                    try:
                        with child_handle() as pid:
                            if not pid:
                                fd = os.open("journal", c.NEW | os.O_APPEND | os.O_RDWR, 0o600, dir_fd=parent)
                                check = lambda row: c.keys(row, "cut")
                                journal = c.Journal(fd, parent, "fixture", check)
                                tip = journal.append({"cut": "predecessor"}, c.sha(b""))
                                if cut == "after":
                                    journal.append({"cut": transition}, tip)
                                elif cut == "torn":
                                    os.write(fd, b'{')
                                    os.fsync(fd)
                                os._exit(0)  # abrupt process exit, bypass cleanup
                        raw = (Path(path) / "journal").read_bytes()
                        if cut == "torn":
                            with self.assertRaisesRegex(c.Refusal, "torn_journal"):
                                c.chain(raw, "fixture", lambda r: c.keys(r, "cut"))
                        else:
                            rows, _ = c.chain(raw, "fixture", lambda r: c.keys(r, "cut"))
                            self.assertEqual(len(rows), 1 + (cut == "after"))
                    finally:
                        os.close(parent)


if __name__ == "__main__":
    signal.alarm(25)
    unittest.main(verbosity=2)
