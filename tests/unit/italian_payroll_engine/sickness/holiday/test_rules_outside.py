"""No question about the section when the absence holds no covered holiday."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.sickness.holiday.rules import legacy_section_issue
from italian_payroll_engine.types import present


@pytest.mark.parametrize(
    ("first", "last", "asked"),
    [
        (date(2026, 3, 9), date(2026, 3, 13), False),
        (date(2026, 5, 1), date(2026, 5, 1), True),
    ],
    ids=["no_holiday", "first_of_may"],
)
def test_the_section_is_asked_only_over_a_holiday(
    first: date, last: date, asked: bool
) -> None:
    """Logistica: the top-up belongs to one section of the employers."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    clause = present(present(ccnl.work_rules).sickness_rules)

    issue = legacy_section_issue(
        clause.holiday, load_national_holidays(), first, last, None, "sickness"
    )

    assert (issue is not None) is asked
    if issue is not None:
        assert issue.cause is IssueCause.FACT


def test_a_local_patron_holiday_can_require_the_legacy_section_fact() -> None:
    """The known local date counts even when the employer's section is unknown."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    clause = present(present(ccnl.work_rules).sickness_rules)
    target = present(clause.holiday).model_copy(update={"includes_patron_saint": True})
    employer = EmployerProfile(headcount=Headcount(1), patron_saint_day="03-19")
    patron = date(2026, 3, 19)

    issue = legacy_section_issue(
        target, load_national_holidays(), patron, patron, employer, "sickness"
    )

    assert issue is not None
    assert issue.fact == "legacy_section_applicable"
