"""The days off of an agreed week, from the quota to the amounts of an injury.

2,600 a month over 26, Monday to Wednesday.  Hurt on Tuesday 10 March 2026: of
the three waiting days Wednesday 11 alone is a day of work.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota

_INJURED = date(2026, 3, 10)
_WAITING = tuple(date(2026, 3, day) for day in (11, 12, 13))


def _amounts(last: date, off: frozenset[int]) -> tuple[Decimal, ...]:
    """Return the amounts of the law alone, hurt on 10 March.

    Returns:
        The units and the pay taken off, the waiting units and their pay.
    """
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26), days_off=off),
        0,
        Decimal(0),
    )
    rates = load_insured_absence_rates().injury
    hours = Decimal(173), Decimal(40)
    paid = injury_pay(_INJURED, last, _INJURED, pay, *hours, rates, None)
    return paid.units, paid.deduction, paid.carenza_units, paid.carenza


@pytest.mark.parametrize(
    ("last", "off", "expected"),
    [
        pytest.param(13, (3, 4, 5, 6), (1, 100, 1, 60), id="waiting-days"),
        pytest.param(17, (3, 4, 5, 6), (4, 400, 1, 60), id="and-the-days-after"),
        pytest.param(17, (), (6, 600, 3, 180), id="every-day-worked"),
    ],
)
def test_the_days_off_leave_the_waiting_days(
    last: int, off: tuple[int, ...], expected: tuple[int, ...]
) -> None:
    """Thursday and Friday are out; Saturday 14 and later stay in, off or not."""
    assert _amounts(date(2026, 3, last), frozenset(off)) == expected


def test_a_day_off_takes_its_variable_pay_out() -> None:
    """Two days of 100, their 260 / 26 of the agreed share and 12 of piecework each."""
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
        agreed_share=Decimal(260),
        piecework=dict.fromkeys(_WAITING, Decimal(12)),
    )
    first, _, last = _WAITING

    assert pay.owed(first, last) == Decimal(366)
    assert pay.owed(first, last, frozenset({last})) == Decimal(244)
