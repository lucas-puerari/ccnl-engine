"""Direct eligibility cutoff boundary cases."""

from datetime import date

from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.maturation.rules import next_january_months


def test_year_cutoff_and_future_service() -> None:
    """December 31 qualifies this year; January 1 qualifies the next."""
    december = SeniorityFact.since(date(2020, 12, 31), SenioritySource.EMPLOYER_RECORDS)
    january = SeniorityFact.since(date(2021, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    assert next_january_months(december, date(2027, 1, 1), 72) == 72
    assert next_january_months(january, date(2027, 1, 1), 72) == 71
    assert next_january_months(january, date(2026, 3, 1), 0) == 0
    future = SeniorityFact.since(date(2028, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    assert next_january_months(future, date(2027, 1, 1), 0) == 0
    assert next_january_months(january, date(2027, 12, 1), 83) == 71
