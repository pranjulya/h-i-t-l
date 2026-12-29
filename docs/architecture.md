# Architecture

> Verified against `0004b28` (2026-10-14). Update in the same commit as any flow, state, or invariant change.

## 1. Shape

Human-in-the-loop AI operations service that turns LLM proposals into policy-checked, approved, auditable actions.

## 2. Component Map

| Component | Responsibility |
|---|---|
| `src/` | Source area; see `AGENTS.md` for literal files |
| `tools/` | Source area; see `AGENTS.md` for literal files |

Detailed project design remains in the existing HLD, LLD, ADR, operations, and evaluation documents. This file is the short routing map, not a duplicate specification.

## 3. Invariants

| ID | Invariant | Enforced in |
|---|---|---|
| I1 | The LLM proposes only allow-listed intents and never holds infrastructure credentials. | Source and tests mapped in `AGENTS.md` |
| I2 | PostgreSQL is authoritative for intents, approvals, executions, and audit events. | Source and tests mapped in `AGENTS.md` |
| I3 | A material intent change creates a new revision and invalidates prior approval. | Source and tests mapped in `AGENTS.md` |

## 4. State & Persistence Models

See the mapped source modules and existing detailed design documents for schemas, stores, and lifecycle state.

## 5. Error Map

| Failure Case | Internal Handling | Client/Operator Result |
|---|---|---|
| Invalid or untrusted input | Validate at the boundary before state mutation | Typed rejection without internal detail |
| Required dependency unavailable | Preserve durable state and fail explicitly | Retryable/unavailable outcome; never fabricated success |
| Invariant violation | Stop the transition and retain evidence | Deterministic failure visible to tests and operators |
