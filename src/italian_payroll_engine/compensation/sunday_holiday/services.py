"""The further daily quota of a holiday falling on a Sunday.

L. 260/1949 art. 5 (Normattiva, text of L. 90/1954, page sha256
dbd670c663744af9...): for the festa nazionale, 25 April and 1 May, the
workers "retribuiti in misura fissa" are owed, "qualora la festività
ricorra nel giorno di domenica, [...] anche una ulteriore retribuzione
corrispondente all'aliquota giornaliera" (4 November stopped being a
holiday with L. 54/1977 art. 1).  A CCNL that pays other holidays on a
Sunday names them (``work_rules.sunday_holidays``), 4 November among them
when it grants its celebration on the first Sunday of November the same
treatment; a CCNL may pay 4 November in another month instead.  The quota
is the monthly pay of a full month (:func:`~.rules.monthly_pay`) over the
daily divisor of the clause or, without one, of the CCNL absences.  A run
of a month with another holiday on a Sunday, 4 November included, in a
CCNL that names none, records a notice when a quota could not be determined.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.indemnity.rules import (
    in_tfr,
    outside_tfr,
)
from italian_payroll_engine.compensation.hourly.base.rules import holidays_by_the_hour
from italian_payroll_engine.compensation.sunday_holiday.ccnl_days.rules import (
    clause_days,
)
from italian_payroll_engine.compensation.sunday_holiday.former.services import (
    former_holidays_by_the_hour,
)
from italian_payroll_engine.compensation.sunday_holiday.further.rules import (
    further_days,
)
from italian_payroll_engine.compensation.sunday_holiday.permit.rules import permit_days
from italian_payroll_engine.compensation.sunday_holiday.posting.services import (
    CAPABILITY,
    SundayHoliday,
    decision,
    posted,
)
from italian_payroll_engine.compensation.sunday_holiday.rules import (
    STATUTORY,
    clause_of,
    day_divisor,
    employed,
    hours_divisor,
    monthly_pay,
    sundays,
    unsourced,
)
from italian_payroll_engine.compensation.sunday_holiday.suspension.rules import (
    owed_days,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.severance.base.rules import sunday_holidays_outside_tfr
from italian_payroll_engine.variable_pay.reflection.services import run_holiday_pay
from italian_payroll_engine.variable_pay.shift_premium.rules import (
    shift_average_outside_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "CAPABILITY",
    "SundayHoliday",
    "no_quota",
    "sunday_holiday",
]

_QUOTA_NOTICE = CalculationIssue(
    code="sunday_holiday_quota_unresolved",
    message=(
        "The contract rule or daily divisor could not be determined for a holiday; "
        "only the holiday quotas that could be calculated are included."
    ),
    status=CalculationStatus.FINAL,
    capability=CAPABILITY,
    cause=IssueCause.CONDITION,
    blocks=False,
)
_PART_YEAR_NOTICE = CalculationIssue(
    code="ex_november_fourth_full_quota",
    message=(
        "The full 4 November quota is included even though the employment "
        "does not cover the whole year. Check whether the quota should be prorated."
    ),
    status=CalculationStatus.FINAL,
    capability=CAPABILITY,
    cause=IssueCause.CONDITION,
    blocks=False,
)
_ZERO = Decimal(0)
_MONTHS = 12


#: Item and payslip line of a holiday on a Sunday or the weekly rest.
_ON_SUNDAY = ("sunday_holiday", "Festività cadente di domenica")
#: Those of a day paid once more for the service or the sickness on it.
_FURTHER = ("further_holiday", "Festività retribuita in più")
#: Runs that pay an extra month: the holiday quota is not part of them.
_EXTRA_MONTHS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def _whole_year(ctx: RunContext) -> bool:
    """Return whether the employment covers the whole year of the run.

    Returns:
        True without an employment period, or with one from 1 January to
        31 December or beyond.
    """
    period = ctx.request.employment_period
    year = ctx.request.period_id.year
    return period is None or (
        period.started_on <= dt.date(year, 1, 1)
        and (period.ended_on is None or period.ended_on >= dt.date(year, 12, 31))
    )


def _section(clause: SundayHolidayPay | None, law: str) -> str:
    if clause is None:
        return law
    location = clause.provenance.location
    section = None if location is None else location.section
    return section or "the CCNL"


def _paid(
    ctx: RunContext,
    clause: SundayHolidayPay | None,
    days: list[dt.date],
    by: Decimal,
    half: list[dt.date],
    named: tuple[str, str] = _ON_SUNDAY,
) -> SundayHoliday:
    """Return the earning, entry and decision of ``days`` at the daily quota.

    Returns:
        The quota of the monthly pay of a full month over ``by``, once a day,
        at the pay in force on it (:class:`MonthChains`); of the clause's
        share of a twelfth of the annual pay when it sets one.
    """
    excluded = frozenset() if clause is None else clause.excluded
    variable = run_holiday_pay(ctx)
    monthly = monthly_pay(ctx.regular_chain, excluded) + variable
    inputs: dict[str, Decimal | str] = {
        "days": ",".join(d.isoformat() for d in days),
        **({"half_days": ",".join(d.isoformat() for d in half)} if half else {}),
        "divisor": by,
        "monthly": monthly,
    }
    chains = ctx.month_chains
    dated = [*days, *half] if chains.stretches else ()
    pays = {d: monthly_pay(chains.on(d), excluded) + variable for d in dated}
    inputs |= {f"monthly_{d.isoformat()}": pays[d] for d in sorted(pays)}
    halves = sum((pays.get(d, monthly) for d in half), Decimal(0))
    paid = sum((pays.get(d, monthly) for d in days), halves / 2)
    share = None if clause is None else clause.annual_share
    if share is not None:
        payments = ctx.contract.ccnl.parameters.additional_months.value_at(
            ctx.contract.tctx.competence
        )
        paid = paid * payments / _MONTHS * share
        inputs |= {"yearly_payments": payments, "annual_share": share}
    amount = money(paid / by)
    source = _section(clause, "L. 260/1949 art. 5")
    found = posted(
        ctx,
        (
            named[0],
            Decimal(len(days)) + Decimal(len(half)) / 2,
            amount,
            f"{named[1]}: {source}",
        ),
        "ccnl_clause" if clause is not None else "statutory",
        inputs,
    )
    return _less_outside(ctx, found, monthly)


def _less_outside(
    ctx: RunContext, found: SundayHoliday, monthly: Decimal
) -> SundayHoliday:
    """Return the quota with its part on the elements the TFR leaves out.

    Returns:
        ``found``, measured on ``monthly``, with ``outside_tfr`` set: all of it
        when the closed list of the CCNL leaves the day out.
    """
    if sunday_holidays_outside_tfr(ctx.contract.ccnl):
        return replace(found, outside_tfr=found.amount)
    shifts = shift_average_outside_tfr(ctx.contract.ccnl, ctx.request)
    left = in_tfr(found.amount, monthly, outside_tfr(ctx.regular_chain) + shifts)
    return replace(found, outside_tfr=found.amount - left)


def _ex_november_fourth(
    ctx: RunContext, clause: SundayHolidayPay | None
) -> SundayHoliday:
    """Return the pay of 4 November a CCNL carries in a month of its own.

    Returns:
        The quota in its payment month if due, with a notice for a partial
        year only when the clause leaves eligibility uncertain.
    """
    ex = None if clause is None else clause.ex_november_fourth
    if clause is None or ex is None or ctx.request.period_id.month != ex.month:
        return SundayHoliday()
    if ex.requires_service_on_november_fourth and not employed(
        ctx, dt.date(ctx.request.period_id.year, 11, 4)
    ):
        return SundayHoliday()
    monthly = monthly_pay(ctx.regular_chain, clause.excluded)
    amount = money(monthly * ex.hours / ex.hourly_divisor)
    location = ex.provenance.location
    section = None if location is None else location.section
    found = posted(
        ctx,
        (
            "ex_november_fourth",
            Decimal(1),
            amount,
            f"Ex festività 4 novembre: {section}",
        ),
        "ex_november_fourth",
        {"monthly": monthly, "hours": ex.hours, "hourly_divisor": ex.hourly_divisor},
    )
    found = _less_outside(ctx, found, monthly)
    if ex.requires_service_on_november_fourth or _whole_year(ctx):
        return found
    return replace(found, issues=(_PART_YEAR_NOTICE,))


def _permits(ctx: RunContext, days: list[tuple[str, dt.date]]) -> SundayHoliday:
    """Return the record of the holidays taken as a permit, which pay nothing.

    Returns:
        A nil decision listing ``days``; nothing without any.
    """
    if not days:
        return SundayHoliday()
    listed = ",".join(f"{code}:{day.isoformat()}" for code, day in days)
    return SundayHoliday(
        decisions=(decision(ctx, "taken_as_permit", {"days": listed}, _ZERO),)
    )


def _once_more(
    ctx: RunContext,
    clause: SundayHolidayPay | None,
    days: list[tuple[str, dt.date]],
    by: Decimal | None,
) -> SundayHoliday:
    """Return the pay of the days the clause pays beside the month.

    Returns:
        One daily quota for each of ``days``; nothing without any.
    """
    if not days or by is None:
        return SundayHoliday()
    return _paid(ctx, clause, [day for _, day in days], by, [], _FURTHER)


def no_quota(ctx: RunContext) -> bool:
    """Return whether the run pays no holiday quota at all.

    Returns:
        True on an extra-month run and for a worker paid the holidays as
        hours.
    """
    return ctx.run_kind in _EXTRA_MONTHS or holidays_by_the_hour(ctx)


def sunday_holiday(ctx: RunContext) -> SundayHoliday:
    """Return the further quota of the holidays of the month on a Sunday.

    Returns:
        Nothing on a tredicesima or quattordicesima run (the quota is paid
        "in aggiunta alla retribuzione mensile", with the payslip of the
        month, once), without such a holiday, when the CCNL pays none of
        them in the month, or for a worker whose holidays are paid as hours
        (``holidays_by_the_hour``), but its former holidays; a notice for a
        holiday the CCNL clause is not sourced for (and of a CCNL without a daily
        divisor the engine applies), with a nil decision when nothing is paid; the
        earning, entry and decision of the paid holidays at the CCNL daily
        quota; with the pay of 4 November of a CCNL that carries it in a
        month of its own and of the days the clause pays once more; a nil
        decision of the holidays the worker takes as a permit.
    """
    if no_quota(ctx):
        return former_holidays_by_the_hour(ctx)
    clause = clause_of(ctx)
    further = further_days(ctx, clause)
    owed = owed_days(clause, sundays(ctx), ctx.request.events) + further
    permits = permit_days(clause, owed, ctx.request.holidays_as_permit)
    kept = [holiday for holiday in owed if holiday not in permits]
    found = [holiday for holiday in kept if holiday not in further]
    days = [
        d
        for code, d in found
        if code in (STATUTORY if clause is None else clause.holidays_on(d))
    ]
    # One quota for a day that is also a holiday already paid: 29 June in Rome.
    of_ccnl = clause_days(ctx, clause, () if clause is None else clause.ccnl_days)
    days += [d for d in of_ccnl if d not in days]
    half = clause_days(ctx, clause, () if clause is None else clause.half_days)
    by = day_divisor(ctx, clause)
    ex = _ex_november_fourth(ctx, clause).plus(_permits(ctx, permits))
    ex = ex.plus(_once_more(ctx, clause, [d for d in further if d in kept], by))
    if clause is not None and (clause.hours or clause.week_hours_divisor):
        by = hours_divisor(ctx, clause)
    # A paid holiday without a daily divisor the engine applies is open too.
    open_clause = bool(found) and (
        unsourced(clause, found, unpayable=bool(days) and by is None)
    )
    if (days or half) and by is not None:
        result = _paid(ctx, clause, days, by, half)
    elif open_clause:
        listed = ",".join(d.isoformat() for _, d in found)
        result = SundayHoliday(
            decisions=(decision(ctx, "not_paid", {"days": listed}, _ZERO),)
        )
    else:
        # No holiday, or all paid apart or not at all.
        return ex
    if open_clause:
        result = replace(result, issues=(_QUOTA_NOTICE,))
    return result.plus(ex)
