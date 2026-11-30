"""Freeze candidate source, including new files, independently of the git index."""
import hashlib
from pathlib import Path
import subprocess
import sys

out=Path(sys.argv[1])
base=subprocess.check_output(["git","rev-parse","HEAD"]).decode().strip()
assert base=="554b8ca78fa65f787a0b136f0b52e5080e5c9cce"
scope=["crates","deploy","docs/acceptance/w3/w23cand","docs/acceptance/w3/w31",
       "docs/acceptance/w3/host-measure-w23cand.md","docs/acceptance/w3/host-measure-w23cand2.md",
       "docs/acceptance/w3/host-measure-w23cand3.md","docs/acceptance/w3/w32-oracle.md",
       "docs/acceptance/w3/w32-freeze.sha256","docs/design/w23-adapter-decision.md",
       "docs/design/w23-owner-decisions-20261129.md","docs/design/w23-rustain-transport.md"]
def git(*args):
    return subprocess.check_output(["git",*args])
tracked=git("diff","--name-only",base,"--",*scope).decode().splitlines()
new=git("ls-files","--others","--exclude-standard","--",*scope).decode().splitlines()
patch=git("diff","--no-ext-diff","--binary",base,"--",*scope)
for path in new:
    assert "__pycache__" not in path
    result=subprocess.run(["git","diff","--no-index","--binary","/dev/null",path],capture_output=True)
    assert result.returncode==1
    patch+=result.stdout
(out/"candidate.patch").write_bytes(patch)
paths=sorted(set(tracked+new+["Cargo.lock","deploy/compose.yaml","deploy/profile.py",
    "scripts/check-deploy.py","docs/acceptance/w3/w31/child.py","docs/acceptance/w3/w31/host_case.py",
    "docs/acceptance/w3/w31/offline.py","docs/acceptance/w3/verify_wiring.py"]))
(out/"source.sha256").write_text("".join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+"  "+p+"\n" for p in paths))
print("baseline",base,"files",len(paths),"patch",hashlib.sha256(patch).hexdigest())
