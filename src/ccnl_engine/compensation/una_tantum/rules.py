"""The una tantum installments a run pays, as arrears of their covered months.

Each installment of a CCNL una tantum paid in the month of a regular or
termination run is owed to the worker (:class:`~.models.UnaTantum`): the
amount of the level, its share for a worker hired within the covered
period, in proportion to the part-time hours.  It is paid as the arrears
of the months it covers
(:class:`~ccnl_engine.variable_pay.arrears.inputs.ArrearsEvent`):
the share of the covered months of earlier years is taxed apart at the rate
of the income of the biennio (art. 17 c. 1 lett. b, art. 21 TUIR; Agenzia
delle Entrate, risposte 367/2020 and 243/2021 on the una tantum of a
renewal), the rest with the run.

A month of the covered period counts when the worker was employed at least
the days of the una tantum (``month_min_days``, 15 when the text is
silent), over the months of the period (or the clause's explicit accrual
denominator); a part time is reduced by its
hours; the absences of a month do not reduce it, though a text may pay the
months "di effettiva prestazione"; a run whose employment period is not
stated is paid none.  Every una tantum states the clause of each reading
(:class:`~.models.UnaTantumReadings`).

A clause that reduces the una tantum for the unpaid absences, the part
time and the agreed reductions of hours of the covered period
(``period_reductions``) takes off the months the worker lost to them
(``Employment.una_tantum_reduced_months``) in place of the hours of the
run, and pays none while they are not stated.  A clause that pays the
apprentices by their economic treatment (``apprentice_pay_level``) reads
the amount of the level the apprenticeship pays in the run.

A clause that names no period and no reduction (``whole_in_service``) pays
the whole installment to every worker in service in its month; a worker
hired after the covered period has no earlier month to refer it to, so it is
taxed with the run.
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.apprenticeship.rules import apprentice_pay_level
from ccnl_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from ccnl_engine.employment.inputs import Apprentice, Permanent
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.run.models import RunKind
from ccnl_engine.run.types import PeriodId
from ccnl_engine.variable_pay.arrears.inputs import ArrearsEvent

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.una_tantum.models import UnaTantum
    from ccnl_engine.employment.period.inputs import EmploymentPeriod
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["reductions_missing", "una_tantum_events"]

#: Engine limitation of a run that pays, or would pay, an una tantum.
_PAYING = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_HALF_MONTH = 15
_ZERO = Decimal(0)
#: The programmes paid on the hours of training, not by a level.
_DUAL = frozenset({
    ApprenticeshipProgramme.FIRST_LEVEL,
    ApprenticeshipProgramme.THIRD_LEVEL,
})


def _months(first: date, last: date, days: int = _HALF_MONTH) -> list[tuple[int, int]]:
    """Return the months from ``first`` to ``last`` counted as served.

    Returns:
        ``(year, month)`` of each month with at least ``days`` days from
        ``first`` to ``last``, or all of them.
    """
    months: list[tuple[int, int]] = []
    year, month = first.year, first.month
    while (year, month) <= (last.year, last.month):
        end = calendar.monthrange(year, month)[1]
        start = first.day if (year, month) == (first.year, first.month) else 1
        stop = last.day if (year, month) == (last.year, last.month) else end
        if stop - start + 1 >= min(days, end):
            months.append((year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


def _served(una: UnaTantum, first: date, last: date) -> list[tuple[int, int]]:
    """Return the months of the covered period the worker served.

    Returns:
        The months from ``first`` to ``last`` with
        :attr:`UnaTantum.month_min_days` days of service; with
        :attr:`UnaTantum.hired_by_day`, every month from the first, which
        counts when the service starts by that day.
    """
    by_day = una.hired_by_day
    if by_day is None:
        return _months(first, last, una.month_min_days)
    months = _months(first.replace(day=1), last, 1)
    return months if first.day <= by_day else months[1:]


def _ratio(request: PeriodCalculationRequest) -> Decimal:
    """Return the part-time share of the hours of the run.

    Returns:
        The weekly hours over the full time, 1 when not part time.
    """
    weekly, full = request.weekly_hours, request.full_time_weekly_hours
    if weekly is None or full is None or weekly.value >= full.value:
        return Decimal(1)
    return weekly.value / full.value


def _arrears(
    paid: date,
    amount: Decimal,
    served: list[tuple[int, int]],
    request: PeriodCalculationRequest,
) -> tuple[ArrearsEvent, ...]:
    """Return ``amount`` as the arrears of the earlier years and of the year.

    Returns:
        One event for the share of the served months of earlier years, with
        the deductions the worker declared not used in them (art. 21 c. 4
        TUIR), and one for the rest, each only when above zero; the rest
        refers to the last served month, or to the payment month when
        earlier.
    """
    tax_year = request.payment_date.year
    earlier = [m for m in served if m[0] < tax_year]
    before = money(amount * len(earlier) / len(served))
    events = []
    if before:
        year, month = earlier[-1]
        unused = request.prior_year.arrears_unused_deductions
        period = PeriodId(year, month)
        event = ArrearsEvent(paid, before, reference_period=period)
        events.append(replace(event, unused_deductions=unused))
    if amount - before:
        # An advance paid before its period ends refers to the payment month.
        year, month = min(served[-1], (paid.year, paid.month))
        events.append(
            ArrearsEvent(paid, amount - before, reference_period=PeriodId(year, month))
        )
    return tuple(events)


def _eligible(una: UnaTantum, period: EmploymentPeriod) -> bool:
    """Return whether the employment can be owed ``una``.

    Returns:
        ``False`` for a hire after the covered period, or an employment not
        in service on the day the una tantum requires.
    """
    if period.started_on > una.covers_until:
        return False
    day = una.in_service_on
    return day is None or (
        period.started_on <= day and (period.ended_on is None or period.ended_on >= day)
    )


def _whole(
    request: PeriodCalculationRequest,
    una: UnaTantum,
    paid: date,
    base: Decimal,
) -> tuple[ArrearsEvent, ...]:
    """Return an installment owed whole to a worker in service in its month.

    Returns:
        The amount in proportion to the part-time hours, as the arrears of
        the covered months served, of the payment month without one; none
        for an employment not stated or without a day in the month.
    """
    period = request.employment_period
    if period is None or period.span_in_month(paid.year, paid.month) is None:
        return ()
    first = max(period.started_on, una.covers_from)
    last = min(period.ended_on or una.covers_until, una.covers_until)
    served = _served(una, first, last) if first <= last else []
    month = [(paid.year, paid.month)]
    return _arrears(paid, money(base * _ratio(request)), served or month, request)


def _installment(
    request: PeriodCalculationRequest,
    una: UnaTantum,
    paid: date,
    base: Decimal,
) -> tuple[ArrearsEvent, ...]:
    """Return the arrears of one installment of ``una`` the worker is owed.

    Returns:
        The arrears of its earlier years and of its year, none when the
        employment is not eligible or served no month of the period.
    """
    period = request.employment_period
    if period is None or not _eligible(una, period):
        return ()
    if una.permanent_only and not isinstance(request.contract_type, Permanent):
        return ()
    days = una.month_min_days
    covered = _months(una.covers_from, una.covers_until, days)
    first = max(period.started_on, una.covers_from)
    last = min(period.ended_on or una.covers_until, una.covers_until)
    served = _served(una, first, last) if first <= last else []
    if not served:
        return ()
    months, ratio = Decimal(len(served)), _ratio(request)
    if una.period_reductions:
        lost = request.una_tantum_reduced_months
        if lost is None:
            return ()
        months, ratio = max(_ZERO, months - lost), Decimal(1)
    amount = money(base * months / (una.accrual_denominator or len(covered)) * ratio)
    return _arrears(paid, amount, served, request) if amount else ()


def _level(request: PeriodCalculationRequest, ccnl: CCNL, una: UnaTantum) -> str:
    """Return the level whose amount of ``una`` the worker is owed.

    Returns:
        The level the apprenticeship pays when ``una`` pays the apprentices
        by their economic treatment, the level of the request otherwise.
    """
    if not una.apprentice_pay_level:
        return request.level_code
    employment = request.contract_type
    if isinstance(employment, Apprentice) and employment.programme not in _DUAL:
        return apprentice_pay_level(
            ccnl, request.level_code, employment, request.category
        )
    return request.level_code


def una_tantum_events(
    request: PeriodCalculationRequest, ccnl: CCNL, run_kind: RunKind
) -> tuple[tuple[ArrearsEvent, ...], tuple[UnaTantum, ...]]:
    """Return the arrears of the una tantum the run pays.

    Returns:
        The arrears events and the una tantum the run met, paid or not for
        want of the employment period; one without its readings is the
        path of :data:`UNA_TANTUM`.
    """
    month = request.period_id
    events: list[ArrearsEvent] = []
    met: list[UnaTantum] = []
    for una in ccnl.parameters.una_tantum if run_kind in _PAYING else ():
        for installment in una.installments:
            paid = installment.paid_in
            base = installment.amounts.get(_level(request, ccnl, una))
            if (paid.year, paid.month) != (month.year, month.month) or base is None:
                continue
            met.append(una)
            pay = _whole if una.whole_in_service else _installment
            events.extend(pay(request, una, paid, base))
    return tuple(events), tuple(met)


def reductions_missing(
    request: PeriodCalculationRequest, met: tuple[UnaTantum, ...]
) -> bool:
    """Return whether the run lacks the reduced months an una tantum needs.

    Returns:
        ``True`` when a met una tantum reduces for the covered period and
        ``Employment.una_tantum_reduced_months`` is not stated.
    """
    return request.una_tantum_reduced_months is None and any(
        una.period_reductions for una in met
    )
