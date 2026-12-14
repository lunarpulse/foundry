#!/usr/bin/python3 -I
"""Linux/amd64 B4 custody ABI. Only a born, witnessed service may admit work."""
import array
import ast
import contextlib
import ctypes
import datetime
import errno
import fcntl
import hashlib
import http.client
import io
import json
import os
import re
import secrets
import signal
import sqlite3
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import termios
import time
import tty
import types
from urllib.parse import quote, urlencode

PYTHON = "/usr/bin/python3"
ACTIONS = ("validate", "issue", "close", "export-accounting", "verify-offline")
MAX_I64 = (1 << 63) - 1
U32 = (1 << 32) - 1
LIMIT = 16 << 20
LEAF_MODES = (0o400, 0o600)
BASE = os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
NEW = BASE | os.O_CREAT | os.O_EXCL
SEALS = fcntl.F_SEAL_SEAL | fcntl.F_SEAL_WRITE | fcntl.F_SEAL_GROW | fcntl.F_SEAL_SHRINK
TICKET_FD, ACK_FD, BODY_FD = 3, 4, 5
CRED = struct.Struct("=iII")
FLOCK = struct.Struct("@hh4xqqi4x")  # Linux x86_64, signed pid_t at 24
FRAME = ("version kind campaign index winner_pid winner_start boot child_pid child_start "
         "winner_fd ticket_fd ticket_dev ticket_ino registry_chain registry_prefix ticket_prefix "
         "nonce challenge proof deadline_ns").split()


class Refusal(Exception):
    """Only constant reason codes may cross the public boundary."""


def require(ok, code):
    if not ok:
        raise Refusal(code)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "record_schema")
        result[key] = value
    return result


def bad_number(_):
    raise Refusal("record_schema")


def decode(raw):
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                           parse_float=bad_number, parse_constant=bad_number)
        require(isinstance(value, dict), "record_schema")
        compact(value)  # reject unpaired surrogate escapes
        return value
    except (UnicodeError, ValueError, RecursionError):
        raise Refusal("record_schema") from None


def keys(obj, names):
    require(type(obj) is dict and set(obj) == set(names.split()), "record_schema")
    return obj


def integer(value, low=0, high=MAX_I64):
    require(type(value) is int and low <= value <= high, "integer_range")
    return value


def digest(value):
    require(type(value) is str and re.fullmatch("[a-f0-9]{64}", value), "digest")
    return value


ABSOLUTE_PATH = r"/[A-Za-z0-9._+-]+(?:/[A-Za-z0-9._+-]+)*"


def literal(path, reason="path"):
    require(isinstance(path, str) and path.startswith("/") and "\0" not in path and
            all(part not in ("", ".", "..") for part in path[1:].split("/")), reason)
    return path


def identity(s):
    return {k: getattr(s, "st_" + k) for k in ("dev", "ino", "uid", "gid", "mode")}


def open_directory(name, parent=None):
    return os.open(name, os.O_RDONLY | os.O_DIRECTORY | BASE, dir_fd=parent)


def inspect_leaf(parent, leaf, reason):
    inspected = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
    if stat.S_ISLNK(inspected.st_mode):
        raise OSError(errno.ELOOP, "symbolic link")
    require(stat.S_ISREG(inspected.st_mode) and inspected.st_uid == os.geteuid() and
            inspected.st_nlink == 1, reason)
    return inspected


@contextlib.contextmanager
def checked_leaf(parent, leaf, modes, reason, inspected=None):
    if inspected is None:
        inspected = inspect_leaf(parent, leaf, reason)
    require(stat.S_IMODE(inspected.st_mode) in modes, reason)
    # BASE includes O_NONBLOCK in case the leaf becomes a FIFO after inspection.
    fd = os.open(leaf, os.O_RDONLY | BASE, dir_fd=parent)
    try:
        actual = os.fstat(fd)
        require(identity(actual) == identity(inspected), "io_unavailable")
        require(actual.st_nlink == 1, reason)
        yield fd, actual
    finally:
        os.close(fd)


@contextlib.contextmanager
def opened(path, directory=False, metadata=False, expected=None, modes=LEAF_MODES):
    """All opens relative to checked parent. Keep the leaf live until use ends."""
    parts = literal(path)[1:].split("/")
    with contextlib.ExitStack() as stack:
        fd = open_directory("/")
        stack.callback(os.close, fd)
        chain = [identity(os.fstat(fd))]
        for i, part in enumerate(parts):
            is_dir = directory or i < len(parts) - 1
            if is_dir:
                fd = open_directory(part, fd)
                stack.callback(os.close, fd)
                s = os.fstat(fd)
                require(s.st_uid in (chain[0]["uid"], os.geteuid()) and not s.st_mode & 0o022, "directory_identity")
                if i == len(parts) - 1:
                    require(s.st_uid == os.geteuid() and stat.S_IMODE(s.st_mode) == 0o700,
                            "directory_identity")
            elif metadata:
                fd = os.open(part, os.O_PATH | BASE, dir_fd=fd)
                stack.callback(os.close, fd)
                s = os.fstat(fd)
                require(s.st_uid == os.geteuid() and stat.S_ISREG(s.st_mode) and
                        s.st_nlink == 1, "file_identity")
            else:
                s = inspect_leaf(fd, part, "file_identity")
            chain.append(identity(s))
        if not directory:
            require(stat.S_IMODE(s.st_mode) in LEAF_MODES, "file_identity")
        pin = {"path": path, "chain": sha(compact(chain))}
        require(expected is None or expected == pin, "pin_changed")
        if not directory and not metadata:
            fd, _ = stack.enter_context(checked_leaf(fd, parts[-1], modes, "file_identity", inspected=s))
        yield fd, pin


def read_fd(fd, limit, *, reason="length"):
    n = os.fstat(fd).st_size
    require(0 <= n <= limit, reason)
    raw = os.pread(fd, n + 1, 0)
    require(len(raw) == n and not os.pread(fd, 1, n), reason)
    return raw


def write_all(fd, raw):
    view = memoryview(raw)
    while view:
        size = os.write(fd, view)
        require(size > 0, "short_write")
        view = view[size:]


def tmpfs(fd):
    buf = ctypes.create_string_buffer(256)
    require(ctypes.CDLL(None).fstatfs(fd, buf) == 0 and
            ctypes.c_long.from_buffer(buf).value == 0x01021994, "tmpfs_required")


def body_description(fd):
    tmpfs(fd)
    s = os.fstat(fd)
    mask = fcntl.fcntl(fd, fcntl.F_GET_SEALS)
    require(mask & SEALS == SEALS and stat.S_ISREG(s.st_mode) and s.st_nlink == 0 and
            s.st_uid == os.geteuid() and stat.S_IMODE(s.st_mode) == 0o600 and
            fcntl.fcntl(fd, fcntl.F_GETFL) & (os.O_ACCMODE | os.O_PATH) == os.O_RDONLY,
            "body_backing")
    integer(s.st_size, 1, 8192)
    return dict(dev=s.st_dev, ino=s.st_ino, len=s.st_size, seals=mask)


