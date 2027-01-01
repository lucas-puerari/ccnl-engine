"""The whole record a notice decision or issue leaves, every key and word."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.employment.period.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_HIRED = date(2016, 1, 1)
_LAST = date(2026, 3, 10)
_WORKER = Leaver("metalmeccanico-federmeccanica", "C3", _HIRED, WorkerCategory.OPERAIO)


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
