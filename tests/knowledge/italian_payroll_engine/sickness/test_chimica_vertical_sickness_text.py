"""Chimica-farmaceutica art. 3 D 16: the post kept to a vertical part time.

Text of 19 July 2018 (PDF p. 24): 8, 10 and 12 months by the years of service, but "nel
rapporto di lavoro part-time verticale, il periodo di conservazione del posto di lavoro
non potrà superare l'80% della prestazione annua concordata".

DECLARED READING: 80% of the 365 calendar days, 292.  Hired in 2015, sick from 1 January
2026: the 292nd day is 19 October, the last paid at half.  To it October has 13 days of
the week of five, of 24 / 5 = 4.8 hours: 62.4 x 13.83006 / 2 = 431.50.  The part time of
every day, whose post is kept 360, has half of the month, 1,452.16 / 2 = 726.08.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory, WorkPattern
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_EIGHT, _FIVE, _OFF = Decimal(8), Decimal("4.8"), Decimal(0)


@pytest.mark.parametrize(
    ("hours", "beyond"),
    [
        ((_EIGHT, _EIGHT, _EIGHT, _OFF, _OFF, _OFF, _OFF), True),
        ((_FIVE,) * 5 + (_OFF, _OFF), False),
    ],
    ids=["vertical", "horizontal"],
)
def test_the_days_past_the_cap(hours: tuple[Decimal, ...], *, beyond: bool) -> None:
    """24 hours a week, on three days or on five."""
    episode = SicknessEpisode(
        "s",
        date(2026, 1, 1),
        date(2026, 12, 31),
        has_dependants=True,
        hospital_stays=(),
    )
    result = month(
        10,
        hired=date(2015, 1, 1),
        events=(episode,),
        employment={
            "category": WorkerCategory.IMPIEGATO,
            "weekly_hours": WeeklyHours(Decimal(24)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            "work_pattern": WorkPattern(hours),
        },
    )
    kinds = ("sickness_item", "sickness_inps_item")
    paid = sum((i.amount for i in result.pay_items if i.kind in kinds), Decimal(0))

    assert ("sickness_beyond_comporto" in {i.code for i in result.issues}) is beyond
    assert paid == Decimal("431.50" if beyond else "726.08")
