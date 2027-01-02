"""Pay the average shift premium in the institutes a CCNL names.

A worker on shifts is paid the premium of each shift by its event.  On the days
not worked the clause gives the average of the cycle, a share of the monthly pay
the premium is measured on: a day is that of the ferie (Chimica: 8 hours of 175).
The cycle is even, each shift as often as the others, and the months of the ratei
are on shifts unless ``PeriodFacts.thirteenth_shift_months`` says fewer.  A shift
indemnity paid each month is an allowance: only its part of the extra months is
counted here (``fourteenth_shift_months`` for the quattordicesima).  The notice
indemnity, the ferie left at the end and the maternity hold the average too
(:mod:`~italian_payroll_engine.variable_pay.reflection.services`); the permits and the
other
leaves an insurer pays do not.
"""

from __future__ import annotations

from contextlib import suppress
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HolidayWorkEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    ParentalLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.commission.rules import with_commission
from italian_payroll_engine.variable_pay.day_off.rules import day_off_pay

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.variable_pay.shift_average.models import ShiftAverage

__all__ = [
    "SHIFT_AVERAGE",
    "extra_month_average",
    "extra_month_shift_pay",
    "ferie_average",
    "ferie_by_twelfths",
    "monthly_average",
    "notice_average",
    "shift_months",
    "with_days_off",
]

#: Code of the allowance that carries the average of the shift premiums.
SHIFT_AVERAGE = "shift_average"
_DESCRIPTION = "average shift premium (istituti contrattuali)"
_THIRTEENTH = "thirteenth"
_FOURTEENTH = "fourteenth"
_EXTRA_MONTHS = frozenset({_THIRTEENTH, _FOURTEENTH})
_ZERO = Decimal(0)
_SATURDAY = 5
#: The absences that state their first and last day.
_SPANS = (
    ExtraordinaryLeaveEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    ParentalLeaveEvent,
    SicknessEpisode,
)


def _clause(ccnl: CCNL, request: PeriodCalculationRequest) -> ShiftAverage | None:
    rules = ccnl.work_rules
    stated = request.employer.subsector
    found = () if rules is None else rules.shift_averages
    return next((clause for clause in found if clause.holds(stated)), None)


def _share(
    chain: MonthlyPayChain,
    clause: ShiftAverage,
    rates: Mapping[str, Decimal],
    roles: frozenset[str],
) -> Decimal:
    """Return the average of the roles on the pay of ``chain``.

    Returns:
        The highest of the roles held, on the minimo, the seniority and the
        allowances in cash the clause does not leave out, or on the minimo
        alone for the roles it says; unrounded.
    """
    paid = (
        amount
        for element, amount in chain.allowances
        if not element.in_kind and element.code not in clause.excluded
    )
    whole = chain.base + chain.seniority + sum(paid, _ZERO)
    return max(
        (
            rate * (chain.base if role in clause.minimum_roles else whole)
            for role, rate in rates.items()
            if role in roles
        ),
        default=_ZERO,
    )


def monthly_average(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest
) -> Decimal:
    """Return the monthly average premium of the paid days not worked.

    Args:
        chain: Pay chain of a whole month, at the hours of the worker.
        ccnl: The CCNL of the run.
        request: The request of the run, with the roles of the worker.

    Returns:
        The share of the month, unrounded; zero without the clause or a role.
    """
    clause = _clause(ccnl, request)
    if clause is None:
        return _ZERO
    return _share(chain, clause, clause.rates, request.held_roles)


def ferie_average(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest
) -> Decimal:
    """Return the monthly average premium of the ferie, taken or left.

    Returns:
        :func:`monthly_average`, or for a clause with ``ferie_rates`` the part of
        their share the caller states, the whole when it states none; unrounded.
    """
    clause = _clause(ccnl, request)
    if clause is None or not clause.ferie_rates:
        return monthly_average(chain, ccnl, request)
    whole = _share(chain, clause, clause.ferie_rates, request.held_roles)
    stated = request.ferie_shift_share
    return whole if stated is None else whole * stated


def ferie_by_twelfths(ccnl: CCNL, request: PeriodCalculationRequest) -> bool:
    """Return whether the ferie of the worker hold a premium by twelfths.

    Returns:
        ``True`` for a role of the ``ferie_rates`` of the clause.
    """
    clause = _clause(ccnl, request)
    return clause is not None and not request.held_roles.isdisjoint(clause.ferie_rates)


def notice_average(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest
) -> Decimal:
    """Return the monthly average premium of the notice indemnity.

    Returns:
        The higher of :func:`monthly_average` and of the whole share of the
        ferie, for a premium the CCNL counts in them; unrounded.
    """
    clause = _clause(ccnl, request)
    if clause is None:
        return _ZERO
    leave = _share(chain, clause, clause.ferie_rates, request.held_roles)
    return max(leave, monthly_average(chain, ccnl, request))


def shift_months(request: PeriodCalculationRequest, kind: str) -> int | None:
    """Return the months on shifts of an extra month.

    Returns:
        Those the caller states for the year of ``kind``, ``None`` without them.
    """
    if kind == _FOURTEENTH:
        return request.fourteenth_shift_months
    return request.thirteenth_shift_months


