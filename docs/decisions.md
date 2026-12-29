# Architectural Decisions & Rationale Index

Decisions here are binding constraints. Create a full ADR only for a hard-to-reverse, surprising decision with a material trade-off.

## Decision Index

| Decision | Status | Rationale / Context | Consequence / Trade-off |
|---|---|---|---|
| Deterministic policy core | Accepted | Prompts cannot own authorization or state transitions. | Domain services are shared by CLI and HTTP adapters. |
| Optimistic transactional updates | Accepted | Prevent stale approvals and duplicate execution. | Every state change emits an audit outbox event. |
| Risk-tiered approval | Accepted | Apply stronger human review to higher-impact actions. | Critical actions require distinct approval levels. |
