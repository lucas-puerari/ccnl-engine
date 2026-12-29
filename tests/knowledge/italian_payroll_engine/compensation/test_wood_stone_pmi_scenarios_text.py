"""2014 arts. 45 bis, 48 bis and 49: stone small firms retain stone rules."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _trip,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_PMI = EmployerProfile(headcount=Headcount(20), subsector="lapidei_pmi")
_NO_STEPS = SeniorityFact(0, date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS)


def _run(
    *events: WorkEvent, level: str = "5", seniority: SeniorityFact = _NO_STEPS
) -> PeriodResult:
    """Calculate the stone PMI March 2026 run.

    Returns:
        The payroll result for the specified events and grade.
    """
    return commercio_run(
        *events,
        ccnl_id=_ID,
        level_code=level,
        employer=_PMI,
        category=WorkerCategory.OPERAIO,
        seniority=seniority,
    )


def test_pmi_promotion_revalues_stone_steps() -> None:
    """Three level-4 steps at EUR 13.26 each, not the wood retained steps."""
    result = _run(
        level="4",
        seniority=SeniorityFact(
            74,
            date(2026, 3, 1),
            SenioritySource.EMPLOYER_RECORDS,
            promotion=SeniorityPromotion(date(2025, 12, 1), "5"),
        ),
    )
    assert amounts(result, "seniority_") == [Decimal("39.78")]


def test_pmi_day_trip_uses_stone_daily_share() -> None:
    """One 25-hour trip: EUR 1,729.71 / 26 times 20% = EUR 13.31."""
    result = _run(
        _trip(days=1, daily_amount=None, tfr_base=None, mission_hours=Decimal(25)),
        seniority=_NO_STEPS,
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance" and "daily_amount" in d.inputs
    )
    assert decision.inputs["daily_amount"] == Decimal("13.31")


def test_pmi_sick_month_retains_stone_carenza() -> None:
    """Stone pays the first three days only after six illness days, not seven.

    Of 1,729.71, two waiting days pay 133.05. INPS pays 898.09; with
    20 employees, 1 - 0.0919 INPS - 0.0025 FSBA = 0.9056, so the
    balance is 1,729.71 - 133.05 - 898.09 / 0.9056 = 604.95.
    """
    result = _run(
        SicknessEpisode("ill", date(2026, 3, 1), date(2026, 3, 31)),
        seniority=_NO_STEPS,
    )
    assert amounts(result, "base_salary") == [Decimal("1729.71")]
    # March has 26 payable days: 2 carenza days x 1729.71 / 26 = 133.05.
    # The remaining statutory and employer shares use the stone net rules:
    # 1729.71 - 133.05 - 898.09 / (1 - 0.0919 - 0.0025) = 604.95.
    assert amounts(result, "2026-03-regular_evt0_inps") == [Decimal("898.09")]
    assert amounts(result, "2026-03-regular_evt0_intg") == [Decimal("604.95")]
    assert amounts(result, "2026-03-regular_evt0_crnz") == [Decimal("133.05")]
