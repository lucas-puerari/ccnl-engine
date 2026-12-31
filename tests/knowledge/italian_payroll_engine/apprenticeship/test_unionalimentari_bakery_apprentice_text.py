"""Industrial bakery apprenticeship, Art. 14 (signed text PDF pp. 70-71)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(
    level: str,
    track: str | None,
    months: int,
    duration: int,
    subsector: str | None,
    events: tuple[SicknessEpisode, ...] = (),
) -> PeriodResult:
    """Use March 2026 rates with whole calendar months of training.

    Returns:
        The payslip for the stated training month and events.
    """
    year, month = divmod(2026 * 12 + 2 - months, 12)
    hired = date(year, month + 1, 1)
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="alimentari-pmi-unionalimentari",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Apprentice(
                    months,
                    track=track,
                    suspension_days=(),
                    hired_on_unemployment_benefit=False,
                ),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact(
                    months=max(0, months - duration),
                    as_of=date(2026, 3, 1),
                    source=SenioritySource.EMPLOYER_RECORDS,
                    apprenticeship_months=duration if months >= duration else 0,
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=replace(EMPLOYER, subsector=subsector, second_level_premium=True),
            facts=PeriodFacts(events=events),
        )
    )


@pytest.mark.census("alimentari-pmi-unionalimentari")
@pytest.mark.parametrize(
    ("level", "duration", "months", "gross"),
    [
        ("P1", 36, 0, "2141.31"),
        ("P1", 36, 20, "2141.31"),
        ("P1", 36, 21, "2282.69"),
        ("P1", 36, 31, "2282.69"),
        ("P1", 36, 32, "2434.46"),
        ("P1", 36, 35, "2434.46"),
        ("P1", 36, 36, "2434.46"),
        ("P1", 36, 47, "2434.46"),
        ("P1", 36, 48, "2468.74"),
        ("P3A", 34, 0, "1787.13"),
        ("P3A", 34, 20, "2027.25"),
        ("P3A", 34, 30, "2141.31"),
        ("P3A", 34, 33, "2141.31"),
        ("P3A", 34, 34, "2141.31"),
        ("P4", 28, 0, "1464.23"),
        ("P4", 28, 17, "1645.64"),
        ("P4", 28, 25, "1787.13"),
        ("P4", 28, 27, "1787.13"),
        ("P4", 28, 28, "1787.13"),
    ],
)
def test_bakery_pay_by_printed_duration(
    level: str, duration: int, months: int, gross: str
) -> None:
    """Pay minimum, contingenza and national bonus without a fallback bonus."""
    result = _run(
        level, f"bakery_{duration}", months, duration, "panificazione_industriale"
    )
    assert result.period_gross == Decimal(gross)


@pytest.mark.census("alimentari-pmi-unionalimentari")
@pytest.mark.parametrize(
    ("months", "gross"), [(0, "1464.23"), (17, "1464.23"), (25, "1645.64")]
)
def test_bakery_level_five_stays_above_the_sector_floor(
    months: int, gross: str
) -> None:
    """Pay P6 in both reduced periods, then P5."""
    result = _run("P5", "bakery_28_floor", months, 28, "panificazione_industriale")
    assert result.period_gross == Decimal(gross)


@pytest.mark.census("alimentari-pmi-unionalimentari")
def test_other_professional_pay_is_still_out_of_scope() -> None:
    """Do not borrow the bakery table for other sectors."""
    with pytest.raises(OutOfScopeError):
        _run("4", None, 0, 0, None)


@pytest.mark.census("alimentari-pmi-unionalimentari")
def test_first_sickness_day_pays_sixty_percent() -> None:
    """P6 apprentice pay of EUR 1,464.23 / 173 x 8 x 60% gives EUR 40.62."""
    day = date(2026, 3, 10)
    result = _run(
        "P4",
        "bakery_28",
        4,
        28,
        "panificazione_industriale",
        (SicknessEpisode("single-day", day, day),),
    )
    (waiting_pay,) = (i.amount for i in result.pay_items if i.item_id.endswith("_crnz"))
    assert waiting_pay == Decimal("40.62")
