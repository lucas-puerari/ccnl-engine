"""Commercio art. 95: the study permits of a part-time worker.

2026 text, PDF pp. 96 and 191: arts. 169 and 174 give 40 hours a year to
prepare the exams and 150 hours in three years for the right to study; art. 95
sizes them for a part-time worker as art. 88 does.  At 20 of 40 hours:
40 * 20 / 40 = 20 and 150 * 20 / 40 = 75.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("commercio-confcommercio")


@pytest.mark.parametrize(
    ("kind", "hours"),
    [
        (StudyPermitKind.EXAM_PREPARATION, 20),
        (StudyPermitKind.RIGHT_TO_STUDY, 75),
    ],
)
def test_the_hours_are_in_proportion(kind: StudyPermitKind, hours: int) -> None:
    """The last hour keeps the month whole, the one after it is refused."""

    def gross(*events: StudyPermitEvent) -> Decimal:
        return commercio_run(
            *events,
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ).period_gross

    def taken(before: int) -> StudyPermitEvent:
        return StudyPermitEvent(date(2026, 3, 10), kind, Decimal(1), Decimal(before))

    assert gross(taken(hours - 1)) == gross()
    with pytest.raises(InvalidInputError, match=rf"of the {hours}(\.0)? the CCNL pays"):
        gross(taken(hours))
