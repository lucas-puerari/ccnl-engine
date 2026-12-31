"""ANIASA arts. 40, 60 and 69, retained in the 2025 renewal."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "autorimesse-ic35"
pytestmark = pytest.mark.census("autorimesse-ic35")


def _july_sickness(*excluded: date) -> CalculationDecision:
    """Calculate an illness starting on January 1.

    Returns:
        The sickness decision on July 1.
    """
    result = commercio_run(
        SicknessEpisode(
            "s",
            date(2026, 1, 1),
            date(2026, 7, 1),
            hospital_stays=(),
            excluded_comporto_days=excluded,
        ),
        ccnl_id=_AGREEMENT,
        level_code="B2",
        month=7,
        category=WorkerCategory.IMPIEGATO,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    return decision


def test_injury_waiting_and_top_up() -> None:
    """2352.15/26 x 3 = 271.40 waiting; 90.47 less 63.45 = 27.02."""
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),
        ccnl_id=_AGREEMENT,
        level_code="B2",
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    # INAIL: 2352.15/173 x 40/6 x 14/12 x 60% = 63.45.
    assert decision.inputs["carenza"] == Decimal("271.40")
    assert decision.inputs["indemnity"] == Decimal("63.45")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal("27.02")


def test_second_six_months() -> None:
    """July 1 follows six full calendar months: 2352.15/26 x 50% = 45.24."""
    july = _july_sickness()
    assert july.inputs["band_full_pay_days"] == Decimal(181)
    assert july.inputs["band_comporto_days"] == Decimal(365)
    assert july.amount == Decimal("45.24")


def test_qualifying_stay_pauses_pay_count() -> None:
    """One certified exclusion keeps July 1 at full pay, 2352.15/26 = 90.47."""
    assert _july_sickness(date(2026, 6, 30)).amount == Decimal("90.47")


def test_rolling_retention_across_separate_spells() -> None:
    """Art. 60: 362 earlier days in 36 months leave three payable days.

    July 1-3 pay three half-quotas of EUR 2352.15/26. On July 4 the
    employer pays zero, while INPS pays half of one quota (EUR 45.24).
    """
    earlier = (
        SicknessEpisode("one", date(2024, 1, 1), date(2024, 6, 28)),
        SicknessEpisode("two", date(2025, 1, 1), date(2025, 7, 1)),
    )
    zero = PeriodState.zero()
    result = commercio_run(
        SicknessEpisode("new", date(2026, 7, 1), date(2026, 7, 4), hospital_stays=()),
        ccnl_id=_AGREEMENT,
        level_code="B2",
        month=7,
        category=WorkerCategory.IMPIEGATO,
        opening=replace(zero, accrual=replace(zero.accrual, sickness_episodes=earlier)),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["window_days"] == Decimal(366)
    assert decision.inputs["carenza_pay"] == Decimal("135.70")
    assert decision.inputs["employer_integration"] == Decimal("0.00")
    assert decision.inputs["inps_indemnity"] == Decimal("45.24")
    assert ":beyond_comporto:index=4:" in str(decision.inputs["segments"])


def test_daily_and_hourly_absence() -> None:
    """Art. 40: 2352.15/173 = 13.60; art. 69: 2352.15/26 = 90.47."""
    day = date(2026, 3, 10)
    result = commercio_run(
        AbsenceEvent(day, Decimal(1)), ccnl_id=_AGREEMENT, level_code="B2"
    )
    assert result.unpaid_absence_deduction == Decimal("13.60")
    whole = commercio_run(
        AbsenceEvent(day, Decimal(8), working_days=1),
        ccnl_id=_AGREEMENT,
        level_code="B2",
    )
    assert whole.unpaid_absence_deduction == Decimal("90.47")


@pytest.mark.parametrize(
    ("elapsed", "programme", "limit", "rate"),
    [(11, 36, 184, "0.50"), (12, 24, 92, "1")],
)
def test_apprentice_waiting_and_programme_limit(
    elapsed: int, programme: int, limit: int, rate: str
) -> None:
    """The waiting share depends on training year, not contracted duration."""
    result = commercio_run(
        SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 4)),
        ccnl_id=_AGREEMENT,
        level_code="B2",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        contract_type=Apprentice(months_elapsed=elapsed, programme_months=programme),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["band_comporto_days"] == limit
    assert f":worker={rate}" in str(decision.inputs["segments"])


def test_vertical_comporto_keeps_the_ordinary_pay_band() -> None:
    """At half time, day 183 is past protection, not the statutory allowance."""
    result = commercio_run(
        SicknessEpisode("s", date(2026, 1, 1), date(2026, 7, 2)),
        ccnl_id=_AGREEMENT,
        level_code="B2",
        month=7,
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=WorkPattern(tuple(map(Decimal, (8, 8, 0, 4, 0, 0, 0)))),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["band_full_pay_days"] == 181
    assert ":beyond_comporto:index=183:" in str(decision.inputs["segments"])
