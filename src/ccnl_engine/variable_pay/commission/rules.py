"""Pay the average commissions of a worker in the institutes that hold them."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.compensation.models import Allowance
from ccnl_engine.event.facade import (
    GenderViolenceLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.variable_pay.commission.window.rules import (
    Window,
    commission_worker,
    reads_average_only,
    role_leave_average,
    window_amount,
)
from ccnl_engine.variable_pay.day_off.rules import day_off_pay

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "COMMISSION_AVERAGE",
    "extra_month_commission",
    "leave_commission",
    "monthly_commission",
    "paid_absence_commission",
    "with_commission",
]

#: Code of the allowance that carries the average commissions.
COMMISSION_AVERAGE = "commission_average"
_ZERO = Decimal(0)
_ONE = Decimal(1)
_MONTH_DAYS = 26
_SUNDAY = 6
_WINDOWS = {"thirteenth": Window.THIRTEENTH, "fourteenth": Window.FOURTEENTH}


def with_commission(
    chain: MonthlyPayChain,
    amount: Decimal,
    code: str = COMMISSION_AVERAGE,
    description: str = "average commissions (istituti riflessi)",
    *,
    tfr: bool = True,
) -> MonthlyPayChain:
    """Return ``chain`` paying the average ``amount`` as an allowance.

    ``tfr`` is false for an element the CCNL leaves out of the TFR base.

    Returns:
        ``chain`` itself for a zero amount.
    """
    if not amount:
        return chain
    added = Allowance(
        code=code,
        description=description,
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=date.min, valid_until=None, value=amount),
            )
        ),
        part_time_proportionable=False,
        apprenticeship_pct_relevant=False,
        tfr_relevant=tfr,
    )
    return replace(chain, allowances=(*chain.allowances, (added, amount)))


def monthly_commission(
    ccnl: CCNL, request: PeriodCalculationRequest, window: Window
) -> Decimal:
    """Return the monthly commissions an institute pays.

    Returns:
        The stated average of the window, zero when it is not stated or the
        institute holds none.
    """
    return window_amount(ccnl, request, window) or _ZERO


def extra_month_commission(
    ccnl: CCNL, request: PeriodCalculationRequest, kind: str
) -> Decimal:
    """Return the average commissions of a whole extra month.

    Returns:
        The average of the window of ``kind``, of which the run pays the
        twelfths of the other elements; zero for another run.
    """
    window = _WINDOWS.get(kind)
    return _ZERO if window is None else monthly_commission(ccnl, request, window)


def _ferie(event: object) -> bool:
    return isinstance(event, LeaveTakenEvent) and event.bucket is LeaveBucket.FERIE


def leave_commission(
    ccnl: CCNL, request: PeriodCalculationRequest, competence: date
) -> Decimal:
    """Return the commissions of the ferie and the paid permits of a month.

    Returns:
        The average for each day or hour off; the ferie of a level that does
        not read the average only are the amount stated for them, and those of a
        role of ``commission_levels`` the average alone.  Rounded.
    """
    if not commission_worker(ccnl, request):
        taken = tuple(e for e in request.events if _ferie(e))
        own = role_leave_average(ccnl, request)
        return money(day_off_pay(ccnl, request, competence, own, taken))
    average = monthly_commission(ccnl, request, Window.OTHER)
    if reads_average_only(ccnl, request.level_code):
        return money(day_off_pay(ccnl, request, competence, average, request.events))
    events = tuple(e for e in request.events if not _ferie(e))
    ferie = _ZERO
    if len(events) < len(request.events):
        ferie = monthly_commission(ccnl, request, Window.LEAVE)
    return money(ferie + day_off_pay(ccnl, request, competence, average, events))


def _days_away(request: PeriodCalculationRequest, competence: date) -> set[date]:
    """Return the days of the month in a sickness, an injury or a leave.

    Returns:
        The Mondays to Saturdays of the week of 26 days, each once, of the
        sickness, the injury, the maternity, the paternity and the
        gender-violence leave.
    """
    days: set[date] = set()
    for event in request.events:
        if isinstance(event, (GenderViolenceLeaveEvent, PaternityLeaveEvent)):
            days.update(event.days)
        elif isinstance(event, (SicknessEpisode, MaternityLeaveEvent)):
            days.update(_span(event.started_on, event.ended_on))
        elif isinstance(event, WorkInjuryEvent):
            days.update(_span(event.injury_on, event.ended_on))
    month = (competence.year, competence.month)
    return {d for d in days if (d.year, d.month) == month and d.weekday() < _SUNDAY}


def _span(first: date, last: date) -> Iterator[date]:
    """Yield every date from ``first`` to ``last``.

    Yields:
        Both ends included.
    """
    for offset in range((last - first).days + 1):
        yield first + timedelta(days=offset)


def paid_absence_commission(
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    competence: date,
    left_out: frozenset[date] = frozenset(),
) -> Decimal:
    """Return the commissions the month pays for the days not worked.

    They count towards the minimum of the month beside those of its sales:
    the days of sickness, injury and leave are already paid on the average,
    so the minimum does not pay them again.  ``left_out`` are the days whose
    pay holds no commissions.

    Returns:
        The commissions of the ferie and permits, and the average for each
        day of the other paid absences over 26, at most the month.
    """
    if not commission_worker(ccnl, request):
        return _ZERO
    days = _days_away(request, competence) - left_out
    share = min(Decimal(len(days)) / _MONTH_DAYS, _ONE)
    average = monthly_commission(ccnl, request, Window.OTHER)
    return leave_commission(ccnl, request, competence) + average * share
