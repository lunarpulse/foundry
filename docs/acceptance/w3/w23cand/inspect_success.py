import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess


def measure(out, root, env, a, b, run, rows, head, session):
    seen = set()
    def capture(label):
        new = set(root.glob("artifacts/**/runtime-stage.json")) - seen
        assert len(new) == 1
        path, = new
        seen.add(path)
        dst = out / label
        dst.mkdir()
        for name in ("runtime-stage.json","binding.json","render.json","die-output.json","input-manifest.json"):
            shutil.copyfile(path.with_name(name), dst / {"runtime-stage.json":"runtime.json",
                            "die-output.json":"validated-output.json"}.get(name,name))
        receipt=json.loads(path.read_bytes())
        binding=json.loads(path.with_name("binding.json").read_bytes())
        output=json.loads(path.with_name("die-output.json").read_bytes())
        cid=receipt["container"]
        assert re.fullmatch("[0-9a-f]{64}",cid) and receipt["removed"]==cid
        assert receipt["exit_state"]==dict(Status="exited",ExitCode=0,OOMKilled=False)
        assert receipt["image"]==env["FOUNDRY_W3_IMAGE"] and receipt["render_sha256"]==hashlib.sha256(path.with_name("render.json").read_bytes()).hexdigest()
        assert output["inspected_commit"]==head and output["findings"] is False and output["verdict_categories"]==[]
        assert binding["calls"]==binding["max_cost_microusd"]==0 and binding["role"] in ("verify","lens")
        argv=["/usr/bin/docker","--host","unix:///var/run/docker.sock","container","inspect",cid]
        r=subprocess.run(argv,capture_output=True,env={"PATH":"/usr/bin:/bin","HOME":"/nonexistent"})
        (dst/"absence.json").write_text(json.dumps(dict(argv=argv,exit=r.returncode,diagnostic=r.stderr.decode())))
        assert r.returncode==1 and re.search(rb"no such (object|container)",r.stderr.lower())
        epoch,fence=rows("SELECT claim_epoch,claim_fence FROM product_w1_lifecycle_pins_v1 WHERE order_id=?",(binding["intent"]["order"],))[0]
        (dst/"join.json").write_text(json.dumps(dict(epoch=epoch,fence=fence,run=binding["run"],stage=binding["stage"],container=cid,
            source_sha256=hashlib.sha256((out.parent/"source.sha256").read_bytes()).hexdigest())))
    first=run("product-review-dispatch",a)
    assert first["hold"] is None and first["exit_code"]==0
    capture("first")
    held=run("product-review-dispatch",b)
    assert held["hold"]
    capture("held")
    decision={"session-file":session,"action":"resume","order":"order-b","hold":held["hold"]["hold_instance_id"],
              "target":"confirm","idempotency-key":"w23-inert-resume"}
    result=run("product-review",decision)
    assert result["phase"]=="completed"
    capture("resumed")
