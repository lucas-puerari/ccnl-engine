"""Lapidei industria: the overtime maggiorazioni of art. 17 (2008 text, p. 26).

"1) Lavoro straordinario: 30% 2) Lavoro straordinario effettuato nel 6°
giorno: 40% 3) Lavoro festivo, lavoro straordinario
festivi: 50% [...] 6) Lavoro straordinario notturno: 50%. [...] Le
percentuali di cui sopra non sono cumulabili, intendendosi che la maggiore
assorbe la minore."  The renewals of 2013, 2022 and 2025 leave art. 17 as
it is.

Level C operaio, March 2026: hourly base 2111.34 / 174 (art. 10) = 12.1341;
four weekday overtime hours x 130% = 63.10; four on the Saturday, the
sixth day of the five-day week, x 140% = 67.95.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeKind

pytestmark = pytest.mark.census("lapidei-industria")

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("code", "rate"),
    [
        ("OT_DIURNO", "0.30"),
        ("OT_SESTO_GIORNO", "0.40"),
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


@pytest.mark.parametrize(
    ("day", "kind", "code", "amount"),
    [
        (_DAY, OvertimeKind.WEEKDAY, "OT_DIURNO", "63.10"),
        (date(2026, 3, 14), OvertimeKind.SATURDAY, "OT_SESTO_GIORNO", "67.95"),
    ],
    ids=["weekday-130", "sixth-day-140"],
)
def test_four_hours_of_overtime(
    day: date, kind: OvertimeKind, code: str, amount: str
) -> None:
    """2111.34 / 174 x 1.30 x 4 = 63.10; x 1.40 on the sixth day = 67.95."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="lapidei-industria",
            level_code="C",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            events=(OvertimeEvent(day, Decimal(4), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (band,) = [
        d
        for d in result.decisions
        if d.capability == "overtime" and d.reason_code == "ccnl_overtime_band_applied"
    ]
    assert band.inputs["band_code"] == code
    assert band.amount == Decimal(amount)
