"""Vetro art. 20: a fixed amount per night shift besides the percentage.

CNEL 192160 p. 88: "a partire dal 1° settembre 2022 l'importo passerà a Euro
6,50; a partire dal 1° gennaio 2025 l'importo passerà a Euro 7,50"; the
lampade e display (chapter XVII, p. 189): 4,50 and 5,50 on the same dates.
Two night shifts in June 2026: 15,00 in the general sectors, 11,00 in the
lampade e display, on top of the night-shift percentage.  The daily quota of
an absence is the monthly pay over 26 (maintainer decision of 2026-12-06).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.inputs import ShiftKind, ShiftWorkEvent

_VETRO = "vetro-meccanizzato-assovetro"


def _bands(subsector: str | None, level: str, day: date) -> dict[str, object]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector=subsector),
            period_id=PeriodId(year=day.year, month=day.month),
            payment_date=day.replace(day=27),
            ccnl_id=_VETRO,
            level_code=level,
            opening_state=PeriodState.zero(),
            events=(
                ShiftWorkEvent(day, hours=Decimal(16), kind=ShiftKind.NIGHT, shifts=2),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return {
        str(d.inputs["band_code"]): d.amount
        for d in result.decisions
        if d.reason_code == "ccnl_supplement_applied"
    }


@pytest.mark.parametrize(
    ("subsector", "level", "day", "amount", "percentage"),
    [
        (None, "D", date(2026, 6, 10), "15.00", "U_NIGHT_SHIFT_10"),
        ("soffio", "SO_3", date(2026, 6, 10), "15.00", "U_NIGHT_SHIFT_10"),
        ("lampade_display", "LD_C", date(2026, 6, 10), "11.00", "U_NIGHT_SHIFT"),
    ],
)
def test_the_amount_adds_to_the_night_shift(
    subsector: str | None, level: str, day: date, amount: str, percentage: str
) -> None:
    """Two shifts at the amount of the sector and date, beside the percentage."""
    bands = _bands(subsector, level, day)
    assert bands["U_NIGHT_SHIFT_FIXED"] == Decimal(amount)
    assert percentage in bands


def test_the_daily_quota_is_one_twenty_sixth() -> None:
    """No CCNL quota of an absence: 1/26 by maintainer decision."""
    work = load_ccnl(_VETRO).work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.absence_rules.daily_divisor_method == "by_26"


@pytest.mark.parametrize(
    ("day", "general", "lampade"),
    [
        (date(2022, 8, 31), "5.50", "3.50"),
        (date(2022, 9, 1), "6.50", "4.50"),
        (date(2025, 1, 1), "7.50", "5.50"),
    ],
)
def test_the_amounts_of_each_date(day: date, general: str, lampade: str) -> None:
    """5,50 / 6,50 / 7,50 and 3,50 / 4,50 / 5,50."""
    work = load_ccnl(_VETRO).work_rules
    assert work is not None
    assert work.time_supplements is not None
    own = work.subsector_rules["lampade_display"].time_supplements
    assert own is not None
    for bands, value in ((work.time_supplements, general), (own, lampade)):
        (band,) = [b for b in bands.supplement_bands if b.code == "U_NIGHT_SHIFT_FIXED"]
        assert (band.added, band.per_shift) == (True, True)
        assert band.rate.value_at(day) == Decimal(value)
