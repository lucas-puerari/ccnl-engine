"""Metalmeccanica cooperative art. 7 (CCNL of 22 July 2025, p. 100): overtime.

The table, day work / shift work: "a) Lavoro straordinario: - prime 2 ore
25% 25% - ore successive 30% 30% [...] e) Straordinario festivo (oltre le 8
ore) 55% 55% [...] g) Straordinario notturno (prime 2 ore) 50% 40%
Straordinario notturno (ore successive) 50% 45% [...] l) Straordinario
notturno festivo (oltre le 8 ore) 75% 65%".

Level C3, March 2026: hourly base 2173.17 / 173 = 12.5617; two hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeKind

pytestmark = pytest.mark.census("metalmeccanica-cooperative")


@pytest.mark.parametrize(
    ("kind", "shift", "code", "amount"),
    [
        (OvertimeKind.WEEKDAY, None, "OT_DIURNO", "31.40"),
        (OvertimeKind.NIGHT, False, "OT_NOTTURNO", "37.69"),
        (OvertimeKind.NIGHT, True, "OT_NOTTURNO_TURNI", "35.17"),
        (OvertimeKind.HOLIDAY, None, "OT_FESTIVO", "38.94"),
        (OvertimeKind.NIGHT_HOLIDAY, False, "OT_NOTTURNO_FESTIVO", "43.97"),
        (OvertimeKind.NIGHT_HOLIDAY, True, "OT_NOTTURNO_FESTIVO_TURNI", "41.45"),
    ],
    ids=[
        "day-25",
        "night-50",
        "shift-night-40",
        "holiday-55",
        "night-holiday-75",
        "shift-night-holiday-65",
    ],
)
def test_two_hours_of_each_kind(
    kind: OvertimeKind, shift: bool | None, code: str, amount: str
) -> None:
    """12.5617 x 2 x (1.25, 1.50, 1.40, 1.55, 1.75, 1.65)."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanica-cooperative",
            level_code="C3",
            opening_state=PeriodState.zero(),
            events=(
                OvertimeEvent(
                    date(2026, 3, 10), Decimal(2), kind=kind, in_periodic_shift=shift
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (band,) = [
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    ]
    assert band.inputs["band_code"] == code
    assert band.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [(OvertimeKind.WEEKDAY, "3.14"), (OvertimeKind.NIGHT, "6.28")],
    ids=["day-12.5", "night-25"],
)
def test_banked_hours_take_half_the_premium(kind: OvertimeKind, amount: str) -> None:
    """Banca ore (p. 101): "la maggiorazione onnicomprensiva pari al 50%".

    12.5617 x 2 x 25% / 2 = 3.14; night 12.5617 x 2 x 50% / 2 = 6.28.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanica-cooperative",
            level_code="C3",
            opening_state=PeriodState.zero(),
            events=(
                OvertimeEvent(
                    date(2026, 3, 10),
                    Decimal(2),
                    kind=kind,
                    in_periodic_shift=False,
                    banked=True,
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (bank,) = [d for d in result.decisions if d.reason_code == "overtime_bank_premium"]
    assert bank.inputs["premium_share"] == Decimal("0.5")
    assert bank.amount == Decimal(amount)
