"""The act that ends the employment and who owes the notice."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.termination.notice.inputs import (
    NoticeIndemnityEvent,
    employer_owes,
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


def test_the_early_end_is_a_bool() -> None:
    """``ended_by_employer`` is stated as a bool or left out."""
    with pytest.raises(InvalidInputError) as error:
        NoticeIndemnityEvent(_DAY, ended_by_employer="yes")  # type: ignore[arg-type]

    assert (error.value.field, error.value.feature) == (
        "NoticeIndemnityEvent.ended_by_employer",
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
    assert NoticeIndemnityEvent(
        _DAY, withheld_from_worker=False, ended_by_employer=True
    ).ended_by_employer
    assert NoticeIndemnityEvent(
        _DAY, withheld_from_worker=True, ended_by_employer=False
    ).withheld_from_worker
