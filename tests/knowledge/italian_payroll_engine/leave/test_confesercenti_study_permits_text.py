"""Confesercenti terziario arts. 95, 169 and 174: paid study permits (2026 text).

Signed text of 27 February 2026, pp. 65, 124 and 127: "altri cinque giorni
retribuiti, pari a 40 ore lavorative, all'anno" to prepare the exams and at most
150 hours a head in three years; art. 95 sizes both for a part-time worker as
art. 88 does, at 20 of 40 hours 20 a year and 75 in three.  The hours are in
the monthly pay, 1,823.00 for a level IV with two scatti.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_EXAM, _STUDY = StudyPermitKind.EXAM_PREPARATION, StudyPermitKind.RIGHT_TO_STUDY


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("kind", "week", "hours", "pay"),
    [
        (_EXAM, 40, 40, "1823.00"),
        (_STUDY, 40, 150, "1823.00"),
        (_EXAM, 20, 20, "911.50"),
        (_STUDY, 20, 75, "911.50"),
    ],
)
def test_the_hours_of_study(
    kind: StudyPermitKind, week: int, hours: int, pay: str
) -> None:
    """The last hour is in the pay, the one after it is refused."""

    def gross(taken_before: int) -> Decimal:
        return commercio_run(
            StudyPermitEvent(
                date(2026, 3, 10), kind, Decimal(1), Decimal(taken_before)
            ),
            ccnl_id="terziario-confesercenti",
            level_code="IV",
            weekly_hours=WeeklyHours(Decimal(week)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ).period_gross

    assert gross(hours - 1) == Decimal(pay)
    with pytest.raises(InvalidInputError, match=rf"of the {hours}(\.0)? the CCNL pays"):
        gross(hours)
