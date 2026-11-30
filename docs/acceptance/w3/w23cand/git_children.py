"""Exercise the embedded launcher's fresh Git children using inert object bytes."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time


def measure(spec, _, out, fixture, join):
    ns={"__name__":"git_phase_measurement"}
    exec(compile(sys.argv[3],"embedded-launcher","exec"),ns)
    service=ns["render"](spec["profile"],spec["image"],spec["socket"])["services"]["cast"]
    head=(fixture/"inert-head").read_text().strip()
    base=spec["manifest"]["base"]
    def git(*args, data=None):
        return subprocess.check_output(["/usr/bin/git","-C",spec["repo"],*args],input=data,env=ns["ENV"])
    pack=git("pack-objects","--stdout","--revs",data=(head+"\n").encode())
    assert len(pack)<=16<<20 and git("rev-list","--parents","-1",head).decode().split()==[head,base]
    patch=git("diff","--no-ext-diff","--no-textconv","--no-renames","--binary","--full-index",base,head,"--")
    assert patch and len(patch)<4<<20
    for phase in ("checks","collect","wrong-path","wrong-parent"):
        name="checks" if phase.startswith("wrong-") else phase
        job=dict(phase=name,run=spec["run"],base=head if phase=="wrong-parent" else base,head=head,pack=base64.b64encode(pack).decode())
        if name=="checks":
            job["allowed_paths"]=["other"] if phase=="wrong-path" else ["README"]
        dest=out/"git-phases"/phase
        dest.mkdir(parents=True)
        (dest/"render.json").write_text(json.dumps(service,sort_keys=True))
        result=None
        try:
            result=ns["launch"](service,job,dest,time.monotonic()+30,spec["run"],spec["image_files"])
        except ValueError:
            if phase==name: raise
        r=json.loads((dest/("runtime-"+name+".json")).read_bytes())
        cid=r["container"]
        assert cid==r["removed"] and r["start_requested"] and r["image"]==join["image"]
        absent=subprocess.run(ns["DOCKER"]+["container","inspect",cid],capture_output=True,env=ns["ENV"])
        (dest/"absence.json").write_text(json.dumps(dict(id=cid,exit=absent.returncode,error=absent.stderr.decode())))
        assert absent.returncode==1 and re.search(rb"no such (object|container)",absent.stderr.lower())
        if phase==name:
            assert r["exit_state"]=={"Status":"exited","ExitCode":0,"OOMKilled":False}
            if name=="checks":
                assert result=={"checked":head}
            else:
                assert result["head"]==head and base64.b64decode(result["patch"],validate=True)==patch
                (dest/"collected.patch").write_bytes(patch)
        else:
            assert result is None
        (dest/"validated-output.json").write_text(json.dumps({"subject":join,"phase_id":cid,"base":base,"head":head,
            "case":phase,"result":result,"patch_sha256":hashlib.sha256(patch).hexdigest(),"input_origin":"fixture Git commit"}))
