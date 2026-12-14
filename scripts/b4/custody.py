#!/usr/bin/python3 -I
"""Linux/amd64 B4 custody ABI. Only a born, witnessed service may admit work."""
import array
import contextlib
import ctypes
import fcntl
import hashlib
import http.client
import json
import os
import re
import secrets
import signal
import socket
import stat
import struct
import subprocess
import sys
import time
from urllib.parse import quote, urlencode

PYTHON = "/usr/bin/python3"
ACTIONS = ("validate", "issue", "close", "export-accounting", "verify-offline")
MAX_I64 = (1 << 63) - 1
U32 = (1 << 32) - 1
LIMIT = 16 << 20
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


def literal(path):
    require(isinstance(path, str) and path.startswith("/") and "\0" not in path and
            all(part not in ("", ".", "..") for part in path[1:].split("/")), "path")
    return path


def identity(s):
    return {k: getattr(s, "st_" + k) for k in ("dev", "ino", "uid", "gid", "mode")}


@contextlib.contextmanager
def opened(path, directory=False, metadata=False, expected=None):
    """All opens relative to checked parent. Keep the leaf live until use ends."""
    parts = literal(path)[1:].split("/")
    with contextlib.ExitStack() as stack:
        fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | BASE)
        stack.callback(os.close, fd)
        chain = [identity(os.fstat(fd))]
        for i, part in enumerate(parts):
            is_dir = directory or i < len(parts) - 1
            flags = os.O_DIRECTORY if is_dir else os.O_PATH if metadata else os.O_RDONLY
            fd = os.open(part, flags | BASE, dir_fd=fd)
            stack.callback(os.close, fd)
            s = os.fstat(fd)
            if is_dir:
                require(s.st_uid in (chain[0]["uid"], os.geteuid()) and not s.st_mode & 0o022, "directory_identity")
                if i == len(parts) - 1:
                    require(s.st_uid == os.geteuid() and stat.S_IMODE(s.st_mode) == 0o700,
                            "directory_identity")
            else:
                require(s.st_uid == os.geteuid() and stat.S_ISREG(s.st_mode) and
                        s.st_nlink == 1 and stat.S_IMODE(s.st_mode) in (0o400, 0o600), "file_identity")
            chain.append(identity(s))
        pin = {"path": path, "chain": sha(compact(chain))}
        require(expected is None or expected == pin, "pin_changed")
        yield fd, pin


def read_fd(fd, limit):
    n = os.fstat(fd).st_size
    require(0 <= n <= limit, "length")
    raw = os.pread(fd, n + 1, 0)
    require(len(raw) == n and not os.pread(fd, 1, n), "length")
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
    # The only format admitted in preparation, including across a future reader integration.
    require(raw == b"SYNTHETIC-B4-NONFORWARDING\n", "key_format")
    return "SYNTHETIC-B4-NONFORWARDING"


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


def arm_controller(pd, key_ref, reader):
    """Owner-authorized fixture handoff. The real-owner parser remains closed in this stage."""
    require(os.isatty(0) and os.isatty(1), "owner_acceptance_required")
    with reader.bind_controller(pd) as campaign:
        gate("arm", **campaign.verified_prerequisites())
        require(campaign.fixture, "owner_acceptance_required")
        # No secret-bearing memory exists when the reader/supervisor tree starts.
        campaign.confirm_supervised_service()
        with opened(key_ref, expected=campaign.key_reference) as (fd, _):
            require(stat.S_IMODE(os.fstat(fd).st_mode) == 0o600, "file_identity")
            marker = fixture_key_parser(read_fd(fd, 128))
        # Private endpoint verified against the single born, issued broker exec child.
        campaign.hand_to_issued_child_once(marker)
        return campaign.controller_receipt()


def arguments(args):
    require(args and args[0] in ("arm", "service", *ACTIONS), "action_required")
    action = args[0]
    require("--packet" in args and args.index("--packet") + 1 < len(args), "packet_required")
    require(args[1:2] == ["--packet"], "argument")
    pd = digest(args[2])
    if action == "arm":
        require(len(args) == 5 and args[3] == "--key-store", "key_store_required")
        literal(args[4])
    else:
        require(len(args) == 3, "argument")
    return action, pd


def main(args):
    try:
        action, pd = arguments(args)
        if action in ACTIONS:
            result = thin_client(action, pd)
        elif action == "arm":
            result = arm_controller(pd, args[4], require_reader())
        else:
            result = serve_bound(require_reader().bind_service(pd))
        sys.stdout.buffer.write(compact(result) + b"\n")
        return 0
    except (Refusal, OSError, TimeoutError) as exc:
        reason = str(exc) if isinstance(exc, Refusal) else "io_unavailable"
        sys.stdout.buffer.write(compact(dict(schema_version=1, status="refused", reason=reason)) + b"\n")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
