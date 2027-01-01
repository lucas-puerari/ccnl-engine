"""The record of one paid exam day against the annual grant.

sanita-aran ``exam_selection``: 8 paid days a calendar year; a fixed term has
them in proportion to the days of the term in the year.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.leave.study.days.handlers import day_permit
from italian_payroll_engine.leave.study.models import StudyPermitAllowance
from italian_payroll_engine.leave.term.models import TermLeaveDates
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 3, 10)
_KIND = StudyPermitKind.EXAM_SELECTION
_PATH = "work_rules.study_permits.exam_selection"


def _allowance() -> StudyPermitAllowance:
    permits = present(present(load_ccnl("sanita-aran").work_rules).study_permits)
    return present(permits.exam_selection)


def _context(term: FixedTerm | None = None) -> _EventHandlerCtx:
    dates = None if term is None else TermLeaveDates(date(2026, 1, 1), term)
    context: _EventHandlerCtx = Mock(
        spec=_EventHandlerCtx,
        hourly=HourlyTerms(ruleset="sanita-aran", version="v1"),
        fixed_term_leave=dates,
    )
    return context


def _event(before: int | None) -> StudyPermitEvent:
    return StudyPermitEvent(_DAY, _KIND, Decimal(6), days_taken_before=before)


def test_granted_day_is_recorded_with_its_rule_and_counts() -> None:
    """The third day of eight is paid in the monthly pay, with no extra amount."""
    (decision,) = day_permit(_event(2), _allowance(), _context()).decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule == f"sanita-aran:{_PATH}"
    assert decision.rule_version == "v1"
    assert decision.source == _allowance().provenance.location
    assert decision.inputs == {
        "days_taken_before": Decimal(2),
        "days_granted": Decimal(8),
        "hours": Decimal(6),
    }


def test_fixed_term_grant_is_recorded_under_the_term_rule() -> None:
    """Six months of 2026 are 181 of 365 days: 8 x 181 / 365, about 3.97."""
    context = _context(FixedTerm(planned_months=6))
    (decision,) = day_permit(_event(0), _allowance(), context).decisions
    term = present(_allowance().fixed_term_bank)
    assert term.provenance.location != _allowance().provenance.location
    assert decision.rule == f"sanita-aran:{_PATH}.fixed_term_bank"
    assert decision.source == term.provenance.location


def test_unknown_earlier_days_block_the_run_as_a_missing_fact() -> None:
    """Without the days already taken the grant cannot be checked."""
    (issue,) = day_permit(_event(None), _allowance(), _context()).issues
    assert issue.code == "exam_day_use_unknown"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.capability == "leave"
    assert issue.cause is IssueCause.FACT
    assert issue.fact == "days_taken_before"


def test_ninth_day_of_eight_is_rejected_on_the_counter() -> None:
    """The error names the day asked, the grant and the counter to correct."""
    with pytest.raises(InvalidInputError) as caught:
        day_permit(_event(8), _allowance(), _context())
    assert "day 9 exceeds the paid grant of 8" in str(caught.value)
    assert caught.value.field == "StudyPermitEvent.days_taken_before"
    assert caught.value.feature == "leave"


def test_allowance_without_a_day_grant_is_rejected_on_the_kind() -> None:
    """An hourly bank cannot be used by the day."""
    hourly = StudyPermitAllowance(
        hours=Decimal(150),
        years=1,
        part_time_proportional=False,
        provenance=_allowance().provenance,
    )
    with pytest.raises(InvalidInputError) as caught:
        day_permit(_event(0), hourly, _context())
    assert caught.value.field == "StudyPermitEvent.kind"
    assert caught.value.feature == "leave"
