# AGENTS.md
Build SupportLens per DESIGN.md and preserve the public contracts in supportlens/app.py.
- Synthetic data only.
- Tune dev split only; evaluate test split once.
- Every hyperparameter needs local sweep evidence.
- Never expose tier-restricted canaries to public/L1 users.
- Rollback, fallback and router are mandatory and must be demonstrable.
