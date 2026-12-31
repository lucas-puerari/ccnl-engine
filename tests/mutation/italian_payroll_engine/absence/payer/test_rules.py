"""Who pays the days of an insured leave."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.absence.payer.rules import day_cover

_D = Decimal
_DEDUCTED = _D("111.09")


@pytest.mark.parametrize(
    ("pay", "cover"),
    [
        (InsuredPay(_D(2), _DEDUCTED, _D("0.01"), 2), DayCover.INSURER),
        (
            InsuredPay(_D(2), _DEDUCTED, _D(50), 2, integration=_D(60)),
            DayCover.INSURER,
        ),
        (InsuredPay(_D(2), _DEDUCTED, _D(0), 2, integration=_D(1)), DayCover.EMPLOYER),
        (InsuredPay(_D(2), _DEDUCTED, _D(0), 0, carenza=_D(1)), DayCover.EMPLOYER),
        (InsuredPay(_D(0), _D(0), _D(0), 0), DayCover.EMPLOYER),
        (InsuredPay(_D(2), _D("0.01"), _D(0), 2), DayCover.NOBODY),
    ],
    ids=["insurer", "both", "top-up", "waiting-days", "nothing-taken", "nobody"],
)
def test_who_pays_the_days(pay: InsuredPay, cover: DayCover) -> None:
    """A benefit first, then what the employer pays back, else nobody."""
    assert day_cover(pay) is cover
