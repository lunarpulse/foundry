"""Drive the production broker handler with in-memory HTTP replies and a fresh audit per case."""
from contextlib import closing, nullcontext
import hashlib
import http.client
import io
import json
from pathlib import Path
import runpy
import sqlite3
import subprocess
import sys
import tempfile
from unittest.mock import MagicMock, Mock, patch

HERE = Path(__file__).resolve().parent
fixture = runpy.run_path(str(HERE / "model_counters.py"))
handle = fixture["BROKER"]["handle"]
completion = runpy.run_path(str(HERE.parents[3] / "deploy/model-client.py"))["completion"]
policy = dict(grant_id="fixture", provider="fixture", model="inert", expires_at="2099-01-01T00:00:00Z",
              max_input_tokens=64, max_output_tokens=64, input_microusd_per_token=1, output_microusd_per_token=1)
binding = dict(token_limits=[64, 64])
request = dict(attempt="a", request_id="r", policy=policy, deadline_ms=4070908800000,
               request=dict(run="component", provider="fixture", body=json.dumps(dict(model="inert", messages=[], max_tokens=64))))


def request_wire(body):
    envelope = dict(request, request=dict(request["request"], body=json.dumps(body)))
    wire = json.dumps(envelope).encode()
    return len(wire).to_bytes(4, "big") + wire


class OpenPeer(io.BytesIO):
    """Supply every wire byte, then model an idle open peer without waiting."""

    def readinto(self, buffer):
        count = super().readinto(buffer)
        if not count:
            raise AssertionError("read past the last available byte on an open connection")
        return count


class StalledPeer(io.BytesIO):
    def __init__(self, data, before_timeout):
        super().__init__(data)
        self.before_timeout = before_timeout

    def readinto(self, buffer):
        count = super().readinto(buffer)
        if not count:
            self.before_timeout()
            raise TimeoutError("fixture stalled in headers")
        return count


def check(name, status, body, cost=None, expected_body=None, *, headers=None, refusal=None,
          prelude=b"", persistent=False, observed=None, status_line=None, history=None, stall=False,
          forbid_entity_read=False, through_bridge=True, json_error=None, indices=None,
          request_body=None, broker_options=None, expected_post=None, count_input=None, predispatch=None, wire=None):
    if headers is None:
        headers = f"Content-Length: {len(body)}\r\n".encode()
    if status_line is None:
        status_line = f"HTTP/1.1 {status} Fixture\r\n".encode()
    final = b"" if status is None else status_line + headers + b"\r\n" + body
    upstream = http.client.HTTPConnection("fixture.invalid")
    upstream.connect = Mock(side_effect=AssertionError("socket-free witness attempted to connect"))
    upstream.sock = Mock()
    peer = OpenPeer if persistent else io.BytesIO
    upstream.request = Mock(wraps=upstream.request)
    client = Mock()
    if wire is None:
        wire = request_wire(json.loads(request["request"]["body"]) if request_body is None else request_body)
    client.makefile.return_value = io.BytesIO(wire)
    with tempfile.TemporaryDirectory() as tmp:
        audit = Path(tmp) / "audit.sqlite"
        config = dict(policy=policy, path="/inert", audit_db=str(audit), **(broker_options or {}))
        counter = Mock(side_effect=count_input or (lambda _: 2))
        def before_timeout():
            with closing(sqlite3.connect(audit)) as db:
                row, = db.execute("SELECT contacted,http_status,observed_statuses,actual_microusd FROM contacts")
                assert row[:2] == observed and json.loads(row[2]) == history and row[3] is None, (name, row)
        stream = StalledPeer(prelude + final, before_timeout) if stall else peer(prelude + final)
        upstream.sock.makefile.return_value = io.BufferedReader(stream)
        # Framing and status refusals must precede even the first JSON decode.
        guard = patch.object(fixture["BROKER"]["PROVIDER_JSON"], "decode",
                             side_effect=AssertionError("parsed refused provider body"))
        try:
            no_body = status in (204, 205, 304)
            body_guard = patch.dict(handle.__globals__, provider_body=Mock(side_effect=AssertionError("read forbidden body")))
            with (guard if refusal or not 200 <= status < 300 else nullcontext(),
                  body_guard if no_body else nullcontext(),
                  patch.object(http.client.HTTPResponse, "read", side_effect=AssertionError("read refused entity"))
                  if forbid_entity_read else nullcontext()):
                handle(client, config, lambda: upstream, counter, "fixture")
        except (ValueError, http.client.HTTPException, TimeoutError) as exc:
            assert isinstance(exc, TimeoutError) == stall, (name, exc)
            if predispatch:
                assert str(exc) == predispatch and not audit.exists(), (name, exc)
                upstream.request.assert_not_called()
                client.sendall.assert_not_called()
                if expected_post is None:
                    counter.assert_not_called()
                else:
                    counter.assert_called_once_with(expected_post)
                print(name, "refused before dispatch:", predispatch)
                return
            if cost is not None:
                raise
            if refusal:
                assert refusal in str(exc), (name, exc)
            if json_error:
                assert json_error in str(exc), (name, exc)
            client.sendall.assert_not_called()
        else:
            assert cost is not None, f"{name}: unexpected settlement"
            client.sendall.assert_called_once()
            packet, = client.sendall.call_args.args
            assert int.from_bytes(packet[:4], "big") == len(packet) - 4
            frame = json.loads(packet[4:])
            assert (frame["request_id"], frame["attempt"], frame["actual_microusd"]) == ("r", "a", cost)
            assert frame["reply"]["status"] == status and frame["reply"]["body"].encode() == expected_body
            if through_bridge and 200 <= status < 300:
                events, pending = completion(frame["reply"]["body"].encode(), binding)
                if indices is not None:
                    first = json.loads(events.splitlines()[0].removeprefix(b"data: "))
                    calls = first["choices"][0]["delta"]["tool_calls"]
                    assert [call["index"] for call in calls] == indices
                    assert [call["id"] for call in calls] == pending
        upstream.request.assert_called_once()
        if expected_post is not None:
            counter.assert_called_once_with(expected_post)
            assert upstream.request.call_args.kwargs["body"] == expected_post
        assert upstream.sock is None
        with closing(sqlite3.connect(audit)) as db:
            contact, code = observed if observed is not None else (1 if status is not None else None, status)
            row, = db.execute("SELECT * FROM contacts")
            assert row[:-1] == ("a", "r", "fixture", "component", 1, contact, code, cost), name
            statuses = json.loads(row[-1])
            assert (statuses[-1] if statuses else None) == code, name
            if history is not None:
                assert statuses == history, (name, statuses)
    print(name, "refused, audit actual NULL, zero frames" if cost is None else f"settled {cost}, body matched")


