"""2013 pp. 64-65, arts. 92-93: six paid exam days and 150 study hours.

At level 4 in April 2026 the full monthly minimum is EUR 1,468.88.
The six eight-hour days give 48 hours; 150 is a three-year ceiling.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("kind", "limit"),
    [
        (StudyPermitKind.EXAM_PREPARATION, 48),
        (StudyPermitKind.RIGHT_TO_STUDY, 150),
    ],
    ids=["exam_preparation", "right_to_study"],
)
def test_paid_study_hours(kind: StudyPermitKind, limit: int) -> None:
    """The last paid hour is in the month; the next exceeds the signed limit."""

    def gross(previous: int) -> Decimal:
        return commercio_run(
            StudyPermitEvent(date(2026, 4, 10), kind, Decimal(1), Decimal(previous)),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            month=4,
        ).period_gross

    assert gross(limit - 1) == Decimal("1468.88")
    with pytest.raises(InvalidInputError, match="the CCNL pays"):
        gross(limit)
