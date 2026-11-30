"""Fingerprint the executables selected by Cargo's test runner and final build."""
import hashlib
import json
from pathlib import Path
import re
import sys

directory = Path(sys.argv[1])
build = directory / sys.argv[2]
records = {}
for line in build.read_text().splitlines():
    if line.startswith("{"):
        msg = json.loads(line)
        if msg["reason"] == "compiler-artifact" and msg["executable"]:
            records.setdefault(Path(msg["executable"]).resolve(), set()).add(build.name)
for name in sys.argv[3:]:
    log = directory / name
    found = False
    for line in log.read_text().splitlines():
        match = re.search(r"^\s*Running .*?\(([^()]+)\)$", line)
        if match:
            path = Path(match[1]).resolve(strict=True)
            records.setdefault(path, set()).add(name)
            found = True
    if not found:
        raise ValueError("missing Cargo runner identity in " + name)
assert records and all(path.is_relative_to(Path("target/w31").resolve()) for path in records)
manifest = {}
for path, logs in sorted(records.items()):
    with path.open("rb") as stream:
        manifest[str(path.relative_to(Path.cwd()))] = {
            "sha256": hashlib.file_digest(stream, "sha256").hexdigest(), "logs": sorted(logs)}
(directory / "binaries.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
(directory / "binaries.sha256").write_text("".join(v["sha256"]+"  "+p+"\n" for p,v in manifest.items()))
