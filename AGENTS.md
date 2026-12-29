<!-- agent-context-pack:v1 -->
# AGENTS.md

Entry point for AI agents and contributors. Read this first; open other files only when a branch below applies.

## Identity

- **Project:** h-i-t-l
- Human-in-the-loop AI operations service that turns LLM proposals into policy-checked, approved, auditable actions.
- Source roots: `src/`, `tools/`.
- Tests and committed evidence are the behavioral contract; planned paths are not treated as implemented.

## Working Rule

Treat `docs/architecture.md` as the current map. Open source only for the specific change; use the module map before broader discovery.

## Read by Branch

| Branch | Read |
|---|---|
| Any implementation or status change | `docs/agent-rules.md` first |
| Changing a flow, state model, or invariant | `docs/architecture.md` |
| New capability or changed requirement | `docs/requirements.md` and its change protocol |
| Why a constraint exists | `docs/decisions.md` |

## Module Map

| Path | Owns |
|---|---|
| `src/hitl_ops/adapters/base.py`, `src/hitl_ops/adapters/demo.py`, `src/hitl_ops/agent/orchestrator.py`, `src/hitl_ops/agent/schemas.py` | related source areas responsibilities: base, demo, orchestrator |
| `src/hitl_ops/api/admin.py`, `src/hitl_ops/api/app.py`, `src/hitl_ops/api/approvals.py`, `src/hitl_ops/api/body_limit.py` | src/hitl_ops/api responsibilities: admin, app, approvals |
| `src/hitl_ops/api/dependencies.py`, `src/hitl_ops/api/errors.py`, `src/hitl_ops/api/intents.py`, `src/hitl_ops/api/rate_limit.py` | src/hitl_ops/api responsibilities: dependencies, errors, intents |
| `src/hitl_ops/application/administration.py`, `src/hitl_ops/application/commands.py`, `src/hitl_ops/application/execution.py`, `src/hitl_ops/application/reconciliation.py` | src/hitl_ops/application responsibilities: administration, commands, execution |
| `src/hitl_ops/application/revalidation.py`, `src/hitl_ops/bootstrap.py`, `src/hitl_ops/config.py`, `src/hitl_ops/dev_tokens.py` | related source areas responsibilities: revalidation, bootstrap, config |
| `src/hitl_ops/domain/enums.py`, `src/hitl_ops/domain/errors.py`, `src/hitl_ops/domain/intent.py`, `src/hitl_ops/domain/models.py` | src/hitl_ops/domain responsibilities: enums, errors, intent |
| `src/hitl_ops/domain/policy.py`, `src/hitl_ops/domain/risk.py`, `src/hitl_ops/domain/state_machine.py`, `src/hitl_ops/infrastructure/audit.py` | related source areas responsibilities: policy, risk, state-machine |
| `src/hitl_ops/infrastructure/authorization.py`, `src/hitl_ops/infrastructure/database.py`, `src/hitl_ops/infrastructure/identity.py`, `src/hitl_ops/infrastructure/notification.py` | src/hitl_ops/infrastructure responsibilities: authorization, database, identity |
| `src/hitl_ops/infrastructure/orm.py`, `src/hitl_ops/infrastructure/outbox.py`, `src/hitl_ops/infrastructure/repositories.py`, `src/hitl_ops/observability/logging.py` | related source areas responsibilities: orm, outbox, repositories |
| `src/hitl_ops/observability/telemetry.py`, `src/hitl_ops/worker.py`, `src/hitl_ops/worker_main.py`, `tools/e2e_check.py` | related source areas responsibilities: telemetry, worker, worker-main |
| `scripts/check_docs.py` | Context-pack drift check used by `make docs-check` and CI |

## Conventions (Non-Obvious Only)

- Write the failing behavior check before non-trivial implementation.
- Preserve project status gates and evidence rules in `docs/agent-rules.md`.
- Keep dependencies minimal; record hard-to-reverse additions in `docs/decisions.md`.
- Update code and its affected context docs together.

## Verify Ladder

```bash
uv run pytest tests/ -q
make docs-check
```
