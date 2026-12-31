"""Direct checks of annual paid days and the calendar-year counter."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.leave.study.days.handlers import day_permit
from italian_payroll_engine.leave.study.validators import day_permit_errors
from italian_payroll_engine.leave.term.models import TermLeaveDates
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 3, 10)
_KIND = StudyPermitKind.EXAM_SELECTION


def _exam(day: date, before: int) -> StudyPermitEvent:
    return StudyPermitEvent(day, _KIND, Decimal(6), days_taken_before=before)


def test_day_counter_must_not_be_supplied_in_hours() -> None:
    """The input distinguishes hours of attendance from previous permit days."""
    with pytest.raises(InvalidInputError, match="days_taken_before"):
        StudyPermitEvent(_DAY, _KIND, Decimal(6), days_taken_before=-1)
    with pytest.raises(InvalidInputError, match="days, not hours"):
        StudyPermitEvent(_DAY, _KIND, Decimal(6), Decimal(1), days_taken_before=0)
    with pytest.raises(InvalidInputError, match="only to exam and selection"):
        StudyPermitEvent(
            _DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(6), days_taken_before=0
        )


def test_ordered_days_cannot_repeat_or_forget_earlier_usage() -> None:
    """Distinct calendar years have different banks and hourly events are ignored."""
    earlier = _exam(date(2026, 3, 2), 5)
    hourly = StudyPermitEvent(_DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(4))
    assert (
        day_permit_errors([hourly, earlier, _exam(_DAY, 6), _exam(date(2027, 1, 2), 0)])
        == []
    )
    assert len(day_permit_errors([earlier, _exam(_DAY, 5)])) == 1
    assert len(day_permit_errors([earlier, _exam(earlier.event_date, 6)])) == 1


@pytest.mark.parametrize(
    ("week", "divisor", "fixed", "cap"),
    [(5, 5, False, 8), (4, None, False, 8), (4, 5, False, 7), (5, 5, True, 4)],
)
def test_annual_grant_is_checked_before_monthly_pay(
    week: int, divisor: int | None, fixed: bool, cap: int
) -> None:
    """Only a configured schedule or term reduces the annual day grant."""
    permits = present(present(load_ccnl("sanita-aran").work_rules).study_permits)
    allowance = present(permits.exam_selection).model_copy(
        update={"four_day_week_divisor": divisor}
    )
    context: _EventHandlerCtx = Mock(
        spec=_EventHandlerCtx,
        hourly=HourlyTerms(full_time_week_days=week),
        fixed_term_leave=TermLeaveDates(date(2026, 1, 1), FixedTerm(planned_months=6))
        if fixed
        else None,
    )
    result = day_permit(_exam(_DAY, cap - 1), allowance, context)
    (decision,) = result.decisions
    assert decision.inputs["days_granted"] == cap
    assert decision.amount == 0
    assert not result.items
    missing = day_permit(StudyPermitEvent(_DAY, _KIND, Decimal(6)), allowance, context)
    (issue,) = missing.issues
    assert issue.blocks
    assert issue.fact == "days_taken_before"
    with pytest.raises(InvalidInputError, match="exceeds the paid grant"):
        day_permit(_exam(_DAY, cap), allowance, context)
    with pytest.raises(InvalidInputError, match="no annual day grant"):
        day_permit(_exam(_DAY, 0), present(permits.right_to_study), context)
