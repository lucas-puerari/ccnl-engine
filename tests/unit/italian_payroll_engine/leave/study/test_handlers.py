"""Study permit dispatch and the details of invalid requests."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.leave.study.handlers import _handle_study_permit
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 3, 10)


def _context(agreement: str) -> _EventHandlerCtx:
    return Mock(
        spec=_EventHandlerCtx,
        hourly=HourlyTerms(
            ccnl=load_ccnl(agreement),
            full_time_week_days=5,
            roles=frozenset({"sales_rep"}),
        ),
        leave=None,
        fixed_term_leave=None,
    )


def test_exam_selection_uses_the_annual_day_allowance() -> None:
    """The eight-day bank permits day eight and records the event's hours."""
    event = StudyPermitEvent(
        _DAY, StudyPermitKind.EXAM_SELECTION, Decimal(6), days_taken_before=7
    )
    effect = _handle_study_permit(event, _context("sanita-aran"))
    (decision,) = effect.decisions
    assert decision.inputs == {
        "days_taken_before": Decimal(7),
        "days_granted": Decimal(8),
        "hours": Decimal(6),
    }
    assert decision.amount == 0


def test_university_exam_at_the_eight_hour_limit_is_paid_in_monthly_pay() -> None:
    """Tessile SMI, Annex B art. 7: one paid day per exam, with no extra pay."""
    event = StudyPermitEvent(_DAY, StudyPermitKind.UNIVERSITY_EXAM, Decimal(8))
    (decision,) = _handle_study_permit(event, _context("tessile-smi")).decisions

    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == Decimal(0)
    assert decision.inputs == {
        "kind": "university_exam",
        "hours": Decimal(8),
        "hours_taken_before": Decimal(0),
        "hours_granted": Decimal(8),
        "years": Decimal(1),
    }
    assert decision.source is not None
    assert decision.source.section == "Allegato B, art. 7"


def test_missing_required_role_reports_the_kind() -> None:
    """A permit subject to approval identifies the required role and field."""
    event = StudyPermitEvent(_DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(1))
    with pytest.raises(InvalidInputError) as caught:
        _handle_study_permit(event, _context("funzioni-locali-aran"))
    assert str(caught.value) == (
        "StudyPermitEvent: right_to_study requires "
        "the standard_study_permit_approved role"
    )
    assert caught.value.field == "StudyPermitEvent.kind"
    assert caught.value.feature == "leave"


def test_per_exam_permit_rejects_prior_annual_hours() -> None:
    """A per-exam grant has no annual hours counter to carry forward."""
    event = StudyPermitEvent(
        _DAY, StudyPermitKind.UNIVERSITY_EXAM, Decimal(1), Decimal(1)
    )
    with pytest.raises(InvalidInputError) as caught:
        _handle_study_permit(event, _context("tessile-smi"))
    assert str(caught.value) == (
        "per-exam permits do not take a prior annual hours total"
    )
    assert caught.value.field == "StudyPermitEvent.hours_taken_before"
    assert caught.value.feature == "leave"
