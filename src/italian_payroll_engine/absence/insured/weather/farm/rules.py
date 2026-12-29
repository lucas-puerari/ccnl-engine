"""What is due for the days of CISOA of a farm worker.

INPS pays 80% of the average daily pay, less 5.84%, with the ratei of the
extra months in it and no ceiling for the weather (D.Lgs. 148/2015 art. 18 c. 2);
the employer advances it to a permanent worker of this CCNL (INPS circ. 118/2007)
and adds a share of the daily contractual wage of its own.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.weather.farm.models import (
        FarmGuarantee,
        FarmStopRules,
    )
    from italian_payroll_engine.absence.insured.weather.inputs import WeatherStopEvent
    from italian_payroll_engine.absence.insured.weather.models import WageGuaranteeRates
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain

__all__ = [
    "FarmPay",
    "contractual_wage",
    "day_share",
    "days_possible_before",
    "farm_pay",
    "paid_by_inps",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_HALF = Decimal("0.5")
_MONTHS = 12
_SUNDAY = 6


@dataclass(frozen=True)
class FarmPay:
    """The amounts of the days of CISOA of a month.

    Attributes:
        days: Days not worked, a half one as a half, at most the divisor.
        deduction: The pay of those days, off the pay of the month.
        advance: The CISOA the employer advances, net of the share INPS takes.
        top_up: The share of the daily contractual wage the employer adds.
        contractual: The contractual wage of those days.
    """

    days: Decimal
    deduction: Decimal
    advance: Decimal
    top_up: Decimal
    contractual: Decimal


def paid_by_inps(event: WeatherStopEvent, guarantee: FarmGuarantee) -> bool:
    """Whether INPS itself pays the days of ``event``.

    Returns:
        ``True`` for the weather stops of the months of D.L. 107/2026.
    """
    first = event.event_date
    in_months = guarantee.direct_from <= first < guarantee.direct_until
    return in_months and not event.other_cause


def day_share(hours: Decimal, day_hours: Decimal) -> Decimal:
    """Return the share of a day that ``hours`` of stop are.

    Returns:
        One for the hours of the day or more, a half from half of them,
        zero below.
    """
    if hours >= day_hours:
        return _ONE
    return _HALF if hours * 2 >= day_hours else _ZERO


def days_possible_before(first: date, hired: date | None) -> int:
    """Return the days of CISOA the year may already hold before ``first``.

    Returns:
        The days but Sundays from 1 January, or from the hire, to the eve.
    """
    start = date(first.year, 1, 1)
    start = start if hired is None else max(start, hired)
    span = range(max((first - start).days, 0))
    return sum(1 for n in span if (start + timedelta(n)).weekday() != _SUNDAY)


def contractual_wage(chain: MonthlyPayChain) -> Decimal:
    """Return the contractual monthly wage of a farm worker.

    Operai agricoli, art. 54: the increments are part of the pay and are counted
    "ad ogni effetto per il calcolo delle indennità".

    Returns:
        The minimo, the increments and the elements of the contratto provinciale
        of ``chain``, without the elements of the firm.
    """
    local = sum((v for a, v in chain.allowances if a.territorial), _ZERO)
    return chain.base + chain.seniority + local


def farm_pay(
    days: Decimal,
    pay: MonthPay | None,
    wage: Decimal,
    rules: FarmStopRules,
    rates: WageGuaranteeRates,
    before: Decimal | None = None,
) -> FarmPay:
    """Return the amounts of ``days`` of CISOA.

    Args:
        days: Days not worked.
        pay: The monthly pay the days take off and the CISOA is measured on;
            ``None`` for the days INPS pays itself to a worker paid by the hour.
        wage: Monthly contractual wage of the worker.
        rules: The clause of the CCNL.
        rates: The wage guarantee.
        before: Daily pay of the month before, which the CISOA is measured on;
            ``None`` takes that of ``pay``.

    Returns:
        The deduction, the advance and the top-up, each rounded once.
    """
    counted = min(days, rules.divisor)
    lost = _ZERO if pay is None else pay.monthly * counted / rules.divisor
    months = _ZERO if pay is None else Decimal(pay.extra_months) / _MONTHS
    average = lost if before is None or pay is None else before * counted
    advance = average * (_ONE + months) * rates.rate * (_ONE - rates.worker_share)
    contractual = wage * counted / rules.divisor
    return FarmPay(
        days=counted,
        deduction=money(lost),
        advance=money(advance),
        top_up=money(contractual * rules.top_up),
        contractual=money(contractual),
    )