@contextlib.contextmanager
def sealed_body(raw, accepted_sha):
    require(0 < len(raw) <= 8192 and sha(raw) == digest(accepted_sha), "body_binding")
    writer = os.memfd_create("b4-post", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
    try:
        os.fchmod(writer, 0o600)
        write_all(writer, raw)
        fcntl.fcntl(writer, fcntl.F_ADD_SEALS, SEALS)
        # Intentional private magic link to OUR open memfd. Never a CLI operand.
        reader = os.open(f"/proc/self/fd/{writer}", os.O_RDONLY | os.O_CLOEXEC)
    finally:
        os.close(writer)
    try:
        description = body_description(reader)
        require(read_fd(reader, 8192) == raw, "body_binding")
        yield reader, description
    finally:
        os.close(reader)


class LeaseGuard:
    """Shared latch for all views of the single-threaded service."""
    def __init__(self):
        self.broken = False
        self.pid = os.getpid()

    def on_break(self, signum, frame):
        self.broken = True

    @contextlib.contextmanager
    def installed(self):
        old = signal.signal(signal.SIGIO, self.on_break)
        try:
            yield self
        finally:
            signal.signal(signal.SIGIO, old)

    def check(self, fd):
        require(self.pid == os.getpid() and not self.broken and
                signal.getsignal(signal.SIGIO) == self.on_break and
                fcntl.fcntl(fd, fcntl.F_GETLEASE) == fcntl.F_RDLCK, "view_lease_lost")


@contextlib.contextmanager
def leased_view(root_fd, name, private_bytes, guard):
    require(re.fullmatch("[A-Za-z0-9_-]+", name) and 0 < len(private_bytes) <= 1024, "view_input")
    require(signal.getsignal(signal.SIGIO) == guard.on_break and not guard.broken, "view_lease_lost")
    tmpfs(root_fd)
    s = os.fstat(root_fd)
    require(stat.S_ISDIR(s.st_mode) and s.st_uid == os.geteuid() and
            stat.S_IMODE(s.st_mode) == 0o700, "directory_identity")
    writer = os.open(name, NEW | os.O_WRONLY, 0o600, dir_fd=root_fd)
    created = os.fstat(writer)
    try:
        try:
            write_all(writer, private_bytes)
            os.fchmod(writer, 0o400)
        finally:
            os.close(writer)
        fd = os.open(name, BASE | os.O_RDONLY, dir_fd=root_fd)
        try:
            s = os.fstat(fd)
            require(os.path.samestat(s, created) and s.st_nlink == 1 and
                    stat.S_IMODE(s.st_mode) == 0o400 and s.st_uid == os.geteuid(), "pin_changed")
            # Private equality, no persistent authentication digest.
            require(read_fd(fd, 1024) == private_bytes, "view_input")
            fcntl.fcntl(fd, fcntl.F_SETLEASE, fcntl.F_RDLCK)
            guard.check(fd)
            yield fd
            guard.check(fd)
        finally:
            os.close(fd)
    finally:
        leaf = os.stat(name, dir_fd=root_fd, follow_symlinks=False)
        require(os.path.samestat(leaf, created), "pin_changed")
        os.unlink(name, dir_fd=root_fd)


def bounds(grant, operator_limit):
    n = integer(grant["max_calls"], 1, 2)
    cap = min(integer(operator_limit, 1), integer(grant["max_cost_microusd"], 1))
    h = sum(integer(grant["max_" + axis + "_tokens"], 1, U32) *
            integer(grant[axis + "_microusd_per_token"], 1, U32) for axis in ("input", "output"))
    require(n * h < cap and cap * 1000 <= MAX_I64, "money_bounds")
    return h, n * h, cap


def lock(fd, cmd, byte=0, kind=fcntl.F_WRLCK):
    data = fcntl.fcntl(fd, cmd, FLOCK.pack(kind, os.SEEK_SET, byte, 1, 0))
    return FLOCK.unpack(data)


@contextlib.contextmanager
def campaign_lock(fd):
    lock(fd, fcntl.F_SETLK)
    try:
        yield
    finally:
        lock(fd, fcntl.F_SETLK, kind=fcntl.F_UNLCK)


REGISTRY = {
    "publish": "records", "operands": "pins", "claim": "index acceptance operands_prefix winner",
    "handoff": "index claim_prefix ticket ticket_prefix child_pid child_start nonce",
    "checkpoint": "index claim_prefix ticket_prefix totals closed",
}
BINDING = "index claim_prefix acceptance pd pm terms_sha256 post_sha256 body_description"
TOTAL_FIELDS = ("allocations issued dispatched triples reservations holds attempts decoded admitted journaled "
                "releases fragments posts contacts deliveries decisions known_microusd held_microusd").split()


def pin_schema(pin):
    keys(pin, "path chain")
    literal(pin["path"])
    digest(pin["chain"])


def blob_schema(blob):
    keys(blob, "pin sha256")
    pin_schema(blob["pin"])
    digest(blob["sha256"])


def body_schema(body):
    keys(body, "dev ino len seals")
    for field in ("dev", "ino"):
        integer(body[field], 0, (1 << 64) - 1)
    integer(body["len"], 1, 8192)
    require(integer(body["seals"], 0, (1 << 31) - 1) & SEALS == SEALS, "body_backing")


def registry_schema(row):
    require(type(row) is dict and type(row.get("kind")) is str and row["kind"] in REGISTRY, "record_schema")
    kind = row["kind"]
    keys(row, "kind " + REGISTRY[kind])
    if kind == "publish":
        records = row["records"]
        require(type(records) is list and records, "record_schema")
        for blob in records:
            blob_schema(blob)
    elif kind == "operands":
        p = keys(row["pins"], "index acceptance root db terms post body_description receipt manifest "
                              "session_source session_view ticket_dir profile")
        integer(p["index"], 0, U32)
        digest(p["acceptance"])
        for name in ("root", "db", "session_source", "session_view", "ticket_dir"):
            pin_schema(p[name])
        for name in ("terms", "post", "receipt", "manifest"):
            blob_schema(p[name])
        body_schema(p["body_description"])
        require(p["profile"] == "b3", "record_schema")
    else:
        integer(row["index"], 0, U32)
        for name in ("acceptance", "operands_prefix", "claim_prefix", "ticket_prefix", "nonce"):
            if name in row:
                digest(row[name])
        if kind == "claim":
            w = keys(row["winner"], "pid start boot fd")
            integer(w["pid"], 1)
            integer(w["fd"], 3)
            integer(w["start"], 1)
            require(isinstance(w["boot"], str) and re.fullmatch(
                "[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", w["boot"]), "record_schema")
        elif kind == "handoff":
            integer(row["child_pid"], 1)
            integer(row["child_start"], 1)
            pin_schema(row["ticket"])
        else:
            blob_schema(row["totals"])
            require(type(row["closed"]) is bool, "record_schema")


def binding_schema(binding):
    keys(binding, BINDING)
    integer(binding["index"], 0, U32)
    body_schema(binding["body_description"])
    for k in BINDING.split()[1:-1]:
        digest(binding[k])


def chain(raw, campaign, validate):
    require(len(raw) <= LIMIT and (not raw or raw.endswith(b"\n")) and b"\r" not in raw, "torn_journal")
    h = hashlib.sha256()
    rows = []
    length = 0
    for line in raw.split(b"\n")[:-1]:
        row = keys(decode(line), "schema_version seq previous prefix_len campaign data")
        require(integer(row["schema_version"]) == 1 and integer(row["seq"]) == len(rows) + 1 and
                integer(row["prefix_len"]) == length and row["previous"] == h.hexdigest() and
                row["campaign"] == campaign, "journal_link")
        validate(row["data"])
        h.update(line + b"\n")
        rows.append(row["data"])
        length += len(line) + 1
    return rows, h.hexdigest()


class Journal:
    """Caller owns the serialized slot. A failed durable append poisons the live writer."""
    def __init__(self, fd, parent, campaign, validate):
        self.fd, self.parent, self.campaign, self.validate = fd, parent, campaign, validate
        s = os.fstat(fd)
        require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and stat.S_IMODE(s.st_mode) == 0o600
                and s.st_uid == os.geteuid() and fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_APPEND,
                "file_identity")
        self.failed = False

    def inspect(self):
        raw = read_fd(self.fd, LIMIT)
        rows, tip = chain(raw, self.campaign, self.validate)
        return rows, tip, len(raw)

    def append(self, data, expected):
        require(not self.failed, "journal_uncertain")
        rows, tip, length = self.inspect()
        require(tip == expected, "stale_prefix")
        self.validate(data)
        raw = compact(dict(schema_version=1, seq=len(rows) + 1, previous=tip, prefix_len=length,
                           campaign=self.campaign, data=data)) + b"\n"
        require(length + len(raw) <= LIMIT, "length")
        self.failed = True
        require(os.write(self.fd, raw) == len(raw), "short_write")
        os.fsync(self.fd)
        os.fsync(self.parent)
        rows, new_tip, end = self.inspect()
        require(end == length + len(raw) and rows[-1] == data, "journal_uncertain")
        self.failed = False
        return new_tip


NEXT = {"allocated": "provisioning", "provisioned": "issued", "issued": "dispatch-started"}


def ticket_schema(data):
    outcome = data.get("state") in ("provisioned", "unknown", "refused") if type(data) is dict else False
    keys(data, "binding state" + (" receipt_digest method_calls method_transactions refusal_reason" if outcome else ""))
    binding_schema(data["binding"])
    require(data["state"] in (*NEXT, "provisioning", "dispatch-started", "closed", "unknown", "refused"),
            "ticket_state")
    if outcome:
        integer(data["method_calls"], 0, 1)
        if data["method_transactions"] is not None:
            integer(data["method_transactions"], 0, 1)
        if data["state"] == "provisioned":
            digest(data["receipt_digest"])
            require(data["method_calls"] == data["method_transactions"] == 1 and data["refusal_reason"] is None,
                    "ticket_state")
        else:
            require(data["receipt_digest"] is None and type(data["refusal_reason"]) is str, "ticket_state")


class Ticket:
    """Created only by the live claimant. Never construct a holder from recovered bytes."""
    def __init__(self, journal, binding):
        self.journal, self.binding = journal, binding
        self.tip = journal.append(dict(binding=binding, state="allocated"), sha(b""))
        self.state = "allocated"

    def cas(self, expected, target):
        require(self.state == expected and expected != "closed" and
                (target == "closed" or NEXT.get(expected) == target), "ticket_state")
        self.tip = self.journal.append(dict(binding=self.binding, state=target), self.tip)
        self.state = target

    def child_exit(self):
        rows, tip, _ = self.journal.inspect()
        require(self.state == "provisioning" and len(rows) == 3 and
                rows[-1]["binding"] == self.binding and rows[-1]["state"] in ("provisioned", "unknown", "refused"),
                "ticket_state")
        raw = read_fd(self.journal.fd, LIMIT)
        require(sha(raw[:raw.rfind(b"\n", 0, -1) + 1]) == self.tip, "stale_prefix")
        self.tip, self.state = tip, rows[-1]["state"]


@contextlib.contextmanager
def allocate(registry, tip, pins, pd, ticket_directory, authorize):
    """authorize re-resolves verified history, both baselines and the owner anchor under lock."""
    # Reserve a descriptor number without creating the ticket before durable claim.
    with contextlib.ExitStack() as stack:
        slot = os.open("/dev/null", os.O_RDONLY | os.O_CLOEXEC)
        stack.callback(os.close, slot)
        i = pins["index"]
        with campaign_lock(registry.fd):
            require(registry.inspect()[1] == tip, "stale_prefix")
            authorize(pins, pd, tip)
            op = registry.append(dict(kind="operands", pins=pins), tip)
            winner = dict(pid=os.getpid(), start=start_ticks(os.getpid()), boot=boot_id(), fd=slot)
            claim = registry.append(dict(kind="claim", index=i, acceptance=pins["acceptance"],
                                         operands_prefix=op, winner=winner), op)
            fd = os.open(f"{i}.json", NEW | os.O_RDWR | os.O_APPEND, 0o600, dir_fd=ticket_directory)
            try:
                os.dup2(fd, slot, inheritable=False)
            finally:
                os.close(fd)
            lock(slot, fcntl.F_OFD_SETLK)
            binding = dict(index=i, claim_prefix=claim, acceptance=pins["acceptance"], pd=pd,
                           pm=pins["manifest"]["sha256"], terms_sha256=pins["terms"]["sha256"],
                           post_sha256=pins["post"]["sha256"], body_description=pins["body_description"])
            ticket = Ticket(Journal(slot, ticket_directory, registry.campaign, ticket_schema), binding)
        yield ticket, claim


def start_ticks(pid):
    with open(f"/proc/{pid}/stat", "rb") as f:
        return int(f.read(8192).rsplit(b")", 1)[1].split()[19])


def boot_id():
    with open("/proc/sys/kernel/random/boot_id", encoding="ascii") as f:
        return f.read(64).strip()


def remaining(deadline):
    delta = (deadline - time.monotonic_ns()) / 1e9
    require(delta > 0, "deadline")
    return delta


def peer(sock, pid, start):
    require(sock.family == socket.AF_UNIX and sock.getsockopt(socket.SOL_SOCKET, socket.SO_TYPE)
            == socket.SOCK_SEQPACKET and CRED.unpack(sock.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED,
            CRED.size)) == (pid, os.geteuid(), os.getegid()) and start_ticks(pid) == start, "channel_peer")


def receive(sock, pid, start, deadline, rights=0):
    sock.settimeout(remaining(deadline))
    raw, anc, flags, _ = sock.recvmsg(4096, 256, socket.MSG_CMSG_CLOEXEC)
    fds = []
    creds = []
    try:
        for level, kind, data in anc:
            if level == socket.SOL_SOCKET and kind == socket.SCM_RIGHTS:
                values = array.array("i")
                values.frombytes(data)
                fds.extend(values)
            elif level == socket.SOL_SOCKET and kind == socket.SCM_CREDENTIALS and len(data) == CRED.size:
                creds.append(CRED.unpack(data))
            else:
                raise Refusal("channel_frame")
        require(raw and not flags & (socket.MSG_CTRUNC | socket.MSG_TRUNC) and len(fds) == rights and
                creds == [(pid, os.geteuid(), os.getegid())] and start_ticks(pid) == start, "channel_peer")
        obj = decode(raw)
        require(compact(obj) == raw, "channel_frame")
        remaining(deadline)
        return obj, fds
    except BaseException:
        for fd in fds:
            os.close(fd)
        raise


def send(sock, obj, deadline, fd=None):
    raw = compact(obj)
    require(len(raw) <= 4096, "channel_frame")
    sock.settimeout(remaining(deadline))
    anc = [] if fd is None else [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [fd]))]
    require(sock.sendmsg([raw], anc, socket.MSG_NOSIGNAL) == len(raw), "channel_frame")


def g1_handshake(sock, offer, attest_and_consume):
    """One invocation per designated child. attest_and_consume fsyncs before returning."""
    require(list(offer) == FRAME and offer["version"] == 1 and offer["kind"] == "offer" and
            offer["challenge"] == offer["proof"] == "" and offer["ticket_fd"] == TICKET_FD,
            "channel_frame")
    deadline = offer["deadline_ns"]
    require(remaining(deadline) <= 2, "deadline")
    pid, start = offer["child_pid"], offer["child_start"]
    peer(sock, pid, start)
    send(sock, offer, deadline)
    reply, _ = receive(sock, pid, start, deadline)
    challenge = digest(reply.get("challenge"))
    expected = dict(offer, kind="response", challenge=challenge)
    require(compact(reply) == compact(expected), "channel_frame")
    proof = digest(attest_and_consume(reply))
    require(proof != "0" * 64, "reader_required")
    send(sock, dict(expected, kind="release", proof=proof), deadline)


