"""Unit tests for the employment level-entry date validator."""

from datetime import date

import pytest

from italian_payroll_engine.employment.level_start.validators import check_level_start
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError


def test_level_start_accepts_last_day_of_run_month() -> None:
    """The last day of the competence month is still in that month."""
    check_level_start(date(2024, 2, 29), EmploymentPeriod(date(2024, 2, 1)), (2024, 2))


@pytest.mark.parametrize(
    ("started_on", "message"),
    [
        (date(2024, 1, 31), "precedes employment start"),
        (date(2024, 3, 1), "is after the run month"),
    ],
)
def test_level_start_rejects_dates_outside_employment_and_run_month(
    started_on: date, message: str
) -> None:
    """Both date errors identify the rejected field and owning feature."""
    with pytest.raises(InvalidInputError, match=message) as error:
        check_level_start(started_on, EmploymentPeriod(date(2024, 2, 1)), (2024, 2))

    assert error.value.field == "Employment.level_started_on"
    assert error.value.feature == "employment_facts"
