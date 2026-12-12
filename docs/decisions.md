# Decision Log

| ID | Decision | Reason |
|---|---|---|
| A1 | Agent-facing copilot | Human review lowers residual risk and supports L1/L2 access testing |
| A2 | 3.5-hour build | User constraint drives lean corpus and dropped stretch work |
| A3 | Shared build, individual repositories | Meets the four case-study submission model |
| A4 | Streamlit + CLI | Visual evidence and repeatable rollback/fault demonstrations |
| B1-B4 | ~120 synthetic English documents with access tiers | Reproducible planted conflicts, injections and missing topics |
| C1 | Environment-only Anthropic credentials | Reuses existing environment settings without persisting secrets |
| C2 | Haiku 5.5 + Opus 5.5 | Visible cost/capability routing gap |
| C3 | $25 paid-run cap | Protects from accidental spending |
| C4 | Local embeddings | Offline repeatability and no embedding API cost |
| D1-D3 | Safety-first abstention, P95 <=6 s, newest conflict first | Wrong answers are costlier than unnecessary abstention |
| D4 | 10-draft override proxy | Explicitly simulated rather than presented as live-agent evidence |
| E1 | Single-turn | Keeps context and build work bounded |
| E2 | No repo publishing until approval | Git push is not performed without explicit authorization |
| E3-E4 | Saved evidence and full demo script | 15+ minute slot can cover every mandatory behavior |

No plan.md was present in the workspace. This file records the approved final-plan decisions.
