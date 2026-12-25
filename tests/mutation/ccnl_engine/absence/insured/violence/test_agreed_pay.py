"""The pay share of an agreed diaria in the leave of art. 24 D.Lgs. 80/2015."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.absence.insured.rules import MonthPay
from ccnl_engine.absence.insured.violence.rules import DayShare, agreed_pay
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.events import LeaveHours
from ccnl_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from collections.abc import Iterable

_CHAIN = MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=())
_MONDAY = date(2026, 3, 2)
_ONE, _HALF, _NONE = Decimal(1), Decimal("0.5"), Decimal(0)


def _pay(
    shares: Iterable[DayShare], *hours: LeaveHours, rate: Decimal = _ONE
) -> Decimal:
    """Return the pay of the days on a half of 504 a month and 84 hours.

    Returns:
        The amount to four decimals.
    """
    pay = MonthPay(
        chain=_CHAIN,
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        extra_months=2,
        employee_rate=_NONE,
        agreed_share=Decimal(504),
    )
    amount = agreed_pay(tuple(shares), hours, pay, Decimal(84), rate)
    return amount.quantize(Decimal("0.0001"))


@pytest.mark.parametrize(
    ("inps", "employer", "rate", "paid"),
    [
        (_ONE, _NONE, "0.8", "19.3846"),
        (_NONE, _ONE, "0.8", "15.5077"),
        (_HALF, _HALF, "0.8", "17.4462"),
        (_NONE, _ONE, "1", "19.3846"),
        (_NONE, _ONE, "0", "0"),
        (_HALF, _HALF, "0", "9.6923"),
    ],
    ids=["inps", "ccnl", "split", "ccnl-whole", "no-accrual", "split-no-accrual"],
)
def test_a_whole_day_is_a_26th(
    inps: Decimal, employer: Decimal, rate: str, paid: str
) -> None:
    """504 / 26 = 19.3846, whole when INPS pays the day, at the CCNL rate else.

    In the TFR the days that accrue nothing count at a rate of zero.
    """
    share = DayShare(_MONDAY, False, inps, employer)

    assert _pay((share,), rate=Decimal(rate)) == Decimal(paid)


@pytest.mark.parametrize(
    ("inps", "employer", "paid"), [(_HALF, _NONE, "24"), (_NONE, _HALF, "12")]
)
def test_an_hourly_day_is_its_hours(
    inps: Decimal, employer: Decimal, paid: str
) -> None:
    """Four hours of 84: 24.00, half of it at a rate of 0.5."""
    share = DayShare(_MONDAY, True, inps, employer)

    assert _pay((share,), LeaveHours(_MONDAY, Decimal(4)), rate=_HALF) == Decimal(paid)


def test_the_days_never_pass_the_month() -> None:
    """The 27 working days from 2 March are the month: 504."""
    days = (_MONDAY + timedelta(days=step) for step in range(31))
    shares = [DayShare(d, False, _ONE, _NONE) for d in days if d.weekday() != 6]

    assert len(shares) == 27
    assert _pay(shares) == Decimal(504)
