"""Area Sanità Art. 38(10): ordinary sickness pay over the retention period."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_DAY = date(2026, 3, 2)
_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"


@pytest.mark.parametrize(
    ("elapsed", "medical", "health"),
    [
        (12, "215.65", "175.94"),
        (300, "194.09", "158.35"),
        (400, "107.83", "87.97"),
        (550, "0", "0"),
    ],
    ids=["full", "ninety", "half", "unpaid"],
)
@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_ordinary_sickness_band(
    agreement: str,
    elapsed: int,
    medical: str,
    health: str,
) -> None:
    """One March Monday: 100%, 90%, 50% or zero, from the daily quota.

    Full pay is 5,606.55 or 4,574.35 / 26 with element rounding, giving
    215.65 or 175.94. At 90% the rounded quota less a tenth is 194.09 or
    158.35. Half the quotas, rounded up at half a cent, is 107.83 or 87.97.
    """
    result = commercio_run(
        SicknessEpisode("continuous", _DAY - timedelta(days=elapsed - 1), _DAY),
        ccnl_id=agreement,
        level_code="DIRIGENTE",
        employment_period=EmploymentPeriod(date(2021, 1, 1), None),
    )
    postings = [
        item.amount for item in result.pay_items if item.kind == "sickness_item"
    ]
    assert sum(postings, Decimal(0)) == Decimal(
        medical if agreement == _MEDICAL else health
    )
