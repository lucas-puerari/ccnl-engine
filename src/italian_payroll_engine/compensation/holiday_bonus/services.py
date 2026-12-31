"""Pay the yearly bonus of :class:`HolidayBonus` and its twelfths at the end.

Ceramica art. 44 (CNEL 482 p. 58, CNEL 68 p. 64): in July 12% of the
minimo and the IPO, in twelfths of the months of service of the year from
1 July to 30 June when the employment starts or ends within it, "la
frazione di mese superiore ai 15 giorni" counting whole.  The months are
counted as those of the extra months are (``parameters.accrual_rule``,
:class:`~italian_payroll_engine.extra_month.accrual.models.ExtraMonthAccrual`):
the absences that suspend accrual count none, those stated on the run and those of the
earlier months the extra-month windows of the state record, and art. 44
c. 3 keeps the twelfths of sickness, maternity and injury whole.  The base is the minimo
and the listed allowances of the regular chain, so a part-time worker is
paid in proportion to the hours and an apprentice on the percentage of
the minimo and IPO.  The bonus is ordinary pay for IRPEF, INPS and TFR
(policy of ``fixed_allowance_earning``; art. 67 lists it in the TFR base), out of
the TFR base under a clause with ``tfr_relevant`` false.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.cohort.rules import hire_date
from italian_payroll_engine.compensation.holiday_bonus.rules import (
    covers,
    full_year,
    last_month,
    measure,
    schedule,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import window_days
from italian_payroll_engine.extra_month.qualification.services import (
    run_non_accruing_days,
    unknown_accrual_days,
    worker_accrual_rule,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.holiday_bonus.models import HolidayBonus
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["HolidayBonusSettlement", "bonus_needs_roles", "holiday_bonus", "pays_month"]

_ZERO = Decimal(0)
_KIND = "fixed_allowance_earning"


@dataclass(frozen=True)
class HolidayBonusSettlement:
    """The bonus of a run and what it adds to the totals."""

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    amount: Decimal = _ZERO
    taxed: tuple[bool, bool, bool] = (False, False, False)

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` with the bonus in the bases its policy names.

        Returns:
            A copy of ``totals`` with the INPS, TFR and IRPEF bases and the
            decision of the bonus.
        """
        inps, tfr, irpef = (self.amount if flag else _ZERO for flag in self.taxed)
        return replace(
            totals,
            inps_base=totals.inps_base + inps,
            tfr_base=totals.tfr_base + tfr,
            irpef_base=totals.irpef_base + irpef,
            decisions=totals.decisions + self.decisions,
        )


def pays_month(ctx: RunContext) -> bool:
    """Whether the run pays its month, as the ratei of the extra months.

    Returns:
        ``True`` for a regular run, and for a termination run when the
        regular run of its month is not closed.
    """
    if ctx.run_kind is RunKind.REGULAR:
        return True
    month = ctx.request.period_id
    regular = PayrollRun.regular(month.year, month.month).identifier
    closed = ctx.request.opening_state.accrual.competence_runs
    return ctx.run_kind is RunKind.TERMINATION and regular not in closed


def _accrual(ctx: RunContext, clause: HolidayBonus, year: int) -> ExtraMonthAccrual:
    """Count the months of the window that ends in ``year``.

    The absences that suspend the accrual are those of the run, those the
    extra-month windows of the opening state record for the months closed
    before it and, in a year plan, those the plan states on its other runs.

    Returns:
        The accrual, clipped to the hire and the termination dates.
    """
    request = ctx.request
    plan = request.plan_accrual_days
    stated, unstated = window_days(request.opening_state.accrual.extra_month_windows)
    ccnl = ctx.contract.ccnl
    non_accruing = run_non_accruing_days(request, ccnl) | stated
    unknown = unknown_accrual_days(request.events, ccnl, request) | unstated
    if plan is not None:
        non_accruing |= plan.non_accruing
        unknown |= plan.unknown
    return ExtraMonthAccrual.of(
        schedule(clause),
        year,
        request.employment_period,
        non_accruing_days=non_accruing,
        rule=worker_accrual_rule(ccnl, request.level_code, request.category),
        unknown_days=unknown,
        pattern=request.work_pattern,
    )


