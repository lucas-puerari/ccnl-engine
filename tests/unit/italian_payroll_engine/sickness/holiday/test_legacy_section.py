"""Conditional legacy-section holiday pay during sickness."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.sickness.holiday.rules import (
    covered_target_holidays,
    legacy_section_issue,
)


@pytest.mark.census("logistica-trasporto-confetra")
def test_injury_holiday_uses_same_employer_condition() -> None:
    """For May 1, the injury target is 100%; without the fact it is absent."""
    contract = load_ccnl("logistica-trasporto-confetra")
    assert contract.work_rules is not None
    insured = contract.work_rules.insured_absence
    assert insured is not None
    assert insured.injury is not None
    target = insured.injury.holiday
    assert target is not None
    assert target.rate == Decimal(1)
    calendar = load_national_holidays()
    for fact in (False, True, None):
        employer = EmployerProfile(
            headcount=Headcount(50), legacy_section_applicable=fact
        )
        covered = covered_target_holidays(target, calendar, 2026, employer)
        assert (date(2026, 5, 1) in covered) is (fact is True)
        issue = legacy_section_issue(
            target,
            calendar,
            date(2026, 5, 1),
            date(2026, 5, 1),
            employer,
            "workplace_injury",
        )
        assert (issue is not None) is (fact is None)
        if issue is not None:
            assert issue.code == "missing_fact"
            assert issue.capability == "workplace_injury"