def main(source):
    legacy = json.loads(source.read_bytes())["turns"]
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        translated = directory / "openai.json"
        fixture["openai_fixture"](source, translated)
        turns = json.loads(translated.read_bytes())["turns"]
        for i, (old, new) in enumerate(zip(legacy, turns, strict=True)):
            original = json.dumps(old["response"]).encode()
            check(f"legacy turn {i+1}", 200, original, 3, original)
            body = json.dumps(new["response"]).encode()
            usage = json.dumps(new["response"]["usage"]).encode()
            expected = (b'{"input_tokens":2,"output_tokens":7}', b'{"input_tokens":1,"output_tokens":0}')[i]
            assert body.count(usage) == 1
            check(f"OpenAI turn {i+1}", 200, body, (9, 1)[i], body.replace(usage, expected))
        for case in fixture["MALFORMED_USAGE"]:
            path = directory / (case + ".json")
            fixture["malformed_fixture"](translated, path, case)
            turn, = json.loads(path.read_bytes())["turns"]
            body = turn["response_wire"].encode()
            if case == "total-nan":
                assert hashlib.sha256(body).hexdigest() == "68c204ade92fdd61ee59041a98c0a1fa4bbe34f2747f53b4dbbd7a4ad213b472"
            check(case, 200, body)
        for case in fixture["ADJUDICATION5_CASES"]:
            path = directory / (case + ".json")
            fixture["adjudication5_fixture"](translated, path, case)
            turn, = json.loads(path.read_bytes())["turns"]
            body = turn["response_wire"].encode()
            if case == "truncated-200":
                assert hashlib.sha256(body).hexdigest() == "12288c6665b55497f2d1bcf908365fe8eef957f97fd92cb16255585b80857ebc"
                headers = f"Content-Length: {turn['content_length']}\r\n".encode()
                check(case, 200, body, headers=headers, refusal="incomplete provider reply")
                check("truncated 403 before status", 403, body, headers=headers, refusal="incomplete provider reply")
            else:
                assert body.count(b'"input_tokens":') == 2
                check(case, turn["status"], body, refusal="provider refused request")
                check(case + " same bytes on 200", 200, body)

        chunk_errors = {"chunked-no-zero": "IncompleteRead", "chunked-bad-size": "invalid chunk-size line",
                        "chunked-bad-delimiter": "invalid chunk delimiter", "chunked-short-trailer": "incomplete chunk trailer"}
        for case in fixture["CHUNK_CONTROLS"] + fixture["CHUNK_REFUSALS"]:
            path = directory / (case + ".json")
            fixture["chunked_fixture"](source, path, case)
            for i, turn in enumerate(json.loads(path.read_bytes())["turns"]):
                data = turn["response_wire"].encode()
                header = f"Transfer-Encoding: {turn['transfer_encoding']}\r\n".encode()
                if case in chunk_errors:
                    check(case, 200, data, headers=header, refusal=chunk_errors[case])
                else:
                    check(f"{case} turn {i+1}", 200, data, 3, json.dumps(legacy[i]["response"]).encode(), headers=header)

    body = json.dumps(legacy[-1]["response"]).encode()
    chunked = b"Transfer-Encoding: chunked\r\n"
    chunk = f"{len(body):x}\r\n".encode() + body + b"\r\n"
    check("close delimited", 200, body, 3, body, headers=b"")
    check("chunked", 200, chunk + b"0\r\n\r\n", 3, body, headers=chunked)
    check("missing final chunk", 200, chunk, headers=chunked, refusal="IncompleteRead")
    check("short chunk", 200, chunk[:-3], headers=chunked, refusal="IncompleteRead")
    check("chunk extensions and trailers", 200,
          f'{len(body):X} \t; id = "x;\\"y"\r\n'.encode() + body +
          b"\r\n00;done\r\nX-Note: a b\t\r\nX-End:\r\n\r\n", 3, body, headers=chunked)
    check("bare LF on size", 200, chunk.replace(b"\r\n", b"\n", 1) + b"0\r\n\r\n",
          headers=chunked, refusal="invalid chunk-size line")
    check("unterminated empty trailer", 200, chunk + b"0\r\n", headers=chunked, refusal="incomplete chunk trailer")
    check("bare LF on trailer", 200, chunk + b"0\r\nX-Note: x\n\r\n", headers=chunked, refusal="chunk trailer")
    check("partial trailer field", 200, chunk + b"0\r\nX-Note: x", headers=chunked, refusal="chunk trailer")
    check("OWS inside coding token", 200, chunk + b"0\r\n\r\n",
          headers=b"Transfer-Encoding: chun\tked\r\n", refusal="unsupported reply framing")
    limit = body.ljust(65536)
    check("exact body limit", 200, limit, 3, limit)
    check("exact chunked body limit", 200, b"10000\r\n" + limit + b"\r\n0\r\n\r\n", 3, limit, headers=chunked)
    check("exact limit without final CRLF", 200, b"10000\r\n" + limit + b"\r\n0\r\n",
          headers=chunked, refusal="incomplete chunk trailer")
    check("oversize close delimited", 200, limit + b" ", headers=b"", refusal="reply limit")
    check("oversize chunked", 200, b"10001\r\n" + limit + b" \r\n0\r\n\r\n", headers=chunked, refusal="reply limit")
    check("ambiguous framing", 200, chunk + b"0\r\n\r\n", headers=chunked + b"Content-Length: 1\r\n",
          refusal="unsupported reply framing")
    length = f"Content-Length: {len(body)}\r\n".encode()
    padded_length = f"Content-Length:\t {len(body)} \t\r\n".encode()
    check("length with OWS", 200, body, 3, body, headers=padded_length)
    check("short length with OWS", 200, body[:-1], headers=padded_length, refusal="incomplete provider reply")
    check("matching length list with OWS", 200, body, 3, body,
          headers=f"Content-Length: {len(body)} \t,\t {len(body)} \t\r\n".encode())
    check("repeated matching length", 200, body, 3, body, headers=length * 2)
    check("conflicting length", 200, body, headers=length + b"Content-Length: 1\r\n", refusal="conflicting content lengths")
    check("invalid length", 200, body, headers=b"Content-Length: -1\r\n", refusal="invalid content length")

    # Preserve bytes on either side of usage, including a nested usage name,
    # UTF-8, escaped names, CRLF and the original exponent spelling.
    choices = json.dumps(turns[-1]["response"]["choices"]).encode()
    prefix = b'{\r\n "nested":{"usage":"caf\xc3\xa9"}, "choices":' + choices + br', "us\u0061ge" : '
    suffix = b',\t"extra":1.00E+4 }\r\n'
    usage = br'{"pr\u006fmpt_tokens":1,"completion_tokens":0,"extra":[null,"NaN"]}'
    check("byte preservation", 200, prefix + usage + suffix, 1,
          prefix + b'{"input_tokens":1,"output_tokens":0}' + suffix)
    legacy_usage = b'{"input_tokens":1,"output_tokens":0}'
    for literal in (b'NaN', b'Infinity', b'-Infinity'):
        check("OpenAI extra " + literal.decode(), 200, prefix + usage.replace(b'null', literal) + suffix)
        for status in (200, 403):
            check(f"legacy {status} extra {literal.decode()}", status,
                  prefix + legacy_usage + suffix.replace(b'1.00E+4', literal))
    for status in (302, 403, 500):
        check(f"legacy {status}", status, prefix + legacy_usage + suffix, refusal="provider refused request")
    duplicate = prefix + legacy_usage + b', "usage":{"input_tokens":2,"output_tokens":1}' + suffix
    for status in (200, 302, 403):
        check(f"conflicting top-level usage {status}", status, duplicate)
    check("OpenAI 403", 403, prefix + usage + suffix)
    for literal in (b'+1', b'01', b'undefined'):
        check("invalid JSON literal " + literal.decode(), 200, prefix + usage.replace(b'null', literal) + suffix)
    for axis in ("prompt_tokens", "completion_tokens"):
        for value in (1.0, True, "1", -1, 65):
            counts = {"prompt_tokens": 1, "completion_tokens": 0, axis: value}
            check(f"{axis}={value!r}", 200, prefix + json.dumps(counts).encode() + suffix)

    with tempfile.TemporaryDirectory() as tmp:
        for case in (*fixture["INTERIM_CONTROLS"], *fixture["BOUNDARY_CASES"]):
            path = Path(tmp) / (case + ".json")
            generate = "chunked_fixture" if case in fixture["INTERIM_CONTROLS"] else "boundary_fixture"
            fixture[generate](source, path, case)
            for i, turn in enumerate(json.loads(path.read_bytes())["turns"]):
                data = turn["response_wire"].encode()
                headers = (chunked if "transfer_encoding" in turn else
                           f"Content-Length: {turn['content_length']}\r\n".encode())
                if "response" in turn:
                    prelude = (f"HTTP/1.1 {turn['interim_status']} Fixture\r\nX-Fixture: interim\r\n\r\n".encode()
                               if "interim_status" in turn else b"")
                    check(f"{case} turn {i+1}", 200, data, 3, json.dumps(legacy[i]["response"]).encode(),
                          headers=headers, prelude=prelude, persistent=True)
                else:
                    check(case, turn["status"], data, headers=headers, refusal="provider refused request")

    check("205 Reset Content", 205, b"", headers=chunked, refusal="provider refused request", persistent=True)
    interim = b"HTTP/1.1 103 Early Hints\r\n"
    check("multiple interim responses", 200, body, 3, body, prelude=(interim + b"\r\n") * 2, persistent=True,
          history=[103, 103, 200])
    check("103 then final 403", 403, body, prelude=interim + b"\r\n", refusal="provider refused request")
    for name, prelude, refusal, observed in (
        ("interim without final", interim + b"\r\n", "closed connection", 103),
        ("too many interim responses", (interim + b"\r\n") * 101, "interim response limit", 103),
        ("bare LF on interim status", b"HTTP/1.1 100 Continue\n\r\n", "malformed provider status", "raw:100"),
        ("bare LF on interim headers", interim + b"\n", "invalid interim header", 103),
        ("unterminated interim headers", interim + b"X-Fixture: interim\r\n", "invalid interim header", 103),
        ("framed interim", interim + b"Content-Length: 0\r\n\r\n", "body framing on interim response", 103),
    ):
        check(name, None, b"", prelude=prelude, refusal=refusal, observed=(1, observed))

    with tempfile.TemporaryDirectory() as tmp:
        for case, (_, expected) in fixture["STATUS_CASES"].items():
            path = Path(tmp) / (case + ".json")
            fixture["status_fixture"](source, path, case)
            turn, = json.loads(path.read_bytes())["turns"]
            check(case, None, b"", prelude=(turn["response_head"] + turn["response_wire"]).encode(),
                  persistent=True, observed=(1, expected),
                  refusal="unsupported informational" if expected == 101 else "malformed provider status")

    check("101 stops at status line", None, b"", prelude=b"HTTP/1.1 101\r\n", persistent=True,
          observed=(1, 101), refusal="unsupported informational")
    check("interim with stray body", 200, body, prelude=interim + b"\r\nstray bytes\r\n",
          observed=(1, 103), refusal="malformed provider status")
    check("interim with transfer coding", 200, body, prelude=interim + chunked + b"\r\n",
          observed=(1, 103), refusal="body framing on interim response")
    for name, line, observed in (
        ("missing protocol", b"200 OK\r\n", "raw:200"),
        ("unknown status", b"garbage\r\n", None),
        ("missing version separator", b"HTTP/1.1200 OK\r\n", "raw:200"),
        ("missing reason separator", b"HTTP/1.1 200OK\r\n", "raw:200OK"),
        ("malformed interim before valid final", b"HTTP/1.1 +103 Early Hints\r\n", "raw:+103"),
        ("malformed final after interim", interim + b"\r\nHTTP/1.1 +200 OK\r\n", "raw:+200"),
    ):
        check(name, 200, body, prelude=line, observed=(1, observed), refusal="malformed provider status")
    # The status can end immediately in CRLF on either an interim or a final.
    check("status without reason phrase", 200, body, 3, body, persistent=True,
          prelude=b"HTTP/1.1 103\r\n\r\n", status_line=b"HTTP/1.1 200\r\n")

    header_errors = {"header-stall-200": "fixture stalled", "header-stall-103-200": "fixture stalled",
                     "header-conflicting-length": "conflicting content lengths",
                     "header-parser-defect": "defective provider headers"}
    with tempfile.TemporaryDirectory() as tmp:
        for case in fixture["HEADER_CASES"]:
            path = Path(tmp) / (case + ".json")
            fixture["header_fixture"](source, path, case)
            turn, = json.loads(path.read_bytes())["turns"]
            check(case, None, b"", prelude=(turn["response_head"] + turn["response_wire"]).encode(),
                  stall=turn.get("stall_headers", False), observed=(1, 200),
                  history=[103, 200] if case == "header-stall-103-200" else [200],
                  forbid_entity_read=True, refusal=header_errors[case])
    check("repeated transfer coding", 200, chunk + b"0\r\n\r\n", headers=chunked * 2,
          refusal="unsupported reply framing", history=[200], forbid_entity_read=True)

    with tempfile.TemporaryDirectory() as tmp:
        for case in fixture["LINE_CASES"]:
            path = Path(tmp) / (case + ".json")
            fixture["line_fixture"](source, path, case)
            turn, = json.loads(path.read_bytes())["turns"]
            stall = case == "first-status-stall"
            if stall:
                assert turn["response_head"] == "HTTP/1" and turn["response_wire"] == ""
                code, error = None, "fixture stalled"
            else:
                assert turn["response_wire"].encode() == body
                if case == "status-bare-lf":
                    code, error = "raw:200", "malformed provider status"
                else:
                    code, error = 200, "defective provider headers"
            check(case, None, b"", prelude=(turn["response_head"] + turn["response_wire"]).encode(),
                  stall=stall, observed=(1, code), history=[] if stall else [code],
                  forbid_entity_read=True, refusal=error)
    check("silent peer timeout", None, b"", stall=True, observed=(None, None), history=[],
          forbid_entity_read=True, refusal="fixture stalled")
    check("bare CR on final status", 200, body, status_line=b"HTTP/1.1 200 OK\r",
          observed=(1, "raw:200"), history=["raw:200"], forbid_entity_read=True, refusal="malformed provider status")
    for name, field in (("field name with space", b"X Field: a\r\n"), ("folded field", b" folded\r\n"),
                        ("control in field value", b"X-Field: a\x00b\r\n"), ("bare LF separator", b"\n")):
        check(name, 200, body, headers=length + field, history=[200], forbid_entity_read=True,
              refusal="defective provider headers")

    assert len(body) == 176
    with tempfile.TemporaryDirectory() as tmp:
        for case in fixture["LENGTH_CASES"]:
            path = Path(tmp) / (case + ".json")
            fixture["length_fixture"](source, path, case)
            sample = json.loads(path.read_bytes())["turns"]
            for i, turn in enumerate(sample):
                status_line, fields = turn["response_head"].encode().split(b"\r\n", 1)
                assert status_line == b"HTTP/1.1 200 OK" and fields.endswith(b"\r\n\r\n")
                headers = fields[:-2]
                entity = turn["response_wire"].encode()
                if case in fixture["LENGTH_WIDTHS"]:
                    value = headers.removeprefix(b"Content-Length:").strip()
                    assert value == str(len(entity)).zfill(fixture["LENGTH_WIDTHS"][case]).encode()
                    if case == "length-pad-65519":
                        assert len(headers) == 65536
                if case in ("length-conflict", "length-over"):
                    assert entity == body
                    error = "reply limit" if case == "length-over" else "conflicting content lengths"
                    check(case, 200, entity, headers=headers, persistent=True, history=[200],
                          forbid_entity_read=True, refusal=error)
                else:
                    check(f"{case} turn {i+1}", 200, entity, 3, json.dumps(legacy[i]["response"]).encode(),
                          headers=headers, persistent=True, history=[200])

    digits = b"176".zfill(65530)
    assert fixture["BROKER"]["content_length"](digits.decode()) == 176
    print("65530-digit parsed field value equals 176")
    for width in (65520, 65530):
        check(f"{width}-digit field exceeds line limit", 200, body, headers=b"Content-Length:" + digits[-width:] + b"\r\n",
              history=[200], forbid_entity_read=True, refusal="header line")
    decoder = fixture["BROKER"]["PROVIDER_JSON"]
    for width in (1, 4301, 65519):
        with patch.object(decoder, "decode", wraps=decoder.decode) as decode:
            check(f"all-zero length width {width}", 200, body, headers=b"Content-Length:" + b"0" * width + b"\r\n",
                  persistent=True, history=[200])
            decode.assert_called_once_with("")
    for name, value, error in (
        ("long significant decimal", b"9" * 4301, "reply limit"),
        ("conflicting oversized lengths", b"65537, 65538", "conflicting content lengths"),
        ("nondigit after padding", b"0" * 4301 + b"x176", "invalid content length"),
        ("empty length list member", b"176, ", "invalid content length"),
    ):
        check(name, 200, body, headers=b"Content-Length: " + value + b"\r\n", history=[200],
              forbid_entity_read=True, refusal=error)
    check("65530-digit hexadecimal chunk", 200, b"B0".zfill(65530) + b"\r\n" + body + b"\r\n"
          + b"0" * 4301 + b"\r\n\r\n", 3, body, headers=chunked, persistent=True)
    check("long significant hex", 200, b"f" * 4301 + b"\r\n", headers=chunked, refusal="reply limit")
    check("chunk exceeds remaining budget", 200, chunk + b"10000\r\n", headers=chunked, refusal="reply limit")

    # Compare the generated HTTP bodies to the sealed OpenAI final turn.
    response = turns[-1]["response"]
    original = json.dumps(response).encode()
    counts = json.dumps(response["usage"]).encode()
    expected = original.replace(counts, b'{"input_tokens":1,"output_tokens":0}')
    assert hashlib.sha256(expected).hexdigest() == "78947b7b495122c448269b15e32b8721960607758d23f8e04bf05267706e8fee"
    with tempfile.TemporaryDirectory() as tmp:
        reference = Path(tmp) / "openai.json"
        fixture["openai_fixture"](source, reference)
        for case in fixture["INTEGER_CASES"]:
            path = Path(tmp) / (case + ".json")
            fixture["integer_fixture"](reference, path, case)
            entity = json.loads(path.read_bytes())["turns"][-1]["response_wire"].encode()
            # Inspect integer spellings independently of the production hook.
            usage = json.loads(entity, parse_int=str)["usage"]
            if case in fixture["INTEGER_WIDTHS"]:
                assert usage["reference"] == "7" * fixture["INTEGER_WIDTHS"][case]
            elif case == "integer-nested":
                assert usage["reference"] == [{"values": ["-" + "7" * 5000]}]
            elif case == "integer-padded":
                assert b" " * 5000 + b"1," in entity and usage["prompt_tokens"] == "1"
            else:
                assert usage["prompt_tokens"] == "7" * 5000
                check(case, 200, entity, history=[200], json_error="usage mismatch")
                continue
            check(case, 200, entity, 1, expected, history=[200])

    parse_int = decoder.parse_int
    for sign in ("", "-"):
        assert parse_int(sign + "0" * 5000 + "1") == (-1 if sign else 1)
        assert parse_int(sign + "7" * 300) == int(sign + "7" * 300)
        for size in (301, 5000):
            oversized = parse_int(sign + "0" * 97 + "7" * size)
            assert isinstance(oversized, fixture["BROKER"]["OversizedInteger"])
            assert oversized.significant_digits == size
    for invalid in ("", "-", "+1", "1_0", "١", "０"):
        try:
            parse_int(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(invalid)
    print("integer hook exact through 300 digits, sentinel above cap, padded magnitude and ASCII checked")
    normalized = str(parse_int("1".zfill(5001))).encode()
    check("canonical wire count from zero-padded digits", 200,
          original.replace(b'"prompt_tokens": 1', b'"prompt_tokens": ' + normalized), 1, expected, history=[200])
    check("zero-prefixed billable integer on wire", 200,
          original.replace(b'"prompt_tokens": 1', b'"prompt_tokens": ' + b"0" * 5000 + b"1"),
          history=[200], json_error="Expecting ',' delimiter")
    for entity, field in ((original, b'"completion_tokens": 0'), (expected, b'"input_tokens":1'),
                          (expected, b'"output_tokens":0')):
        key, _ = field.split(b":")
        assert entity.count(field) == 1
        check("oversized " + key.decode(), 200, entity.replace(field, key + b":" + b"7" * 5000),
              history=[200], json_error="usage mismatch")
    for literal in (b"1." + b"2" * 5000, b"1e+" + b"9" * 5000):
        check("ignored long " + ("fraction" if b"." in literal else "exponent"), 200,
              original.replace(b'"total_tokens": 1', b'"total_tokens": ' + literal), 1, expected, history=[200])
    check("invalid escape after oversized integer", 200,
          original.replace(b'"total_tokens": 1', b'"total_tokens": ' + b"7" * 5000 + br', "bad":"\q"'),
          history=[200], json_error="Invalid \\escape")
    # A retained extension tests the broker's frame directly. Its bytes must
    # survive translation or legacy pass-through even outside the usage span.
    extra = br'"m\u0065ta":[{"n":' + b"8" * 5000 + b'}],'
    for name, entity in (("translated", original), ("legacy", expected)):
        check(name + " preserved large integer", 200, b"{" + extra + entity[1:], 1,
              b"{" + extra + expected[1:], history=[200], through_bridge=False)


    bridge_translation_cases()
    config_file_cases()
    duplicate_wire_cases()


def bridge_translation_cases():
    # Independent expected bytes keep punctuation-adjacent whitespace, Unicode,
    # escaped keys, decimal spellings, nested indices and lookalike paths.
    call = br'"type":"function","function":{"index":5,"name":"read","arguments":"{}"}'
    raw_calls = [br'{ "i\u006edex" : 81 ' + b',\t' + call + b',"id":"a"}',
                 b'{' + call + b' ,\r\n"index":-0 \t, "id":"b"}',
                 b'{"id":"c",' + call + b' , "index":2e0  }']
    clean_calls = [b'{  \t' + call + b',"id":"a"}',
                   b'{' + call + b' \r\n \t, "id":"b"}',
                   b'{"id":"c",' + call + b'    }']
    message = br'"index":0,"finish_reason":"tool_calls","m\u0065ssage":{"role":"assistant","tool_calls":'
    choice = b'{' + message + b'[' + b','.join(raw_calls) + b']}}'
    clean = b'{' + message + b'[' + b','.join(clean_calls) + b']}}'
    top = '{"é":{"tool_calls":[{"index":7}]},"number":1E+01,"choices":['.encode()
    tail = b'], "usage": {"input_tokens":2, "output_tokens":1}}\r\n'
    check("indexed legacy calls and positional SSE", 200, top + choice + tail, 3, top + clean + tail,
          indices=[0, 1, 2])
    check("index-free legacy calls exact", 200, top + clean + tail, 3, top + clean + tail, indices=[0, 1, 2])
    openai = b'], "usage": {"prompt_tokens":2,"completion_tokens":1,"index":91}}\r\n'
    mapped = b'], "usage": {"input_tokens":2,"output_tokens":1}}\r\n'
    check("indexed OpenAI calls and positional SSE", 200, top + choice + openai, 3,
          top + clean + mapped, indices=[0, 1, 2])
    check("usage before escaped choices", 200,
          br'{"usage":{"completion_tokens":1,"prompt_tokens":2},"ch\u006fices":[' + choice + b']}',
          3, br'{"usage":{"input_tokens":2,"output_tokens":1},"ch\u006fices":[' + clean + b']}',
          indices=[0, 1, 2])
    single = b'{"message":{"tool_calls":[{ "index":9 },{"id":"x"},null]}}'
    check("all choices and single-member call", 200, top + choice + b',' + single + tail, 3,
          top + clean + b',' + single.replace(b'"index":9', b'') + tail, through_bridge=False)
    for key, target in ((b"choices", b'"choices":'), (b"message", br'"m\u0065ssage":'),
                        (b"tool_calls", b'"tool_calls":[' + raw_calls[0]),
                        (b"index", br'"i\u006edex" :')):
        body = (top + choice + tail).replace(target, b'"' + key + b'":null,' + target, 1)
        check("duplicate tool path " + key.decode(), 200, body, history=[200], json_error="ambiguous")
    turn2 = {"model": "inert", "messages": [
        {"role": "assistant", "tool_calls": [{"id": "a", "type": "function",
                                             "function": {"name": "read", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "a", "content": "fixture"}], "max_tokens": 64}
    plain = json.dumps(turn2, separators=(",", ":")).encode()
    injected = plain[:-1] + b',"thinking":{"type":"disabled"}}'
    for label, options, sent in (("absent", {}, plain), ("false", {"disable_thinking": False}, plain),
                                 ("true", {"disable_thinking": True}, injected)):
        check("counted and forwarded thinking " + label, 200, top + clean + tail, 3, top + clean + tail,
              request_body=turn2, broker_options=options, expected_post=sent)
    check("thinking injection exceeds counter cap", 200, b"", request_body=turn2,
          broker_options={"disable_thinking": True}, expected_post=injected,
          count_input=lambda data: 64 if data == plain else 65, predispatch="input cap")
    check("explicit agent thinking", 200, b"", request_body=dict(turn2, thinking={"type": "enabled"}),
          broker_options={"disable_thinking": True}, predispatch="unsupported billable request")
    for value in (None, 0, 1, "false", {}):
        check(f"invalid disable_thinking {value!r}", 200, b"", broker_options={"disable_thinking": value},
              predispatch="disable_thinking must be boolean")
    error = b'{"error":{"message":"The reasoning_content in the thinking mode must be passed back to the API"}}'
    check("thinking turn two 400", 400, error, refusal="provider refused request",
          history=[400], request_body=turn2, expected_post=plain)


def config_file_cases():
    broker = fixture["BROKER"]
    broker_path = broker["__file__"]
    # Run the actual CLI. Any attempted socket construction fails the probe
    # before the OS can allocate a socket, even if bind would otherwise fail.
    guarded_cli = """
import runpy, sys
def guard(event, args):
    if event.startswith("socket."):
        raise AssertionError("unexpected socket operation: " + event)
sys.addaudithook(guard)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        config_path, audit = root / "config.json", root / "audit.sqlite"
        counter = root / "counter"
        counter.write_text('#!/bin/sh\ncat > "$0.bytes"\nwc -c < "$0.bytes"\n')
        counted = root / "counter.bytes"
        counter.chmod(0o700)
        approved = dict(policy, origin="https://fixture.invalid", max_input_tokens=84,
                        input_microusd_per_token=2, output_microusd_per_token=3)
        config = dict(policy=approved, path="/inert", token_counter=str(counter), audit_db=str(audit))
        raw = json.dumps(config, separators=(",", ":"))
        for name, before, after in (
            ("true then false", "{", '{"disable_thinking":true,"disable_thinking":false,'),
            ("false then true", "{", '{"disable_thinking":false,"disable_thinking":true,'),
            ("duplicate path", '"path":', '"path":"/inert","path":'),
            ("nested policy", '"origin":', '"origin":"https://other.invalid","origin":'),
            ("escaped setting", "{", r'{"disable_thinking":true,"disable\u005Fthinking":false,'),
            ("escaped invalid setting", "{", r'{"disable_think\u0069ng":null,"disable_thinking":true,'),
        ):
            config_path.write_text(raw.replace(before, after, 1))
            proc = subprocess.run([sys.executable, "-IB", "-c", guarded_cli, broker_path, str(config_path)],
                                  capture_output=True, timeout=5)
            assert proc.returncode > 0 and proc.stderr.splitlines()[-1:] == [
                b"ValueError: ambiguous JSON object: duplicate key"], (name, proc)
            assert not audit.exists() and not counted.exists(), name
            print("disk config", name, "refused at startup, zero binds and audit rows")

        for setting, cap in ((None, 84), (False, 84), (True, 115), (True, 84)):
            approved["max_input_tokens"] = cap
            if setting is not None:
                config["disable_thinking"] = setting
            config_path.write_text(json.dumps(config))
            disk_request(config_path, approved, setting, cap, counted, audit)
            counted.unlink()
            audit.unlink(missing_ok=True)


def disk_request(config_path, approved, setting, cap, counted, audit):
    # Exercise one production child in memory. The real executable counter
    # records stdin, and the HTTP connection writes the broker's POST to a mock.
    broker = fixture["BROKER"]
    plain = b'{"model":"inert","messages":[{"role":"user","content":"fixture15"}],"max_tokens":64}'
    expected = plain[:-1] + b',"thinking":{"type":"disabled"}}' if setting else plain
    assert len(expected) == (115 if setting else 84)
    envelope = dict(request, policy=approved, request=dict(request["request"], body=plain.decode()))
    raw = json.dumps(envelope).encode()
    client = MagicMock()
    client.makefile.return_value = io.BytesIO(len(raw).to_bytes(4, "big") + raw)
    listener = MagicMock()
    listener.__enter__.return_value = listener
    listener.accept.side_effect = [(client, None), StopIteration]
    body = b'{"usage":{"input_tokens":2,"output_tokens":3}}'
    upstream = http.client.HTTPConnection("fixture.invalid")
    upstream.connect = Mock(side_effect=AssertionError("unexpected connect"))
    upstream.sock = Mock()
    upstream.sock.makefile.return_value = io.BytesIO(
        f"HTTP/1.1 200 OK\r\nContent-Length: {len(body)}\r\n\r\n".encode() + body)
    upstream.request = Mock(wraps=upstream.request)
    child = Mock(wraps=broker["os"])
    child.X_OK = broker["os"].X_OK
    child.environ = {"FOUNDRY_PROVIDER_KEY": "fixture"}
    child.umask = Mock()
    child.fork.return_value = 0
    child._exit = Mock()
    signals = Mock()
    signals.getitimer.return_value = (60, 0)
    with (patch.dict(broker["main"].__globals__, os=child, signal=signals),
          patch.object(broker["socket"], "socket", return_value=listener),
          patch.object(http.client, "HTTPSConnection", return_value=upstream)):
        try:
            broker["main"](config_path)
        except StopIteration:
            assert len(expected) <= cap
        except ValueError as exc:
            assert len(expected) > cap and str(exc) == "input cap", exc
    listener.bind.assert_called_once_with(broker["SOCKET"])
    listener.listen.assert_called_once()
    assert counted.read_bytes() == expected
    if len(expected) <= cap:
        upstream.request.assert_called_once()
        assert upstream.request.call_args.kwargs["body"] == expected
        client.sendall.assert_called_once()
        packet, = client.sendall.call_args.args
        assert int.from_bytes(packet[:4], "big") == len(packet) - 4
        frame = json.loads(packet[4:])
        assert frame == dict(attempt="a", request_id="r", actual_microusd=13,
                             reply=dict(status=200, body=body.decode()))
        with closing(sqlite3.connect(audit)) as db:
            row, = db.execute("SELECT possible_dispatch,contacted,observed_statuses,actual_microusd FROM contacts")
            assert row == (1, 1, "[200]", 13)
        result = "settled 13"
    else:
        upstream.request.assert_not_called()
        client.sendall.assert_not_called()
        assert not audit.exists()
        result = "refused before dispatch"
    print("disk config", "absent" if setting is None else str(setting).lower(),
          f"cap {cap}: bound, counted {len(expected)} bytes,", result)


def duplicate_wire_cases():
    for label, extra in (("top-level", b'"extra":0,"extra":1'),
                         ("nested escaped", br'"nested":[{"tag":1,"t\u0061g":2}]')):
        reply = b'{' + extra + b',"usage":{"input_tokens":2,"output_tokens":1}}'
        check("duplicate reply " + label, 200, reply, history=[200], json_error="duplicate key")

    frame = json.dumps(request).encode()
    inner = dict(request["request"], body=r'{"mod\u0065l":"other",' + request["request"]["body"][1:])
    for label, raw in (("controller frame", b'{"attempt":"other",' + frame[1:]),
                       ("embedded request", json.dumps(dict(request, request=inner)).encode())):
        check("duplicate " + label, 200, b"", wire=len(raw).to_bytes(4, "big") + raw,
              predispatch="ambiguous JSON object: duplicate key")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
