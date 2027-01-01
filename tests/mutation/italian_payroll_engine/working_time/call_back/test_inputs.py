"""What a call back to work accepts."""

from __future__ import annotations

from datetime import date
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.working_time.call_back.inputs import CallBackEvent
from tests.mutation.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(CallBackEvent, "2026-03-02"),  # type: ignore[arg-type]
            (
                "CallBackEvent.event_date must be a date (not a datetime); got "
                "'2026-03-02'"
            ),
            "CallBackEvent.event_date",
        ),
        (
            partial(CallBackEvent, date(2026, 3, 2), at_night="yes"),  # type: ignore[arg-type]
            "CallBackEvent.at_night must be a bool; got 'yes'",
            "CallBackEvent.at_night",
        ),
    ],
)
def test_a_field_of_another_type_is_refused(
    build: Callable[[], object], message: str, field: str
) -> None:
    """The error names the field and its type."""
    assert_refused(build, message, field, "overtime")
