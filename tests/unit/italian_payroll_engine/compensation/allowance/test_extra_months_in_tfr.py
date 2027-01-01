"""An allowance out of the TFR month by month, in it with the extra months.

Terme Federterme art. 43 II (CCNL of 8 October 2024, PDF p. 51) leaves the EDR
out of its closed list and names the thirteenth and the fourteenth in it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance

_VALUE = Decimal("10.32")


@pytest.mark.parametrize(
    ("relevant", "extra_months", "month", "thirteenth"),
    [
        (True, False, "0", "0"),
        (False, False, "10.32", "10.32"),
        (False, True, "10.32", "0"),
        (True, True, "0", "0"),
    ],
    ids=["in", "out", "in-the-extra-months", "in-both"],
)
def test_the_pay_left_out_of_the_tfr(
    relevant: bool, extra_months: bool, month: str, thirteenth: str
) -> None:
    """The amount out of the base in a month and in the thirteenth."""
    period = ValidityPeriod(value=_VALUE, valid_from=date(2024, 1, 1), valid_until=None)
    allowance = Allowance(
        code="EDR",
        description="EDR",
        monthly=TimeSeries(periods=(period,)),
        tfr_relevant=relevant,
        extra_months_in_tfr=extra_months,
    )
    chain = MonthlyPayChain(
        base=Decimal(1000), seniority=Decimal(0), allowances=((allowance, _VALUE),)
    )

    assert chain.tfr_excluded_total == Decimal(month)
    assert chain.for_extra_month(13).tfr_excluded_total == Decimal(thirteenth)
    assert chain.for_extra_month(13).allowances_total == _VALUE
