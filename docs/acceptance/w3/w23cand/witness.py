"""Pace only the stage input of the already owned product child."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
import subprocess
import time
import sys
import sqlite3
import shutil

here = Path(__file__).resolve().parent
out, root = map(Path, sys.argv[1:3])
spec = json.load(sys.stdin)
ns = {"__name__": "embedded_launcher"}
exec(compile(sys.argv[3], "embedded_launcher", "exec"), ns)
pin = (out.parent / "image.id").read_text().strip()
source = hashlib.sha256((out.parent / "source.sha256").read_bytes()).hexdigest()
request=json.loads((root/"request.json").read_bytes())
assert request["operation"]["image"]==spec["image"]==pin
service=ns["render"](spec["profile"],pin,spec["socket"])["services"]["cast"]
if out.name=="collected-handoff":
    assert spec["stage"]["role"] in ("verify","lens") and spec["calls"]==0 and spec["provider"]=="none"
    assert spec["task"] is None
    with (out/"inspector-preflight.json").open("x") as dest:
        json.dump(dict(stage=spec["stage"]["stage_id"],run=spec["run"],image=pin,render=service,source=source),dest)
    # Keep the exact launcher stdout that the controller subsequently consumes.
    stream = io.StringIO()
    try:
        with contextlib.redirect_stdout(stream):
            ns["dispatch"](spec)
    finally:
        for name in ("runtime-stage.json","binding.json","render.json","input-manifest.json"):
            path=Path(spec["workdir"])/name
            if path.is_file():shutil.copyfile(path,out/name)
    dest = out.parent / "B5" / "collected-handoff"
    dest.mkdir(parents=True)
    for name, target in (("runtime-stage.json", "runtime.json"), ("binding.json", "binding.json"),
                         ("render.json", "render.json")):
        shutil.copyfile(out / name, dest / target)
    receipt = json.loads((dest / "runtime.json").read_bytes())
    cid = receipt["container"]
    assert re.fullmatch("[a-f0-9]{64}", cid) and receipt["removed"] == cid
    assert receipt["phase"] == "stage" and receipt["run"] == spec["run"] and receipt["image"] == pin
    assert receipt["render_sha256"] == hashlib.sha256((dest / "render.json").read_bytes()).hexdigest()
    assert receipt["exit_state"] == dict(Status="exited", ExitCode=0, OOMKilled=False)
    seed = json.loads((out / "collected-handoff.json").read_bytes())
    output = json.loads(stream.getvalue())
    assert output["inspected_commit"] == seed["fixture_head"] == spec["stage"]["artifact_commit"]
    assert output.get("produced_commit") is None and output["findings"] is False and output["verdict_categories"] == []
    (dest / "validated-output.json").write_text(stream.getvalue())
    join = dict(container=cid, owner=receipt["owner"], run=spec["run"], stage=spec["stage"]["stage_id"],
                source_sha256=source, render_sha256=receipt["render_sha256"], image=pin,
                order=spec["order"], epoch=seed["epoch"], fence=seed["fence"], operation=seed["operation"])
    (dest / "join.json").write_text(json.dumps(join))
    argv = ns["DOCKER"] + ["container", "inspect", cid]
    absent = subprocess.run(argv, capture_output=True, env=ns["ENV"], timeout=5)
    diagnostic = absent.stderr.decode()
    (dest / "absence.json").write_text(json.dumps(dict(id=cid, argv=argv, exit=absent.returncode,
        diagnostic=diagnostic, monotonic_ns=time.monotonic_ns())))
    assert absent.returncode == 1 and re.search(r"no such (?:container|object): " + cid + r"$", diagnostic, re.I)
    sys.stdout.write(stream.getvalue())
    sys.exit(0)
with sqlite3.connect((root/"product.sqlite").as_uri()+"?mode=ro",uri=True) as reader:
    worker,epoch,fence,lease=reader.execute("SELECT worker,epoch,fence,deadline FROM product_producers_v1 WHERE order_id=? AND operation_key=?",
                                           (spec["order"],spec["run"])).fetchone()
frozen=dict(source_sha256=source,image=pin,image_files=spec["image_files"],case=out.name,
            order=spec["order"],stage=spec["stage"]["stage_id"],run=spec["run"],claim_epoch=epoch,fence=fence,
            worker=worker,lease=lease,task_sha256=hashlib.sha256(spec["task"].encode()).hexdigest(),
            broker=str(root/"broker.sock") if out.name.startswith("w32-") else None,
            provider=spec["provider"],budget_scope=spec["budget_scope"],grant=request["operation"].get("grant"),
            socket=spec["socket"],timeout=spec["timeout"],launcher_end_ms=spec["launcher_end_ms"],
            stage_end_ms=spec["stage_end_ms"],render=service,
            render_sha256=hashlib.sha256(json.dumps(service,sort_keys=True).encode()).hexdigest())
with (out/"pre-observation.json").open("x") as dest:
    json.dump(frozen,dest,sort_keys=True)
custody = root / "fixture-broker-credential"
with custody.open("xb") as secret:
    secret.write(b"inert custody specimen only")
custody.chmod(0o600)
proxy = runpy.run_path(str(here / "proxy_cases.py"))
probe = proxy["probe"] if out.name.startswith("w32-") else None
if out.name=="w32-toolchain":
    probe=runpy.run_path(str(here/"offline_build.py"))["measure"]
if out.name=="w32-objects":
    probe=runpy.run_path(str(here/"git_children.py"))["measure"]
w31 = runpy.run_path(str(here.parent / "w31/witness.py"))
w31["inspect_case"](spec, ns, out, root, source, pin=pin, model_probe=probe, custody=custody,
                    after_reap=proxy["after_removal"] if probe is proxy["probe"] else None)
