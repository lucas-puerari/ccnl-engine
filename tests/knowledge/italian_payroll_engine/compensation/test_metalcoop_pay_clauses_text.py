"""Metalmeccanica cooperative: hourly quota, steps, 13th, apprentices, trasferta.

CCNL of 22 July 2025 (CNEL 242519) and verbale of 23 June 2026.  Title IV,
art. 3 (PDF p. 106): "dividendo per 173 i minimi tabellari".  Art. 6 (pp. 108
and 109): a step every biennium, C3 29.64, "un massimo di 5 bienni".  Art. 7
(p. 110): a 13th "ragguagliato alla retribuzione globale di fatto".  Allegato
10, art. 2 (p. 175) and art. 8 (p. 178): 85%, 90% and 95% in thirds of 36, 30
or 24 months.  Art. 7 B of the trasferta (p. 41), from June 2025: whole 50.67,
meal 13.15, night 24.38; verbale p. 2, from June 2026: 51.68, 13.40, 24.86.
Minima in March 2026: D2 1,945.13, C3 2,173.17 (p. 108).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import AbsenceEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("metalmeccanica-cooperative")


def _run(
    *events: WorkEvent,
    run: PayrollRun | None = None,
    level: str = "C3",
    hired: date = date(2025, 1, 1),
    contract: Apprentice | None = None,
) -> PeriodResult:
    chosen = run or PayrollRun.regular(2026, 3)
    return ENGINE.calculate_period(
        PeriodInput(
            run=chosen,
            payment_date=date(chosen.year, chosen.month, 27),
            employment=Employment(
                ccnl_id="metalmeccanica-cooperative",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
        )
    )


def test_the_hour_is_a_173rd_of_the_month() -> None:
    """One hour away: 2,173.17 / 173 = 12.56."""
    result = _run(AbsenceEvent(date(2026, 3, 10), Decimal(1)))

    assert result.unpaid_absence_deduction == Decimal("12.56")


@pytest.mark.parametrize(
    ("hired", "steps"),
    [(2018, "118.56"), (2016, "148.20"), (2012, "148.20")],
    ids=["four", "five", "seven-bienni-pay-five"],
)
def test_at_most_five_biennial_steps(hired: int, steps: str) -> None:
    """29.64 a step at C3, four after eight years, never more than five."""
    result = _run(hired=date(hired, 1, 1))

    assert sum(amounts(result, "seniority"), Decimal(0)) == Decimal(steps)


def test_the_thirteenth_is_one_month_of_the_global_pay() -> None:
    """2,216.63 from June 2026 and five steps of 29.64: 2,364.83."""
    result = _run(run=PayrollRun.thirteenth(2026, 12), hired=date(2012, 1, 1))

    assert result.period_gross == Decimal("2364.83")


@pytest.mark.parametrize(
    ("track", "level", "months", "gross"),
    [
        (36, "C3", 11, "1847.19"),
        (36, "C3", 12, "1955.85"),
        (36, "C3", 24, "2064.51"),
        (36, "C3", 36, "2173.17"),
        (30, "C3", 9, "1847.19"),
        (30, "C3", 10, "1955.85"),
        (30, "C3", 20, "2064.51"),
        (30, "C3", 30, "2173.17"),
        (24, "D2", 7, "1653.36"),
        (24, "D2", 8, "1750.62"),
        (24, "D2", 16, "1847.87"),
        (24, "D2", 24, "1945.13"),
    ],
)
def test_the_apprentice_share_by_third(
    track: int, level: str, months: int, gross: str
) -> None:
    """85%, 90% and 95% of the minimum in each third, all of it after."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    result = _run(
        level=level,
        hired=date(year, month + 1, 1),
        contract=Apprentice(
            months,
            track=f"professionalizzante_{track}",
            hired_on_unemployment_benefit=False,
        ),
    )

    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("day", "meals", "overnight", "paid"),
    [
        (date(2026, 3, 10), 2, True, "101.34"),
        (date(2026, 3, 10), 1, True, "75.06"),
        (date(2026, 7, 14), 2, True, "103.36"),
        (date(2026, 7, 14), 1, True, "76.52"),
    ],
    ids=["whole-2025", "shares-2025", "whole-2026", "shares-2026"],
)
def test_the_forfait_of_two_days_away(
    day: date, meals: int, overnight: bool, paid: str
) -> None:
    """Two days of the whole forfait, or of one meal and the night."""
    result = _run(
        TravelAllowanceEvent(
            event_date=day,
            days=2,
            outside_municipality=True,
            meals_lodging="none",
            meals=meals,
            overnight=overnight,
        ),
        run=PayrollRun.regular(day.year, day.month),
    )
    items = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert sum(items, Decimal(0)) == Decimal(paid)
