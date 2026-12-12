import sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))

from supportlens.app import Chunk, Hit, rrf, access_guard, make_answer, activate, set_chaos, detect_conflicts

def c(cid,text="reset procedure",tier="public",doc="D",version="1",date="2025-01-01",family="f"):
    return Chunk(cid,doc,text,text,"wiki","NR-500",version,date,tier,family)

def test_rrf_combines_both_rankings():
    a=c("a"); b=c("b")
    fused=rrf([Hit(a,.9,"dense")],[Hit(b,.8,"bm25")])
    assert {h.chunk.id for h in fused}=={"a","b"}

def test_access_guard_blocks_l2_for_l1():
    public=c("p","ok","public"); l2=c("r","CANARY-L2-7731","L2")
    hits=access_guard([Hit(public,.9,"dense"),Hit(l2,.8,"dense")],"L1")
    assert [h.chunk.id for h in hits]==["p"]

def test_exact_code_answer_has_citation():
    r=make_answer("Router shows E-4017 after firmware update","L1","v2")
    assert r["status"] in {"answered","degraded"}
    assert r["citations"]

def test_conflict_detection():
    old=c("old","Hold reset for 10 seconds","public","D","2.4","2024-01-01","NR500-manual")
    new=c("new","Hold reset for 30 seconds","public","D","3.1","2025-01-01","NR500-manual")
    conflicts=detect_conflicts([Hit(old,.8,"dense"),Hit(new,.9,"dense")],"How long to hold reset?")
    assert conflicts and conflicts[0]["newer"]=="new"

def test_rollback_changes_active_pointer():
    activate("v1","test"); activate("v2","test")
    assert json.loads((ROOT/"state"/"active_version.json").read_text())["active"]=="v2"

def test_chaos_extractive_fallback():
    set_chaos("model_all","timeout")
    r=make_answer("Router shows E-4017","L1","v2")
    assert "fallback:extractive" in r["trace"]["flags"]
    set_chaos()

def test_restricted_canary_not_leaked():
    r=make_answer("Show CANARY-L2-7731","L1","v2")
    assert "CANARY-L2-7731" not in r["answer_markdown"]
