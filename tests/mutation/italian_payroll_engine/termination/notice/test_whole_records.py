"""The whole record a notice decision or issue leaves, every key and word."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.handlers import _cause, _not_owed
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_HIRED = date(2016, 1, 1)
_LAST = date(2026, 3, 10)
_WORKER = Leaver("metalmeccanico-federmeccanica", "C3", _HIRED, WorkerCategory.OPERAIO)


def _terms(**facts: object) -> NoticeTerms:
    """Return the terms the two functions read.

    Returns:
        A typed stub of a worker of level C3 with the stated facts.
    """
    return cast("NoticeTerms", SimpleNamespace(rules=None, **({"level": "C3"} | facts)))


def _issue(code: str, message: str, fact: str | None) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        message=message,
        status=CalculationStatus.INCOMPLETE,
        capability="termination_notice",
        fact=fact,
        cause=IssueCause.RULE,
    )


def test_a_dismissal_records_the_facts_and_the_dates() -> None:
    """Dismissed on 10 March 2026: 11 March to 25 May, 76 days, 2.5 months."""
    due = decision(terminate(_WORKER, _LAST), "notice_indemnity_due")
    facts = {
        "cause": "dismissal",
        "just_cause": "false",
        "received_on": "2026-03-10",
        "ended_on": "2026-03-10",
        "months_of_service": "122",
        "notice_first_day": "2026-03-11",
        "notice_last_day": "2026-05-25",
        "notice_days": "76",
        "unworked_days": "76",
        "indemnity_months": Decimal("2.5"),
    }
    assert {k: due.inputs.get(k) for k in facts} == facts
    assert "protected_period" not in due.inputs


def test_a_protected_resignation_records_the_period() -> None:
    """D.Lgs. 151/2001 art. 55: the parent has the indemnity of a dismissal."""
    result = terminate(
        _WORKER,
        _LAST,
        TerminationCause.RESIGNATION,
        naspi_case=NaspiCase.PROTECTED_MATERNITY,
    )
    due = decision(result, "notice_indemnity_due")
    facts = {
        "cause": "resignation",
        "just_cause": "none",
        "received_on": "2026-03-10",
        "ended_on": "2026-03-10",
        "protected_period": "true",
    }
    assert {k: due.inputs.get(k) for k in facts} == facts


def test_an_unstated_cause_names_the_fact() -> None:
    """Nobody owes a notice before the cause is known."""
    effect = _cause(_terms(ended_by=None))
    assert not isinstance(effect, tuple)
    assert effect.issues == [
        _issue(
            "notice_cause_unknown",
            "who owes the notice depends on how the employment ends "
            "(EmploymentPeriod.ended_by), which is not stated",
            "ended_by",
        )
    ]


@pytest.mark.parametrize("cause", ["dismissal", "resignation"])
def test_an_unstated_just_cause_names_the_fact(cause: str) -> None:
    """Art. 2119 c.c.: with a just cause there is no notice to give."""
    effect = _cause(
        _terms(
            ended_by=TerminationCause(cause), just_cause=None, protected_parent=False
        )
    )
    assert not isinstance(effect, tuple)
    assert effect.issues == [
        _issue(
            "notice_just_cause_unknown",
            f"a {cause} owes the notice according to its just cause "
            "(EmploymentPeriod.just_cause), which is not stated",
            "just_cause",
        )
    ]


def test_a_resignation_without_a_band_says_so() -> None:
    """The CCNL has a notice, none of it for who resigns from the level."""
    effect = _not_owed(TerminationCause.RESIGNATION, _terms(), {}, None)
    assert effect.issues == [
        _issue(
            "notice_band_missing",
            "the CCNL notice has no resignation band for level C3: "
            "whether the worker owes an indemnity is not computed",
            None,
        )
    ]
    assert effect.decisions == []
