"""AGIDAE schools, signed July 2024 agreement, arts. 38 and 62-63."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "scuole-private-agidae"
pytestmark = pytest.mark.census("scuole-private-agidae")


def _sickness(first: date, last: date, *excluded: date) -> CalculationDecision:
    """Calculate an episode with stated previous-month insured pay.

    Returns:
        The sickness decision for the month containing the last day.
    """
    base = InpsSicknessBase(
        theoretical_pay=Decimal("1821.30"), recurring_annual=Decimal(0)
    )
    result = commercio_run(
        SicknessEpisode(
            "s", first, last, excluded_comporto_days=excluded, inps_base=base
        ),
        ccnl_id=_AGREEMENT,
        level_code="L4",
        month=last.month,
        category=WorkerCategory.IMPIEGATO,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    return decision


def test_work_injury() -> None:
    """Art. 63: 1821.30/26 x 3 = 210.15; 70.05 less 48.12 is 21.93."""
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),
        ccnl_id=_AGREEMENT,
        level_code="L4",
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("210.15")
    # 1821.30/164 x 40/6 x 13/12 x 60% = 48.12 direct INAIL.
    assert decision.inputs["indemnity"] == Decimal("48.12")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal("21.93")


def test_net_sickness_target() -> None:
    """Art. 62: 210.15 waiting; two insured days at the net target."""
    sick = _sickness(date(2026, 3, 9), date(2026, 3, 13))
    # 1821.30 x 13/12 / 30 x 50% x 2 = 65.77 INPS.
    # 2 x 70.05 - 65.77 / .9025 = 67.22 employer gross-up difference.
    assert sick.inputs["inps_indemnity"] == Decimal("65.77")
    assert sick.inputs["carenza_pay"] == Decimal("210.15")
    assert sick.inputs["employer_integration"] == Decimal("67.22")


def test_sickness_previous_month_comparator() -> None:
    """The EUR 70.05 deduction is independent of the prior net comparator."""
    day = date(2026, 3, 2)
    for original, expected in ((None, "70.05"), (Decimal(1300), "55.41")):
        event = SicknessEpisode(
            "single", day, day, prior_normal_net_monthly_pay=original
        )
        result = commercio_run(
            event,
            ccnl_id=_AGREEMENT,
            level_code="L4",
            category=WorkerCategory.IMPIEGATO,
        )
        assert amount(result, "_abs") == Decimal("70.05")
        assert amount(result, "_crnz") == Decimal(expected)
        assert any(
            issue.code == "sickness_historical_wage_unknown" for issue in result.issues
        ) == (original is None)


def test_sickness_pay_cap_accumulates_separate_episodes() -> None:
    """Jan 1 to Jun 28 uses 179 days; only Jul 1 pays 1821.30/26 = 70.05."""
    previous = SicknessEpisode("prior", date(2026, 1, 1), date(2026, 6, 28))
    opening = PeriodState.zero()
    opening = replace(
        opening,
        accrual=replace(
            opening.accrual,
            sickness_episodes=(previous,),
            sickness_known_from=date(2023, 7, 1),
        ),
    )
    result = commercio_run(
        SicknessEpisode("new", date(2026, 7, 1), date(2026, 7, 2)),
        ccnl_id=_AGREEMENT,
        level_code="L4",
        month=7,
        category=WorkerCategory.IMPIEGATO,
        opening=opening,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["carenza_pay"] == Decimal("70.05")
    assert "sickness_beyond_comporto" not in {issue.code for issue in result.issues}


def test_continuous_calendar_months() -> None:
    """Six calendar months from September 2 cover March 1, but not March 2."""
    sick = _sickness(date(2025, 9, 2), date(2026, 3, 3))
    assert "2026-03-01..2026-03-01:indemnified" in str(sick.inputs["segments"])
    assert "2026-03-02..2026-03-03:beyond_comporto" in str(sick.inputs["segments"])


def test_rolling_protection_over_separate_episodes() -> None:
    """Art. 62 A p. 36: 364 older days in three years, none in this pay year.

    July 1 is day 365 of protection: EUR 1821.30/26 = EUR 70.05.
    July 2 is outside protection and pays zero even with annual pay left.
    """
    earlier = (
        SicknessEpisode("one", date(2024, 1, 1), date(2024, 6, 30)),
        SicknessEpisode("two", date(2025, 1, 1), date(2025, 7, 1)),
    )
    zero = PeriodState.zero()
    result = commercio_run(
        SicknessEpisode("new", date(2026, 7, 1), date(2026, 7, 4)),
        ccnl_id=_AGREEMENT,
        level_code="L4",
        month=7,
        category=WorkerCategory.IMPIEGATO,
        opening=replace(
            zero,
            accrual=replace(
                zero.accrual,
                sickness_episodes=earlier,
                sickness_known_from=date(2023, 7, 1),
            ),
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["carenza_pay"] == Decimal("70.05")
    assert "sickness_beyond_comporto" in {issue.code for issue in result.issues}


def test_certified_therapy_past_pay_cap() -> None:
    """July 1 alone is exempt: 1821.30/26 = 70.05; no regular day is paid."""
    first, last = date(2026, 1, 1), date(2026, 7, 5)
    assert _sickness(first, last).amount == Decimal("0.00")
    assert _sickness(first, last, date(2026, 7, 1)).amount == Decimal("70.05")


def test_hourly_quota_by_profile() -> None:
    """Art. 38: 1821.30/104 = 17.51 for a 24-hour full-time week."""
    result = commercio_run(
        AbsenceEvent(date(2026, 3, 10), Decimal(1)),
        ccnl_id=_AGREEMENT,
        level_code="L4",
        full_time_weekly_hours=WeeklyHours(Decimal(24)),
    )
    assert result.unpaid_absence_deduction == Decimal("17.51")


def test_daily_quota() -> None:
    """Art. 38 p. 24: 1821.30/26 = 70.05 for a day of absence."""
    whole = commercio_run(
        AbsenceEvent(date(2026, 3, 10), Decimal(8), working_days=1),
        ccnl_id=_AGREEMENT,
        level_code="L4",
    )
    assert whole.unpaid_absence_deduction == Decimal("70.05")
