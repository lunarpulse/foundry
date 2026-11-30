import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import time

trees={n:identity(Path("/opt/foundry")/n) for n in ("toolchain","vendor")}
with open("/opt/foundry/bin/rustain","rb") as f:
    rustain_sha=hashlib.file_digest(f,"sha256").hexdigest()
data=json.load(sys.stdin)
root=Path("/work/qualification")
root.mkdir(mode=0o700)
os.chdir(root)
env=dict(PATH="/opt/foundry/toolchain/bin:/usr/bin:/bin",HOME="/work",GIT_ALLOW_PROTOCOL="",
         GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL="/dev/null",GIT_NO_LAZY_FETCH="1",
         CARGO_INCREMENTAL="0",CARGO_BUILD_JOBS="1",CARGO_NET_OFFLINE="true")
for key,name in [("CARGO_HOME","cargo"),("CARGO_TARGET_DIR","target"),("TMPDIR","tmp")]:
    dest=Path("/work/.w23")/name
    dest.mkdir(parents=True)
    env[key]=str(dest)
for args,stdin in [(["init","-q","--template="],b""),(["index-pack","--strict","--stdin"],base64.b64decode(data["pack"],validate=True)),
                   (["checkout","--detach",data["base"]],b"")]:
    subprocess.run(["/usr/bin/git",*args],env=env,input=stdin,stdout=subprocess.DEVNULL,check=True)
argv=["/opt/foundry/toolchain/bin/cargo","--config",'source.crates-io.replace-with="w3-vendor"',
      "--config",'source.w3-vendor.directory="/opt/foundry/vendor"',"check","--locked","--offline","-j1"]
peak=0
start=time.monotonic()
with subprocess.Popen(argv,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
    while proc.poll() is None:
        stat=os.statvfs("/work")
        peak=max(peak,(stat.f_blocks-stat.f_bfree)*stat.f_frsize)
        if time.monotonic()-start>=180:
            proc.kill()
        time.sleep(.02)
    metrics={}
    for name in ("memory.peak","pids.peak","memory.max","pids.max"):
        path=Path("/sys/fs/cgroup")/name
        metrics[name]=path.read_text().strip() if path.exists() else None
    print(json.dumps(dict(argv=argv,trees=trees,rustain_sha256=rustain_sha,wall_seconds=time.monotonic()-start,exit=proc.returncode,
                          tmpfs_peak_sample_bytes=peak,cgroup=metrics,uid=os.getuid(),gid=os.getgid())))
