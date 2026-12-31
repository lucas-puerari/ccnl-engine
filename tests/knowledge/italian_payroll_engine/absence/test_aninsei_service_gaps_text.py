"""ANINSEI 2024-2027, arts. 42 and 44 (pp. 71-72): two separate pay limits."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "scuole-private-laiche-aninsei"
pytestmark = pytest.mark.census("scuole-private-laiche-aninsei")


def _decision(
    event: SicknessEpisode | WorkInjuryEvent, month: int
) -> CalculationDecision:
    result = run(
        "regular",
        month,
        ccnl=_AGREEMENT,
        events=(event,),
        employment={"level_code": "II", "category": WorkerCategory.IMPIEGATO},
    )
    (decision,) = [
        d for d in result.decisions if d.capability in {"sickness", "workplace_injury"}
    ]
    return decision


def _sickness(start: date, end: date) -> CalculationDecision:
    base = InpsSicknessBase(
        theoretical_pay=Decimal("1354.06"), recurring_annual=Decimal(0)
    )
    return _decision(SicknessEpisode("s", start, end, inps_base=base), end.month)


@pytest.mark.parametrize(
    ("last", "total", "inps"),
    [(2, "39.06", "0.00"), (11, "351.53", "171.14"), (12, "403.61", "195.59")],
)
def test_sickness_days_one_ten_and_eleven(last: int, total: str, inps: str) -> None:
    """1354.06/26: 75% of 1 or 9 quotas, then one at 100%; INPS 48.89661 x 50%."""
    decision = _sickness(date(2026, 3, 2), date(2026, 3, last))
    assert decision.amount == Decimal(total)
    assert decision.inputs["inps_indemnity"] == Decimal(inps)


def test_sickness_days_180_and_181() -> None:
    """July 1 is day 180: 1354.06/26 = 52.08; July 2 adds nothing."""
    start = date(2026, 1, 3)
    assert _sickness(start, date(2026, 7, 1)).amount == Decimal("52.08")
    excess = _sickness(start, date(2026, 7, 2))
    assert excess.amount == Decimal("52.08")
    assert excess.reason_code == "sickness_beyond_comporto"


@pytest.mark.parametrize(
    ("linked", "expected"), [(False, "40.07"), (True, "53.43")], ids=["new", "relapse"]
)
def test_only_the_remaining_day_of_annual_protection(
    *, linked: bool, expected: str
) -> None:
    """Art. 42 p. 71: 179 prior days leave only September 1 payable.

    New illness starts at 75% of EUR (1354.06 + 20 + 15)/26; certified
    continuation stays in the full band. September 2 gives no further employer top-up.
    """
    earlier = SicknessEpisode("p", date(2026, 3, 5), date(2026, 8, 30))
    zero = PeriodState.zero()
    result = commercio_run(
        SicknessEpisode(
            "s", date(2026, 9, 1), date(2026, 9, 2), relapse_of="p" if linked else None
        ),
        ccnl_id=_AGREEMENT,
        level_code="II",
        month=9,
        category=WorkerCategory.IMPIEGATO,
        opening=replace(
            zero, accrual=replace(zero.accrual, sickness_episodes=(earlier,))
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.amount == Decimal(expected)


def test_injury_waiting_and_first_insured_day() -> None:
    """Three quotas total 156.24; day 4: 52.08 less 33.78 direct INAIL = 18.30."""
    start = date(2026, 3, 9)
    assert _decision(WorkInjuryEvent(start, date(2026, 3, 10)), 3).amount == Decimal(
        "52.08"
    )
    assert _decision(WorkInjuryEvent(start, date(2026, 3, 12)), 3).amount == Decimal(
        "156.24"
    )
    fourth = _decision(WorkInjuryEvent(start, date(2026, 3, 13)), 3)
    assert fourth.inputs["integration"] == Decimal("18.30")
    assert fourth.inputs["indemnity_advanced"] == "no"


def test_injury_days_180_and_181() -> None:
    """Day 180: 1354.06/26 less 42.23 INAIL = 9.85; day 181 INAIL only."""
    start = date(2026, 1, 2)
    assert _decision(WorkInjuryEvent(start, date(2026, 7, 1)), 7).amount == Decimal(
        "9.85"
    )
    after = _decision(WorkInjuryEvent(start, date(2026, 7, 2)), 7)
    assert after.amount == Decimal("9.85")
    assert after.inputs["indemnity"] == Decimal("84.46")
