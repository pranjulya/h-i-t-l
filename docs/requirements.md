# Requirements

This register tracks behavior obligations and the formal change protocol.

## Requirement Register

| ID | Requirement | Source of Truth | Tests | Status |
|---|---|---|---|---|
| R1 | The LLM proposes only allow-listed intents and never holds infrastructure credentials. | `src/hitl_ops/adapters/base.py` and `docs/architecture.md` | `tests/` | done |
| R2 | PostgreSQL is authoritative for intents, approvals, executions, and audit events. | `src/hitl_ops/adapters/base.py` and `docs/architecture.md` | `tests/` | done |
| R3 | A material intent change creates a new revision and invalidates prior approval. | `src/hitl_ops/adapters/base.py` and `docs/architecture.md` | `tests/` | done |

## Out of Scope

- Capabilities not present in source or approved project plans.
- Provider, infrastructure, publication, or spending changes without explicit authorization.
- Claims of measured behavior without committed evidence.

## Change Protocol

1. Update or append the requirement row; never reuse retired IDs.
2. Update `docs/architecture.md` when flows, state, or invariants change.
3. Update public contracts and tests together.
4. Record hard-to-reverse trade-offs in `docs/decisions.md`.
5. Run `make docs-check` and the project verify command.
6. Commit code and affected documentation together.
