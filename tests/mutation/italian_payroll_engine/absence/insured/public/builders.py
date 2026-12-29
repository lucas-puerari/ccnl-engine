"""Clauses and context of a leave a public administration pays, for the unit tests.

The worker is a nurse of Comparto Sanità on 2,298.21 a month, March 2026: a day
is 1/26, so the five of a week are 441.95, and an hour 1/156.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING, Any, NamedTuple
from unittest.mock import patch

from italian_payroll_engine.absence.insured.public.models import (
    EmployerPaidLeave,
    PublicLeave,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.event.registry.handlers import _HANDLER_REGISTRY
from italian_payroll_engine.events import PaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.event.handlers import _EventHandlerCtx

__all__ = [
    "BORN",
    "PAID_BY_CLAUSE",
    "WEEK",
    "Posted",
    "clause",
    "context",
    "no_hourly_base",
    "posted",
    "run_handler",
    "section",
]

WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
BORN = date(2025, 6, 1)
#: Path of the rule a leave the agreement pays cites.
PAID_BY_CLAUSE = "ccnl/sanita-aran:work_rules.insured_absence.employer_paid"


def clause(leave: PublicLeave, **values: Any) -> EmployerPaidLeave:  # noqa: ANN401
    """Return a clause that pays ``leave`` whole, with ``values`` in place.

    Returns:
        The clause, with the source of one of Comparto Sanità.
    """
    work = load_ccnl("sanita-aran").work_rules
    assert work is not None
    assert work.insured_absence is not None
    source = work.insured_absence.employer_paid[0].provenance
    return EmployerPaidLeave.model_validate({
        "leave": leave,
        "share": Decimal(1),
        "provenance": source.model_dump(),
        **values,
    })


def section(rule: EmployerPaidLeave) -> str | None:
    """Return the article ``rule`` cites.

    Returns:
        The section of its source.
    """
    return present(rule.provenance.location).section


@cache
def context() -> _EventHandlerCtx:
    """Return the context the run of the nurse gives to an event handler.

    Returns:
        The context, taken from a run whose handler posts nothing.
    """
    seen: list[_EventHandlerCtx] = []

    def spy(_event: object, ctx: _EventHandlerCtx) -> EventEffect:
        seen.append(ctx)
        return EventEffect()

    with patch.dict(_HANDLER_REGISTRY, {PaternityLeaveEvent: spy}):
        commercio_run(
            PaternityLeaveEvent(WEEK),
            ccnl_id="sanita-aran",
            level_code="PROFESSIONISTI",
            category=WorkerCategory.IMPIEGATO,
            roles=frozenset({"infermiere"}),
            month=3,
        )
    return seen[0]


def no_hourly_base() -> _EventHandlerCtx:
    """Return the context of a run whose hourly pay cannot be derived.

    Returns:
        The context without the terms of the hour.
    """
    return replace(context(), hourly=HourlyTerms())


class Posted(NamedTuple):
    """What a handler returns, in values a test can state.

    Attributes:
        lines: Suffix, amount and units of each item.
        decision: Capability, reason, path of the rule and amount.
        inputs: Inputs of the decision, as text.
        source: Section the decision cites.
        issues: Code and capability of each issue.
        outside_tfr: What the TFS and TFR base loses.
        figurative: Lost pay in the base of the credit fund.
    """

    lines: list[tuple[str, str, str]]
    decision: tuple[str, str, str, str] | None
    inputs: dict[str, str]
    source: str | None
    issues: list[tuple[str, str | None]]
    outside_tfr: Decimal
    figurative: Decimal


def run_handler(
    handler: Callable[..., EventEffect],
    event: object,
    *clauses: EmployerPaidLeave,
    ctx: _EventHandlerCtx | None = None,
    **terms: Any,  # noqa: ANN401
) -> EventEffect:
    """Return the effect ``handler`` gives ``event`` for the nurse.

    Args:
        handler: Handler of a leave the administration pays.
        event: The leave.
        clauses: The clauses of the agreement.
        ctx: The context, that of :func:`context` by default.
        terms: Fields of the ``InsuredTerms`` to replace.

    Returns:
        The effect.
    """
    ctx = ctx or context()
    insured = replace(present(ctx.insured), **terms)
    payer = replace(present(insured.public), clauses=clauses)
    return handler(event, ctx, insured, payer)


def posted(effect: EventEffect) -> Posted:
    """Return the values of ``effect``.

    Returns:
        Its lines, its only decision, its issues and its bases.
    """
    (decision,) = effect.decisions or (None,)
    source = None if decision is None else decision.source
    return Posted(
        [
            (
                item.item_id.rsplit("_", 1)[-1],
                str(item.amount),
                str(getattr(item, "absence_days", None)),
            )
            for item in effect.items
        ],
        None
        if decision is None
        else (
            decision.capability,
            decision.reason_code,
            str(decision.rule),
            str(decision.amount),
        ),
        {} if decision is None else {k: str(v) for k, v in decision.inputs.items()},
        None if source is None else source.section,
        [(issue.code, issue.capability) for issue in effect.issues],
        effect.tfr_delta,
        effect.figurative_pay,
    )
