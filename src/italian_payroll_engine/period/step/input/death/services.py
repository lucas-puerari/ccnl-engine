"""Quote both ordinary wages used in the survivor settlement."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.termination.death.month.services import death_month_balance
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.termination.death.month.services import (
        DeathMonthSettlement,
    )


def run_death_month_balance(ctx: RunContext) -> DeathMonthSettlement:
    """Settle the survivor balance using the ordinary payroll calculation.

    Returns:
        The separate settlement, quoting both wages only when applicable.
    """
    return death_month_balance(ctx, _death_month_wages)


def _ordinary_wage(ctx: RunContext) -> Decimal:
    """Measure the ordinary chain after ordinary absence deductions.

    Returns:
        The engine's rounded monthly wages less the absences it prices for
        this employed span. Unrelated variable earnings and deductions are
        not part of the survivor award.
    """
    if not any(isinstance(event, AbsenceEvent) for event in ctx.request.events):
        return ctx.monthly_gross
    _, _, entries = variable_events(ctx)
    return ctx.monthly_gross - sum(
        (e.amount for e in entries if e.pay_item_kind == "absence_deduction"),
        Decimal(0),
    )


def _death_month_wages(ctx: RunContext) -> tuple[Decimal, Decimal]:
    """Use ordinary payroll for the same month with and without the death.

    Returns:
        Wages accrued through death and wages due had employment continued.
        Retain the hire date, work schedule and absences in both cases.
    """
    # Context outcomes themselves depend on the settlement step.
    from italian_payroll_engine.period.context.request.services import (  # noqa: PLC0415
        build_pay_context,
    )

    request = ctx.request
    if ctx.proration.posted_by is not None:
        # A separate termination run may settle the award after wages posted.
        month = request.period_id
        request = replace(request, run=PayrollRun.regular(month.year, month.month))
        ctx = build_pay_context(request, ctx.repo, ctx.resolver)
    ongoing = replace(present(request.employment_period), ended_on=None, ended_by=None)
    events = tuple(
        e
        for e in request.events
        if not isinstance(e, (TerminationTFREvent, NoticeIndemnityEvent))
    )
    month_end = build_pay_context(
        replace(request, employment_period=ongoing, events=events),
        ctx.repo,
        ctx.resolver,
    )
    return _ordinary_wage(ctx), _ordinary_wage(month_end)
