"""Issues for facts needed to place a worker in a hire cohort."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.agreement.cohort.issue.rules import leave_issue, unplaced
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus


@pytest.mark.parametrize(
    ("ccnl_id", "capability"),
    [
        ("commercio-confcommercio", "seniority"),
        ("lavanderie-industriali-assosistema", "base_salary"),
        ("igiene-ambientale-utilitalia", "tfr"),
    ],
)
def test_missing_hire_date_identifies_the_affected_capability(
    ccnl_id: str, capability: str
) -> None:
    """The hire date affects the apprentice's salary, the seniority or the TFR."""
    ccnl = load_ccnl(ccnl_id)
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[-1].model_copy(
        update={"hired_until": date(2000, 1, 1)}
    )
    issue = unplaced(cohort, None)
    assert issue.capability == capability
    assert issue.fact == "seniority"
    assert issue.status == CalculationStatus.INCOMPLETE
    assert issue.code == "hire_cohort_unknown"
    assert issue.message == (
        "the CCNL keeps its own rules for the workers hired by "
        "2000-01-01 and the hire date is not "
        "stated: the run applies the rules of the CCNL; "
        "state Employment.employment_period"
    )


def test_leave_issue_identifies_missing_roles() -> None:
    """Unknown roles leave the cohort's leave entitlement incomplete."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[0].model_copy(
        update={
            "hired_until": date(2000, 1, 1),
            "annual_leave_days": 26,
            "annual_leave_role": "legacy_leave",
        }
    )
    issue = leave_issue(cohort)
    assert issue.code == "hire_cohort_leave_unknown"
    assert issue.capability == "leave"
    assert issue.status == CalculationStatus.INCOMPLETE
    assert issue.fact == "roles"
    assert issue.message == (
        "the CCNL keeps 26 days of ferie for the workers hired by 2000-01-01 "
        "who already had them, and the roles are not stated: the run credits "
        "the days of the CCNL; state Employment.roles (legacy_leave for "
        "a worker who had them, an empty set for none)"
    )


def test_known_hire_date_identifies_missing_work_province() -> None:
    """With a hire date, the missing placement fact is the work province."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert ccnl.work_rules is not None
    cohort = ccnl.work_rules.hire_cohorts[1].model_copy(
        update={"hired_until": date(2000, 1, 1)}
    )
    issue = unplaced(cohort, date(1990, 1, 1))
    assert issue.fact == "work_province"
    assert issue.capability == "sickness"
    assert issue.message == (
        "the CCNL keeps its own rules for the workers hired by "
        "2000-01-01 and the province of work is not "
        "stated: the run applies the rules of the CCNL; state PeriodFacts.work_province"
    )