def extra_month_shift_pay(
    chain: MonthlyPayChain, ccnl: CCNL, request: PeriodCalculationRequest, kind: str
) -> tuple[Decimal, Decimal]:
    """Return what the shifts put in an extra month, for a year on shifts.

    Returns:
        The average premium, of the tredicesima alone, and the monthly shift
        indemnities ``chain`` holds; unrounded, zero for another run.
    """
    clause = _clause(ccnl, request)
    if clause is None or kind not in _EXTRA_MONTHS:
        return _ZERO, _ZERO
    rates = clause.thirteenth_rates if kind == _THIRTEENTH else {}
    held = sum(
        (v for a, v in chain.allowances if a.code in clause.monthly_allowances), _ZERO
    )
    return _share(chain, clause, rates, request.held_roles), held


def extra_month_average(
    chain: MonthlyPayChain,
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    kind: str,
    fraction: Decimal,
) -> MonthlyPayChain:
    """Return the chain of an extra month with the pay of the shifts.

    Args:
        chain: Pay chain of the extra month, before its twelfths.
        ccnl: The CCNL of the run.
        request: The request of the run, with the months on shifts if stated.
        kind: Kind of the extra month.
        fraction: Part of the extra month matured, which the run pays.

    Returns:
        ``chain`` with the average premium and the monthly indemnities, so that
        ``fraction`` of them is a twelfth for each month on shifts; ``chain``
        itself for another run.
    """
    average, held = extra_month_shift_pay(chain, ccnl, request, kind)
    if not average and not held:
        return chain
    months, matured = shift_months(request, kind), 12 * fraction
    if months is None or months >= matured:
        return _with_average(chain, average)
    clause = present(_clause(ccnl, request))  # pragma: no mutate
    paid = tuple(
        (a, money(v * months / matured) if a.code in clause.monthly_allowances else v)
        for a, v in chain.allowances
    )
    return _with_average(replace(chain, allowances=paid), average * months / matured)


def _with_average(chain: MonthlyPayChain, amount: Decimal) -> MonthlyPayChain:
    return with_commission(chain, money(amount), SHIFT_AVERAGE, _DESCRIPTION)


def _held(event: object) -> tuple[date, ...]:
    """Return the days of ``event`` on which a holiday is not paid as such.

    Returns:
        A holiday worked, and the days of an absence with a pay of its own or
        none.
    """
    if isinstance(event, HolidayWorkEvent):
        return (event.event_date,)
    if isinstance(event, (AbsenceEvent, GenderViolenceLeaveEvent)):
        return tuple(event.days)
    if isinstance(event, WorkInjuryEvent):
        first = event.injury_on
    elif isinstance(event, _SPANS):
        first = event.started_on
    else:
        return ()
    count = (event.ended_on - first).days + 1
    return tuple(first + timedelta(days=n) for n in range(count))


def _holidays_off(
    request: PeriodCalculationRequest, holidays: frozenset[date], competence: date
) -> int:
    """Return how many holidays of the month, Monday to Friday, were days off.

    Returns:
        The ``holidays``, the patron saint day of the employer included, within
        the employment that no event holds.
    """
    patron = request.employer.patron_saint_day
    if patron is not None:
        with suppress(ValueError):  # 29 February in a non-leap year
            holidays |= {date.fromisoformat(f"{competence.year}-{patron}")}
    held = {day for event in request.events for day in _held(event)}
    period = request.employment_period
    month = (competence.year, competence.month)
    return sum(
        1
        for day in holidays - held
        if (day.year, day.month) == month
        and day.weekday() < _SATURDAY
        and (
            period is None
            or (
                period.started_on <= day
                and (period.ended_on is None or day <= period.ended_on)
            )
        )
    )


def with_days_off(
    chain: MonthlyPayChain,
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    competence: date,
    month: MonthlyPayChain,
    holidays: frozenset[date],
) -> MonthlyPayChain:
    """Return the chain of a month with the average of its ferie and holidays.

    Args:
        chain: Pay chain of the run.
        ccnl: The CCNL of the run.
        request: The request of the run, with its events.
        competence: Competence date of the run.
        month: Pay chain of a whole month, which the average is a share of.
        holidays: The holidays of the year.

    Returns:
        ``chain`` paying the monthly average over the ferie divisor of the CCNL
        for each day of ferie taken, with the average of the ferie, and for each
        holiday not worked.
    """
    average = monthly_average(month, ccnl, request)
    leave = ferie_average(month, ccnl, request)
    if not average and not leave:
        return chain
    ferie = tuple(
        event
        for event in request.events
        if isinstance(event, LeaveTakenEvent) and event.bucket is LeaveBucket.FERIE
    )
    off = Decimal(_holidays_off(request, holidays, competence))
    paid = day_off_pay(ccnl, request, competence, leave, ferie)
    paid += day_off_pay(ccnl, request, competence, average, (), off)
    return _with_average(chain, paid)
