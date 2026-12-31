"""Pay components of hours on a higher grade join the ordinary chain."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.proration.duties.models import LevelPay


def test_higher_hours_add_seniority_and_the_dated_allowance() -> None:
    """Ten / 100 of EUR 2000 and 50 adds EUR 200 and 5; 10 x .78 adds 7.80."""
    day = date(2026, 6, 1)
    amount = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=day, valid_until=None, value=Decimal(".78")),
        )
    )
    zero = TimeSeries(
        periods=(ValidityPeriod(valid_from=day, valid_until=None, value=Decimal(0)),)
    )
    allowance = Allowance(
        code="higher", description="Hourly allowance", monthly=zero, hourly=amount
    )
    original = MonthlyPayChain(Decimal(1000), Decimal(20), ((allowance, Decimal(6)),))
    higher = MonthlyPayChain(Decimal(2000), Decimal(50), ((allowance, Decimal(0)),))
    change = LevelPay("D", Decimal(10), higher, Decimal(100))
    paid = change.added_to(original, day)
    assert (paid.base, paid.seniority, paid.allowances) == (
        Decimal(1200),
        Decimal(25),
        ((allowance, Decimal("13.80")),),
    )
