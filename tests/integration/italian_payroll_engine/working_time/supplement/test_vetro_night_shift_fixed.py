"""Vetro art. 20: a fixed amount per night shift besides the percentage.

CNEL 192160 p. 88: "a partire dal 1° settembre 2022 l'importo passerà a Euro
6,50; a partire dal 1° gennaio 2025 l'importo passerà a Euro 7,50"; the
lampade e display (chapter XVII, p. 189): 4,50 and 5,50 on the same dates.
Two night shifts in June 2026: 15,00 in the general sectors, 11,00 in the
lampade e display, on top of the night-shift percentage.  The daily quota of
an absence is the monthly pay over 26 (maintainer decision of 2026-12-06);
art. 28 of the lampade e display: "Per i lavoratori di cui al gruppo 1) e
2) per determinare la quota giornaliera dello stipendio mensile si divide lo
stipendio stesso per 25": one day of unpaid absence of LD_C (impiegato),
June 2026, is 1.939,82 / 25 = 77,59.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import ShiftKind, ShiftWorkEvent
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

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


def test_a_lampade_impiegato_loses_a_25th_a_day() -> None:
    """One working day of unpaid absence of LD_C: 1939.82 / 25 = 77.59."""
    result = regular_period(
        employment=Employment(
            ccnl_id=_VETRO,
            level_code="LD_C",
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        month=6,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lampade_display"),
        current_year=employment_only(),
        events=(AbsenceEvent(date(2026, 6, 10), Decimal(8), working_days=1),),
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert (item.kind, item.amount) == ("absence_deduction", Decimal("77.59"))
    (decision,) = [d for d in result.decisions if d.capability == "absence"]
    assert decision.inputs["quota_divisor"] == Decimal(25)
