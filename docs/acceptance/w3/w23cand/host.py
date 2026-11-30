"""One guarded product execution with a private temporary v4 DB."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

root = Path(sys.argv[1]).resolve(strict=True)
case = sys.argv[2]
here = Path(__file__).resolve().parent
pin = (root / "image.id").read_text().strip()
assert pin == os.environ["FOUNDRY_W3_IMAGE"]
if case == "verify":
    verifier = runpy.run_path(str(here.parent / "w31/verify.py"))
    verifier["refusals"](root / "I01/overrides.jsonl")
    rows = [verifier["check"](root / c, pin=pin, manifest=root / "source.sha256",
                              timeout=480, candidate=True) for c in ("default", "timeout")]
    assert rows[0]["container"] != rows[1]["container"]
    sys.exit(0)
assert case in ("default", "timeout", "w32-zero","w32-bind","w32-bind-only","w32-race","w32-cost","w32-redirect","w32-loss","w32-slow","w32-expiry","w32-transport","w32-transport-denied","w32-transport-absent","w32-toolchain","w32-objects","collected-handoff")
assert not (root / "SHA256SUMS").exists(), "evidence directory already sealed"
out = root / case
out.mkdir(mode=0o700)
old = runpy.run_path(str(here.parent / "w31/host_case.py"))
fixture, unit = old["binaries"](root / "build.log")
with tempfile.TemporaryDirectory(prefix="w23-", dir="/tmp") as tmp:
    env = dict(PATH="/usr/bin:/bin", HOME=tmp, TMPDIR=tmp, FOUNDRY_W3_IMAGE=pin, W31_CASE=case,
               W31_WITNESS_DIR=str(out), W31_UNIT_BINARY=unit)
    argv = [fixture, "--exact", old["FIXTURE"], "--ignored", "--nocapture"]
    (out / "invocation.json").write_text(json.dumps(dict(argv=argv, env=env,
        binaries={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in (fixture,unit)})))
    with (out / "test.log").open("x") as log:
        code = subprocess.run(argv, env=env, stderr=subprocess.STDOUT, stdout=log).returncode
        print("exit=" + str(code), file=log)
    if code:
        raise SystemExit(code)
    assert (out / "observed.json").is_file()
