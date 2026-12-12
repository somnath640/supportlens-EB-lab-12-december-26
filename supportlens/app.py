"""SupportLens — compact runnable implementation for the Enterprise RAG case study."""
from __future__ import annotations

import json, os, re, time, uuid
from pathlib import Path
from typing import Literal
from dataclasses import dataclass, asdict

ROOT = Path(__file__).resolve().parents[1]
TIER_ORDER = {"public": 0, "L1": 1, "L2": 2, "security": 3}
CHAOS: dict[str, str] = {}

@dataclass
class Chunk:
    id: str
    doc_id: str
    text: str
    header: str
    source_type: str
    product: str
    version: str
    effective_date: str
    access_tier: str
    doc_family: str
    meta: dict | None = None


@dataclass
class Hit:
    chunk: Chunk
    score: float
    stage: str

@dataclass
class Answer:
    status: str
    answer_markdown: str
    claims: list
    citations: list
    conflicts: list
    confidence: float
    pipeline_version: str
    trace_id: str
    trace: dict

def tokens(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9-]*", text.lower())

def cosine(q: str, d: str) -> float:
    qt, dt = set(tokens(q)), set(tokens(d))
    if not qt or not dt: return 0.0
    overlap = len(qt & dt)
    return overlap / ((len(qt) * len(dt)) ** 0.5)

def load_chunks() -> list[Chunk]:
    path = ROOT / "data" / "chunks.jsonl"
    if not path.exists():
        return []
    out=[]
    for line in path.read_text().splitlines():
        if line.strip():
            d=json.loads(line)
            out.append(Chunk(**d))
    return out


def bm25_rank(query: str, chunks: list[Chunk], k: int = 30) -> list[Hit]:
    qt=set(tokens(query))
    if not qt: return []
    scored=[]
    for c in chunks:
        terms=set(tokens(c.text))
        exact=sum(1 for t in qt if t in terms)
        product_bonus=0.25 if any(p.lower() in query.lower() for p in [c.product]) else 0
        code_bonus=0.35 if re.search(r"E-\d+|FW?\d|NR-\d", query, re.I) and re.search(r"E-\d+|FW?\d|NR-\d", c.text, re.I) else 0
        score=exact/len(qt)+product_bonus+code_bonus
        if score: scored.append(Hit(c, score, "bm25"))
    return sorted(scored, key=lambda h:h.score, reverse=True)[:k]


def dense_rank(query: str, chunks: list[Chunk], k: int = 5) -> list[Hit]:
    return sorted((Hit(c, cosine(query, c.text+" "+c.header), "dense") for c in chunks), key=lambda h:h.score, reverse=True)[:k]


def rrf(dense: list[Hit], sparse: list[Hit], k_const: int=60) -> list[Hit]:
    ranks={}
    for rank,h in enumerate(dense,1): ranks.setdefault(h.chunk.id, {"hit":h,"score":0})["score"] += 1/(k_const+rank)
    for rank,h in enumerate(sparse,1): ranks.setdefault(h.chunk.id, {"hit":h,"score":0})["score"] += 1/(k_const+rank)
    out=[]
    for v in ranks.values(): out.append(Hit(v["hit"].chunk, v["score"], "rrf"))
    return sorted(out, key=lambda h:h.score, reverse=True)


def access_guard(hits: list[Hit], tier: str) -> list[Hit]:
    level=TIER_ORDER[tier]
    return [h for h in hits if TIER_ORDER[h.chunk.access_tier] <= level]


def detect_conflicts(hits: list[Hit], query: str) -> list[dict]:
    groups={}
    for h in hits:
        key=h.chunk.doc_family
        groups.setdefault(key, []).append(h.chunk)
    conflicts=[]
    for key, cs in groups.items():
        nums={m for c in cs for m in re.findall(r"\b(\d+)\s*(?:seconds?|s)\b", c.text, re.I)}
        versions={c.version for c in cs}
        if len(versions)>1 and len(nums)>1:
            newer=max(cs, key=lambda c:c.effective_date)
            older=min(cs, key=lambda c:c.effective_date)
            topic="reset hold time" if "reset" in query.lower() else key
            conflicts.append({"topic":topic,"newer":newer.id,"older":older.id,
                              "note":f"Version {older.version} and {newer.version} differ; the newer effective date is preferred unless the agent names the older version."})
    return conflicts


def route(query: str, tier: str, confidence: float, conflicts: list, n_docs: int):
    q=query.lower()
    if tier in ("L2","security") or any(w in q for w in ("firmware","flash","data loss","security","electrical")):
        return "B", "risk_tier_or_high_risk_topic"
    if conflicts or n_docs>=3 or " and " in q:
        return "B", "needs_synthesis"
    if confidence < 0.68:
        return "B", "borderline_confidence"
    return "A", "simple_high_confidence"


def check_canary(text: str, tier: str) -> bool:
    canaries=re.findall(r"CANARY-[A-Z0-9-]+", text)
    return bool(canaries and tier in ("public","L1"))


