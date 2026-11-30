"""Check edited hunks of files with pre-existing rustfmt debt."""
from difflib import SequenceMatcher
from pathlib import Path
import subprocess

for path in ["crates/foundry/src/main.rs", "crates/foundry-line/src/review_host.rs",
             "crates/foundry-ledger/src/product/review.rs"]:
    content = Path(path).read_bytes()
    baseline = subprocess.check_output(["git", "show", "HEAD:" + path]).splitlines()
    lines = content.splitlines()
    clean = subprocess.check_output(["rustfmt", "--edition", "2024", "--config",
                                     "skip_children=true", "--emit", "stdout"], input=content).splitlines()
    edits = {i for tag, _, _, a, b in SequenceMatcher(None, baseline, lines, autojunk=False).get_opcodes()
             if tag != "equal" for i in range(a, b)}
    for tag, a, b, _, _ in SequenceMatcher(None, lines, clean, autojunk=False).get_opcodes():
        if tag != "equal" and edits.intersection(range(a, max(a + 1, b))):
            raise SystemExit(f"{path}:{a+1} changed lines require rustfmt")
