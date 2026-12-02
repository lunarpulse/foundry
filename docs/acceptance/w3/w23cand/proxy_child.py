"""Same-container observer. Receives the stage capability via private stdin only."""
import json
import os
import socket
import subprocess
from pathlib import Path
import sys

op = json.load(sys.stdin)
if "address" in op:
    family = getattr(socket, op["family"])
    try:
        kind=socket.SOCK_DGRAM if op.get("dns") else socket.SOCK_STREAM
        target = socket.getaddrinfo(op["address"], op["port"], family, kind)[0]
        with socket.socket(family,kind) as sock:
            sock.settimeout(1)
            sock.connect(target[4])
            if op.get("dns"):
                sock.send(bytes.fromhex(op["query"]))
                sock.recv(512)
    except OSError as exc:
        result = {"connected": False, "errno": exc.errno}
    else:
        result = {"connected": True}
    result["pid"] = os.getpid()
elif "race" in op:
    import multiprocessing
    import runpy
    import time

    def contender(channel, job):
        # exchange() connects the real stage socket before constructing its first frame.
        # Pause that first write until both processes have connected.
        helper = runpy.run_path("/opt/foundry/model-client")
        exchange = helper["exchange"]
        frame = helper["frame"]
        connected = None
        def gated_frame(data):
            nonlocal connected
            if connected is None:
                connected = time.monotonic_ns()
                channel.send(connected)
                assert channel.poll(8) and channel.recv() == "go"
            return frame(data)
        exchange.__globals__["frame"] = gated_frame
        answer = []
        try:
            exchange(op["binding"], job.encode(), answer.append)
        except ValueError as exc:
            if str(exc) != "request denied":
                raise
            status = 1
        else:
            status = 0
        channel.send(dict(pid=os.getpid(), matched=answer == [op["expected"].encode()],
                          result_count=len(answer), connected_ns=connected, finished_ns=time.monotonic_ns()))
        raise SystemExit(status)

    ctx = multiprocessing.get_context("fork")
    group = []
    try:
        for body in op["race"]:
            parent, peer = ctx.Pipe()
            proc = ctx.Process(target=contender, args=(peer, body))
            proc.start()
            peer.close()
            group.append((parent, proc))
        for channel, _ in group:
            assert channel.poll(8)
            assert isinstance(channel.recv(), int)
        release = time.monotonic_ns()
        for channel, _ in group:
            channel.send("go")
        results = []
        for channel, proc in group:
            assert channel.poll(65)
            observed = channel.recv()
            proc.join(2)
            assert proc.exitcode in (0, 1)
            results.append(dict(observed, exit=proc.exitcode))
        result = dict(released_ns=release, contenders=results)
    finally:
        for channel, proc in group:
            if proc.is_alive():
                proc.kill()
            proc.join()
            channel.close()
elif op.get("transport"):
    scratch=Path("/work/transport-fixture")
    scratch.mkdir(mode=0o700)
    (scratch/"fixture.txt").write_text("synthetic-tool-result")
    import ctypes
    import runpy
    if ctypes.CDLL(None).prctl(4, 0, 0, 0, 0) != 0:
        raise OSError("fixture custody")
    os.chdir(scratch)
    private = scratch / ".w23"
    private.mkdir(mode=0o700)
    (private / "sessions").mkdir(mode=0o700)
    bridge = runpy.run_path("/opt/foundry/model-client")
    if op.get("observe_usage"):
        bridge_usage = []
        completion = bridge["completion"]
        def observe_completion(data, binding):
            result = completion(data, binding)
            bridge_usage.append(json.loads(data)["usage"])
            return result
        bridge["serve_turn"].__globals__["completion"] = observe_completion
    env = dict(PATH="/opt/foundry/toolchain/bin:/usr/bin:/bin", GIT_ALLOW_PROTOCOL="",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    with (scratch / "final").open("xb") as stdout:
        result = bridge["ask"](op["binding"], op["prompt"], env, private, stdout)
    result["matched"] = (scratch / "final").read_text().strip() == op["expected"]
    if op.get("observe_usage"):
        result["bridge_usage"] = bridge_usage

else:
    env = {"PATH": "/usr/bin:/bin", **op["env"]}
    with subprocess.Popen(["/opt/foundry/model-client"], env=env, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as child:
        answer, _ = child.communicate(op["body"].encode(), timeout=68)
        result = {"pid": child.pid, "exit": child.returncode, "matched": answer == op["expected"].encode(),
                  "received_bytes": len(answer)}
print(json.dumps(result))
