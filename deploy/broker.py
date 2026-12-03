#!/usr/bin/python3 -I
"""Die operator's Unix-to-TLS broker. Run under the credential custodian UID.

Adjudication 8 found that reading past a 101 lost the contact audit and that
integer conversion could admit malformed final statuses to pricing. Validate
every status line on the wire and audit an unsolicited switch before refusing.
The stock 205 witness exercises the existing bodyless refusal through completion.

Adjudication 9 found that a timeout in final headers lost a parsed status and
that HTTPMessage could carry a syntax defect into pricing. Commit each observed
status on the original contact before reading further. Refuse defective final
headers and ambiguous framing before consuming the provider body.

Adjudication 10 found that a timeout inside the first status line lost confirmed
contact, and a bare LF on a final field passed the mail-style header parser.
Commit contact on the first reply byte. Check field syntax and CRLF on the wire
before handing final headers to http.client for response framing.

Adjudication 11 found that a valid 4,301-digit Content-Length for 176 bytes
stranded the reservation at Python's decimal conversion limit. Validate the
digits, compare repeated values without their zero padding, and bound decimal
lengths and hexadecimal chunk sizes before conversion. An all-zero length
frames an empty entity. On a 200 it reaches the usual empty-JSON refusal.

Adjudication 12 found that an ignored 4,301-digit JSON integer stranded a
128 reservation on a final turn priced at 1. The shared provider decoder
retains the digit count of oversized integers during both syntax and span
reads. Only the two selected billable counts must fit the policy caps.

Adjudication 14 found that reversing two disable_thinking members in the
configuration changed dispatch. Reject repeated decoded names in every JSON
object before binding the listener, forwarding a request or pricing a reply.
"""
import datetime
import http.client
from functools import partial
import json
import os
from pathlib import Path
import re
import signal
import socket
import sqlite3
from contextlib import closing
import subprocess
import sys
import time
from urllib.parse import urlsplit

SOCKET = "/run/foundry/providers/broker.sock"
FRAME = 256 << 10
REPLY_LIMIT = 65536
HTTP_LINE_LIMIT = 65536

# RFC 9112 chunk extensions use token or quoted-string values.
TOKEN = rb"[!#$%&'*+.^_`|~0-9A-Za-z-]+"
QUOTED = rb'"(?:[\t !#-\x5b\x5d-\x7e\x80-\xff]|\\[\t !-\x7e\x80-\xff])*"'
CHUNK_LINE = re.compile(rb"([0-9A-Fa-f]+)(?:[ \t]*;[ \t]*" + TOKEN
                        + rb"(?:[ \t]*=[ \t]*(?:" + TOKEN + rb"|" + QUOTED + rb"))?)*\r\n")
FIELD_LINE = re.compile(TOKEN + rb":[\t\x20-\x7e\x80-\xff]*\r\n")
STATUS_LINE = re.compile(rb"(HTTP/[0-9]\.[0-9]) ([0-9]{3})(?: ([\t\x20-\x7e\x80-\xff]*))?\r\n")


def raw_status(line):
    """Recover a bounded status token for audit only. Never use it for pricing."""
    version = re.match(rb"HTTP/[0-9]\.[0-9]", line)
    fields = (line[version.end():] if version else line).split(None, 2)
    if not fields:
        return None
    token = fields[0]
    if not version and not token[:1].isdigit():
        if len(fields) < 2 or not fields[1][:1].isdigit():
            return None
        token = fields[1]
    # The prefix preserves spellings such as 0200 in SQLite's INTEGER column.
    return "raw:" + repr(token[:32])[2:-1]


class FinalHeaderReader:
    """Validate the bounded lines requested by http.client.parse_headers."""

    def __init__(self, stream):
        self.stream = stream

    def readline(self, limit):
        line = self.stream.readline(limit)
        if len(line) > HTTP_LINE_LIMIT:
            raise http.client.LineTooLong("header line")
        if line != b"\r\n" and not FIELD_LINE.fullmatch(line):
            raise ValueError("defective provider headers")
        return line


