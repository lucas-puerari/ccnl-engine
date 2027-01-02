"""The study hours of a fixed-term worker (Sanita): by the months of the term."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.leave.study.handlers import _handle_study_permit
from italian_payroll_engine.leave.study.validators import study_permit_errors
from italian_payroll_engine.leave.term.models import TermLeaveDates
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 3, 10)


def test_the_term_prorates_the_annual_hours() -> None:
    """1 January to 30 June 2026: 150 x 181 / 365 = 74.38 hours, not 150."""
    ctx = Mock(
        spec=_EventHandlerCtx,
        hourly=HourlyTerms(
            ccnl=load_ccnl("sanita-aran"),
            ruleset="sanita-aran",
            full_time_week_days=5,
            roles=frozenset(),
        ),
        leave=None,
        fixed_term_leave=TermLeaveDates(
            date(2026, 1, 1), FixedTerm(term_ends_on=date(2026, 6, 30))
        ),
    )

    def permit(hours: str) -> StudyPermitEvent:
        return StudyPermitEvent(_DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(hours))

    (decision,) = _handle_study_permit(permit("74"), ctx).decisions

    assert decision.inputs["hours_granted"] == Decimal(150) * 181 / 365
    assert decision.rule.endswith(".fixed_term_bank")
    assert decision.rule == (
        "sanita-aran:work_rules.study_permits.right_to_study.fixed_term_bank"
    )
    assert decision.source is not None
    assert decision.source.section == "Art. 62 c. 2"
    with pytest.raises(InvalidInputError) as refused:
        _handle_study_permit(permit("75"), ctx)
    assert refused.value.field == "StudyPermitEvent.hours"

    # At 74.38 hours already taken, none of the prorated bank remains.
    exhausted = StudyPermitEvent(
        _DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(1), Decimal("74.38")
    )
    with pytest.raises(InvalidInputError) as refused:
        _handle_study_permit(exhausted, ctx)
    assert refused.value.field == "StudyPermitEvent.hours"


def test_permits_counted_in_days_are_not_counted_in_hours() -> None:
    """Two exam days, each with the days before it and no hours before."""
    permits = [
        StudyPermitEvent(
            date(2026, 3, day),
            StudyPermitKind.EXAM_SELECTION,
            Decimal(6),
            days_taken_before=day - 10,
        )
        for day in (10, 11)
    ]

    assert study_permit_errors(permits) == ()

    # The permits counted in hours after them are still checked.
    counted = [
        StudyPermitEvent(date(2026, 3, day), StudyPermitKind.EXAM_SELECTION, Decimal(6))
        for day in (12, 13)
    ]
    (error,) = study_permit_errors([*permits, *counted])
    assert error.startswith("StudyPermitEvent of 2026-03-13: earlier exam_selection")
