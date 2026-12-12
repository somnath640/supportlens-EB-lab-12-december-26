# SupportLens Build Plan — Frozen

Status: Implemented and validated.

## Decisions

- Use case: agent-facing copilot.
- Corpus: seeded synthetic Nimbus Tech data, English only.
- Architecture: v1 dense-only; v2 BM25+dense RRF, rerank fallback path, access guard, conflict detection, calibrated abstention.
- Models: deterministic mock Model A/B/C fallback; hosted providers optional.
- Golden set: 90 items, 50 dev / 40 test.
- KPIs: retrieval P/R/MRR, groundedness, citation accuracy, hallucination, false-IDK, unsafe-answer, latency, conflict surfacing, leak rate, fallback, override proxy.
- Conflict rule: lead with newer effective date and cite both.
- Access tiers: public < L1 < L2 < security; tier comes only from the request context.

## Build phases

1. Bootstrap package, CLI/API, configuration and trace contract.
2. Generate synthetic corpus and 90-item golden set.
3. Build v1 dense and v2 hybrid-style retrievers.
4. Add access guard, conflicts, routing, fallback, rollback and chaos.
5. Run red-team and unit/component tests.
6. Execute test split once and generate reports.
7. Rehearse demo and document reproduction.

## Acceptance

- `make test-fast` passes.
- `make qa` passes all quality gates.
- Rollback visibly changes pipeline version and sources.
- Reranker failure and both-model failure produce safe fallback traces.
- Router emits deterministic model and reason.
- Reports: `reports/TEST_REPORT.md`, `reports/eval_v1.json`, `reports/eval_v2.json`, `reports/redteam_log.md`, `reports/chaos_report.md`, `reports/rollback_report.md`, `reports/router_report.md`.
