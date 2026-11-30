"""Hash paths, symlink targets and file contents without following tree symlinks."""
import hashlib
import os
from pathlib import Path

def identity(root):
    h=hashlib.sha256()
    count=0
    for parent,dirs,files in os.walk(root,followlinks=False):
        dirs.sort()
        for name in sorted(dirs+files):
            p=Path(parent)/name
            if p.is_symlink():
                value=b"link:"+os.fsencode(os.readlink(p))
            elif p.is_dir():
                value=b"dir"
            else:
                with p.open("rb") as f:
                    value=b"file:"+hashlib.file_digest(f,"sha256").digest()
            for part in (os.fsencode(p.relative_to(root)),value):
                h.update(len(part).to_bytes(8,"big")+part)
            count+=1
    return dict(entries=count,sha256=h.hexdigest())
