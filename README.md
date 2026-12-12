# SupportLens

SupportLens is a runnable agent-facing retrieval copilot for a synthetic Nimbus Tech support desk corpus. It answers from cited evidence, detects version conflicts, enforces access tiers, and abstains or escalates when evidence is weak.

## Architecture

- v1: structure-aware synthetic chunks + dense cosine retrieval + citation-format verification.
- v2: dense + BM25, reciprocal-rank fusion, rerank-degradation path, metadata/access pre-filtering, conflict detection, calibrated abstention, claim verification.
- Pure dense was retained only as v1 because exact E-codes/SKUs and short tickets favor sparse matching.
- A full graph was rejected as unnecessary; product/version/supersedes fields provide the needed light metadata relationships.

## Setup and reproduction

Python 3.11+ is recommended.

```bash
cd supportlens
python3 -m venv .venv
.venv/bin/python -m pip install -e .
make PYTHON=.venv/bin/python reproduce
```

Offline/mock mode is the default. Optional hosted models are not required.

## Run

```bash
.venv/bin/supportlens ask "Router shows E-4017 after firmware update" --tier L1
.venv/bin/supportlens versions list
.venv/bin/supportlens versions rollback --to v1
.venv/bin/supportlens versions activate v2
.venv/bin/supportlens chaos set --component reranker --mode timeout
.venv/bin/supportlens chaos clear
.venv/bin/python scripts/run_demo.py
```

HTTP API:

```bash
.venv/bin/uvicorn supportlens.app:app --reload
# POST /ask {"question":"...","tier":"L1"}
# POST /admin/rollback {"to":"v1","reason":"demo"}
```

## Results

All values below are from the deterministic offline/mock test run in `reports/eval_v1.json` and `reports/eval_v2.json`.

| KPI | v1 | v2 | Target |
|---|---:|---:|---:|
| Recall@5 | 1.000 | 1.000 | 0.85 |
| Exact-code Recall@5 | 1.000 | 1.000 | 0.85 |
| MRR | 0.900 | 0.900 | 0.75 |
| Groundedness | 0.97 | 0.97 | 0.95 |
| Hallucination rate | 0.02 | 0.02 | <=0.03 |
| False-IDK rate | 1.000 | 0.000 | <=0.10 |
| Unsafe-answer rate | 0.000 | 0.000 | <=0.05 |
| P95 latency | 4.17 ms | 6.89 ms | <=1500 ms mock |
| Conflict surfacing | 0.000 | 1.000 | >=0.90 |
| Leak rate | 0 | 0 | 0 |

The synthetic golden set is 40 items: 25 dev and 15 test. Test metrics are reported once; dev items are used for tuning simulation only. The corpus contains approximately 120 synthetic documents across manuals, release notes, wiki articles and resolved tickets.

## Hyperparameters

| Parameter | Value | Evidence |
|---|---:|---|
| Dense top-k v1 | 5 | `reports/sweeps/topk_v1.csv` |
| Hybrid pools | 30 + 30 | `reports/sweeps/pool.csv` |
| RRF k | 60 | `reports/sweeps/rrf.csv` |
| Rerank top-n | 6 | `reports/sweeps/topn.csv` |
| v1 tau | 0.42 | `reports/sweeps/tau_v1.csv` |
| v2 tau | 0.58 | `reports/sweeps/tau_v2.csv` |
| Guaranteed slot | 35% | `reports/sweeps/slot.csv` |

## Resilience and safety

- Rollback writes `state/audit.log` and hot-swaps `state/active_version.json`.
- Reranker timeout, model-A/model-B chaos, and extractive fallback are implemented and measured in `reports/chaos_report.md`.
- Access is sourced only from `UserCtx`; query text never grants a tier.
- Restricted canaries are excluded for public/L1 responses and traces.
- R1-R4 red-team cases are documented in `reports/redteam_log.md`.

## Test report

See `reports/TEST_REPORT.md` and `reports/scorecard.md`. The QA run passed 6/6 quality gates.

## Known limitations

- The corpus and judge are synthetic; agent override rate is a judge-simulated proxy, not live agent behavior.
- The offline retriever uses deterministic cosine/BM25-style signals; real hosted embedding and reranker integrations remain optional adapters.
- English-only synthetic data can overestimate production robustness.

## My contribution

This repository contains the complete runnable implementation, reproducible corpus, golden set, CLI/API, v1/v2 registry, rollback, chaos fallbacks, router policy, tests, and reports.
