"""Socket-free checks of the loopback conversion, framing and pinned CLI config."""
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

bridge = runpy.run_path("deploy/model-client.py")
encode = bridge["encode"]
binding = dict(run="case", provider="fixture", model="inert", budget_scope=["w32"],
               token="synthetic", token_limits=[64, 64])
req = dict(model="inert", messages=[dict(role="user", content="read")], tools=[],
           stream=True, stream_options={"include_usage": True})
body = bridge["broker_body"](encode(req), binding, [])
assert json.loads(body) == dict(model="inert", messages=req["messages"], tools=[], max_tokens=64)
call = dict(id="t1", type="function", function=dict(name="Read", arguments='{"file_path":"fixture.txt"}'))
def answer(message, finish):
    return encode(dict(choices=[dict(index=0, message=dict(role="assistant", **message), finish_reason=finish)],
                       usage=dict(input_tokens=2, output_tokens=1)))

wire, pending = bridge["completion"](answer(dict(tool_calls=[call]), "tool_calls"), binding)
assert pending == ["t1"] and json.loads(wire.splitlines()[0][6:])["choices"][0]["delta"]["tool_calls"] == [dict(call,index=0)]
continuation = dict(req, messages=req["messages"] + [dict(role="tool", content="data", tool_call_id="t1")])
assert json.loads(bridge["broker_body"](encode(continuation), binding, pending))["messages"] == continuation["messages"]
final = answer(dict(content="fixture"), "stop")
events, pending = bridge["completion"](final, binding)
assert not pending and events.endswith(b"data: [DONE]\n\n")
assert json.loads(events.splitlines()[2][6:])["usage"] == {"prompt_tokens":2,"completion_tokens":1}

def refused(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("expected rejection")

for change in ({"model":"elsewhere"}, {"stream":False}, {"temperature":1}, {"stream_options":{}}):
    refused(bridge["broker_body"], encode({**req, **change}), binding, [])
refused(bridge["broker_body"], encode(req), binding, ["t1"])
refused(bridge["completion"], answer(dict(content="truncated"), "length"), binding)
for usage in ({"input_tokens":2}, {"input_tokens":True,"output_tokens":1},
              {"input_tokens":2,"output_tokens":65}, {"prompt_tokens":2,"completion_tokens":1}):
    refused(bridge["completion"], encode({**json.loads(final), "usage":usage}), binding)

class UnixDouble:
    def __init__(self, reply):
        self.reply = io.BytesIO(reply)
        self.writes = []
    def __enter__(self):
        return self
    def __exit__(self, *_):
        pass
    def connect(self, path):
        assert path == "/run/foundry-model.sock"
    def sendall(self, wire):
        assert int.from_bytes(wire[:4], "big") == len(wire) - 4
        self.writes.append(json.loads(wire[4:]))
    def makefile(self, mode):
        assert mode == "rb"
        return self.reply

identity = "px-" + hashlib.sha256(b"case|fixture|" + body).hexdigest()[:16]
reply = dict(run="case", provider="fixture", budget_scope=["w32"], body=final.decode(), request_id=identity)
for raw, ok in [(bridge["frame"](encode(reply)), True), (bridge["frame"](encode(reply))[:-1], False),
                (bridge["frame"](encode(dict(reply, request_id="wrong"))), False)]:
    sock = UnixDouble(raw)
    received = []
    with patch("socket.socket", return_value=sock):
        if ok:
            bridge["exchange"](binding, body, received.append)
        else:
            refused(bridge["exchange"], binding, body, received.append)
    assert sock.writes[0] == {"token":"synthetic","request":dict(run="case",provider="fixture",budget_scope=["w32"],body=body.decode())}
    assert sock.writes[1:] == ([{"received":identity}] if ok else [])
    assert received == ([final] if ok else [])

# Exercise the complete HTTP handler on memory streams. The real Linux peer
# attribution, loopback and Unix socket are measurements for the host.
class LoopbackDouble:
    def __init__(self, request):
        self.request = request
        self.response = b""
    def makefile(self, mode):
        assert mode == "rb"
        return io.BytesIO(self.request)
    def sendall(self, data):
        self.response += data

route = b"POST /v1/chat/completions HTTP/1.1\r\n"
headers = b"Host: 127.0.0.1:17843\r\nContent-Type: application/json\r\n"
http = route + headers + f"Content-Length: {len(encode(req))}\r\n\r\n".encode() + encode(req)
for owned, request, ok in [(True, http, True), (False, http, False),
                           (True, http.replace(route, b"GET /v1/models HTTP/1.1\r\n"), False)]:
    local = LoopbackDouble(request)
    unix = UnixDouble(bridge["frame"](encode(reply)))
    state = dict(posts=1, complete=False, pending=[], request_ids=[], verified_peer=False)
    handler = bridge["serve_turn"]
    with patch.dict(handler.__globals__, owns_connection=lambda *_: owned), patch("socket.socket", return_value=unix):
        args = (local, ("127.0.0.1", 48001), 17843, SimpleNamespace(pid=os.getpid()), binding, state)
        if ok:
            handler(*args)
        else:
            refused(handler, *args)
    assert state["complete"] == ok
    assert state["request_ids"] == ([identity] if ok else [])
    assert len(unix.writes) == (2 if ok else 0)
    assert local.response.endswith(events) == ok

stock = Path(sys.argv[1]).resolve(strict=True)
with stock.open("rb") as f:
    digest = hashlib.file_digest(f, "sha256").hexdigest()
assert digest == "22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b"
with tempfile.TemporaryDirectory(prefix="w23-config-") as d:
    root = Path(d)
    env = dict(PATH="/usr/bin:/bin", HOME=d, RUSTAIN_CONFIG_DIR=d+"/config", RUSTAIN_DATA_DIR=d+"/data", TMPDIR=d)
    args = bridge["ask_argv"](root, 17843, "inert", "synthetic")
    cmd = [stock, *args[1:args.index("ask")], "--profile", "coding", "config", "show", "--json"]
    cfg = json.loads(subprocess.check_output(cmd, cwd=d, env=env, stderr=subprocess.DEVNULL))
    assert cfg["model"] == "inert" and cfg["active_profile"] == "coding"
    assert [k for k,p in cfg["provider"].items() if p["enabled"]] == ["w3"]
    w3 = cfg["provider"]["w3"]
    assert w3["kind"] == "openai-compatible" and w3["model_id"] == "inert"
    assert w3["api_key_env"] == "" and w3["base_url"] == "http://127.0.0.1:17843/v1"
    assert not w3["discover_models"] and w3["supports_tools"]
print("Stock SHA-256", digest)
print("Effective stock config: coding, model inert, w3 only, keyless custom Chat, pinned loopback, discovery off.")
print("HTTP handler, tool and final SSE, cap, peer/route refusal, request identity and ACK checks passed with memory doubles.")
