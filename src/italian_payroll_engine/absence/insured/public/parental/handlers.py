"""Handlers of the parental leave of a public employee, by the day or the hour.

The first days of the clause are paid whole, without the allowances it leaves
out; those after them the share art.
34 D.Lgs. 151/2001 gives each day, of the pay lost.  The TFS and TFR base
keeps the whole pay of the days paid in part (INPS messaggio 2968/2020), and
the credit and life insurance contributions are due on the lost pay of all
(circ. 81/2015 par. 1.1).  A day without any pay leaves the TFS and TFR base:
the messaggio speaks of "retribuzione ridotta" only.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.handlers import _span
from italian_payroll_engine.absence.insured.hours.rules import hours_pay
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.parental.handlers import (
    PARENTAL,
    _fact_issues,
    _parental_limitations,
)
from italian_payroll_engine.absence.insured.parental.hourly.agreement.validators import (  # noqa: E501
    agreement_issue,
)
from italian_payroll_engine.absence.insured.parental.hourly.handlers import (
    HOURS_UNDERIVED,
    _day_hours,
    _deduction,
    _hourly_conditions,
)
from italian_payroll_engine.absence.insured.parental.hourly.rules import allocate_hours
from italian_payroll_engine.absence.insured.parental.income.rules import (
    income_check,
)
from italian_payroll_engine.absence.insured.parental.rules import allocate
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.rules import (
    PublicPay,
    day_units,
    excluded_part,
    paid_back,
    parental_shares,
    part_shares,
)
from italian_payroll_engine.absence.insured.public.services import (
    clause_unread,
    post_public_leave,
    unpriced,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
        HourlyParentalLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.parental.hourly.rules import HourlyDays
    from italian_payroll_engine.absence.insured.parental.inputs import (
        ParentalLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.public.models import EmployerPaidLeave
    from italian_payroll_engine.absence.insured.public.rules import PublicPayer
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

__all__ = [
    "STATUTORY_FLOOR",
    "handle_public_parental",
    "handle_public_parental_hours",
]

#: The indemnity of the law, on a month with variable pay, could be more.
STATUTORY_FLOOR = "public_leave_statutory_floor"

_ZERO = Decimal(0)
_ONE = Decimal(1)


def _public_pay(
    taken: tuple[Decimal, Decimal],
    shares: dict[date, Decimal],
    units: Mapping[date, Decimal],
    kept: Mapping[date, Decimal],
) -> PublicPay:
    """Return the pay of the days or hours of ``shares``.

    An allowance the clause leaves out is not pay the leave loses: the base of
    the credit fund does not hold it, as in the maternity leave.

    Args:
        taken: The units deducted and their pay.
        shares: Share of its pay each day keeps.
        units: Payable units, or hours, of each day.
        kept: :func:`_kept` of ``shares``.

    Returns:
        What is deducted and paid, and the parts that leave each base.
    """
    deduction = taken[1]
    paid = paid_back(deduction, kept, units)
    unpaid = {day: _ZERO if share else _ONE for day, share in shares.items()}
    return PublicPay(
        *taken,
        paid,
        Decimal(len(shares)),
        outside_tfs=paid_back(deduction, unpaid, units),
        figurative=deduction - paid_back(deduction, shares, units),
    )


def _floor_notice(
    before: InpsSicknessBase | None,
    pay: MonthPay,
    paid: Decimal,
) -> list[CalculationIssue]:
    """Say what the variable pay of the month before could add to the leave.

    The pay of an administration "non può essere inferiore" to the indemnity
    (art. 2 c. 2 D.Lgs. 151/2001), which art. 23 computes on the shift
    allowances too; INPS messaggio 2968/2020 leaves the pay tied to the
    presence out of the pay of these days.  The run follows the second.

    Args:
        before: The pay of the month before the leave, when stated.
        pay: The pay of the month.
        paid: What the leave is paid at the share of the law.

    Returns:
        A notice that names the difference, none without variable pay.
    """
    if not paid or before is None or before.theoretical_pay <= pay.monthly:
        return []
    more = money(paid * (before.theoretical_pay / pay.monthly - _ONE))
    return [
        CalculationIssue(
            code=STATUTORY_FLOOR,
            message=(
                f"the month before the leave has {before.theoretical_pay} of pay, "
                f"more than the {pay.monthly} of fixed pay the days are paid on: if "
                "the indemnity of the law, which holds the shift and variable pay, "
                "is the least due (art. 2 c. 2 D.Lgs. 151/2001), the days after the "
                f"first ones are owed up to {more} more"
            ),
            status=CalculationStatus.PROVISIONAL,
            capability=PARENTAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
    ]


def _reduced(
    shares: dict[date, Decimal], clause: EmployerPaidLeave
) -> dict[date, Decimal]:
    """Return the shares of the days after those the clause pays.

    Returns:
        The share of each day, zero for a day at the share of the clause.
    """
    return {d: s if s < clause.share else _ZERO for d, s in shares.items()}


def _kept(
    shares: dict[date, Decimal], reduced: Mapping[date, Decimal], excluded: Decimal
) -> dict[date, Decimal]:
    """Take the allowances the clause leaves out off the days it pays.

    Args:
        shares: Share of its pay each day keeps.
        reduced: The part of it at the share of the law, which is of the whole
            pay: :func:`_reduced` or :func:`_reduced_hours`.
        excluded: :func:`.excluded_part` of the clause.

    Returns:
        The share of each day without them.
    """
    return {
        day: share - (share - reduced[day]) * excluded for day, share in shares.items()
    }


def _reduced_hours(
    days: HourlyDays, remaining: Decimal, span: tuple[date, date]
) -> dict[date, Decimal]:
    """Count only the statutory pay after the contractual hours run out.

    Returns:
        The statutory share of all leave hours on each day in the pay period.
        Earlier days still consume the allowance.
    """
    left = max(Fraction(remaining), Fraction(0))
    shares: dict[date, Decimal] = {}
    for day, parts in days.pieces.items():
        paid = Fraction(0)
        for part, rate in parts:
            covered = min(part, left)
            left -= covered
            paid += (part - covered) * Fraction(rate or _ZERO)
        if span[0] <= day <= span[1]:
            share = paid / days.share(day)
            shares[day] = Decimal(share.numerator) / Decimal(share.denominator)
    return shares


def handle_public_parental(
    event: ParentalLeaveEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    payer: PublicPayer,
) -> EventEffect:
    """Pay the days of the parental leave in the month.

    Returns:
        The effect of the leave; without the days already paid whole for the
        child, none is and the run says which fact it misses.
    """
    clause = payer.clause(PublicLeave.PARENTAL)
    span = _span(event, terms, PARENTAL)
    if clause is None:
        return clause_unread(PARENTAL)
    if terms.pay is None:
        return no_quota(PARENTAL)
    days = allocate(event, terms.rates.parental)
    # The prolongation of art. 33 is not the leave of art. 32 of the clause.
    before = clause.max_days if event.prolonged else event.topped_up_days_before
    shares = parental_shares(
        days.rates, clause, (clause.max_days or 0) if before is None else before
    )
    in_span = {d: share for d, share in shares.items() if span[0] <= d <= span[1]}
    units = day_units(terms.pay, in_span)
    reduced = _reduced(in_span, clause)
    kept = _kept(in_span, reduced, excluded_part(terms.pay, clause))
    pay = _public_pay(terms.pay.taken(*span), in_span, units, kept)
    effect = post_public_leave(
        PARENTAL, pay, span, clause.provenance.location, terms, ctx
    )
    effect.limitations, income = _parental_limitations(days, [*in_span], event)
    effect.issues += [
        *_fact_issues(
            before is None, missing_sixth_end=False, cohort_unknown=days.cohort_unknown
        ),
        *income,
        *_floor_notice(
            event.parental_base_pay,
            terms.pay,
            paid_back(pay.deduction, reduced, units),
        ),
    ]
    return effect


def handle_public_parental_hours(
    event: HourlyParentalLeaveEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    payer: PublicPayer,
) -> EventEffect:
    """Pay the hours of parental leave in the month.

    Returns:
        The effect of the leave.
    """
    clause = payer.clause(PublicLeave.PARENTAL)
    span = _span(event, terms, PARENTAL)
    if clause is None:
        return clause_unread(PARENTAL)
    if terms.pay is None:
        return no_quota(PARENTAL)
    rule = terms.hourly_clause
    whole = rule is None or rule.month_hours is None
    days, unknown = allocate_hours(
        event, terms.rates.parental, _day_hours(event, terms), whole=whole
    )
    before = event.topped_up_days_before
    issues = _fact_issues(
        before is None, missing_sixth_end=False, cohort_unknown=unknown
    )
    limit = Decimal(clause.max_days or 0)
    used = limit if before is None else before
    shares = part_shares(days.pieces, clause, used)
    in_span = {d: share for d, share in shares.items() if span[0] <= d <= span[1]}
    if rule is not None and rule.daily_quota_hours:
        deduction = _deduction(event, span, terms, ctx)
    else:
        deduction = hours_pay(
            event.hours, span, ctx.hourly, PARENTAL, HOURS_UNDERIVED, whole=True
        )
    hours = event.hours_within(*span)
    reduced = _reduced_hours(days, limit - used, span)
    kept = _kept(in_span, reduced, excluded_part(terms.pay, clause))
    no_price, least = _ZERO, min(kept.values(), default=_ZERO)
    if isinstance(deduction, CalculationIssue):
        issues += unpriced(deduction, least, hours)
        no_price, hours, deduction = hours, _ZERO, _ZERO
    taken = {item.day: item.hours for item in event.hours}
    pay = replace(
        _public_pay((hours, deduction), in_span, taken, kept),
        unpriced=no_price,
        unpriced_whole=least == _ONE,
    )
    effect = post_public_leave(
        PARENTAL, pay, span, clause.provenance.location, terms, ctx
    )
    income, unpublished = income_check(
        days.rates(), [*in_span], event.individual_income, PARENTAL
    )
    local = agreement_issue(event.local_hourly_agreement, PARENTAL)
    effect.limitations, notices = _hourly_conditions(rule, unpublished=unpublished)
    effect.issues += [
        *issues,
        *notices,
        *(i for i in (income, local) if i is not None),
        *_floor_notice(
            event.parental_base_pay,
            terms.pay,
            paid_back(deduction, reduced, taken),
        ),
    ]
    return effect
