"""Art. 8 (PDF pp. 30-35) and the Lapidei pay table (PDF p. 96)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.apprenticeship.completion.rules import training_end
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
@pytest.mark.parametrize(
    ("level", "months", "below", "benefit_hire", "expected"),
    [
        ("6", 0, 2, False, "1631.22"),
        ("6", 5, 2, False, "1631.22"),
        ("6", 6, 2, False, "1866.67"),
        ("6", 12, 2, False, "1866.67"),
        ("6", 17, 2, False, "1866.67"),
        ("6", 18, 2, True, "1935.76"),
        ("5", 0, 1, False, "1935.76"),
        ("5", 11, 2, False, "1823.74"),
        ("5", 12, 2, False, "1935.76"),
        ("5", 23, 2, False, "1935.76"),
        ("5", 24, 2, False, "1961.57"),
        ("5", 35, 2, False, "1961.57"),
        ("5", 36, 2, False, "1961.57"),
        ("5", 36, 2, True, "2034.17"),
    ],
)
def test_pay_by_training_month(
    level: str, months: int, below: int, benefit_hire: bool, expected: str
) -> None:
    """Apply the minima, the 0.908/0.9416 ceiling and qualification increments."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    hired = date(year, month + 1, 1)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="materiali-costruzione-lapidei-confapi",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Apprentice(
                    months_elapsed=months,
                    levels_below=below,
                    suspension_days=(),
                    hired_on_unemployment_benefit=benefit_hire,
                ),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal(expected)


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
@pytest.mark.parametrize(
    ("suspensions", "stated_end", "expected"),
    [
        pytest.param((45,), None, date(2027, 3, 31), id="at-threshold"),
        pytest.param((45, 46), None, date(2027, 5, 16), id="over-threshold"),
        pytest.param((), date(2027, 1, 31), date(2027, 1, 31), id="shorter-term"),
    ],
)
def test_training_end_includes_full_qualifying_suspension_or_stated_end(
    suspensions: tuple[int, ...], stated_end: date | None, expected: date
) -> None:
    """Only a suspension strictly over 45 days extends training in full."""
    ccnl = load_ccnl("materiali-costruzione-lapidei-confapi")
    apprentice = Apprentice(
        months_elapsed=18, suspension_days=suspensions, training_ends_on=stated_end
    )
    assert training_end(
        ccnl, ccnl.level_by_code("6"), apprentice, date(2025, 10, 1)
    ) == (expected)


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_fifteen_days_of_notice_begin_after_training() -> None:
    """The dismissal owes the 15 calendar days from the end of training."""
    hired = date(2024, 10, 1)
    ended = date(2026, 3, 31)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=ended,
            employment=Employment(
                ccnl_id="materiali-costruzione-lapidei-confapi",
                level_code="6",
                category=WorkerCategory.OPERAIO,
                contract_type=Apprentice(17, levels_below=2, training_ends_on=ended),
                employment_period=EmploymentPeriod(
                    hired, ended, TerminationCause.DISMISSAL, False
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=(NoticeIndemnityEvent(date(2026, 3, 16)),)),
        )
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-04-01"
    assert due.inputs["notice_last_day"] == "2026-04-15"
    assert due.inputs["unworked_days"] == "15"
