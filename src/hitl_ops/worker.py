"""Worker entry point: claim eligible revisions, execute, reconcile.

Worker identity and network access are separate from API/agent components.
The tick is bounded; a scheduler (compose command or CI job) drives it.

The durable claim/``EXECUTING`` transition commits in its own transaction
*before* the provider call. A provider side effect followed by a worker crash
therefore leaves a durable ``EXECUTING`` claim that reconciliation can resolve,
instead of rolling the claim back and re-sending the same operation.
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

from sqlalchemy import func, or_, select

from hitl_ops.adapters.base import DenyingTargetQuery, InfrastructureAdapter
from hitl_ops.application.execution import ExecutionService
from hitl_ops.application.reconciliation import (
    MAX_RECONCILE_ATTEMPTS,
    ReconciliationService,
)
from hitl_ops.application.revalidation import ExecutionPermit, RevalidationService
from hitl_ops.domain.enums import IntentState
from hitl_ops.domain.errors import DomainError, StateConflictError
from hitl_ops.infrastructure.notification import LoggingNotificationSink
from hitl_ops.infrastructure.orm import ActionIntentORM, ExecutionORM
from hitl_ops.infrastructure.outbox import OutboxPublisher
from hitl_ops.infrastructure.repositories import PolicyBundleRepository

logger = logging.getLogger(__name__)

_EXECUTABLE_STATES = (IntentState.AUTO_APPROVED.value, IntentState.APPROVED.value)
_TICK_LIMIT = 5


async def run_worker_tick(
    session_factory: Any,
    adapter: InfrastructureAdapter,
    notification_sink: Any | None = None,
) -> dict[str, int]:
    """One bounded worker pass: execute eligible intents, reconcile unknowns.

    Reconciliation has exactly one scheduler: this pass. The recovery path may
    move an execution to UNKNOWN and schedule it, but never reconciles on its
    own, so an unresolved provider sees at most one status call per due window.
    """

    stats = {"executed": 0, "reconciled": 0, "skipped": 0}

    # Snapshot due unknowns before executing: reconciliation is a separate pass
    # and must not immediately resolve what this same tick just marked unknown.
    async with session_factory() as session:
        pending_unknowns = (
            (
                await session.execute(
                    select(ExecutionORM.id)
                    .where(
                        ExecutionORM.status == "UNKNOWN",
                        ExecutionORM.reconcile_attempts < MAX_RECONCILE_ATTEMPTS,
                        or_(
                            ExecutionORM.next_reconcile_at.is_(None),
                            ExecutionORM.next_reconcile_at <= func.now(),
                        ),
                    )
                    .order_by(ExecutionORM.next_reconcile_at.asc().nulls_first())
                    .limit(_TICK_LIMIT)
                )
            )
            .scalars()
            .all()
        )

    async with session_factory() as session:
        eligible = (
            await session.execute(
                select(
                    ActionIntentORM.tenant_id, ActionIntentORM.intent_id, ActionIntentORM.revision
                )
                .where(ActionIntentORM.state.in_(_EXECUTABLE_STATES))
                .limit(_TICK_LIMIT)
            )
        ).all()

    for tenant_id, intent_id, revision in eligible:
        command_id = uuid.uuid4().hex
        permit = await _claim(session_factory, adapter, tenant_id, intent_id, revision, command_id)
        if permit is None:
            stats["skipped"] += 1
            continue
        executed = await _execute(session_factory, adapter, permit, command_id)
        if executed:
            stats["executed"] += 1
        else:
            stats["skipped"] += 1

    for execution_id in pending_unknowns:
        command_id = uuid.uuid4().hex
        try:
            async with session_factory() as session, session.begin():
                reconciliation = ReconciliationService(session, adapter)
                await reconciliation.reconcile(
                    execution_id=execution_id, worker_id="execution-worker", command_id=command_id
                )
                stats["reconciled"] += 1
        except DomainError:
            stats["skipped"] += 1
        except Exception:
            # One poisoned execution must not abort the tick: everything after
            # this loop (execution of other revisions, outbox publication)
            # would be starved on every pass until it resolved itself.
            logger.exception("reconciliation failed for execution %s", execution_id)
            stats["skipped"] += 1

    publisher = OutboxPublisher(
        session_factory,
        notification_sink or LoggingNotificationSink(),
    )
    publication = await publisher.publish_pending()
    stats["audited"] = publication["audited"]
    stats["notified"] = publication["notified"]
    # Surfaces a persistently failing audit/notification sink, which is
    # otherwise only visible inside the publisher.
    stats["delivery_failed"] = publication["failed"]
    return stats


async def _claim(
    session_factory: Any,
    adapter: InfrastructureAdapter,
    tenant_id: str,
    intent_id: Any,
    revision: int,
    command_id: str,
) -> ExecutionPermit | None:
    """Claim and revalidate, committing the EXECUTING state durably."""

    try:
        async with session_factory() as session, session.begin():
            bundle = await PolicyBundleRepository(session).get_active(tenant_id)
            if bundle is None:
                return None
            revalidation = RevalidationService(session)
            permit = await revalidation.claim_and_revalidate(
                tenant_id=tenant_id,
                intent_id=intent_id,
                revision=revision,
                worker_id="execution-worker",
                command_id=command_id,
                target_query=_target_query_for(adapter),
                bundle=bundle,
            )
            if not isinstance(permit, ExecutionPermit):
                return None
            return permit
    except StateConflictError:
        return None


async def _execute(
    session_factory: Any,
    adapter: InfrastructureAdapter,
    permit: ExecutionPermit,
    command_id: str,
) -> bool:
    """Invoke the provider and persist the outcome in a fresh transaction."""

    try:
        async with session_factory() as session, session.begin():
            executor = ExecutionService(session, adapter)
            await executor.execute_permit(
                permit, worker_id="execution-worker", command_id=command_id
            )
        return True
    except StateConflictError:
        return False


def _target_query_for(adapter: InfrastructureAdapter) -> Any:
    """Prefer the adapter's own bounded read path; otherwise fail closed."""

    if callable(getattr(adapter, "fetch", None)):
        return adapter
    return DenyingTargetQuery()