class ProviderResponse(http.client.HTTPResponse):
    """Read informational responses on the same buffered stream as the final reply."""

    def __init__(self, *args, record_contact, **kwargs):
        super().__init__(*args, **kwargs)
        self.record_contact = record_contact

    def begin(self):
        # _read_status installs the field validator for the final headers.
        # Restore the same buffered stream (including any prefetched body).
        stream = self.fp
        try:
            super().begin()
        finally:
            self.fp = stream

    def _read_status(self):
        # Adjudication 7: begin() skipped 100 but returned 103 as the final
        # response. Consume bounded, CRLF-terminated interim header sections.
        stream = self.fp
        for count in range(101):
            first = stream.read(1)
            if not first:
                raise http.client.RemoteDisconnected("Remote end closed connection without response")
            if count == 0:
                self.record_contact(None)
            line = first if first == b"\n" else first + stream.readline(HTTP_LINE_LIMIT)
            match = STATUS_LINE.fullmatch(line)
            if len(line) > HTTP_LINE_LIMIT or match is None:
                self.record_contact(raw_status(line))
                raise ValueError("malformed provider status line")
            version, code, reason = match.groups()
            status = int(code)
            self.record_contact(status)
            if (not version.startswith(b"HTTP/1.") and version != b"HTTP/0.9") or status < 100:
                raise ValueError("unsupported provider status line")
            if status >= 200:
                self.fp = FinalHeaderReader(stream)
                return version.decode("ascii"), status, (reason or b"").decode("latin-1")
            if status == 101 or version == b"HTTP/0.9":
                raise ValueError("unsupported informational response")
            if count == 100:
                raise ValueError("interim response limit")
            for _ in range(100):
                field = stream.readline(HTTP_LINE_LIMIT + 1)
                if field == b"\r\n":
                    break
                if len(field) > HTTP_LINE_LIMIT or not FIELD_LINE.fullmatch(field):
                    raise ValueError("invalid interim header")
                if field.split(b":", 1)[0].lower() in (b"content-length", b"transfer-encoding"):
                    raise ValueError("body framing on interim response")
            else:
                raise ValueError("interim header limit")


def reject_provider_constant(value):
    raise ValueError("invalid JSON number: " + value)


class OversizedInteger:
    def __init__(self, significant_digits):
        self.significant_digits = significant_digits


def provider_integer(token):
    digits = token.removeprefix("-")
    if not digits.isascii() or not digits.isdecimal():
        raise ValueError("invalid provider integer")
    significant = digits.lstrip("0") or "0"
    if len(significant) > 300:
        return OversizedInteger(len(significant))
    value = int(significant)
    return -value if token.startswith("-") else value


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("ambiguous JSON object: duplicate key")
        obj[key] = value
    return obj


def strict_loads(data):
    return json.loads(data, object_pairs_hook=unique_object)


PROVIDER_JSON = json.JSONDecoder(parse_int=provider_integer, parse_constant=reject_provider_constant,
                                 object_pairs_hook=unique_object)


def exact(reader, n):
    data = reader.read(n)
    if len(data) != n:
        raise ValueError("incomplete frame")
    return data


def member_spans(text, start):
    """Yield decoded name, name start, value start and value end in a parsed object."""
    skip_space = json.decoder.WHITESPACE.match
    pos = skip_space(text, start + 1).end()
    while text[pos] != "}":
        key, end = PROVIDER_JSON.raw_decode(text, pos)
        value_start = skip_space(text, text.index(":", end) + 1).end()
        _, end = PROVIDER_JSON.raw_decode(text, value_start)
        yield key, pos, value_start, end
        pos = skip_space(text, end).end()
        if text[pos] == ",":
            pos = skip_space(text, pos + 1).end()


def named_member(spans, name):
    matches = [(start, end) for key, _, start, end in spans if key == name]
    if len(matches) > 1:
        raise ValueError("ambiguous " + name)
    return matches[0] if matches else None


def object_items(text, array):
    """Locate object elements in a previously validated JSON array."""
    if array is None or text[array[0]] != "[":
        return
    skip = json.decoder.WHITESPACE.match
    pos = skip(text, array[0] + 1).end()
    while text[pos] != "]":
        if text[pos] == "{":
            yield member_spans(text, pos)
        _, end = PROVIDER_JSON.raw_decode(text, pos)
        pos = skip(text, end).end()
        if text[pos] == ",":
            pos = skip(text, pos + 1).end()


