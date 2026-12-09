"""One real broker.handle exchange on private pipes, with a memory-only HTTP peer."""
import importlib.util
import io
import json
import os
import pathlib
import sqlite3
import sys

module, root, policy, usage, cut = sys.argv[1:]
spec = importlib.util.spec_from_file_location("broker", module)
broker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(broker)
root = pathlib.Path(root)
audit = root / "contacts.sqlite"
config = {"policy": json.loads(policy), "audit_db": str(audit), "path": "/fixture"}

def observe(name):
    with (root / name).open("ab") as output:
        output.write(b"1\n")
    if os.environ.get("B3_W5_OBSERVE") == "1":
        with (root / (name + ".jsonl")).open("a") as output:
            print(json.dumps(peer.identity), file=output)

class Peer:
    def request(self, method, path, body, headers):
        assert method == "POST" and path == "/fixture"
        with sqlite3.connect(audit) as db:
            assert db.execute("select possible_dispatch from contacts where attempt=?",
                              (self.attempt,)).fetchone() == (1,)
        observe("posts")
        if cut == "post":
            raise EOFError("controlled response loss")

    def getresponse(self):
        body = ('{"choices":[],"usage":' + usage + '}').encode()
        wire = b"HTTP/1.1 200 OK\r\nContent-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body
        sock = type("ResponseInput", (), {"makefile": lambda self, mode: io.BytesIO(wire)})()
        response = self.response_class(sock)
        response.begin()
        return response

    def close(self):
        pass

class ControllerFrame:
    def makefile(self, mode):
        wire = sys.stdin.buffer.read()
        frame = json.loads(wire[4:])
        assert len(wire) == 4 + int.from_bytes(wire[:4], "big")
        peer.attempt = frame["attempt"]
        peer.identity = [frame["policy"]["grant_id"], frame["request"]["run"],
                         frame["request_id"], peer.attempt]
        with sqlite3.connect(f"file:{root}/product.sqlite?mode=ro", uri=True) as db:
            assert db.execute("select state,actual from product_model_attempts_v2 where grant_id=? and run=? and request_id=? and attempt=?",
                              (frame["policy"]["grant_id"], frame["request"]["run"], frame["request_id"], peer.attempt)).fetchone() == ("uncertain", None)
        observe("frames")
        return io.BytesIO(wire)

    def sendall(self, wire):
        if cut == "reply":
            raise EOFError("controlled loss after broker settlement")
        sys.stdout.buffer.write(wire)

peer = Peer()
broker.handle(ControllerFrame(), config, lambda: peer, lambda data: 1, "")
