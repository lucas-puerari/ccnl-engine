"""The pay of a shared job and the diaria of a domestic worker.

CCNL lavoro domestico of 28 October 2025, arts. 8, 33 and 34.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    TravelAllowanceEvent,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_DAY = date(2026, 3, 10)


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.parametrize(
    ("ccnl_id", "hours", "base", "tfr", "thirteenth"),
    [
        (_REDUCED, 15, "368.70", "36.05", "468.60"),
        (_REDUCED, 10, "245.80", "24.48", "312.40"),
        (_REDUCED, 20, "491.59", "47.62", "624.79"),
    ],
)
def test_each_worker_of_a_shared_job_is_paid_by_the_hours(
    ccnl_id: str, hours: int, base: str, tfr: str, thirteenth: str
) -> None:
    """Art. 8 c. 4, two workers of level BS on one job of 30 weekly hours.

    15 hours: 737.39 / 2 = 368.70 and 199.80 / 2 = 99.90 of board and lodging,
    468.60 of tredicesima.  Two weekday hours of overtime are at the hourly
    pay of the job, 937.19 / 130 x 1.25 x 2 = 18.02, whoever works them, and in
    the TFR base (art. 41 c. 1): (468.60 + 18.02) / 13.5 = 36.05.
    """
    overtime = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.WEEKDAY)
    week = Decimal(hours)
    month = domestic_month(
        ccnl_id, "BS", 3, overtime, weekly_hours=week, job_hours=Decimal(30)
    )
    extra = domestic_month(
        ccnl_id,
        "BS",
        12,
        weekly_hours=week,
        job_hours=Decimal(30),
        run=PayrollRun.thirteenth(2026, 12),
    )

    assert _items(month, "base_salary_earning") == [Decimal(base)]
    assert _items(month, "tfr_accrual_item") == [Decimal(tfr)]
    assert _items(month, "overtime_earning") == [Decimal("18.02")]
    assert extra.period_gross == Decimal(thirteenth)


@pytest.mark.census("lavoro-domestico-convivente")
@pytest.mark.parametrize(
    ("hours", "base", "tfr", "thirteenth"),
    [(30, "546.20", "55.26", "746.00"), (24, "436.96", "47.17", "636.76")],
)
def test_a_shared_live_in_job_is_paid_by_the_share_of_its_hours(
    hours: int, base: str, tfr: str, thirteenth: str
) -> None:
    """Art. 8 c. 4, two workers of level B on one job of 54 weekly hours.

    983.16 x 30 / 54 = 546.20 and 983.16 x 24 / 54 = 436.96: with the hours of
    the job stated no full time is missing.  Board and lodging stay whole, the
    reading for two workers who both live in: (546.20 + 199.80) / 13.5 = 55.26.
    """
    week, job = Decimal(hours), Decimal(54)
    month = domestic_month(_LIVE_IN, "B", 3, weekly_hours=week, job_hours=job)
    extra = domestic_month(
        _LIVE_IN,
        "B",
        12,
        weekly_hours=week,
        job_hours=job,
        run=PayrollRun.thirteenth(2026, 12),
    )

    assert _items(month, "base_salary_earning") == [Decimal(base)]
    assert _items(month, "tfr_accrual_item") == [Decimal(tfr)]
    assert extra.period_gross == Decimal(thirteenth)
    assert "full_time_hours_unknown" not in {i.code for i in month.issues}


def test_a_shared_job_stays_within_the_thirty_hours() -> None:
    """Art. 14 c. 2: Tabella B is for a job of at most 30 weekly hours."""
    with pytest.raises(InvalidInputError, match="shared job has 31") as error:
        domestic_month(
            _REDUCED, "BS", 3, weekly_hours=Decimal(15), job_hours=Decimal(31)
        )
    assert error.value.field == "SharedWeeklyHours.job_hours"


@pytest.mark.parametrize(
    ("ccnl_id", "level", "days", "amount"),
    [
        (_LIVE_IN, "D", 1, "12.40"),
        (_LIVE_IN, "DS", 1, "12.94"),
        (_LIVE_IN, "CS", 1, "9.18"),
        (_LIVE_IN, "D", 5, "62.00"),
    ],
)
def test_the_diaria_counts_the_function_allowance(
    ccnl_id: str, level: str, days: int, amount: str
) -> None:
    """Art. 33 c. 2: a day of trasferta is 20% of the daily minimum of Tabella A.

    The minimum of D and D super is "comprensiva" of the indennità di funzione
    (art. 34 c. 2 a): (1404.51 + 207.69) x 20% / 26 = 12.40 and (1474.73 +
    207.69) x 20% / 26 = 12.94; level CS has none, 1193.84 x 20% / 26 = 9.18.
    """
    trip = TravelAllowanceEvent(
        event_date=_DAY,
        days=days,
        outside_municipality=False,
        meals_lodging="both",
        agreed_at_hiring=False,
    )
    result = domestic_month(ccnl_id, level, 3, trip)

    assert sum(_items(result, "travel_allowance_item"), Decimal(0)) == Decimal(amount)
