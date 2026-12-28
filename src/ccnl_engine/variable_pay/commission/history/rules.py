"""Average of the commissions of the closed months, where none is stated.

The state keeps the last twelve months of a worker paid by commission
(:mod:`~ccnl_engine.variable_pay.commission.history.services`), each with its
sales and the averages paid for the days off, all "percepite".  Three averages
of Commercio read them:

- the twelve months before the run (arts. 164 and 225, protocol art. 15);
- the year of a tredicesima, "maturate nell'anno corrente" (art. 224);
- the last calendar half-year (art. 152).

A service that is shorter counts from the first whole month, so a hire within
a month does not lower the average.  The last three years of the notice, the
colleagues of the ferie and the year of a termination, whose own month is not
closed yet, stay with the caller.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["KEPT_MONTHS", "averaged_months", "closed_average", "unknown_months"]

#: Months the state keeps: the longest window read here.
KEPT_MONTHS = 12
_HALF = 6


def _month(index: int) -> date:
    return date(index // KEPT_MONTHS, index % KEPT_MONTHS + 1, 1)


def _index(day: date) -> int:
    return day.year * KEPT_MONTHS + day.month - 1


def _closed(request: PeriodCalculationRequest) -> dict[date, Decimal | None]:
    """Return the commissions of each month the opening state keeps.

    Returns:
        By first day; ``None`` for a month closed without a known total.
    """
    kept = request.opening_state.accrual.closed_months
    return {m.month: m.commissions for m in kept}


def averaged_months(request: PeriodCalculationRequest, name: str) -> tuple[date, ...]:
    """Return the months the average ``name`` counts.

    The window ends with the month of the run when that is closed already, as
    for a quattordicesima paid after June, else with the month before.

    Returns:
        First days, oldest first, from the first whole month of the service;
        empty for an average the closed months do not give.
    """
    period, run = request.period_id, request.run
    now = _index(date(period.year, period.month, 1))
    end = now if _month(now) in _closed(request) else now - 1
    if name == "twelve_month_average":
        start = end - KEPT_MONTHS + 1
    elif name == "half_year_average":
        end = now - now % _HALF - 1
        start = end - _HALF + 1
    elif (
        name == "year_average"
        and run is not None
        and run.run_kind is RunKind.THIRTEENTH
    ):
        start = now - now % KEPT_MONTHS
    else:
        return ()
    if request.employment_period is not None:
        hired = request.employment_period.started_on
        start = max(start, _index(hired) + (hired.day > 1))
    return tuple(_month(index) for index in range(start, end + 1))


def unknown_months(request: PeriodCalculationRequest, name: str) -> tuple[date, ...]:
    """Return the months that keep the state from giving the average ``name``.

    Returns:
        First days, oldest first; empty when the state holds none of the
        months, as for a worker whose earlier runs were closed elsewhere.
    """
    closed, months = _closed(request), averaged_months(request, name)
    if closed.keys().isdisjoint(months):
        return ()
    return tuple(month for month in months if closed.get(month) is None)


def closed_average(request: PeriodCalculationRequest, name: str) -> Decimal | None:
    """Return the monthly average ``name`` of the closed months.

    Returns:
        To the cent; ``None`` without a month to count or with one unknown.
    """
    closed = _closed(request)
    known = [closed.get(m) for m in averaged_months(request, name)]
    amounts = [amount for amount in known if amount is not None]
    if not amounts or len(amounts) < len(known):
        return None
    return money(sum(amounts, Decimal(0)) / len(amounts))