def _yearly(ctx: RunContext, clause: HolidayBonus) -> tuple[ExtraMonthAccrual, ...]:
    """Return the window the run of the payment month pays.

    Returns:
        The window that ended last month, or ends with this one for a bonus
        of the calendar year, for an employment that began within it and goes
        on after it; nothing in any other month.
    """
    month = ctx.request.period_id
    if month.month != clause.payment_month:
        return ()
    last = last_month(clause)
    window_end = date(month.year, last, calendar.monthrange(month.year, last)[1])
    period = ctx.request.employment_period
    if period is not None and (
        period.started_on > window_end
        or (period.ended_on is not None and period.ended_on <= window_end)
    ):
        return ()
    return (_accrual(ctx, clause, month.year),)


def _closing(ctx: RunContext, clause: HolidayBonus) -> tuple[ExtraMonthAccrual, ...]:
    """Return the twelfths the run of the termination month pays.

    Returns:
        The window running on the termination date, counted up to it;
        nothing on a run of another month.
    """
    period = ctx.request.employment_period
    ended = None if period is None else period.ended_on
    month = ctx.request.period_id
    if ended is None or (ended.year, ended.month) != (month.year, month.month):
        return ()
    year = ended.year + (1 if ended.month > last_month(clause) else 0)
    return (_accrual(ctx, clause, year),)


def _due(ctx: RunContext, clause: HolidayBonus) -> tuple[ExtraMonthAccrual, ...]:
    """Return the windows a run pays to a worker the clause covers.

    Returns:
        The year's, that of the end of the employment, or nothing.
    """
    if not pays_month(ctx):
        return ()
    return _yearly(ctx, clause) + _closing(ctx, clause)


def bonus_needs_roles(ctx: RunContext, clause: HolidayBonus) -> bool:
    """Whether a run with no roles stated pays ``clause`` or not by them.

    Returns:
        ``True`` only in a run that would pay it: in the other months the
        roles move no amount.
    """
    hired = hire_date(ctx.request.employment_period, ctx.request.seniority)
    return clause.needs_roles(hired, ctx.worker_category) and any(
        a.accrued for a in _due(ctx, clause)
    )


def holiday_bonus(ctx: RunContext) -> HolidayBonusSettlement:
    """Return the bonus the run pays, with its earning, entry and decision.

    Returns:
        Nothing for a CCNL without the clause, for a worker it does not
        cover, on an extra-month run, on a
        run that does not pay its month or when no month of service
        accrued; else the bonus on the regular chain of the run, provisional
        when absences whose suspension is not stated may change it.
    """
    clause = ctx.contract.ccnl.parameters.holiday_bonus
    if clause is None or not covers(ctx, clause):
        return HolidayBonusSettlement()
    accruals = _due(ctx, clause)
    months = sum((a.accrued for a in accruals), _ZERO)
    if months == _ZERO:
        return HolidayBonusSettlement()
    share = sum((a.fraction for a in accruals), _ZERO)
    amount = money(full_year(ctx, clause) * share)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
    treatment = _treatment_from_resolution(resolution)
    item_id = f"holiday_bonus_{ctx.run_id}"
    payment = ctx.contract.tctx.payment
    location = clause.provenance.location
    item = FixedAllowanceEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=months,
        amount=amount,
        source=f"{clause.name}: {months}/12",
        allowance_code=clause.code,
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        payment,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=resolution.policy_id,
    )
    rule, version = _ccnl_rule(ctx.contract.ccnl, ctx.contract.tctx.competence.year)
    undetermined = any(a.undetermined for a in accruals)
    decision = CalculationDecision(
        capability="base_salary",
        status=(
            CalculationStatus.PROVISIONAL if undetermined else CalculationStatus.FINAL
        ),
        reason_code="holiday_bonus_paid",
        rule=f"{rule}:parameters.holiday_bonus",
        rule_version=version,
        source=location,
        inputs={"months": str(months), **measure(ctx, clause)},
        amount=amount,
    )
    return HolidayBonusSettlement(
        items=(item,),
        entries=(entry,),
        decisions=(decision,),
        amount=amount,
        taxed=(
            treatment.inps,
            treatment.tfr and clause.tfr_relevant,
            treatment.irpef,
        ),
    )