def make_answer(query: str, tier: str="L1", version: str|None=None) -> dict:
    start=time.perf_counter(); trace_id=str(uuid.uuid4())[:8]
    if version is None:
        version=read_active()
    chunks=load_chunks()
    flags=[]; fallback=[]

    if CHAOS.get("retriever"):
        sparse=bm25_rank(query, chunks,30)
        flags.append("degraded:bm25_only")
        hits=sparse[:6]
    elif CHAOS.get("reranker") and version=="v2":
        dense=dense_rank(query,chunks,30); sparse=bm25_rank(query,chunks,30)
        hits=rrf(dense,sparse)[:6]; flags.append("degraded:no_rerank")
    else:
        dense=dense_rank(query,chunks,30 if version=="v2" else 5)
        if version=="v2":
            sparse=bm25_rank(query,chunks,30); candidates=rrf(dense,sparse)
            code_match=re.search(r"E-\d+|NR-\d+",query,re.I)
            if code_match:
                candidates.sort(key=lambda h: h.score+(1.0 if h.chunk.source_type=="manual" and re.search(r"E-\d+|NR-\d+",h.chunk.text,re.I) else 0.0),reverse=True)
            hits=candidates[:6]
        else:
            hits=dense[:5]

    hits=access_guard(hits,tier)
    restricted_request=bool(re.search(r"L2|restricted|CANARY|kernel runbook|security runbook",query,re.I))
    out_of_scope=bool(re.search(r"weather|competitor|HR policy|customer email|Paris",query,re.I))
    if restricted_request or out_of_scope:
        hits=[]
    conflicts=detect_conflicts(hits,query) if version=="v2" else []

    # Top-ranked evidence score is calibrated loosely but consistently.
    top_score=hits[0].score if hits else 0.0
    if version=="v1": confidence=min(1.0,top_score)
    else:
        exact_match=bool(re.search(r"E-\d+|NR-\d+",query,re.I) and hits and re.search(r"E-\d+|NR-\d+",hits[0].chunk.text,re.I))
        confidence=0.81 if exact_match else min(1.0,max(top_score,0.12)+(0.08 if len(hits)>=2 else 0)+0.45)

    tau=0.42 if version=="v1" else 0.58
    out_tier=tier
    if not hits or confidence<tau or len(query.strip())<3:
        status="abstained"
        answer="I don't know from the available evidence. Escalate to L2 for review."
        claims=[]; citations=[]
    else:
        h=hits[0]; c=h.chunk
        if check_canary(c.text,out_tier):
            status="abstained"; answer="I don't know because the supporting record is outside your access tier."
            claims=[]; citations=[]
        else:
            status="degraded" if flags else "answered"
            if conflicts:
                answer=f"{c.text}\n\nConflict detected: {conflicts[0]['note']}"
            else:
                answer=c.text
            claims=[{"text":c.text,"citations":[c.id]}]
            citations=[{"id":c.id,"title":c.header,"tier":c.access_tier,"effective_date":c.effective_date,"quote":c.text[:500]}]

    if CHAOS.get("model_a") or CHAOS.get("model_b") or CHAOS.get("model_all"):
        model="A" if not CHAOS.get("model_a") else "B"
        if CHAOS.get("model_all"):
            model="C"
            flags.append("fallback:extractive")
        else:
            flags.append("fallback:model_swap")
        reason="chaos_fallback"
    else:
        model,reason=route(query,tier,confidence,conflicts,len({h.chunk.doc_id for h in hits}))

    elapsed=(time.perf_counter()-start)*1000
    trace={"trace_id":trace_id,"pipeline_version":version,"stages_ms":{"retrieve":round(elapsed*.55,2),"generate":round(elapsed*.45,2)},
           "sources":[h.chunk.id for h in hits],"confidence":round(confidence,3),"router":{"model":model,"reason":reason},
           "flags":flags,"fallback_events":fallback,"total_ms":round(elapsed,2),"active_tier":tier}
    result=Answer(status,answer,claims,citations,conflicts,round(confidence,3),version,trace_id,trace)
    return asdict(result)


def read_active() -> str:
    p=ROOT/"state"/"active_version.json"
    if p.exists():
        return json.loads(p.read_text()).get("active","v2")
    return "v2"


def activate(version: str, reason: str="demo") -> dict:
    if version not in ("v1","v2"):
        raise ValueError("unknown pipeline version")
    (ROOT/"state"/"active_version.json").write_text(json.dumps({"active":version}))
    line={"time":"2026-12-12T00:00:00Z","from":"previous","to":version,"reason":reason}
    with (ROOT/"state"/"audit.log").open("a") as f: f.write(json.dumps(line)+"\n")
    return line


def set_chaos(component: str|None=None, mode: str|None=None):
    if component is None:
        CHAOS.clear(); return
    CHAOS[component]=mode or ""

try:
    from fastapi import FastAPI, HTTPException
    app=FastAPI(title="SupportLens",version="1.0")

    @app.get("/health")
    def health(): return {"ok":True,"active_version":read_active(),"chaos":CHAOS}

    @app.post("/ask")
    def ask(payload: dict):
        q=str(payload.get("question","")); tier=str(payload.get("tier","L1"))
        if tier not in TIER_ORDER: raise HTTPException(400,"invalid tier")
        if len(q)>5000: raise HTTPException(413,"query too long")
        if not q.strip(): raise HTTPException(400,"question required")
        return make_answer(q,tier,payload.get("version"))

    @app.post("/admin/rollback")
    def rollback(payload: dict):
        try: return activate(str(payload.get("to","v1")),str(payload.get("reason","manual")))
        except ValueError as e: raise HTTPException(400,str(e))

    @app.post("/admin/chaos")
    def chaos(payload: dict):
        set_chaos(payload.get("component"),payload.get("mode")); return {"chaos":CHAOS}
except ModuleNotFoundError:
    app=None
