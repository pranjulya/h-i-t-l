# Detailed Agent Rules

Preserved from the pre-rollout root instructions. These rules remain authoritative for implementation and status changes.

# Agent instructions

1. Read `Implementation.md` and the current phase file before changing anything.
2. The planning package is already approved and complete on `main`. Do not expand scope without a PRD/architecture update first.
3. Keep business rules in plain Python domain/application services; never place them in prompts, routers, LangGraph nodes, or infrastructure adapters.
4. PostgreSQL is authoritative for intents, approvals, executions, and audit events. Redis may not be a source of truth.
5. The LLM may propose only allow-listed tool intents and must never hold credentials or call infrastructure SDKs.
6. Every state change uses a database transaction, optimistic version check, and audit outbox event.
7. Every material intent change creates a new intent revision and invalidates prior approval; never mutate an approved revision.
8. Implement one phase at a time with the tests and review gate named in that phase.
9. Update phase status only after its Definition of Done is satisfied.
10. New scope requires a PRD and architecture review update before implementation.

## Former Claude-Specific Context

# Project context

Project 05 is a learning-first Human-in-the-Loop AI Ops service. The application converts an agent proposal into a canonical immutable action intent, then applies deterministic risk, policy, approval, revalidation, execution, and audit controls.

Authoritative documents:

- Product contract: `docs/product/PRD.md`
- State rules: `docs/architecture/approval-state-machine.md`
- Risk and policy: `docs/architecture/risk-policy-model.md`
- Component design: `docs/architecture/HLD.md` and `docs/architecture/LLD.md`
- Execution order: `Implementation.md` and `implementation/`

Hard boundaries: no application code before user approval; no LLM-to-infrastructure path; no approval of mutable or vaguely described actions; no execution without current authorization, current policy, target-state revalidation, and an idempotency key.
