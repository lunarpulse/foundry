"""Local component checks. The image operand is synthetic unless supplied by the host."""
import json
import os
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
import tempfile

here = Path(__file__).resolve().parent
root = here.parents[3]
out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
regression = runpy.run_path(str(here.parent / "w31/offline.py"))
regression["refusals"].__globals__["PIN"] = os.environ.get("FOUNDRY_W3_IMAGE", "sha256:" + "c"*64)
regression["refusals"](out / "overrides.jsonl")
regression["wiring"](sys.argv[2])
broker = runpy.run_path(str(root / "deploy/broker.py"))
policy = dict(grant_id="local-component",provider="fixture", model="fixture", expires_at="2099-01-01T00:00:00Z", max_input_tokens=8,
              max_output_tokens=8,input_microusd_per_token=1,output_microusd_per_token=2)
scratch=tempfile.TemporaryDirectory(prefix="w23-broker-component-")
config = dict(policy=policy,path="/fixture",audit_db=str(Path(scratch.name)/"audit.sqlite"))
wire = dict(attempt="a",request_id="r",policy=policy,deadline_ms=4070908800000,
            request=dict(run="component",provider="fixture",body=json.dumps(dict(model="fixture",messages=[],max_tokens=8))))
events=[]
def responder(status, usage):
    def request(*args,**kwargs):
        events.append((args[:2],sorted(kwargs)))
    return SimpleNamespace(request=request, close=lambda:None, getresponse=lambda:SimpleNamespace(status=status,
        read=lambda _:json.dumps(dict(usage=usage)).encode()))
for status in (200,302):
    wire["attempt"]=str(status)
    before=len(events)
    reply=broker["exchange"](wire,config,lambda:responder(status,{"input_tokens":3,"output_tokens":1}),lambda _:4,"fixture")
    assert len(events)==before+1 and reply["actual_microusd"]==5 and reply["reply"]["status"]==status
    assert (reply["reply"]["body"]=="") == (status==302)
for n in (0,9):
    try:
        broker["exchange"](wire,config,lambda:1/0,lambda _:n,"fixture")
    except ValueError:
        pass
    else:
        raise AssertionError("counter cap")
scratch.cleanup()
print("synthetic broker: two separate single POSTs, 200/302 with confirmed 5 fixture units; under/over input cap denied before connect")
