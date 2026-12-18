"""Lapidei industria: the overtime maggiorazioni of art. 17 (2008 text, p. 26).

"1) Lavoro straordinario: 30% [...] 3) Lavoro festivo, lavoro straordinario
festivi: 50% [...] 6) Lavoro straordinario notturno: 50%. [...] Le
percentuali di cui sopra non sono cumulabili, intendendosi che la maggiore
assorbe la minore."  The renewals of 2013, 2022 and 2025 leave art. 17 as
it is.

Level C operaio, March 2026: hourly base 2111.34 / 174 (art. 10) = 12.1341;
four weekday overtime hours x 130% = 63.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.event.facade import OvertimeEvent
from ccnl_engine.inputs import WorkerCategory
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId

pytestmark = pytest.mark.census("lapidei-industria")

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("code", "rate"),
    [
        ("OT_DIURNO", "0.30"),
        ("OT_NOTTURNO", "0.50"),
        ("OT_FESTIVO", "0.50"),
        ("OT_NOTTURNO_FESTIVO", "0.50"),
    ],
)
def test_the_bands_of_art_17(code: str, rate: str) -> None:
    """30% by day, 50% at night or on holidays, never added up."""
    rules = load_ccnl("lapidei-industria").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    (band,) = [b for b in rules.time_supplements.overtime_bands if b.code == code]
    assert band.rate.value_at(_DAY) == Decimal(rate)


def test_four_weekday_hours_at_130_percent() -> None:
    """2111.34 / 174 x 1.30 x 4 = 63.10."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="lapidei-industria",
            level_code="C",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            events=(OvertimeEvent(_DAY, Decimal(4)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (band,) = [
        d
        for d in result.decisions
        if d.capability == "overtime" and d.reason_code == "ccnl_overtime_band_applied"
    ]
    assert band.inputs["band_code"] == "OT_DIURNO"
    assert band.amount == Decimal("63.10")
