"""Stage exactly the reviewed offline inputs in a fresh, private build context."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import sys
import tarfile

inputs, context, evidence = map(Path, sys.argv[1:4])
manifest = (inputs/"SHA256SUMS").read_bytes()
assert hashlib.sha256(manifest).hexdigest()==sys.argv[4], "approved input manifest differs"
names = {"rustain","toolchain.tar","vendor.tar","transport-fixture.json","qualification.commit",
         "qualification.pack","provenance.json"}
digests = {}
for line in manifest.decode().splitlines():
    match = re.fullmatch(r"([a-f0-9]{64})  ([a-zA-Z0-9_.-]+)", line)
    assert match and match[2] not in digests
    digests[match[2]] = match[1]
assert set(digests)==names
for name, wanted in digests.items():
    p=inputs/name
    assert p.is_file() and not p.is_symlink()
    with p.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==wanted, name
assert digests["rustain"]=="22086c623e344bd4e0f82b1892aed11042cea86852909e4017c3d0f4c82dc13b", "expected stock v0.6.0 linux x86_64 release"
release = json.loads((inputs / "provenance.json").read_bytes())["rustain"]
asset = "rustain-0.6.0-x86_64-unknown-linux-gnu"
assert release["url"] == "https://github.com/lunarpulse/rustain/releases/download/v0.6.0/" + asset
assert release["sha256"] == digests["rustain"] and release["sha256sums_entry"] == digests["rustain"] + "  " + asset
assert release["minisign"] == "not verified (minisign unavailable on measured host)"
fixture=json.loads((inputs/"transport-fixture.json").read_bytes())
assert len(fixture["turns"])==2 and all(t["request_contains"] for t in fixture["turns"])
assert fixture["expected_final"] and fixture["turns"][1]["request_contains"]=="synthetic-tool-result"
assert re.fullmatch("[0-9a-f]{40}",(inputs/"qualification.commit").read_text().strip())
assert 0<(inputs/"qualification.pack").stat().st_size<=16<<20
assert not any(context.iterdir())
# The context parent stays 0700. data_filter creates directories under the
# process umask; image paths must be traversable by the unprivileged worker.
old_mask = os.umask(0o022)
try:
    for name in ("toolchain", "vendor"):
        with tarfile.open(inputs / (name + ".tar")) as archive:
            archive.extractall(context / name, filter="data")
finally:
    os.umask(old_mask)
for name in ("cargo","rustc","cc"):
    assert (context/"toolchain/bin"/name).is_file(), name
for name in ("Dockerfile","worker.py","model-client.py","die.py"):
    shutil.copyfile(Path("deploy")/name,context/name)
shutil.copyfile(inputs/"rustain",context/"rustain")
for name in ("transport-fixture.json","qualification.commit","qualification.pack","provenance.json"):
    shutil.copyfile(inputs/name,evidence/name)
(evidence/"input-manifest.sha256").write_bytes(manifest)

identity=runpy.run_path(str(Path(__file__).with_name("tree.py")))["identity"]
(evidence/"tree-identities.json").write_text(json.dumps({n:identity(context/n) for n in ("toolchain","vendor")},indent=2))