def tool_index_edits(text, choices):
    for choice in object_items(text, choices):
        message = named_member(choice, "message")
        if message is None or text[message[0]] != "{":
            continue
        calls = named_member(member_spans(text, message[0]), "tool_calls")
        for members in object_items(text, calls):
            previous_end = None
            found = False
            for key, start, _, end in members:
                if key == "index":
                    if found:
                        raise ValueError("ambiguous tool call index")
                    found = True
                    yield start, end, ""
                    # Remove just the comma. Preserve whitespace on both sides.
                    boundary = end if previous_end is None else previous_end
                    comma = json.decoder.WHITESPACE.match(text, boundary).end()
                    if text[comma] == ",":
                        yield comma, comma + 1, ""
                previous_end = end


def success_usage(text, usage, policy):
    if not isinstance(usage, dict):
        raise ValueError("usage must be an object")
    # Decoded names catch escaped or repeated members. All edit offsets refer
    # to the original text, including when usage precedes the choices.
    spans = list(member_spans(text, text.index("{")))
    start, end = named_member(spans, "usage")  # usage was required by the document decode
    units = {"input_tokens", "output_tokens"}
    openai = {"prompt_tokens", "completion_tokens"}
    counters = [key for key, _, _, _ in member_spans(text, start) if key in units or key in openai]
    if len(counters) != len(set(counters)):
        raise ValueError("ambiguous usage")
    legacy = set(usage) == units
    if not legacy:
        if not openai <= usage.keys() or units.intersection(usage):
            raise ValueError("unknown billable units")
        usage = {"input_tokens": usage["prompt_tokens"], "output_tokens": usage["completion_tokens"]}
    for axis in ("input", "output"):
        count = usage[axis + "_tokens"]
        if type(count) is not int or not 0 <= count <= policy["max_" + axis + "_tokens"]:
            raise ValueError("usage mismatch")
    # The frozen bridge assigns positional indices when building the SSE delta.
    edits = list(tool_index_edits(text, named_member(spans, "choices")))
    if not legacy:
        edits.append((start, end, json.dumps(usage, separators=(",", ":"))))
    if not edits:
        return usage, text
    parts = []
    pos = 0
    for first, last, replacement in sorted(edits):
        parts.extend((text[pos:first], replacement))
        pos = last
    parts.append(text[pos:])
    return usage, "".join(parts)


def bounded_size(digits, maximum, base):
    """Convert validated, unpadded digits only after checking the entity budget."""
    bound = str(maximum) if base == 10 else format(maximum, "x")
    if (len(digits), digits) > (len(bound), bound):
        raise ValueError("reply limit")
    return int(digits, base)


def content_length(value):
    fields = [field.strip(" \t") for field in value.split(",")]
    if any(not field.isascii() or not field.isdecimal() for field in fields):
        raise ValueError("invalid content length")
    lengths = {field.lstrip("0") or "0" for field in fields}
    if len(lengths) != 1:
        raise ValueError("conflicting content lengths")
    return bounded_size(lengths.pop(), REPLY_LIMIT, 10)


def chunked_body(reader):
    """Return entity bytes only after the last chunk and complete trailer section."""
    answer = bytearray()
    while True:
        line = reader.readline(HTTP_LINE_LIMIT + 1)
        if not line:
            raise http.client.IncompleteRead(b"")
        size_line = CHUNK_LINE.fullmatch(line)
        if len(line) > HTTP_LINE_LIMIT or size_line is None:
            raise ValueError("invalid chunk-size line")
        digits = size_line[1].lstrip(b"0").decode("ascii").lower() or "0"
        size = bounded_size(digits, REPLY_LIMIT - len(answer), 16)
        if size == 0:
            break
        data = reader.read(size)
        if len(data) != size:
            raise http.client.IncompleteRead(data)
        if reader.read(2) != b"\r\n":
            raise ValueError("invalid chunk delimiter")
        answer.extend(data)
    while True:
        line = reader.readline(HTTP_LINE_LIMIT + 1)
        if line == b"\r\n":
            return bytes(answer)
        if len(line) > HTTP_LINE_LIMIT or not FIELD_LINE.fullmatch(line):
            raise ValueError("invalid or incomplete chunk trailer")


