# ADR-001: Hybrid retrieval for v2

- Status: Accepted.
- Context: Mixed manuals, wiki sections and tickets include exact codes plus paraphrased symptoms.
- Options: pure dense, pure BM25, hybrid RRF, hybrid+rerank, full graph.
- Decision: Dense + BM25 RRF for v2, with rerank when available and deterministic degradation otherwise.
- Consequences: Exact-code recall improves and access/conflict stages are testable; reranking latency is bounded.
- Evidence: `reports/ablation.md` and `reports/eval_v2.json`.
