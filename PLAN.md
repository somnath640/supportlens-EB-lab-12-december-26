# Support Knowledge Assistant: Final Plan (3-hour build)

## Status

Approved execution plan. Implementation uses mock/offline mode by default and optional live Anthropic providers only when environment credentials are available.

## Decisions

| ID | Decision | Reason |
|---|---|---|
| A1 | Agent-facing copilot | Human review reduces residual customer harm; L1/L2 provides access-tier testing |
| A2 | 3.5-hour build | Fits the stated session constraint and prioritizes mandatory R8-R12 |
| A3 | Shared build, own repo each | Public individual repository requirement |
| A4 | Streamlit UI + CLI | UI displays evidence clearly; CLI repeats rollback and faults |
| B1-B4 | Synthetic fictional vendor, ~120 docs, English, access tiers | Known-answer conflicts and injections are reproducible |
| C1 | Reuse `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN` | Credentials remain in environment; no secrets written |
| C2 | Haiku 5.5 + Opus 5.5 | Large cost/capability gap makes routing visible |
| C3 | $25 spending cap | Stop before each paid run exceeds budget |
| C4 | Local embeddings | Repeatable, offline, no embedding API cost |
| D1-D3 | Wrong answer worse than abstention; P95 <=6s; newest leads | Safety-first threshold and conflict policy |
| D4 | User rates ~10 drafts | Simulated override proxy is labelled, not measured with real agents |
| E1 | Single-turn | Single ticket question avoids scope and time cost |
| E2 | Publishing delayed pending account/repository approval | No repo push or public action without explicit approval |
| E3-E4 | Transcript, screenshots and recording; 15+ min demo | Full evidence script rehearsed locally |

## Lean scale

- ~6 manuals
- ~8 release notes
- ~30 wiki articles
- ~76 resolved tickets
- 40 golden questions: exact code 8, paraphrase 9, multi-source 5, conflict 4, unanswerable 9, restricted 5
- 25 dev / 15 test, fixed by construction
- Embeddings: compare `bge-small-en-v1.5` and `e5-small-v2`
- Judge: Haiku 5.5 where credentials support it; deterministic offline checks remain the gate
- Consistency: 5 questions x 3 runs
- Override proxy: 10 drafts

## Architecture

Question + tier → access/version filter → BM25 + dense → RRF → cross-encoder or honest rerank fallback → calibrated cutoff → 3000-token context with 40% top-source reserve → rules-based router → citation check → draft/escalation → JSONL trace.

v1 is dense-only with per-version cosine cutoff. v2 adds hybrid retrieval, reranking, metadata/conflict handling and claim verification. Rollback never removes the access guard.

## Time budget

| Phase | Minutes |
|---|---:|
| 0 Setup and provider check | 10 |
| 1 Synthetic corpus and profile | 25 |
| 2 Golden set and chunkers | 25 |
| 3 v1 baseline/logging/eval | 25 |
| 4 v2, ablation and cutoff | 35 |
| 5 Router/fallback/rollback/UI/evidence | 30 |
| 6 RT1-RT11 red team | 20 |
| 7 Frozen test run and override rating | 15 |
| 8 README, clean-clone, secret scan, rehearsal | 25 |

## Mandatory verification

- Both pipeline versions return measurably different results.
- Live rollback v2 -> v1 changes sources/conflict behavior.
- Retriever and generation failures activate visible fallback traces.
- Router uses at least two model labels under an explainable policy.
- Test split is evaluated only after dev tuning is frozen.
- Every number in reports comes from executed report/test artifacts.
