"""A probation the employer ends pays the calendar month, not its weekdays."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)


@pytest.mark.parametrize(
    ("started", "ended", "cause", "due"),
    [
        # The month is paid to its end: the whole salary.
        ((3, 1), (3, 10), TerminationCause.DISMISSAL, "2742.34"),
        # Hired on the 2nd: 29 thirtieths, to the end of the month.
        ((3, 2), (3, 10), TerminationCause.DISMISSAL, "2650.93"),
        # The worker who resigns is paid to the day of the exit.
        ((3, 1), (3, 10), TerminationCause.RESIGNATION, "914.11"),
    ],
)
def test_the_pay_of_the_month_of_the_exit(
    started: tuple[int, int], ended: tuple[int, int], cause: TerminationCause, due: str
) -> None:
    """ABI art. 41 c. 4: pay to the end of the month if the employer ends it."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(
            date(2026, *started),
            date(2026, *ended),
            cause,
            probation_until=date(2026, 5, 31),
        ),
    )
    assert amounts(result, "base_salary") == [Decimal(due)]