def install_exec_slots(mapping):
    """Only in the single-threaded designated child just before exec."""
    copies = {dst: fcntl.fcntl(src, fcntl.F_DUPFD_CLOEXEC, 10) for dst, src in mapping.items()}
    for dst, src in copies.items():
        os.dup2(src, dst, inheritable=True)
    for name in os.listdir("/proc/self/fd"):
        fd = int(name)
        if fd > 2 and fd not in copies:
            try:
                os.close(fd)
            except OSError as exc:
                if exc.errno != 9:
                    raise


def exec_g1(argv, ticket, channel, body, executable):
    # execveat/AT_EMPTY_PATH via fexecve on this build pins the actual ELF.
    image = fcntl.fcntl(executable, fcntl.F_DUPFD_CLOEXEC, 10)
    # Keep the verified image until exec, but never in the new image.
    install_exec_slots({3: ticket, 4: channel, 5: body, image: image})
    os.set_inheritable(image, False)
    os.execve(image, argv, {})


DBA = "--db $DB --installation-id $I --database-id $D_ID".split()
OA = "--session-file $OWNER_VIEW".split()
SA = "--service-file $SERVICE_VIEW --connector $CONNECTOR --repository-id $REPO_ID --api-origin $SOURCE_ORIGIN".split()
HS = "--session-file $HS_VIEW --order $O".split()
TEMPLATES = {
    "bootstrap": ["$F", "product-bootstrap", *DBA, "--manifest", "$BOOTSTRAP"],
    "login": ["$F", "product-login", *DBA, "--session-file", "$OWNER_SOURCE"],
    "scope": ["$F", "product-scope", *DBA, *OA, "--action", "sources"],
    "configure": ["$F", "product-service", *DBA, *OA, *(
        "--action configure --service-id $SID --expected-revision 0 --request-key $K_CONFIG "
        "--source-instance $S --lease-until $LEASE --actions intake_read,admit_delivery,ack_delivery,drive_review").split()],
    "credential": ["$F", "product-service", *DBA, *OA, *(
        "--action issue --service-id $SID --expected-revision 1 --request-key $K_SERVICE "
        "--expires-at $SERVICE_EXPIRY --credential-file $SERVICE_SOURCE").split()],
    "query": ["$F", "product-service", *DBA, *OA, *"--action query --service-id $SID --request-key $K_QUERY".split()],
    "intake": ["$F", "product-intake", *DBA, *SA, *(
        "--order $O --issue-id $ISSUE --issue-snapshot $SNAPSHOT --observed-updated-at $OBSERVED").split()],
    "approve-pack": ["$F", "product-pack", *DBA, *OA, *(
        "--action approve --source-instance $S --digest $PACK --expected-revision 0 --request-key $K_PACK").split()],
    "select-pack": ["$F", "product-pack", *DBA, *OA, *(
        "--action select --source-instance $S --digest $PACK --expected-revision 0 --request-key $K_SELECT "
        "--order $O --lifecycle $LIFE").split()],
    "task": ["$F", "product-task", *DBA, *OA, *(
        "--order $O --lifecycle $LIFE --admission-hash $ADMISSION --task-sha256 $TASK_SHA --request-key $K_TASK").split()],
    "provision": "$PROVISION --root $R --db $DB --session-file $OWNER_VIEW --record $TERMS".split(),
    "serve": "$F serve --product --db $DB --bind $BIND".split(),
    "broker": [PYTHON, "-I", "deploy/broker.py", "$CONFIG"],
    "status": ["$F", "product-producer", *DBA, *SA, *"--action status --order $O --request-key $J".split()],
    "result": ["$F", "product-result", *DBA, *HS, *"--result-id $RID --intent $INTENT".split()],
    "grant": ["$F", "product-grant", *DBA, *HS, "--token-file", "$TOKEN_SOURCE"],
    "approve": ["$F", "product-approve", *DBA, *HS, *(
        "--grant-id $DECISION_GRANT_ID --grant-file $TOKEN_VIEW --expected-source-revision $REV "
        "--expected-attempt $ATT --run-id $RUN_ID --generation $GEN --artifact-digest $RESULT_COMMIT "
        "--tuple-digest $TUPLE --intent $INTENT --idempotency-key $K_HUMAN --receipt-out $RECEIPT").split()],
}


def render(step, operands):
    require(step in TEMPLATES, "action")
    argv = []
    for item in TEMPLATES[step]:
        if item.startswith("$"):
            value = operands.get(item[1:])
            require(type(value) in (int, str) and str(value) and "\0" not in str(value), "operand")
            item = str(value)
        argv.append(item)
    return argv


def run_private(step, operands, *, env, stdin, stdout, deadline, admission):
    require(step not in ("broker", "serve", "provision"), "action")
    argv = render(step, operands)
    # Admission owns the stop and pins the executable through actual exec.
    admission(step, argv)
    return subprocess.run(argv, env=env, stdin=stdin, stdout=stdout, stderr=subprocess.DEVNULL,
                          shell=False, close_fds=True, timeout=remaining(deadline), check=True).returncode


COST = "call_count delivered_count known_microusd held_microusd uncertain_calls"


def cost_display(row):
    keys(row, COST)
    return compact({k: integer(row[k]) for k in COST.split()})


def endpoint(bind):
    require(type(bind) is str and re.fullmatch(r"127[.]0[.]0[.]1:[1-9][0-9]{0,4}", bind), "bind")
    port = int(bind.split(":")[1])
    require(0 < port < 65536 and port != 17723, "bind")
    return "127.0.0.1", port


def get_target(which, p):
    if which == "GET-E":
        return "/b3/orders/{}/runs/{}/evaluation".format(*(quote(p[k], safe="") for k in ("O", "J")))
    require(which == "GET-R", "action")
    query = [("query_id", "run_outcomes_cost_v1")]
    query.extend((name, p[k]) for name, k in zip(
        ("source_instance_id", "repository_key", "from", "to", "pack_digest"), ("S", "RK", "FROM", "TO", "PACK")))
    return "/b3/retrospective?" + urlencode(query, quote_via=quote)


def header_block(bind, target, bearer=None, service=None, length=None):
    endpoint(bind)
    post = length is not None
    if post:
        integer(length, 1, 8192)
        require(target == "/api/product/execution" and bearer and service, "http_header")
    else:
        require(service is None and target.startswith("/b3/"), "http_header")
    fields = [("Host", bind), ("Connection", "close")]
    if bearer is not None:
        fields.append(("Authorization", "Bearer " + bearer))
    if service is not None:
        fields.append(("X-Foundry-Service", service))
    if post:
        fields.extend([("Content-Type", "application/json"), ("Content-Length", str(length))])
    require(re.fullmatch("[!-~]+", target) and all(re.fullmatch("[ -~]{1,1100}", v) for _, v in fields),
            "http_header")
    lines = [("POST" if post else "GET") + " " + target + " HTTP/1.1"]
    lines.extend(k + ": " + v for k, v in fields)
    return ("\r\n".join(lines) + "\r\n\r\n").encode("ascii")


def local_request(bind, target, bearer, deadline, *, body=None, service=None):
    """Private client in its own supervised process. Caller owns the dispatch gate."""
    address = endpoint(bind)
    length = None
    if body is not None:
        fd, pin, expected = body
        require(fd == BODY_FD and body_description(fd) == pin and sha(read_fd(fd, 8192)) == expected,
                "body_binding")
        length = pin["len"]
    header = header_block(bind, target, bearer, service, length)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(remaining(deadline))
        sock.connect(address)
        sock.settimeout(remaining(deadline))
        sock.sendall(header)
        if body is not None:
            offset = 0
            while offset < length:
                remaining(deadline)
                # A nonblocking socket can yield EAGAIN. Abort without replay.
                count = os.sendfile(sock.fileno(), fd, offset, length - offset)
                require(0 < count <= length - offset, "partial_send")
                offset += count
        sock.settimeout(remaining(deadline))
        with http.client.HTTPResponse(sock) as response:
            response.begin()
            size = response.length
            raw = response.read((1 << 20) + 1)
            require(len(raw) <= 1 << 20 and (size is None or len(raw) == size), "http_response")
            remaining(deadline)
            if body is not None:
                return {"status": response.status, "bytes": len(raw)}
            return response.status, response.getheader("Cache-Control"), raw


def totals_schema(row):
    keys(row, "index phase stimulus_nonce registry_prefix ticket_prefix allocation cumulative")
    integer(row["index"], 0, U32)
    require(row["phase"] in ("before", "after"), "record_schema")
    for field in ("stimulus_nonce", "registry_prefix", "ticket_prefix"):
        digest(row[field])
    for field in ("allocation", "cumulative"):
        keys(row[field], " ".join(TOTAL_FIELDS))
        for number in row[field].values():
            if number is not None:
                integer(number)


def observer_argv(manifest, index, action, row, stimulus):
    literal(manifest)
    require(type(index) is str and re.fullmatch("0|[1-9][0-9]{0,9}", index)
            and int(index) <= U32, "index")
    require(action in ("arm", "before", "after", "verify") and
            re.fullmatch(r"LV(?:0[1-9]|1[0-3])|DQ0[1-8]", row) and
            re.fullmatch("[a-z][a-z0-9.-]{0,79}", stimulus), "action")
    return [PYTHON, "-I", "scripts/b4/observe.py", manifest, index, action, row, stimulus]


def fixture_key_parser(raw):
    # Legacy fixture campaigns bind this one exact marker.
    require(raw == b"SYNTHETIC-B4-NONFORWARDING\n", "key_format")
    return "SYNTHETIC-B4-NONFORWARDING"


@contextlib.contextmanager
def key_store_open(path, expected=None):
    with opened(path, expected=expected, modes=(0o600,)) as (fd, _):
        st = os.fstat(fd)
        require(stat.S_IMODE(st.st_mode) == 0o600, "file_identity")
        require(1 <= st.st_size <= 4096, "key_format")
        raw = read_fd(fd, 4096, reason="key_format")
        require(len(raw) == st.st_size, "key_format")
        yield raw, st


KEY_NAME = r"[A-Z][A-Z0-9_]{0,63}"
KEY_VALUE = rb"[!-~]{1,1024}"


def parse_env_member(raw, member):
    require(isinstance(member, str) and re.fullmatch(KEY_NAME, member), "key_format")
    selected = None
    for line in raw.removesuffix(b"\n").split(b"\n"):
        name, sep, value = line.partition(b"=")
        require(sep and re.fullmatch(KEY_NAME.encode("ascii"), name) and
                re.fullmatch(KEY_VALUE, value) and b"'" not in value and b'"' not in value,
                "key_format")
        require(name == member.encode("ascii"), "unknown_field")
        require(selected is None, "duplicate_field")
        selected = value
    return selected.decode("ascii")


def parse_raw_value(raw):
    value = raw.removesuffix(b"\n")
    require(re.fullmatch(KEY_VALUE, value), "key_format")
    return value.decode("ascii")


def key_store_parser(format, member=None):
    if format == "env":
        require(isinstance(member, str) and re.fullmatch(KEY_NAME, member), "key_format")
        return lambda raw: parse_env_member(raw, member)
    require(format == "raw" and member is None, "key_format")
    return parse_raw_value


