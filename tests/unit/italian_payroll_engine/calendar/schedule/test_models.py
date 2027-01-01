"""What a payroll schedule refuses to hold."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.calendar.schedule.models import (
    PayrollRunCount,
    PayrollSchedule,
)
from italian_payroll_engine.run.models import PayrollRun

if TYPE_CHECKING:
    from collections.abc import Callable

_MARCH = PayrollRun.regular(2026, 3)


@pytest.mark.parametrize(
    ("build", "error", "message"),
    [
        (
            lambda: PayrollRunCount("12"),  # type: ignore[arg-type]
            TypeError,
            "run count must be an int; got str",
        ),
        (lambda: PayrollRunCount(0), ValueError, "run count must be >= 1; got 0"),
        (
            lambda: PayrollSchedule(2026, (_MARCH, _MARCH)),
            ValueError,
            f"duplicate run_id '{_MARCH.run_id}' in PayrollSchedule",
        ),
        (
            lambda: PayrollSchedule(2027, (_MARCH,)),
            ValueError,
            f"run {_MARCH.run_id} belongs to year 2026 but schedule is for year 2027",
        ),
    ],
)
def test_a_count_or_schedule_that_cannot_be_is_refused(
    build: Callable[[], object], error: type[Exception], message: str
) -> None:
    """The message says what is wrong."""
    with pytest.raises(error) as refused:
        build()

    assert str(refused.value) == message


def test_one_run_is_a_valid_count() -> None:
    """The smallest number of payslips."""
    assert PayrollRunCount(1).value == 1
