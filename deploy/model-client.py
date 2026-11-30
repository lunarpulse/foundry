#!/usr/bin/python3 -I
"""W3 framed Unix client and the per-producer stock rustain HTTP bridge."""
import hashlib
from http.client import parse_headers
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time


RUSTAIN = "/opt/foundry/bin/rustain"
RELEASE_SHA256 = "22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b"


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def frame(data):
    if len(data) > 256 << 10:
        raise ValueError("frame size")
    return len(data).to_bytes(4, "big") + data


def request_id(binding, body):
    key = "|".join((binding["run"], binding["provider"], body.decode())).encode()
    return "px-" + hashlib.sha256(key).hexdigest()[:16]


def exchange(binding, body, deliver):
    if len(body) > 65536:
        raise ValueError("request size")
    request = {key: binding[key] for key in ("run", "provider", "budget_scope")}
    request["body"] = body.decode()
    identity = request_id(binding, body)
    with socket.socket(socket.AF_UNIX) as client:
        client.connect("/run/foundry-model.sock")
        client.sendall(frame(encode({"token": binding["token"], "request": request})))
        with client.makefile("rb") as reader:
            header = reader.read(4)
            size = int.from_bytes(header, "big")
            if len(header) != 4 or size > 256 << 10:
                raise ValueError("bad response")
            payload = reader.read(size)
            if len(payload) != size:
                raise ValueError("partial response")
            response = json.loads(payload)
        if (response.get("request_id") != identity or
                any(response.get(k) != request[k] for k in ("run", "provider", "budget_scope"))):
            raise ValueError("request denied")
        # Only acknowledge after validating and flushing the consumer's reply.
        deliver(response["body"].encode())
        if request["provider"] != "none":
            client.sendall(frame(encode({"received": identity})))


def main():
    seconds = 65
    if "FOUNDRY_PROXY_DEADLINE_MS" in os.environ:
        seconds = min(seconds, int(os.environ["FOUNDRY_PROXY_DEADLINE_MS"]) / 1000 - time.time())
    if seconds <= 0:
        raise TimeoutError("expired stage")
    signal.setitimer(signal.ITIMER_REAL, seconds)
    binding = {k: os.environ["FOUNDRY_PROXY_" + k.upper()] for k in ("token", "run", "provider")}
    binding["budget_scope"] = json.loads(os.environ["FOUNDRY_PROXY_BUDGET_SCOPE"])
    def deliver(data):
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()
    exchange(binding, sys.stdin.buffer.read(65537), deliver)


def owns_connection(pid, peer_port, port):
    # The loopback port is public to tools. Match the client side of this
    # established TCP connection to an open FD of our still-live direct child.
    loopback = "0100007F"  # /proc/net/tcp byte order on the pinned x86_64 target
    local = f"{loopback}:{peer_port:04X}"
    remote = f"{loopback}:{port:04X}"
    for row in Path("/proc/net/tcp").read_text().splitlines()[1:]:
        fields = row.split()
        if fields[1:4] != [local, remote, "01"]:
            continue
        target = "socket:[" + fields[9] + "]"
        for fd in (Path("/proc") / str(pid) / "fd").iterdir():
            try:
                if os.readlink(fd) == target:
                    return True
            except FileNotFoundError:
                continue
    return False


def broker_body(raw, binding, pending):
    req = json.loads(raw)
    if (req.pop("stream", None) is not True or req.pop("stream_options", None) != {"include_usage": True}
            or set(req) - {"model", "messages", "tools"} or req["model"] != binding["model"]
            or not isinstance(req["messages"], list) or not req["messages"]):
        raise ValueError("unsupported completion request")
    # A second send is legal only for the tool results requested by turn one.
    results = [m["tool_call_id"] for m in req["messages"] if m["role"] == "tool"]
    if len(results) != len(pending) or set(results) != set(pending):
        raise ValueError("unexpected continuation")
    req["max_tokens"] = min(8192, binding["token_limits"][1])
    return encode(req)


def completion(data, binding):
    answer = json.loads(data)
    usage = answer["usage"]
    if set(usage) != {"input_tokens", "output_tokens"} or any(
        type(usage[k]) is not int or not 0 <= usage[k] <= limit
        for k, limit in zip(("input_tokens", "output_tokens"), binding["token_limits"], strict=True)
    ):
        raise ValueError("unsupported usage")
    choice, = answer["choices"]
    message, finish = choice["message"], choice["finish_reason"]
    if choice.get("index") != 0 or message["role"] != "assistant":
        raise ValueError("unexpected choice")
    delta = {"role": "assistant"}
    pending = []
    if finish == "tool_calls":
        calls = []
        for i, call in enumerate(message["tool_calls"]):
            func = call["function"]
            if (call["type"] != "function" or not isinstance(call["id"], str) or not call["id"]
                    or call["id"] in pending or not isinstance(func["name"], str) or not func["name"]
                    or not isinstance(json.loads(func["arguments"]), dict)):
                raise ValueError("unsupported tool call")
            calls.append(dict(index=i, **call))
            pending.append(call["id"])
        if not pending:
            raise ValueError("missing tool call")
        delta["tool_calls"] = calls
    elif finish != "stop" or message.get("tool_calls") or not isinstance(message.get("content"), str) or not message["content"]:
        raise ValueError("incomplete final reply")
    if message.get("content") is not None:
        delta["content"] = message["content"]
    chunks = [{"choices": [{"index": 0, "delta": delta, "finish_reason": finish}]},
              {"choices": [], "usage": {"prompt_tokens": usage["input_tokens"],
                                        "completion_tokens": usage["output_tokens"]}}]
    return b"".join(b"data: " + encode(c) + b"\n\n" for c in chunks) + b"data: [DONE]\n\n", pending


