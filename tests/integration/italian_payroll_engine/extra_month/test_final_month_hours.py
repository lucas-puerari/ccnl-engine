"""Hours changing in the month the employment ends, in the ratei it settles.

Commercio level 4 hired on 1 January 2026, resigning in April, 20 hours
from 10 April.  January to March at full time and April at (9 + 21 / 2)
/ 30 make 3.65 ratei at full time, 542.56 each extra month: less than the
594.58 of four months at full time.  Ending on 25 April, April counts its
25 days: 3.68.  The reverse change, 20 to 40 hours: 2.35.  The year plans
and the plan resumed on March agree; a run computed alone has no stretches
to state the change with.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.paths import four_paths


@pytest.mark.parametrize(
    ("day", "before", "after", "each"),
    [
        (30, 40, 20, Decimal("542.56")),
        (25, 40, 20, Decimal("547.02")),
        (30, 20, 40, Decimal("349.32")),
    ],
    ids=["end-of-month", "ending-on-the-25th", "reverse"],
)
def test_the_last_month_weighs_its_days_at_their_hours(
    day: int, before: int, after: int, each: Decimal
) -> None:
    """Each extra month at the weighed ratei, on the three year paths."""
    end = EmploymentPeriod(
        HIRED,
        date(2026, 4, day),
        ended_by=TerminationCause.RESIGNATION,
        just_cause=False,
        naspi_case=NaspiCase.ORDINARY,
    )
    worker = replace(
        commercio_l4(end),
        weekly_hours=WeeklyHours(Decimal(before)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    change = EmploymentChange(
        date(2026, 4, 10), weekly_hours=WeeklyHours(Decimal(after))
    )
    paths = four_paths(year(worker, changes=(change,)), "2026-04-regular")

    summaries = paths.summaries()
    assert summaries["tax"] == summaries["resumed"] == summaries["competence"]
    extras = [
        i.amount for i in paths.competence.pay_items if i.kind == "extra_month_earning"
    ]
    assert extras == [each, each]
