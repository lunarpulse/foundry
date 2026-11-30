"""Host-only witness of an authorized harmless locked crate inside the stage child."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
def measure(spec, ns, out, root, join):
    evidence = out.parent
    pack = (evidence / "qualification.pack").read_bytes()
    assert 0 < len(pack) <= 16 << 20
    job = {"base": (evidence / "qualification.commit").read_text().strip(), "pack":base64.b64encode(pack).decode()}
    proc = subprocess.run(ns["DOCKER"]+["exec","-i",join["container"],"/usr/bin/python3","-I","-c",(HERE/"tree.py").read_text()+"\n"+(HERE/"cargo_child.py").read_text()],
                          input=json.dumps(job).encode(),env=ns["ENV"],capture_output=True,timeout=200)
    raw = dict(join=join,exit=proc.returncode,commit=job["base"],pack_sha256=hashlib.sha256(pack).hexdigest())
    if proc.stdout:
        raw["measurement"]=json.loads(proc.stdout)
    (out/"locked-crate.json").write_text(json.dumps(raw,indent=2))
    assert raw.get("measurement",{}).get("trees")==json.loads((evidence/"tree-identities.json").read_bytes())
    rustain_sha=next(line.split()[0] for line in (evidence/"input-manifest.sha256").read_text().splitlines() if line.endswith("  rustain"))
    assert raw["measurement"]["rustain_sha256"]==rustain_sha
    assert proc.returncode==0 and raw["measurement"]["exit"]==0
