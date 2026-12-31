"""Confimi Art. 9 (2021 CCNL PDF pp. 70-75) and 2025 renewal Art. 36."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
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


@pytest.mark.census("metalmeccanico-confimi-pmi")
@pytest.mark.parametrize(
    ("level", "duration", "elapsed", "stated_end", "gross"),
    [
        ("3", 36, 0, False, "1598.22"),
        ("3", 36, 11, False, "1598.22"),
        ("3", 36, 12, False, "1775.80"),
        ("3", 36, 23, False, "1775.80"),
        ("3", 36, 24, False, "1969.25"),
        ("3", 36, 35, False, "1969.25"),
        ("3", 36, 36, False, "1969.25"),
        ("3", 24, 0, True, "1598.22"),
        ("3", 24, 8, True, "1775.80"),
        ("3", 24, 16, True, "1969.25"),
        ("3", 24, 23, True, "1969.25"),
        ("3", 24, 24, True, "1969.25"),
        ("4", 36, 0, False, "1775.80"),
        ("4", 36, 12, False, "1969.25"),
        ("4", 36, 24, False, "2055.25"),
        ("8", 30, 0, False, "2361.06"),
        ("8", 30, 10, False, "2533.62"),
        ("8", 30, 20, False, "2755.71"),
        ("8", 30, 29, False, "2755.71"),
        ("8", 30, 30, False, "2815.10"),
        ("9", 30, 0, False, "2533.62"),
        ("9", 30, 10, False, "2815.10"),
        ("9", 30, 20, False, "3123.05"),
    ],
)
def test_the_three_pay_periods_and_qualification(
    level: str, duration: int, elapsed: int, stated_end: bool, gross: str
) -> None:
    """Use each signed duration, without crediting training toward increments."""
    hire_year, hire_month = divmod(2026 * 12 + 2 - elapsed, 12)
    hire = date(hire_year, hire_month + 1, 1)
    end_year, end_month = divmod(hire_year * 12 + hire_month + duration, 12)
    qualification = date(end_year, end_month + 1, 1)
    seniority = SeniorityFact(
        months=0,
        as_of=qualification if elapsed >= duration else date(2026, 3, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
        apprenticeship_months=duration if elapsed >= duration else 0,
    )
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-confimi-pmi",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Apprentice(
                    elapsed,
                    programme_months=duration,
                    training_ends_on=qualification - timedelta(days=1)
                    if stated_end
                    else None,
                    hired_on_unemployment_benefit=False,
                ),
                employment_period=EmploymentPeriod(hire),
                seniority=seniority,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal(gross)


@pytest.mark.census("metalmeccanico-confimi-pmi")
def test_fifteen_days_of_notice_begin_after_training() -> None:
    """The dismissal owes the 15 calendar days from the end of training."""
    hired = date(2023, 4, 1)
    ended = date(2026, 3, 31)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=ended,
            employment=Employment(
                ccnl_id="metalmeccanico-confimi-pmi",
                level_code="3",
                category=WorkerCategory.OPERAIO,
                contract_type=Apprentice(35, training_ends_on=ended),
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