def check_key_store(path, format, member=None):
    require(not tracing_active(), "tracing_detected")
    with key_store_open(path) as (raw, st):
        key_store_parser(format, member)(raw)
        return dict(schema_version=1, status="ok", path=path, format=format, member=member,
                    bytes=len(raw), mode="0600", uid=st.st_uid)


def concealed_input(fd, limit=1024):
    require(os.isatty(fd), "owner_terminal_required")
    try:
        original = termios.tcgetattr(fd)
        private = original.copy()
        private[6] = original[6].copy()
        tty.cfmakeraw(private)
        private[0] |= original[0] & termios.ICRNL  # Preserve the terminal's Enter-to-LF mapping.
        echo = termios.ECHO | termios.ECHOE | termios.ECHOK | termios.ECHONL
        private[3] &= ~echo
        eof = False
        try:
            termios.tcsetattr(fd, termios.TCSANOW, private)
            require(not termios.tcgetattr(fd)[3] & echo, "owner_terminal_required")
            line = bytearray()
            while len(line) <= limit:
                byte = os.read(fd, 1)
                if byte == b"\n":
                    require(line and re.fullmatch(rb"[!-~]+", line), "key_format")
                    return line.decode("ascii")
                if not byte:
                    eof = True
                    raise Refusal("key_format")
                line.extend(byte)
            raise Refusal("key_format")
        finally:
            try:
                termios.tcsetattr(fd, termios.TCSANOW, original)
            except termios.error as exc:
                # A hung-up PTY returns EOF, then rejects all termios ioctls.
                if not eof or exc.args[0] != errno.EIO:
                    raise
    except termios.error:
        raise Refusal("owner_terminal_required") from None


def broker_child_environment(value):
    return {"PATH": "/usr/bin:/bin", "FOUNDRY_PROVIDER_KEY": value}


def tracing_active():
    names = ("PYTHONINSPECT", "PYTHONVERBOSE", "PYTHONSTARTUP", "PYTHONPATH",
             "PYTHONBREAKPOINT", "PYTHONHOME", "PYTHONTRACE")
    return bool(sys.gettrace() is not None or sys.getprofile() is not None or
                sys.flags.verbose or sys.flags.inspect or any(name in os.environ for name in names))


def require_reader():
    # Integration seam. Stage 1c must supply a live independently authenticated
    # session here. No ambient variable, file-presence check or CLI flag arms it.
    raise Refusal("reader_required")


CONTROL = "schema_version action campaign pd pm index root nonce stimulus_nonce operands"
CONTEXT = "schema_version campaign pd pm index root nonce stimulus_nonce socket service_pid service_start"


def control_schema(msg):
    keys(msg, CONTROL)
    require(integer(msg["schema_version"]) == 1 and msg["action"] in (*ACTIONS, *CONTROL_VERBS),
            "action")
    for name in ("pm", "nonce", "stimulus_nonce"):
        digest(msg[name])
    if msg["pd"] is None:
        require(msg["action"] in ("prepare-store", "admit-local"), "packet_required")
    else:
        digest(msg["pd"])
    require(type(msg["campaign"]) is str and re.fullmatch("[A-Za-z0-9._-]{1,128}", msg["campaign"]),
            "record_schema")
    integer(msg["index"], 0, U32)
    literal(msg["root"])
    require(isinstance(msg["operands"], list) and len(msg["operands"]) <= 32, "operand")
    for item in msg["operands"]:
        digest(item)


CONTROL_VERBS = ("prepare-store", "admit-local", "execute-once", "reopen-accounting",
                 "read-evaluation", "read-retrospective", "human-decision", "replay-readonly")


def thin_client(action, pd):
    # fd 6 is a sealed, NONSECRET context installed by the bound selector.
    try:
        body_description(6)
    except (OSError, Refusal):
        raise Refusal("bound_context_required") from None
    ctx = keys(decode(read_fd(6, 4096)), CONTEXT)
    require(ctx["pd"] == pd, "packet_binding")
    msg = {k: v for k, v in ctx.items() if k not in ("socket", "service_pid", "service_start")}
    msg.update(action=action, operands=[])
    control_schema(msg)
    path = literal(ctx["socket"])
    pid = integer(ctx["service_pid"], 1)
    start = integer(ctx["service_start"], 1)
    deadline = time.monotonic_ns() + 2_000_000_000
    with opened(os.path.dirname(path), directory=True) as (directory, _):
        leaf = os.path.basename(path)
        s = os.stat(leaf, dir_fd=directory, follow_symlinks=False)
        require(stat.S_ISSOCK(s.st_mode) and s.st_uid == os.geteuid() and
                stat.S_IMODE(s.st_mode) == 0o600, "channel_peer")
        with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            sock.settimeout(remaining(deadline))
            sock.connect(f"/proc/self/fd/{directory}/{leaf}")
            peer(sock, pid, start)
            send(sock, msg, deadline)
            reply, _ = receive(sock, pid, start, deadline)
    return checked_reply(reply, msg)


def checked_reply(reply, msg):
    keys(reply, "schema_version action stimulus_nonce status reason proof")
    require(integer(reply["schema_version"]) == 1 and reply["action"] == msg["action"] and
            reply["stimulus_nonce"] == msg["stimulus_nonce"], "channel_frame")
    if reply["status"] == "refused":
        require(reply["reason"] in GATES and reply["proof"] is None, "channel_frame")
        raise Refusal(reply["reason"])
    require(reply["status"] == "ok" and reply["reason"] is None, "channel_frame")
    digest(reply["proof"])
    return reply


GATES = {"reader_required", "owner_acceptance_required", "owner_decision_required", "replay_proof_required",
         "provider_directory_required", "reader_coverage_required", "bound_context_required",
         "accounting_witness_required", "preflight_required", "packet_binding", "deadline", "inspection_only"}


def service_request(sock, context, selector, consume, dispatch):
    """Handle exactly one request from a designated post-birth selector. No credentials on this socket."""
    pid, start = selector
    deadline = time.monotonic_ns() + 2_000_000_000
    peer(sock, pid, start)
    req, _ = receive(sock, pid, start, deadline)
    control_schema(req)
    require(all(req[k] == v for k, v in context.items()), "packet_binding")
    reply = {k: req[k] for k in ("schema_version", "action", "stimulus_nonce")}
    try:
        consume(req)  # lookup and consume independently issued one-use verb/nonce and ordered operand vector
        proof = digest(dispatch(req))
        reply.update(status="ok", reason=None, proof=proof)
    except Refusal as exc:
        require(str(exc) in GATES, "channel_frame")
        reply.update(status="refused", reason=str(exc), proof=None)
    send(sock, reply, deadline)


TERMS = "installation_id database_id order_id lifecycle operator_ceiling_microusd max_attempts"
GRANT = ("grant_id provider model origin disclosure expires_at max_calls max_cost_microusd "
         "max_input_tokens max_output_tokens input_microusd_per_token output_microusd_per_token")
ENTRY = ("index eligible terms grant request_key root db session_file terms_file "
         "terms_sha256 post_sha256 receipt_sha256")