def serve_turn(conn, peer, port, agent, binding, state):
    if not owns_connection(agent.pid, peer[1], port):
        raise ValueError("unexpected loopback caller")
    keys = Path(f"/proc/{agent.pid}/environ").read_bytes().split(b"\0")
    if any(k.startswith(b"FOUNDRY_PROXY_") for k in keys):
        raise ValueError("model environment custody")
    state["verified_peer"] = True
    if state["complete"] or state["posts"] > 2:
        raise ValueError("unexpected extra turn")
    with conn.makefile("rb") as reader:
        if reader.readline(4097) != b"POST /v1/chat/completions HTTP/1.1\r\n":
            raise ValueError("unexpected HTTP route")
        headers = parse_headers(reader)
        if (headers.get_all("Host") != [f"127.0.0.1:{port}"] or "Transfer-Encoding" in headers
                or "Authorization" in headers or headers.get_all("Content-Type") != ["application/json"]):
            raise ValueError("unexpected HTTP headers")
        length, = headers.get_all("Content-Length", [])
        if not length.isascii() or not length.isdecimal() or not 0 < int(length) <= 65536:
            raise ValueError("HTTP body size")
        raw = reader.read(int(length))
        if len(raw) != int(length):
            raise ValueError("partial HTTP body")
    body = broker_body(raw, binding, state["pending"])
    def deliver(data):
        reply, pending = completion(data, binding)
        conn.sendall(b"HTTP/1.1 200 OK\r\nConnection: close\r\nContent-Type: text/event-stream\r\n"
                     + f"Content-Length: {len(reply)}\r\n\r\n".encode() + reply)
        state["pending"] = pending
        state["complete"] = not pending
    state["request_ids"].append(request_id(binding, body))
    exchange(binding, body, deliver)


def ask_argv(scratch, port, model, prompt):
    config = scratch / "provider.toml"
    # Credential-adjacent keys cannot be passed via -c in 0.6.0.
    with config.open("x") as cfg:
        cfg.write('[provider.w3]\nkind="openai-compatible"\nprovider_id="w3"\n'
                  'model_id="w3"\napi_key_env=""\nsupports_tools=true\ndiscover_models=false\n')
        for name in ("anthropic", "openai", "openai-codex", "openrouter", "google", "google-gemini-cli",
                     "deepseek", "moonshot", "xai", "xai-oauth", "ollama", "github-copilot"):
            cfg.write(f'[provider.{name}]\nprovider_id="{name}"\nmodel_id=""\napi_key_env=""\nenabled=false\n')
    return [RUSTAIN, "--new", "--config-file", str(config), "--model", model,
            "-c", "provider.w3.model_id=" + json.dumps(model),
            "-c", f"provider.w3.base_url=http://127.0.0.1:{port}/v1",
            "ask", "--profile", "coding", "--max-turns", "2", "--max-duration", "130",
            "--final-message-only", "--yolo", "--", prompt]


def ask(binding, prompt, env, scratch, stdout=subprocess.DEVNULL):
    """Run the pinned direct child, servicing its bounded turns on this thread."""
    with open(RUSTAIN, "rb") as release:
        digest = hashlib.file_digest(release, "sha256").hexdigest()
    if digest != RELEASE_SHA256:
        raise ValueError("unexpected rustain binary")
    if any(k.startswith("FOUNDRY_PROXY_") for k in env):
        raise ValueError("unclean model environment")
    if any(os.path.lexists(p) for p in (".claude", ".rustain")):
        raise ValueError("workspace config collision")
    Path(".claude").mkdir(mode=0o700)
    Path(".claude/sessions").symlink_to(scratch / "sessions")
    until = time.monotonic() + min(140, binding["stage_end_ms"] / 1000 - time.time())
    if time.monotonic() >= until:
        raise TimeoutError("expired stage")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]
        state = dict(posts=0, pending=[], complete=False, request_ids=[], verified_peer=False)
        argv = ask_argv(scratch, port, binding["model"], prompt)
        with subprocess.Popen(argv, env=dict(env, HOME=str(scratch), RUSTAIN_CONFIG_DIR=str(scratch / "config"),
                              RUSTAIN_DATA_DIR=str(scratch / "data")), stdin=subprocess.DEVNULL,
                              stdout=stdout, stderr=subprocess.DEVNULL) as agent:
            def expired(*_):
                raise TimeoutError("exchange deadline")
            prior = signal.signal(signal.SIGALRM, expired)
            failed = False
            try:
                server.settimeout(.1)
                while agent.poll() is None:
                    remaining = until - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError("stage deadline")
                    try:
                        conn, peer = server.accept()
                    except socket.timeout:
                        continue
                    with conn:
                        signal.setitimer(signal.ITIMER_REAL, min(65, remaining))
                        state["posts"] += 1
                        try:
                            if not failed:
                                serve_turn(conn, peer, port, agent, binding, state)
                        except Exception:
                            # A failed turn closes forwarding permanently. Keep counting
                            # any local retry until the process exits or cleanup is due.
                            failed = True
                            until = min(until, time.monotonic() + 5)
                        if failed:
                            try:
                                conn.sendall(b"HTTP/1.1 403 Forbidden\r\nConnection: close\r\nContent-Length: 0\r\n\r\n")
                            except OSError:
                                pass
                        signal.setitimer(signal.ITIMER_REAL, 0)
            except OSError:
                failed = True
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
                signal.signal(signal.SIGALRM, prior)
                state["forced_stop"] = agent.poll() is None
                if state["forced_stop"]:
                    agent.kill()
                agent.wait()
        state.pop("pending")
        state["complete"] &= not failed
        return dict(state, pid=agent.pid, bridge_pid=os.getpid(), rustain_sha256=digest, exit=agent.returncode)



if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit("proxy request denied")
