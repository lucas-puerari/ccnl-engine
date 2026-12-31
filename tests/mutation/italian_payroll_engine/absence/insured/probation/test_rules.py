"""The injury in the probation: who the condition reaches, and what is asked."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.integration.rules import worker_rules
from italian_payroll_engine.absence.insured.injury.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.probation.rules import (
    insurer_issues,
    probation_issues,
    probation_rules,
)
from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.services import bundled_repository

_HIRED = date(2026, 3, 1)
_UNTIL = date(2026, 4, 30)


def _rules(condition: str | None = "apprentices") -> InjuryRules:
    work = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    return work.insured_absence.injury.model_copy(
        update={
            "seniority_bands": (),
            "integration_bands": (InjuryIntegrationBand(day_from=1, rate=Decimal(1)),),
            "integration_rate": Decimal(1),
            "hourly_integration": object(),
            "after_probation": condition,
            "extra_months_withheld": True,
        }
    )


def _terms(*, apprentice: bool = True, until: date | None = _UNTIL) -> InsuredTerms:
    return InsuredTerms(
        employed=None,
        pay=None,
        rates=bundled_repository().load_insured_absence_rates(),
        rules=None,
        hourly_divisor=Decimal(173),
        weekly_hours=Decimal(40),
        permanent=not apprentice,
        rule="r",
        rule_version="1",
        apprentice=apprentice,
        period=EmploymentPeriod(_HIRED, probation_until=until),
    )


def test_the_last_day_of_the_probation_leaves_the_law_alone() -> None:
    """Every pay of the CCNL goes, the advance too; the holiday stays."""
    rules = _rules()
    left = probation_rules(rules, _terms(), _UNTIL)

    assert left.carenza_rate is None
    assert left.integration_rate is None
    assert left.integration_bands == ()
    assert left.hourly_integration is None
    assert left.holiday == rules.holiday
    assert rules.advanced
    assert not left.advanced
    assert rules.extra_months_withheld
    assert not left.extra_months_withheld


@pytest.mark.parametrize("apprentice", [True, False])
def test_a_condition_on_everyone_reaches_every_contract(*, apprentice: bool) -> None:
    """Whatever the contract: INAIL pays the worker itself."""
    rules = _rules("everyone")
    terms = _terms(apprentice=apprentice)
    left = probation_rules(rules, terms, _UNTIL)

    assert (left.carenza_rate, left.integration_bands) == (None, ())
    assert not left.advanced
    unstated = replace(terms, period=EmploymentPeriod(_HIRED))
    assert len(probation_issues(rules, unstated, _UNTIL)) == 1


@pytest.mark.parametrize(
    ("condition", "terms", "day"),
    [
        pytest.param("apprentices", _terms(), date(2026, 5, 1), id="past-it"),
        pytest.param("apprentices", _terms(until=None), _UNTIL, id="not-stated"),
        pytest.param(
            "apprentices", _terms(apprentice=False), _UNTIL, id="not-an-apprentice"
        ),
        pytest.param(None, _terms(), _UNTIL, id="no-condition"),
        pytest.param("everyone", _terms(), date(2026, 5, 1), id="everyone-past-it"),
    ],
)
def test_the_others_keep_the_ccnl(
    condition: str | None, terms: InsuredTerms, day: date
) -> None:
    """The rules come back as they are."""
    rules = _rules(condition)
    assert probation_rules(rules, terms, day) is rules


def test_the_end_of_the_probation_is_asked_within_six_months() -> None:
    """Hired on 1 March: 31 August is the last day of the longest probation."""
    (issue,) = probation_issues(_rules(), _terms(until=None), date(2026, 8, 31))

    assert issue.code == "injury_probation_unknown"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "probation_until"
    assert issue.capability == "workplace_injury"
    assert "EmploymentPeriod.probation_until" in issue.message


def test_without_the_hire_the_end_is_asked_at_any_day() -> None:
    """Nothing says the six months are over."""
    terms = replace(_terms(until=None), period=None)
    assert len(probation_issues(_rules(), terms, date(2030, 1, 1))) == 1


@pytest.mark.parametrize(
    ("rules", "terms", "day"),
    [
        pytest.param(_rules(), _terms(until=None), date(2026, 9, 1), id="six-months"),
        pytest.param(_rules(), _terms(), _UNTIL, id="stated"),
        pytest.param(
            _rules(), _terms(apprentice=False, until=None), _UNTIL, id="qualified"
        ),
        pytest.param(_rules(None), _terms(until=None), _UNTIL, id="no-condition"),
        pytest.param(None, _terms(until=None), _UNTIL, id="no-rules"),
    ],
)
def test_nothing_is_asked_otherwise(
    rules: InjuryRules | None, terms: InsuredTerms, day: date
) -> None:
    """The answer would change nothing."""
    assert probation_issues(rules, terms, day) == ()


@pytest.mark.parametrize(
    ("permanent", "apprentice", "left_out", "paid"),
    [
        (True, False, True, True),
        (False, True, True, True),
        (False, False, True, False),
        (False, False, False, True),
    ],
    ids=["permanent", "apprentice", "fixed-term", "clause-for-all"],
)
def test_a_clause_can_leave_the_fixed_term_out(
    *, permanent: bool, apprentice: bool, left_out: bool, paid: bool
) -> None:
    """The law alone, and no question on a probation that changes nothing."""
    rules = _rules("everyone").model_copy(update={"not_fixed_term": left_out})
    injury_on = date(2026, 3, 10)
    terms = replace(
        _terms(apprentice=apprentice, until=date(2026, 3, 5)), permanent=permanent
    )
    assert bool(worker_rules(rules, terms, injury_on).integration_bands) is paid
    unknown = replace(terms, period=EmploymentPeriod(_HIRED))
    assert bool(probation_issues(rules, unknown, injury_on)) is paid


def test_the_indemnity_inail_pays_itself() -> None:
    """The CCNL advances it, and not to this worker: 607.11 off the payslip."""
    clause = _rules()
    left = clause.model_copy(update={"advanced": False})

    (issue,) = insurer_issues(clause, left, Decimal("607.11"))

    assert (issue.code, issue.capability) == (
        "injury_indemnity_paid_by_inail",
        "workplace_injury",
    )
    assert issue.message == (
        "INAIL owes the worker 607.11 for the days of this run and pays it itself: "
        "the CCNL treatment, the advance of the employer included, does not reach "
        "a worker in the probation or hired for a term that it leaves out, so the "
        "payslip does not hold it"
    )
    assert issue.status is CalculationStatus.FINAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False


def test_the_indemnity_that_needs_no_notice() -> None:
    """No clause or rules, nothing owed, advanced, or advanced to no one."""
    clause = _rules()
    left = clause.model_copy(update={"advanced": False})
    some = Decimal(1)

    assert insurer_issues(None, left, some) == ()
    assert insurer_issues(clause, None, some) == ()
    assert insurer_issues(clause, left, Decimal(0)) == ()
    assert insurer_issues(clause, clause, some) == ()
    assert insurer_issues(left, left, some) == ()
