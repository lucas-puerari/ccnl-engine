"""The act that ends the employment and who owes the notice."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.termination.notice.inputs import (
    NoticeIndemnityEvent,
    employer_owes,
    single_notice,
)

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("cause", "just", "owes"),
    [
        ("dismissal", False, True),
        ("dismissal", True, False),
        ("dismissal", None, False),
        ("resignation", False, False),
        ("resignation", True, True),
        ("death", None, True),
        ("mutual_agreement", None, False),
    ],
)
def test_who_owes_the_notice(cause: str, just: bool | None, owes: bool) -> None:
    """Artt. 2118-2119 c.c."""
    assert employer_owes(TerminationCause(cause), just) is owes


def test_the_act_is_dated() -> None:
    """The day of the act dates the event; it is a date."""
    assert NoticeIndemnityEvent(_DAY).event_date == _DAY
    with pytest.raises(InvalidInputError) as error:
        NoticeIndemnityEvent("2026-03-10")  # type: ignore[arg-type]

    assert (error.value.field, error.value.feature) == (
        "NoticeIndemnityEvent.received_on",
        "termination_notice",
    )


@pytest.mark.parametrize(
    ("keyword", "value"),
    [
        ("ended_by_employer", "yes"),
        ("protected_resignation_certified", "yes"),
        ("withheld_from_worker", "yes"),
        ("maternity_leave_ended_on", "2026-03-01"),
        ("conventional_seniority_months", -1),
        ("hours_worked_last_year", Decimal("-0.1")),
        ("hours_worked_last_year", "1"),
        ("retirement_conditions_met", "yes"),
        ("ownership_changed_on", "2026-03-01"),
        ("ownership_changed_on", date(2026, 3, 11)),
    ],
)
def test_invalid_event_fields_report_field_and_feature(
    keyword: str, value: object
) -> None:
    """Invalid facts identify the field and the notice feature."""
    with pytest.raises(InvalidInputError) as error:
        NoticeIndemnityEvent(_DAY, **{keyword: value})  # type: ignore[arg-type]

    assert (error.value.field, error.value.feature) == (
        f"NoticeIndemnityEvent.{keyword}",
        "termination_notice",
    )


def test_zero_hours_are_valid() -> None:
    """The documented lower bound on worked hours is inclusive."""
    event = NoticeIndemnityEvent(_DAY, hours_worked_last_year=Decimal(0))
    assert event.hours_worked_last_year == Decimal(0)


def test_multiple_notices_report_field_and_feature() -> None:
    """A termination has only one notice, even when the acts are identical."""
    event = NoticeIndemnityEvent(_DAY)
    with pytest.raises(InvalidInputError) as error:
        single_notice((event, event))
    assert (error.value.field, error.value.feature) == (
        "PeriodFacts.events",
        "termination_notice",
    )


def test_a_notice_the_employer_ended_leaves_no_debt_to_withhold() -> None:
    """The two statements exclude each other when both are true."""
    with pytest.raises(InvalidInputError, match="owes no indemnity") as error:
        NoticeIndemnityEvent(_DAY, withheld_from_worker=True, ended_by_employer=True)

    assert (error.value.field, error.value.feature) == (
        "NoticeIndemnityEvent.withheld_from_worker",
        "termination_notice",
    )
    assert "NoticeIndemnityEvent: a worker whose notice the employer ended " in str(
        error.value
    )
    assert NoticeIndemnityEvent(
        _DAY, withheld_from_worker=False, ended_by_employer=True
    ).ended_by_employer
    assert NoticeIndemnityEvent(
        _DAY, withheld_from_worker=True, ended_by_employer=False
    ).withheld_from_worker
