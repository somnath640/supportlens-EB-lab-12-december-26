#!/usr/bin/env python3
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from supportlens.app import make_answer, activate, set_chaos

def run():
    set_chaos(); activate("v2","demo reset")
    queries=["Router shows E-4017 after firmware update","How long to hold reset on NR-500?","wifi keeps dropping every few minutes"]
    print("SupportLens demo — 18 minute target")
    for q in queries:
        v2=make_answer(q,"L1","v2")
        activate("v1","demo rollback probe"); v1=make_answer(q,"L1","v1")
        activate("v2","demo restore")
        print(json.dumps({"query":q,"v2":{"top_source":v2["trace"]["sources"][:1],"confidence":v2["confidence"],"conflicts":len(v2["conflicts"]),"status":v2["status"]},"v1":{"top_source":v1["trace"]["sources"][:1],"confidence":v1["confidence"],"conflicts":len(v1["conflicts"]),"status":v1["status"]}},ensure_ascii=False))
    set_chaos("model_a","timeout")
    print("MODEL-A FAILURE",json.dumps(make_answer("Router shows E-4017","L1","v2"),indent=2))
    set_chaos("model_all","timeout")
    print("ALL-MODELS FAILURE",json.dumps(make_answer("Router shows E-4017","L1","v2"),indent=2))
    set_chaos()

if __name__=="__main__": run()