def accepted_entry(e):
    keys(e, ENTRY)
    integer(e["index"], 0, U32)
    require(type(e["eligible"]) is bool, "record_schema")
    t, g = keys(e["terms"], TERMS), keys(e["grant"], GRANT)
    integer(t["max_attempts"], 1, 1)
    integer(t["lifecycle"], 1)
    bounds(g, t["operator_ceiling_microusd"])
    for k in ("root", "db", "session_file", "terms_file"):
        literal(e[k])
    require(e["db"] == e["root"] + "/product.sqlite", "operand")
    for k in ("terms_sha256", "post_sha256", "receipt_sha256"):
        digest(e[k])
    for value in (t["order_id"], g["provider"], g["model"], g["grant_id"]):
        require(type(value) is str and re.fullmatch("[A-Za-z0-9._-]{1,128}", value), "operand")
    require(g["provider"] != "none" and g["disclosure"] == "admitted-task-checkout-and-tool-results"
            and re.fullmatch(r"https://[a-z0-9.-]+", g["origin"]) and all(
                re.fullmatch("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                for label in g["origin"][8:].split(".")), "operand")
    for value in (e["request_key"], t["installation_id"], t["database_id"], g["expires_at"]):
        require(type(value) is str and value, "operand")


def compare_operands(entry, receipt, terms_raw, post_raw, config, approved_config, api_origin, image):
    """Use only after original task receipt, grant expiry and owner exhibit were authenticated."""
    accepted_entry(entry)
    require(sha(terms_raw) == entry["terms_sha256"] and sha(post_raw) == entry["post_sha256"] and
            len(post_raw) <= 8192 and sha(receipt) == entry["receipt_sha256"], "body_binding")
    r = decode(receipt)
    t, g = entry["terms"], entry["grant"]
    for k, dest in (("installation", "installation_id"), ("database", "database_id"),
                    ("order_id", "order_id"), ("lifecycle", "lifecycle")):
        require(compact(r[k]) == compact(t[dest]), "operand")
    post = dict(order=r["order_id"], lifecycle=r["lifecycle"], admission_hash=r["admission_hash"],
                request_key=entry["request_key"], connector=r["connector"], repository_id=r["repository"],
                api_origin=api_origin, operation=dict(action="produce", task_sha256=r["task_sha256"],
                                                     image=image, grant=g))
    # Type-sensitive JSON comparison. The stored-byte SHA above is a distinct check.
    same = lambda a, b: json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    require(same(decode(terms_raw), t) and same(decode(post_raw), post), "operand")
    keys(config, "policy path audit_db token_counter" + (" disable_thinking" if "disable_thinking" in config else ""))
    require(same(config, approved_config) and same(config["policy"], g) and
            type(config.get("disable_thinking", False)) is bool and
            re.fullmatch(r"/(?!/)[A-Za-z0-9/._~-]+", config["path"]), "operand")
    literal(config["token_counter"])
    literal(config["audit_db"])


class Authority:
    """Replay a verified publication stream inside each locked admission. Fresh instance per replay."""
    def __init__(self):
        self.known, self.pending, self.used = set(), set(), set()
        self.head, self.mapping, self.pd = "GENESIS", None, None
        self.count = 0

    def publish(self, records):
        # records: exact acceptance digest, exact PD, authenticated complete mapping
        candidates = []
        require(records, "record_schema")
        for accept, pd, m in records:
            digest(accept)
            digest(pd)
            keys(m, "predecessor pm max_orders entries resolves")
            digest(m["pm"])
            integer(m["max_orders"], 1, U32)
            prev = m["predecessor"]
            require(accept not in self.known and
                    ((prev == "GENESIS" and not self.known and len(records) == 1) or prev in self.known),
                    "acceptance_history")
            require(type(m["entries"]) is list and m["entries"] and type(m["resolves"]) is list, "record_schema")
            for e in m["entries"]:
                accepted_entry(e)
            indices = {e["index"] for e in m["entries"]}
            require(len(indices) == len(m["entries"]), "acceptance_history")
            for h in m["resolves"]:
                digest(h)
            self.known.add(accept)
            if prev == self.head:
                if self.mapping:
                    require(m["pm"] == self.mapping["pm"] and
                            all(e["index"] in indices for e in self.mapping["entries"]), "acceptance_history")
                candidates.append((accept, pd, m))
        if len(candidates) == 1:
            a, pd, m = candidates[0]
            if set(m["resolves"]) == self.pending and len(m["resolves"]) == len(self.pending):
                self.head, self.mapping, self.pd = a, m, pd
                self.pending.clear()
                return
            require(not m["resolves"], "acceptance_history")
        self.pending.update(a for a, _, _ in candidates)

    def selected(self, index, accept, pd):
        require(self.mapping and not self.pending and self.head == accept and self.pd == pd, "acceptance_history")
        for e in self.mapping["entries"]:
            if e["index"] == index and e["eligible"]:
                return e
        raise Refusal("withdrawn")

    def claim(self, index, accept, pd):
        e = self.selected(index, accept, pd)
        vals = enumerate((index, e["root"], e["terms"]["order_id"], e["terms"]["installation_id"],
                          e["terms"]["database_id"], e["grant"]["grant_id"], e["request_key"]))
        ids = set(vals)
        require(not ids & self.used and self.count < self.mapping["max_orders"], "consumed")
        self.used.update(ids)
        self.count += 1


def private_listener(path):
    """Under an already pinned 0700 directory. Never replace an existing socket."""
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
        sock.bind(path)
        os.chmod(path, 0o600)
        sock.listen(1)
        return sock
    except BaseException:
        sock.close()
        raise


def provision_child(argv, image, ticket, body, path, registry, registry_pin, claim_tip,
                    ticket_pin, deadline, witness):
    """Caller is single-threaded and already traced, under its serialized holder gate."""
    witness.before_birth()
    with campaign_lock(registry.fd), private_listener(path) as listener:
        try:
            witness.resolve_for_method(ticket.binding, claim_tip)
            ticket.cas("allocated", "provisioning")
            nonce = secrets.token_hex(32)
            pid = os.fork()
            if not pid:
                try:
                    listener.close()
                    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as endpoint_sock:
                        endpoint_sock.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
                        endpoint_sock.connect(path)
                        exec_g1(argv, ticket.journal.fd, endpoint_sock.fileno(), body, image)
                finally:
                    os._exit(125)
            # wait_owned also retains the birth handle and bounds reap on any exception.
            with witness.wait_owned(pid, deadline) as child:
                start = start_ticks(pid)
                listener.settimeout(remaining(deadline))
                sock, _ = listener.accept()
                with sock:
                    peer(sock, pid, start)
                    index = ticket.binding["index"]
                    tip = registry.append(dict(kind="handoff", index=index, claim_prefix=claim_tip,
                                               ticket=ticket_pin, ticket_prefix=ticket.tip, child_pid=pid,
                                               child_start=start, nonce=nonce), claim_tip)
                    s = os.fstat(ticket.journal.fd)
                    offer = dict(version=1, kind="offer", campaign=registry.campaign, index=index,
                                 winner_pid=os.getpid(), winner_start=start_ticks(os.getpid()), boot=boot_id(),
                                 child_pid=pid, child_start=start, winner_fd=ticket.journal.fd, ticket_fd=3,
                                 ticket_dev=s.st_dev, ticket_ino=s.st_ino, registry_chain=registry_pin["chain"],
                                 registry_prefix=tip, ticket_prefix=ticket.tip, nonce=nonce, challenge="", proof="",
                                 deadline_ns=min(deadline, time.monotonic_ns() + 2_000_000_000))
                    g1_handshake(sock, offer, witness.consume_method_ack)
                    child.wait_for_durable_exit()
                    ticket.child_exit()
                    require(ticket.state == "provisioned", "method_outcome")
                    return tip
        finally:
            os.unlink(path)


def dispatch_once(registry, ticket, body, proof, handoff):
    """proof and handoff operate on this stopped client's single birth/connection."""
    with campaign_lock(registry.fd):
        proof.resolve_for_dispatch(ticket.binding, ticket.tip)
        require(body_description(body) == ticket.binding["body_description"] and
                sha(read_fd(body, 8192)) == ticket.binding["post_sha256"], "body_binding")
        ticket.cas("issued", "dispatch-started")
        proof.checkpoint_dispatch(ticket)
        # Returns after last send release, or consumes the right on failure.
        return handoff(body)


def gate(action, *, reader=False, coverage=False, owner=False, decision=False,
         replay=False, directory=False, preflight=False, accounting=False):
    require(reader, "reader_required")
    require(coverage, "reader_coverage_required")
    if action in ("arm", "issue", "execute-once"):
        require(owner, "owner_acceptance_required")
        require(preflight, "preflight_required")
        require(directory, "provider_directory_required")
    if action in ("human-decision", "replay-approval"):
        require(decision, "owner_decision_required")
    if action == "replay-approval":
        require(replay, "replay_proof_required")
    if action in ("export-accounting", "verify-offline"):
        require(accounting, "accounting_witness_required")


def scoped_accounting(path, pin, grant, run):
    """Fresh read transaction on the admitted audit inode. The authority chooses both keys."""
    import sqlite3

    with opened(path, expected=pin) as (fd, _):
        # Open the canonical pathname so SQLite resolves its legitimate journal/sidecars.
        uri = "file:" + quote(path, safe="/") + "?mode=ro"
        with contextlib.closing(sqlite3.connect(uri, uri=True, timeout=0)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            rows = db.execute(
                "SELECT grant_id,run,request_id,attempt,possible_dispatch,contacted,http_status,actual_microusd "
                "FROM contacts WHERE grant_id=? AND run=? ORDER BY request_id,attempt", (grant, run)).fetchall()
            db.rollback()
        with opened(path, expected=pin) as (again, _):
            require(os.path.samestat(os.fstat(fd), os.fstat(again)), "pin_changed")
        result = []
        for g, j, request, attempt, possible, contact, status, actual in rows:
            require(g == grant and j == run and re.fullmatch("px-[a-f0-9]{16}", request) and
                    re.fullmatch("[a-f0-9]{32}", attempt), "accounting_witness_required")
            integer(possible, 1, 1)
            if contact is not None:
                integer(contact, 0, 1)
            if status is not None:
                # A malformed/raw broker status requires separate private reconciliation.
                integer(status, 100, 999)
            if actual is not None:
                integer(actual)
            result.append(dict(grant_id=g, run=j, request_id=request, attempt=attempt, possible_dispatch=possible,
                               contacted=contact, http_status=status, actual_microusd=actual))
        return result


class PrivateInputs:
    """Pins are from the private bound context. A lane request supplies no private reference."""
    def __init__(self, references, view_root, guard):
        self.references, self.view_root, self.guard = references, view_root, guard

    def value(self, name):
        pin = self.references[name]
        with opened(pin["path"], expected=pin) as (fd, _):
            require(stat.S_IMODE(os.fstat(fd).st_mode) == 0o600, "file_identity")
            return read_fd(fd, 1024)

    @contextlib.contextmanager
    def view(self, name, leaf):
        pin = self.view_root
        with opened(pin["path"], directory=True, expected=pin) as (directory, _):
            with leased_view(directory, leaf, self.value(name), self.guard) as fd:
                path = pin["path"] + "/" + leaf
                with opened(path, metadata=True) as (meta, view_pin):
                    require(os.path.samestat(os.fstat(meta), os.fstat(fd)), "pin_changed")
                    yield path, view_pin, fd

    def header(self, name):
        raw = self.value(name).rstrip(b"\r\n")
        require(re.fullmatch(rb"[!-~]{1,1024}", raw), "http_header")
        return raw.decode("ascii")


def private_cli(step, p, inputs, owner_view, stdin, stdout, env, deadline, admission):
    with contextlib.ExitStack() as stack:
        resolved = dict(p)
        for token, source in (("$SERVICE_VIEW", "service"), ("$HS_VIEW", "human"), ("$TOKEN_VIEW", "decision")):
            if token in TEMPLATES[step]:
                path, _, fd = stack.enter_context(inputs.view(source, secrets.token_hex(16)))
                inputs.guard.check(fd)
                resolved[token[1:]] = path
        if "$OWNER_VIEW" in TEMPLATES[step]:
            path, _, fd = owner_view
            inputs.guard.check(fd)
            resolved["OWNER_VIEW"] = path
        return run_private(step, resolved, env=env, stdin=stdin, stdout=stdout, deadline=deadline,
                           admission=admission)


def display_decision(terminal, result_commit, tuple_digest, patch, snapshot, intent):
    require(os.isatty(terminal) and re.fullmatch("[0-9a-f]{40}", result_commit), "owner_decision_required")
    digest(tuple_digest)
    cost = cost_display(snapshot)
    intent_bytes = intent.encode("utf-8")
    require(intent_bytes and b"\0" not in intent_bytes, "operand")
    for value in (result_commit.encode(), tuple_digest.encode(), patch, cost, intent_bytes):
        write_all(terminal, value + b"\n")
    return sha(cost), sha(intent_bytes)


def observe(bound, action, row, verb, deadline):
    argv = observer_argv(bound["manifest"], str(bound["index"]), action, row, verb)
    # One nonsecret response. Bound output by reading a single maximum-sized packet plus one byte.
    with subprocess.Popen(argv, env={"PATH": "/usr/bin:/bin"}, close_fds=True, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        import selectors
        raw = bytearray()
        try:
            with selectors.DefaultSelector() as poll:
                poll.register(proc.stdout, selectors.EVENT_READ)
                while poll.select(remaining(deadline)):
                    part = os.read(proc.stdout.fileno(), 4097 - len(raw))
                    if not part:
                        break
                    raw.extend(part)
                    require(len(raw) <= 4096, "channel_frame")
                else:
                    raise Refusal("deadline")
            require(proc.wait(timeout=remaining(deadline)) == 0, "reader_required")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    msg = keys(decode(bytes(raw)), "schema_version action id stimulus pm index stimulus_nonce seq proof")
    require(integer(msg["schema_version"]) == 1 and msg["action"] == action and msg["id"] == row and
            msg["stimulus"] == verb and msg["pm"] == bound["pm"] and integer(msg["index"]) == bound["index"]
            and msg["stimulus_nonce"] == bound["stimulus_nonce"], "channel_frame")
    integer(msg["seq"], 1)
    return digest(msg["proof"])


def read_blob(blob):
    blob_schema(blob)
    with opened(blob["pin"]["path"], expected=blob["pin"]) as (fd, _):
        raw = read_fd(fd, 1 << 20)
        require(sha(raw) == blob["sha256"], "pin_changed")
        return raw


def read_acceptance(blob, registry_pin, campaign, confirm_original):
    doc = keys(decode(read_blob(blob)), "schema_version campaign mapping proposal actor owner_account "
                                        "channel message_id utc registry_chain")
    directory, filename = os.path.split(blob["pin"]["path"])
    w3 = os.path.dirname(registry_pin["path"])
    require(filename == "acceptance.json" and (directory == w3 or os.path.dirname(directory) == w3 + "/revisions")
            and doc["proposal"]["pin"]["path"] == directory + "/proposal.json", "packet_binding")
    proposal = keys(decode(read_blob(doc["proposal"])), "schema_version campaign mapping actor owner_account "
                                                        "lv02_seal_sha256 certificate_sha256 owner_terms_and_annex")
    require(integer(doc["schema_version"]) == integer(proposal["schema_version"]) == 1 and
            doc["registry_chain"] == registry_pin["chain"] and doc["campaign"] == proposal["campaign"] == campaign
            and doc["actor"] == proposal["actor"] and doc["owner_account"] == proposal["owner_account"] and
            json.dumps(doc["mapping"], sort_keys=True) == json.dumps(proposal["mapping"], sort_keys=True) and
            (doc["mapping"]["predecessor"] == "GENESIS") == (directory == w3), "packet_binding")
    digest(proposal["lv02_seal_sha256"])
    require(type(proposal["certificate_sha256"]) is list and proposal["certificate_sha256"] and
            type(proposal["owner_terms_and_annex"]) is str and proposal["owner_terms_and_annex"].strip(),
            "preflight_required")
    for value in proposal["certificate_sha256"]:
        digest(value)
    confirm_original(doc, proposal, blob["sha256"])  # independently authenticated owner-channel receipt
    return blob["sha256"], doc["proposal"]["sha256"], doc["mapping"]


def resolve_registry(journal, registry_pin, confirm_original, inspect_checkpoint):
    rows, expected, _ = journal.inspect()
    authority = Authority()
    active = prepared = None
    # Recompute every prefix over the exact bytes, including G1's serialization.
    h = hashlib.sha256()
    for line, row in zip(read_fd(journal.fd, LIMIT).split(b"\n")[:-1], rows, strict=True):
        h.update(line + b"\n")
        tip = h.hexdigest()
        kind = row["kind"]
        if kind == "publish":
            records = [read_acceptance(b, registry_pin, journal.campaign, confirm_original) for b in row["records"]]
            authority.publish(records)
        elif kind == "operands":
            p = row["pins"]
            e = authority.selected(p["index"], p["acceptance"], authority.pd)
            require(active is None and p["manifest"]["sha256"] == authority.mapping["pm"] and
                    p["root"]["path"] == e["root"] and p["db"]["path"] == e["db"] and
                    p["terms"]["pin"]["path"] == e["terms_file"] and p["session_view"]["path"] == e["session_file"]
                    and p["post"]["pin"]["path"] == e["root"] + "/produce.json" and
                    p["ticket_dir"]["path"] == os.path.dirname(registry_pin["path"]) + "/tickets" and
                    all(p[k]["sha256"] == e[k + "_sha256"] for k in ("terms", "receipt", "post")), "operand")
            prepared = (p["index"], p["acceptance"], tip)
        elif kind == "claim":
            require(active is None and prepared == (row["index"], row["acceptance"], row["operands_prefix"]),
                    "consumed")
            authority.claim(row["index"], row["acceptance"], authority.pd)
            active, prepared = (row["index"], tip), None
        else:
            require(active == (row["index"], row["claim_prefix"]), "journal_uncertain")
            if kind == "checkpoint":
                inspect_checkpoint(row, read_blob(row["totals"]))
                if row["closed"]:
                    active = None
    require(h.hexdigest() == expected, "stale_prefix")
    return authority, active, expected


def group_cli(steps, job, leases):
    """The owner-terminal context supplies private FDs. Reader observes only public proof IDs."""
    for step in steps:
        with job.private_step(step, leases) as p:
            private_cli(step, p.operands, p.inputs, p.owner_view, p.stdin, p.stdout, p.env,
                        p.deadline, p.admit)
            p.reconcile_exit()
    return job.finish()


def run_bound_action(req, job, leases):
    """A job is bound to one already authenticated selector and its serialized interval."""
    action = req["action"]
    if action == "prepare-store":
        return group_cli(("bootstrap", "login", "scope", "configure", "credential", "query"), job, leases)
    if action == "admit-local":
        return group_cli(("intake", "approve-pack", "select-pack", "task"), job, leases)
    if action == "reopen-accounting":
        return group_cli(("status",), job, leases)
    if action == "human-decision":
        # A fresh witnessed personal choice for each irreversible operation.
        group_cli(("result",), job.result_interval(), leases)
        with job.private_display() as d:
            attest = display_decision(d.tty, d.commit, d.tuple_digest, d.patch, d.snapshot, d.intent)
            if not d.confirm_at_terminal(attest):
                return job.finish()
        return group_cli(("grant", "approve"), job, leases)
    if action == "replay-readonly" and job.phase == "approval":
        gate("replay-approval", **job.verified_prerequisites())
        return group_cli(("approve",), job, leases)
    if action in ("read-evaluation", "read-retrospective", "replay-readonly"):
        with job.one_read_interval() as r:
            bearer = None if r.no_bearer else r.inputs.header("human")
            response = local_request(r.bind, get_target(r.which, r.operands), bearer, r.deadline)
            r.persist_scoped_response(*response)
        return job.finish()
    if action == "execute-once":
        dispatch_once(job.registry, job.ticket, job.body_fd, job.witness, job.release_designated_client)
        return job.finish()
    if action == "export-accounting":
        rows = scoped_accounting(job.audit_pin["path"], job.audit_pin, job.grant_id, job.run_id)
        return job.reconcile_accounting(rows)
    if action == "validate":
        compare_operands(job.entry, job.receipt, job.terms, job.post, job.config, job.accepted_config,
                         job.api_origin, job.image)
        return job.finish()
    if action == "verify-offline":
        return job.verify_confined_vectors()
    require(action == "issue", "action")
    compare_operands(job.entry, job.receipt, job.terms, job.post, job.config, job.accepted_config,
                     job.api_origin, job.image)
    # This stack belongs to the uninterrupted service across selectors, not to the issue request.
    body, description = job.lifetime.enter_context(sealed_body(job.post, job.entry["post_sha256"]))
    pins = job.pins_with_body(description)
    job.witness.bind_body_alias(body, description, pins["post"]["sha256"])
    ticket, claim = job.lifetime.enter_context(allocate(job.registry, job.tip, pins, req["pd"],
                                                        job.ticket_directory, job.authorize_locked))
    tip = provision_child(render("provision", job.operands), job.image_fd, ticket, body, job.ack_path,
                          job.registry, job.registry_pin, claim, job.pin_ticket(ticket), job.deadline, job.witness)
    with campaign_lock(job.registry.fd):
        job.witness.check_receipt_and_readiness(ticket, tip)
        ticket.cas("provisioned", "issued")
        job.checkpoint(ticket, tip)
    job.retain_issued(ticket, body)
    job.start_witnessed_children(render("serve", job.operands), render("broker", job.operands))
    return job.finish()


def serve_bound(session):
    """Persistent birth-bound endpoint. Integration supplies the reader, bound jobs and owned birth handles."""
    with session, LeaseGuard().installed() as leases:
        for connection, ctx, selector in session.requests():
            with connection:
                def dispatch(req):
                    action = req["action"]
                    if action == "close":
                        # Fail closed even while an admission ACK is outstanding.
                        return session.disarm_and_reconcile()
                    gate(action, **session.verified_prerequisites(req))
                    require(not leases.broken, "reader_coverage_required")
                    with session.private_job(req) as job:
                        return run_bound_action(req, job, leases)
                service_request(connection, ctx, selector, session.consume_nonce, dispatch)


def arm_controller(pd, key_ref, reader=None):
    """The bound campaign selects the adapter and owns the one-use child endpoint."""
    require(not tracing_active(), "tracing_detected")
    require(os.isatty(0) and os.isatty(1), "owner_acceptance_required")
    if reader is None:
        reader = require_reader()
    with reader.bind_controller(pd) as campaign:
        gate("arm", **campaign.verified_prerequisites())
        require(campaign.fixture, "owner_acceptance_required")
        # No secret-bearing memory exists when the reader/supervisor tree starts.
        campaign.confirm_supervised_service()
        format = getattr(campaign, "key_format", None)
        if format is None:
            with opened(key_ref, expected=campaign.key_reference, modes=(0o600,)) as (fd, _):
                value = fixture_key_parser(read_fd(fd, 128))
        else:
            parser = key_store_parser(format, getattr(campaign, "key_member", None))
            with key_store_open(key_ref, expected=campaign.key_reference) as (raw, _):
                value = parser(raw)
        # Private endpoint verified against the single born, issued broker exec child.
        campaign.hand_to_issued_child_once(value)
        return campaign.controller_receipt()


def arguments(args):
    require(args and args[0] in ("arm", "service", *ACTIONS), "action_required")
    action = args[0]
    require("--packet" in args and args.index("--packet") + 1 < len(args), "packet_required")
    require(args[1:2] == ["--packet"], "argument")
    pd = digest(args[2])
    if action == "arm":
        require(len(args) == 5 and args[3] == "--key-store", "key_store_required")
        require(re.fullmatch(ABSOLUTE_PATH, args[4]) and len(args[4]) <= 256, "argument")
        literal(args[4], "argument")
    else:
        require(len(args) == 3, "argument")
    return action, pd


# Preparation metadata is outside config. Only config is ever serialized for the broker.
POLICY_TYPES = dict.fromkeys(GRANT.split(), "integer") | {
    "provider": "identifier", "grant_id": "identifier", "disclosure": "identifier",
    "model": "model", "origin": "origin", "expires_at": "utc"}
CONFIG_TYPES = dict(policy=POLICY_TYPES, path="endpoint", audit_db="absolute_path",
                    token_counter="absolute_path", disable_thinking="boolean")
RENDER_TYPES = dict(config=CONFIG_TYPES, synthetic="boolean", operator_ceiling_microusd="integer")
BROKER_SOURCE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "deploy/broker.py")
BROKER_SHA256 = "c89b1ae4825ab64e6ae8b4668fecf23334d5ae1c6719b4d7aff1353924630402"


@contextlib.contextmanager
def preparation_parent(path, missing=False):
    # opened() also enforces custody-only directory ownership and private leaf modes.
    # These public operands include tracked files, executables and fresh fixtures under /tmp.
    path = literal(path if os.path.isabs(path) else os.path.join(os.getcwd(), path))
    parts = path[1:].split("/")
    with contextlib.ExitStack() as stack:
        fd = open_directory("/")
        stack.callback(os.close, fd)
        for i, part in enumerate(parts[:-1]):
            try:
                fd = open_directory(part, fd)
            except FileNotFoundError:
                if not missing:
                    raise
                yield fd, "/" + "/".join(parts[:i]), None
                return
            stack.callback(os.close, fd)
        yield fd, os.path.dirname(path), parts[-1]


@contextlib.contextmanager
def preparation_file(parent, leaf):
    fd = os.open(leaf, os.O_RDONLY | BASE, dir_fd=parent)
    try:
        require(stat.S_ISREG(os.fstat(fd).st_mode), "regular_file_required")
        yield fd
    finally:
        os.close(fd)


def preparation_bytes(path):
    with preparation_parent(path) as (parent, _, leaf), preparation_file(parent, leaf) as fd:
        return read_fd(fd, LIMIT)


def new_receipt(path, raw):
    with preparation_parent(path) as (parent, _, leaf):
        fd = os.open(leaf, NEW | os.O_WRONLY, 0o600, dir_fd=parent)
        try:
            require(stat.S_ISREG(os.fstat(fd).st_mode), "regular_file_required")
            os.fchmod(fd, 0o600)
            write_all(fd, raw)
        except BaseException:
            os.unlink(leaf, dir_fd=parent)
            raise
        finally:
            os.close(fd)


def render_fields(schema, template, values, changes, prefix=""):
    expected = set(schema)
    if prefix == "config.policy.":
        expected.add("_comment")
        require(isinstance(template, dict) and isinstance(template.get("_comment"), str), "template_comment")
    require(type(template) is dict and set(template) == expected, "template_shape")
    require(type(values) is dict and set(values) == set(schema), "values_shape")
    for name, kind in schema.items():
        cell, value, field = template[name], values[name], prefix + name
        if isinstance(kind, dict):
            render_fields(kind, cell, value, changes, field + ".")
            continue
        keys(cell, "value type _comment")
        require(cell["value"] is None and cell["type"] == kind and type(cell["_comment"]) is str, "template_cell")
        require(value is not None, "null_value")
        changes[field] = [None, value]


def check_field(kind, value):
    if kind == "integer":
        integer(value)
    elif kind == "boolean":
        require(type(value) is bool, "boolean")
    else:
        require(type(value) is str, "string")
        if kind in ("identifier", "model"):
            pattern = r"[A-Za-z0-9._:-]+" if kind == "model" else r"[A-Za-z0-9._-]+"
            require(re.fullmatch(pattern, value), kind)
        elif kind == "absolute_path":
            literal(value)
            require(re.fullmatch(ABSOLUTE_PATH, value), "path")
        elif kind == "endpoint":
            require(re.fullmatch(r"/(?!/)[A-Za-z0-9/._~-]*", value) and ".." not in value, "endpoint")
        elif kind == "origin":
            label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
            require(re.fullmatch(r"https://" + label + r"(?:\." + label + r")*", value)
                    and len(value[8:]) <= 253, "origin")
        elif kind == "utc":
            require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?Z", value),
                    "expiry")
            try:
                datetime.datetime.fromisoformat(value[:-1] + "+00:00")
            except ValueError:
                raise Refusal("expiry") from None


def config_shape(config):
    return type(config) is dict and set(config) in (set(CONFIG_TYPES), set(CONFIG_TYPES) - {"disable_thinking"})


def check_policy(policy):
    keys(policy, GRANT)
    for name, value in policy.items():
        check_field(POLICY_TYPES[name], value)
    return policy


def check_config(config, synthetic=False):
    require(config_shape(config), "config_shape")
    policy = check_policy(config["policy"])
    for name in config.keys() - {"policy"}:
        check_field(CONFIG_TYPES[name], config[name])
    if synthetic:
        require(policy["origin"].endswith(".invalid")
                and all(policy[k].startswith("synthetic-") for k in ("provider", "model", "grant_id", "disclosure"))
                and all(config[k].startswith("/synthetic/") for k in ("path", "audit_db", "token_counter")),
                "synthetic_config_required")
    return policy


def render_config(template, values, out):
    form, data = (decode(preparation_bytes(path)) for path in (template, values))
    require(data.get("synthetic") is True, "synthetic_required")
    version = form.pop("schema_version", None)
    require(type(version) is int and version == 1, "template_shape")
    changes = {}
    render_fields(RENDER_TYPES, form, data, changes)
    config = data["config"]
    policy = check_config(config, synthetic=True)
    operator = data["operator_ceiling_microusd"]
    h, total, ceiling = bounds(policy, operator)
    raw = json.dumps(config, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n"
    new_receipt(out, raw)
    return dict(fields=changes, H=h, NxH=total, G=policy["max_cost_microusd"], U=operator,
                margin=ceiling-total, sha256=sha(raw))


def compare_policy(config, policy):
    accepted = check_config(decode(preparation_bytes(config)))
    operand = decode(preparation_bytes(policy))
    provider = "equal"
    if "request" in operand and "policy" in operand:
        request = operand["request"]
        require(type(request) is dict and "provider" in request, "request_shape")
        try:
            check_field("identifier", request["provider"])
        except Refusal:
            raise Refusal("request_shape") from None
        candidate = check_policy(operand["policy"])
        provider = "equal" if request["provider"] == candidate["provider"] else "different"
    elif "policy" in operand:
        candidate = check_config(operand)
    else:
        candidate = check_policy(operand)
    result = {name: "equal" if accepted[name] == candidate[name] else "different" for name in sorted(accepted)}
    return dict(policy=result, request_provider=provider)


def counter_metadata(fd, st):
    require(st.st_uid in (0, os.geteuid()) and not st.st_mode & 0o022 and st.st_mode & 0o111,
            "counter_mode")
    h = hashlib.sha256()
    while chunk := os.read(fd, 1 << 20):
        h.update(chunk)
    require(st.st_ctime_ns == os.fstat(fd).st_ctime_ns, "counter_changed")
    return dict(type="regular", uid=st.st_uid, mode=stat.S_IMODE(st.st_mode),
                size=st.st_size, sha256=h.hexdigest())


def qualify_counter(counter, max_input, probe):
    literal(counter)
    if isinstance(max_input, str):
        digits = max_input.lstrip("0")
        require(re.fullmatch("[1-9][0-9]{0,4}", digits), "integer_range")
        max_input = int(digits)
    cap = integer(max_input, 1, 65536)
    with preparation_parent(counter) as (parent, _, leaf), \
         checked_leaf(parent, leaf, (0o500, 0o700), "counter_mode") as (fd, st):
        meta = counter_metadata(fd, st)
        with opened(probe) as (source, _):
            data = read_fd(source, 65536)
            require(data, "length")

        results = []
        elapsed = []
        stderr_bytes = 0

        def check_counter_path():
            with preparation_parent(counter) as (current, _, name):
                named = os.stat(name, dir_fd=current, follow_symlinks=False)
                require(os.path.samestat(st, named) and named.st_ctime_ns == st.st_ctime_ns,
                        "counter_changed")

        check_counter_path()
        for _ in range(2):
            start = time.monotonic_ns()
            try:
                run = subprocess.run([counter], input=data, capture_output=True, check=True,
                                     env={"PATH": "/usr/bin:/bin"}, timeout=4)
            except subprocess.TimeoutExpired:
                raise Refusal("counter_timeout") from None
            except subprocess.CalledProcessError:
                raise Refusal("counter_exit") from None
            elapsed.append((time.monotonic_ns() - start + 999999) // 1000000)
            check_counter_path()
            require(re.fullmatch(rb"(0|[1-9][0-9]{0,9})\n?", run.stdout), "counter_output")
            result = int(run.stdout)
            require(0 < result <= cap, "counter_output")
            results.append(result)
            stderr_bytes += len(run.stderr)
        require(results[0] == results[1], "counter_nondeterministic")
    return dict(schema_version=1, status="ok", counter=counter, sha256=meta["sha256"],
                bytes=meta["size"], mode=f'{meta["mode"]:04o}', uid=meta["uid"],
                probe_sha256=sha(data), probe_bytes=len(data), result=result, max_input=cap,
                within_cap=True, runs=2, stderr_bytes=stderr_bytes, max_elapsed_ms=max(elapsed))


def preflight_operand(role, path):
    with preparation_parent(path, missing=True) as (parent, ancestor, leaf):
        info = os.fstat(parent)
        record = dict(ancestor=dict(path=ancestor, uid=info.st_uid, mode=stat.S_IMODE(info.st_mode),
                                    type="directory"))
        if role == "audit":
            require(info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == 0o700, "audit_ancestor")
        if role != "counter":
            if leaf is not None:
                try:
                    os.stat(leaf, dir_fd=parent, follow_symlinks=False)
                except FileNotFoundError:
                    pass
                else:
                    raise Refusal(role + "_occupied")
            return record | {"exists": False}
        literal(path)
        require(leaf is not None, "missing_counter")
        with preparation_file(parent, leaf) as fd:
            return record | counter_metadata(fd, os.fstat(fd))


def clock_operands():
    boot = boot_id()
    real, mono, elapsed = (time.clock_gettime_ns(clock) for clock in
                           (time.CLOCK_REALTIME, time.CLOCK_MONOTONIC, time.CLOCK_BOOTTIME))
    with open("/proc/stat", encoding="ascii") as f:
        epoch = next((int(line.split()[1]) for line in f if line.startswith("btime ")), None)
    require(epoch is not None, "btime_missing")
    btime_ns = epoch * 10**9
    boot_epoch = real - elapsed
    mono_epoch = real - mono
    return dict(boot_id=boot, realtime_ns=real, monotonic_ns=mono, boottime_ns=elapsed, btime_ns=btime_ns,
                boot_epoch_ns=boot_epoch, difference_ns=abs(boot_epoch - btime_ns),
                monotonic_epoch_ns=mono_epoch, monotonic_difference_ns=abs(mono_epoch - btime_ns),
                suspend_ns=elapsed - mono)


def preflight(audit_location, socket, counter):
    report = {role: preflight_operand(role, path) for role, path in
              (("audit", audit_location), ("socket", socket), ("counter", counter))}
    report["clock"] = clock_operands()
    if report["clock"]["difference_ns"] > 5 * 10**9:
        return report | dict(status="refused", reason="clock_disagreement")
    return report | dict(status="ok")


BROKER_IMPORTS = {"datetime", "http.client", "functools", "json", "os", "pathlib", "re", "signal",
                  "socket", "sqlite3", "contextlib", "subprocess", "sys", "time", "urllib.parse"}
BROKER_FROM_IMPORTS = {
    ("functools", "partial"), ("pathlib", "Path"), ("contextlib", "closing"), ("urllib.parse", "urlsplit"),
}


class BrokerImportRefusal(Refusal):
    def __init__(self, line, statement):
        super().__init__("broker_import_side_effect")
        self.line = line
        self.statement = statement


def check_broker_ast(raw):
    try:
        tree = ast.parse(raw, BROKER_SOURCE)
    except SyntaxError as exc:
        raise BrokerImportRefusal(exc.lineno or 1, "SyntaxError") from None

    def reject(node):
        raise BrokerImportRefusal(getattr(node, "lineno", 1), type(node).__name__)

    # The guard body is dormant. An else suite would execute during import.
    guard = tree.body[-1] if tree.body else tree
    if not isinstance(guard, ast.If) or guard.orelse:
        reject(guard)
    test = guard.test
    if not (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq)):
        reject(guard)
    operands = test.left, test.comparators[0]
    if not (any(isinstance(n, ast.Name) and n.id == "__name__" for n in operands)
            and any(isinstance(n, ast.Constant) and n.value == "__main__" for n in operands)):
        reject(guard)

    def module_attr(expr, modules):
        if not isinstance(expr, ast.Attribute) or expr.attr.startswith("_"):
            return None
        owner = expr.value
        prefix = modules.get(owner.id) if isinstance(owner, ast.Name) else module_attr(owner, modules)
        if not prefix:
            return None
        path = prefix + "." + expr.attr
        if prefix in {"socket", "subprocess", "signal"} or path in {"os.environ", "sys.argv"}:
            return None
        return path if prefix in BROKER_IMPORTS or path in BROKER_IMPORTS else None

    def value(expr, modules, *, attributes):
        if isinstance(expr, ast.Name):
            return True
        if isinstance(expr, ast.Attribute):
            return attributes and module_attr(expr, modules) is not None
        if isinstance(expr, ast.BinOp):
            return all(value(n, modules, attributes=attributes) for n in (expr.left, expr.right))
        # literal_eval also recognizes set(), which is outside the call whitelist.
        if any(isinstance(n, ast.Call) for n in ast.walk(expr)):
            return False
        try:
            ast.literal_eval(expr)
        except (TypeError, ValueError):
            return False
        return True

    def statements(body, modules, *, class_body=False):
        for i, node in enumerate(body):
            if (i == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)):
                continue  # The module and its classes have docstrings.
            if isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.asname or alias.name.split(".")[0]
                    if alias.name not in BROKER_IMPORTS or name == "__name__":
                        reject(node)
                    modules[name] = alias.name if alias.asname else name
                continue
            if isinstance(node, ast.ImportFrom):
                if node.level or len(node.names) != 1:
                    reject(node)
                alias = node.names[0]
                if alias.asname or (node.module, alias.name) not in BROKER_FROM_IMPORTS:
                    reject(node)
                modules.pop(alias.name, None)
                continue
            if isinstance(node, ast.FunctionDef):
                # Defaults, annotations and decorators execute at definition time.
                expressions = [*node.args.defaults, *node.args.kw_defaults, node.returns]
                expressions.extend(arg.annotation for arg in ast.walk(node.args) if isinstance(arg, ast.arg))
                if node.decorator_list or not all(value(n, modules, attributes=True) for n in expressions if n):
                    reject(node)
                names = [node.name]
            elif isinstance(node, ast.ClassDef):
                if node.decorator_list or node.keywords or not all(
                        isinstance(base, ast.Name) or module_attr(base, modules) for base in node.bases):
                    reject(node)
                statements(node.body, modules.copy(), class_body=True)
                names = [node.name]
            elif isinstance(node, ast.Pass) and class_body:
                continue
            elif isinstance(node, ast.Assign):
                expr = node.value
                if not all(isinstance(target, ast.Name) for target in node.targets):
                    reject(node)
                if isinstance(expr, ast.Call):
                    arguments = [*expr.args, *(k.value for k in expr.keywords)]
                    if (module_attr(expr.func, modules) not in ("re.compile", "json.JSONDecoder")
                            or any(k.arg is None for k in expr.keywords)
                            or not all(value(n, modules, attributes=True) for n in arguments)):
                        reject(node)
                elif isinstance(expr, ast.Name) or not value(expr, modules, attributes=False):
                    reject(node)
                names = [target.id for target in node.targets]
            else:
                reject(node)
            for name in names:
                if name == "__name__":
                    reject(node)
                modules.pop(name, None)

    statements(tree.body[:-1], {})


def offline_broker():
    raw = preparation_bytes(BROKER_SOURCE)
    check_broker_ast(raw)
    source_hash = sha(raw)
    require(source_hash == BROKER_SHA256, "broker_source_changed")
    module = types.ModuleType("b4_offline_broker")
    exec(compile(raw, BROKER_SOURCE, "exec"), module.__dict__)
    require(sha(preparation_bytes(BROKER_SOURCE)) == source_hash, "broker_source_changed")
    return module, source_hash


class MemoryFrame:
    def __init__(self, raw):
        self.raw = raw
        self.sent = b""
        self.sender = None

    def makefile(self, mode):
        return io.BytesIO(self.raw)

    def sendall(self, raw):
        self.sender = sys._getframe(1).f_code.co_name
        self.sent += raw


class MemoryProvider:
    """exchange installs the unchanged ProviderResponse parser on this connection."""
    def __init__(self, path, reply):
        self.path = path
        self.wire = MemoryFrame(b"HTTP/1.1 200 OK\r\nContent-Length: " + str(len(reply)).encode()
                                + b"\r\n\r\n" + reply)

    def request(self, method, path, body, headers):
        require(method == "POST" and path == self.path, "memory_endpoint")

    def getresponse(self):
        response = self.response_class(self.wire)
        response.begin()
        return response

    def close(self):
        pass


def broker_vectors(policy):
    # Declare independent expectations before opening the disposable audit or dispatching a frame.
    normal = dict(input_tokens=2, output_tokens=1)
    cost = 2 * policy["input_microusd_per_token"] + policy["output_microusd_per_token"]
    success = dict(boundary="handle", usage=normal, actual_microusd=cost, audit=[cost])
    openai = dict(prompt_tokens=2, completion_tokens=1)
    def reply(usage):
        return compact(dict(usage=usage))
    def refused(boundary, code, audit):
        return dict(boundary=boundary, refusal=code, audit=audit)
    return [
        ("legacy", reply(normal), success),
        ("openai_minimal", reply(openai), success),
        ("openai_details", reply(openai | dict(prompt_cache_hit_tokens=1, prompt_cache_miss_tokens=1,
                                               completion_tokens_details=dict(reasoning_tokens=1))), success),
        ("duplicate", b'{"usage":{"input_tokens":2,"input_tokens":1,"output_tokens":1}}',
         refused("unique_object", "duplicate_key", [None])),
        ("mixed", reply(openai | {"input_tokens": 2}), refused("success_usage", "unknown_units", [None])),
        ("noninteger", reply(normal | {"input_tokens": "2"}), refused("success_usage", "usage_mismatch", [None])),
        ("negative", reply(normal | {"input_tokens": -1}), refused("success_usage", "usage_mismatch", [None])),
        ("over_cap", reply(normal | {"output_tokens": policy["max_output_tokens"] + 1}),
         refused("success_usage", "usage_mismatch", [None])),
        ("config_type", b"", refused("disable_thinking", "thinking_type", [])),
        ("endpoint", b"", refused("require", "endpoint_mismatch", [])),
        ("relative_counter", b"", refused("require", "counter_path", [])),
        ("missing_counter", b"", refused("run_broker_vector", "missing_counter", [])),
        ("malformed_frame", b"", refused("exact", "incomplete_frame", [])),
    ]


def run_broker_vector(broker, config, name, reply):
    local = config.copy()
    if name == "config_type":
        local["disable_thinking"] = 1
    if name == "endpoint":
        local["path"] += "/other"
    require(local["path"] == config["path"], "endpoint_mismatch")
    if name == "relative_counter":
        local["token_counter"] = "synthetic-counter"
    if name == "missing_counter":
        local["token_counter"] += ".missing"
    require(os.path.isabs(local["token_counter"]), "counter_path")
    try:
        preflight_operand("counter", local["token_counter"])
    except FileNotFoundError:
        raise Refusal("missing_counter") from None
    broker.disable_thinking(local)
    policy = local["policy"]
    messages = [dict(role="user", content="synthetic task")]
    if name == "openai_details":
        messages.extend([dict(role="assistant", tool_calls=[
            dict(id="synthetic-call", type="function", function=dict(name="synthetic", arguments="{}"))]),
                         dict(role="tool", tool_call_id="synthetic-call", content="synthetic result")])
    body = dict(model=policy["model"], messages=messages, max_tokens=policy["max_output_tokens"])
    frame = compact(dict(policy=policy, request=dict(provider=policy["provider"], body=compact(body).decode(),
                                                    run="synthetic-run"),
                         attempt=name, request_id=name, deadline_ms=time.time_ns() // 1_000_000 + 60_000))
    client = MemoryFrame(b"\x00" if name == "malformed_frame" else len(frame).to_bytes(4, "big") + frame)
    broker.handle(client, local, lambda: MemoryProvider(config["path"], reply), lambda data: 1, "synthetic")
    require(len(client.sent) >= 4 and int.from_bytes(client.sent[:4], "big") == len(client.sent)-4, "reply_frame")
    result = decode(client.sent[4:])
    return dict(boundary=client.sender, usage=decode(result["reply"]["body"].encode())["usage"],
                actual_microusd=result["actual_microusd"])


def observe_vector(broker, config, name, reply):
    codes = {"ambiguous JSON object: duplicate key": "duplicate_key", "unknown billable units": "unknown_units",
             "usage mismatch": "usage_mismatch", "disable_thinking must be boolean": "thinking_type",
             "incomplete frame": "incomplete_frame"}
    try:
        observed = run_broker_vector(broker, config, name, reply)
    except Exception as exc:
        tb = exc.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        reason = str(exc) if isinstance(exc, Refusal) else codes.get(str(exc), "unexpected_error")
        observed = dict(boundary=tb.tb_frame.f_code.co_name, refusal=reason)
    rows = []
    if os.path.exists(config["audit_db"]):
        try:
            with contextlib.closing(sqlite3.connect(config["audit_db"])) as db:
                rows = [r[0] for r in db.execute("SELECT actual_microusd FROM contacts WHERE attempt=?", (name,))]
        except sqlite3.Error:
            return observed | {"audit": "audit_unavailable"}
    return observed | {"audit": rows}


def verify_broker_contract(config, vectors_out):
    data = decode(preparation_bytes(config))
    policy = check_config(data, synthetic=True)
    fixture_path = os.path.join(os.path.dirname(os.path.dirname(BROKER_SOURCE)),
                                "docs/acceptance/b4/w2/w2-broker-values.synthetic.json")
    fixture = keys(decode(preparation_bytes(fixture_path)), "synthetic config operator_ceiling_microusd")
    require(fixture.get("synthetic") is True and data == fixture["config"], "synthetic_fixture_required")
    bounds(policy, fixture["operator_ceiling_microusd"])
    vectors = broker_vectors(policy)
    broker, source_hash = offline_broker()
    rows = []
    with tempfile.TemporaryDirectory(prefix="b4-offline-") as root:
        counter = os.path.join(root, "counter")
        new_receipt(counter, b"#!/bin/sh\nprintf '1\\n'\n")
        os.chmod(counter, 0o700)
        local = data | dict(audit_db=os.path.join(root, "audit.sqlite"), token_counter=counter)
        for name, reply, expected in vectors:
            observed = observe_vector(broker, local, name, reply)
            passed = json.dumps(observed, sort_keys=True) == json.dumps(expected, sort_keys=True)
            rows.append(dict(name=name, expected=expected, observed=observed) | {"pass": passed})
    new_receipt(vectors_out, b"".join(compact(row) + b"\n" for row in rows))
    return dict(broker_sha256=source_hash, count=len(rows),
                first_mismatch=next((r["name"] for r in rows if not r["pass"]), None))


PREPARATION = {
    "check-key-store": (check_key_store, ("path", "format")),
    "qualify-counter": (qualify_counter, ("counter", "max-input", "probe")),
    "render-config": (render_config, ("template", "values", "out")),
    "compare-policy": (compare_policy, ("config", "policy")),
    "preflight": (preflight, ("audit-location", "socket", "counter")),
    "verify-broker-contract": (verify_broker_contract, ("config", "vectors-out")),
}


def preparation_command(args):
    command, names = PREPARATION[args[0]]
    flags = args[1::2]
    if command is check_key_store and "--member" in flags:
        names = (*names, "member")
    require(len(args) == 1 + 2 * len(names) and set(flags) == {"--" + name for name in names}, "argument")
    operands = dict(zip(flags, args[2::2]))
    result = command(*(operands["--" + name] for name in names))
    sys.stdout.buffer.write(compact(result) + b"\n")
    if command is compare_policy and ("different" in result["policy"].values() or
                                      result["request_provider"] == "different"):
        return 3
    if command is verify_broker_contract and result["first_mismatch"]:
        return 3
    if command is preflight and result["status"] == "refused":
        return 2
    return 0


def main(args):
    try:
        if args and args[0] in PREPARATION:
            return preparation_command(args)
        action, pd = arguments(args)
        if action in ACTIONS:
            result = thin_client(action, pd)
        elif action == "arm":
            result = arm_controller(pd, args[4])
        else:
            result = serve_bound(require_reader().bind_service(pd))
        sys.stdout.buffer.write(compact(result) + b"\n")
        return 0
    except (Refusal, OSError, TimeoutError) as exc:
        reason = str(exc) if isinstance(exc, Refusal) else "io_unavailable"
        receipt = dict(schema_version=1, status="refused", reason=reason)
        if isinstance(exc, BrokerImportRefusal):
            receipt.update(line=exc.line, statement=exc.statement)
        sys.stdout.buffer.write(compact(receipt) + b"\n")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