def provider_body(res):
    # Adjudication 6 (w23cand-adjudication6.md): trailing SP/HTAB on a valid
    # chunked reply caused a false refusal. Select framing after stripping OWS.
    # HTTPResponse's chunk decoder can discard an invalid delimiter or accept
    # EOF in trailers. Inspect its buffered wire stream before pricing any JSON.
    length = res.getheader("Content-Length")
    transfer = res.getheader("Transfer-Encoding")
    if transfer is not None:
        if length is not None or transfer.strip(" \t").lower() != "chunked":
            raise ValueError("unsupported reply framing")
        try:
            return chunked_body(res.fp)
        finally:
            res.close()
    if length is not None:
        # Adjudication 7: http.client can treat "176, 176" as unknown.
        # Finish at the verified message boundary even if the peer stays open.
        declared = content_length(length)
        answer = res.read(declared)
        if len(answer) != declared:
            raise ValueError("incomplete provider reply")
        return answer
    answer = res.read(REPLY_LIMIT + 1)
    if len(answer) > REPLY_LIMIT:
        raise ValueError("reply limit")
    return answer


def disable_thinking(config):
    value = config.get("disable_thinking", False)
    if type(value) is not bool:
        raise ValueError("disable_thinking must be boolean")
    return value


def exchange(raw, config, connect, count_input, authorization):
    policy = raw["policy"]
    if policy != config["policy"] or raw["request"]["provider"] != policy["provider"]:
        raise ValueError("broker policy mismatch")
    if datetime.datetime.fromisoformat(policy["expires_at"].replace("Z", "+00:00")).timestamp() <= datetime.datetime.now().timestamp():
        raise ValueError("expired grant")
    body = strict_loads(raw["request"]["body"])
    if (set(body) - {"model", "messages", "max_tokens", "tools", "tool_choice"}
            or body["model"] != policy["model"] or not isinstance(body["messages"], list)
            or type(body["max_tokens"]) is not int or not 0 < body["max_tokens"] <= policy["max_output_tokens"]):
        raise ValueError("unsupported billable request")
    # The frozen bridge cannot round-trip reasoning_content. Providers that
    # require it in thinking mode refuse the next tool-result turn with 400.
    if disable_thinking(config):
        body.setdefault("thinking", {"type": "disabled"})
    data = json.dumps(body, separators=(",", ":")).encode()
    # The custodian pins a model-specific upper-bound counter including chat
    # templates and tool definitions. Missing/unknown pricing or units deny.
    if not 0 < count_input(data) <= policy["max_input_tokens"]:
        raise ValueError("input cap")
    if time.time_ns() // 1_000_000 >= raw["deadline_ms"]:
        raise ValueError("forward expired")
    audit = config["audit_db"]
    # Reopening the broker cannot replay an ambiguous HTTP exchange. The
    # controller owns the budget; only the broker can observe HTTP contact.
    with closing(sqlite3.connect(audit)) as db, db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS contacts(attempt TEXT PRIMARY KEY,
            request_id TEXT NOT NULL, grant_id TEXT NOT NULL, run TEXT NOT NULL,
            possible_dispatch INTEGER NOT NULL, contacted INTEGER, http_status INTEGER,
            actual_microusd INTEGER, observed_statuses TEXT)""")
        # Old rows retain their last known status and unknown history.
        if "observed_statuses" not in {row[1] for row in db.execute("PRAGMA table_info(contacts)")}:
            db.execute("ALTER TABLE contacts ADD COLUMN observed_statuses TEXT")
        db.execute("""INSERT INTO contacts(attempt,request_id,grant_id,run,possible_dispatch,observed_statuses)
                      VALUES(?,?,?,?,1,'[]')""",
                   (raw["attempt"],raw["request_id"],policy["grant_id"],raw["request"]["run"]))
    observed_statuses = []

    def record_contact(status):
        # Stray bytes after an interim can confirm contact without a new code.
        if status is not None:
            observed_statuses.append(status)
        with closing(sqlite3.connect(audit)) as db, db:
            db.execute("""UPDATE contacts SET contacted=1, http_status=COALESCE(?,http_status),
                          observed_statuses=? WHERE attempt=?""",
                       (status, json.dumps(observed_statuses), raw["attempt"]))

    conn = connect()
    try:
        conn.response_class = partial(ProviderResponse, record_contact=record_contact)
        conn.request("POST", config["path"], body=data, headers={
            "Authorization": authorization, "Content-Type": "application/json"})
        res = conn.getresponse()
        if res.headers.defects:
            raise ValueError("defective provider headers")
        # Option A (owner Discord 1577483349897904139, 2026-12-01): on success
        # translate OpenAI prompt/completion counts to the two certified units.
        # Adjudication 5 (w23cand-adjudication5.md, findings A and B): a reply
        # declared 248 bytes and delivered 247 bytes of valid JSON. Check HTTP
        # framing before parsing. Error-body billing predates Option A: 5174225
        # priced the last conflicting usage on 302/403 before dropping the body.
        # Refuse every non-2xx with the full hold and unknown actual.
        # Adjudication 7: raw chunk handling on 204 could reach pricing.
        # These final POST statuses cannot carry usage, whatever fields or
        # stray bytes follow. Keep the contacted audit and full uncertain hold.
        if res.status in (204, 205, 304):
            raise ValueError("provider refused request")
        answer = provider_body(res)
        if not 200 <= res.status < 300:
            raise ValueError("provider refused request")
        # Adjudication 4 (w23cand-adjudication4.md): parse the entire UTF-8
        # reply as RFC 8259 JSON, including ignored members, before using any
        # counters. Both mapped values must be non-negative JSON integers
        # within their caps. Refusal leaves the dispatch audit actual NULL
        # and raises before handle can emit a settlement frame.
        text = answer.decode("utf-8")
        usage = PROVIDER_JSON.decode(text)["usage"]
        usage, reply_body = success_usage(text, usage, policy)
        cost = (usage["input_tokens"] * policy["input_microusd_per_token"]
                + usage["output_tokens"] * policy["output_microusd_per_token"])
        with closing(sqlite3.connect(audit)) as db, db:
            db.execute("UPDATE contacts SET actual_microusd=? WHERE attempt=?",(cost,raw["attempt"]))
        return {"attempt": raw["attempt"], "request_id": raw["request_id"],
                "actual_microusd": cost, "reply": {"status": res.status,
                "body": reply_body}}
    finally:
        conn.close()


def handle(client, config, connect, count_input, authorization, clamp_deadline=False):
    with client.makefile("rb") as reader:
        n = int.from_bytes(exact(reader, 4), "big")
        if n > FRAME:
            raise ValueError("frame limit")
        request = strict_loads(exact(reader, n))
        if clamp_deadline:
            left = request["deadline_ms"] / 1000 - time.time()
            if left <= 0:
                raise ValueError("expired exchange")
            signal.setitimer(signal.ITIMER_REAL, min(left, signal.getitimer(signal.ITIMER_REAL)[0]))
        reply = exchange(request, config, connect, count_input, authorization)
    data = json.dumps(reply).encode()
    client.sendall(len(data).to_bytes(4, "big") + data)


def main(config_path):
    config = strict_loads(Path(config_path).read_bytes())
    disable_thinking(config)
    origin = urlsplit(config["policy"]["origin"])
    if (origin.scheme != "https" or origin.netloc != origin.hostname or origin.path or origin.query
            or origin.fragment or not config["path"].startswith("/") or config["path"].startswith("//")):
        raise ValueError("broker endpoint")
    if not Path(config["audit_db"]).is_absolute():
        raise ValueError("broker audit path")
    # Independent broker-side approval of the exact policy, endpoint, adapter
    # and model counter. No key crosses the controller socket.
    counter = Path(config["token_counter"])
    if not counter.is_absolute() or not os.access(counter, os.X_OK):
        raise ValueError("missing model-specific counter")
    def count(data):
        proc = subprocess.run([counter], input=data, capture_output=True, check=True,
                              env={"PATH": "/usr/bin:/bin"}, timeout=4)
        return int(proc.stdout)

    os.umask(0o117)
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(SOCKET)
        server.listen(4)
        signal.signal(signal.SIGCHLD, signal.SIG_IGN)
        while True:
            client, _ = server.accept()
            if os.fork() == 0:
                server.close()
                signal.signal(signal.SIGCHLD, signal.SIG_DFL)
                signal.setitimer(signal.ITIMER_REAL, 60)
                try:
                    with client:
                        handle(client, config, lambda: http.client.HTTPSConnection(origin.hostname, timeout=60),
                               count, "Bearer " + os.environ["FOUNDRY_PROVIDER_KEY"], clamp_deadline=True)
                finally:
                    os._exit(0)
            client.close()


if __name__ == "__main__":
    main(sys.argv[1])
