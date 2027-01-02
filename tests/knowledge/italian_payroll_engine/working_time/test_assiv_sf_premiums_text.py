"""Vigilanza ASSIV, servizi fiduciari: the premiums of their section (2013).

CCNL 8 April 2013, ADAPT copy.  Art. 11 (PDF p. 112): "STRAORDINARIO FERIALE
DIURNO fino 48a ora settimanale 25% - dalla 49a ora 30%", "DOMENICALE/FESTIVO
DIURNO 40%, NOTTURNO 50%", "INDENNITA' SESTO GIORNO DIURNO/NOTTURNO 10%".
Titolo III (p. 106): "LAVORO SUPPLEMENTARE DIURNO 38% forfettizzato".  Art. 14
(p. 113): a rest day worked and recovered, 10% of the daily pay; recovered
after seven days of work, 15%.  Art. 18 (p. 115): a holiday on the weekly rest
adds one daily pay.  Art. 10 (p. 111): 173 hours, 22 or 26 days.  Accord of 16
February 2024 (PDF p. 3): Sunday 15% by day and 20% by night from 1 January
2025.

Level D, hired in 2025: 1262.86 in March 2026, 1281.43 from 1 April 2026, so
1262.86 / 173 = 7.29977 and 1281.43 / 173 = 7.40711 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("vigilanza-privata-assiv-sf")

_SF = "vigilanza-privata-assiv-sf"
_HIRED = EmploymentPeriod(date(2025, 1, 1))
_EIGHT = Decimal(8)


def _run(*events: WorkEvent, month: int = 3, **worker: object) -> PeriodResult:
    return commercio_run(
        *events,
        month=month,
        ccnl_id=_SF,
        level_code="D",
        employment_period=_HIRED,
        **worker,  # type: ignore[arg-type]
    )


def _paid(result: PeriodResult) -> Decimal:
    return sum((i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("day", "kind", "amount"),
    [
        # 7.29977 x 8 x 15% and x 20%
        (date(2026, 3, 15), HolidayWorkKind.SUNDAY, "8.76"),
        (date(2026, 3, 15), HolidayWorkKind.NIGHT_SUNDAY, "11.68"),
        # Easter Monday, hours and premium: 7.40711 x 8 x 1.40 and x 1.50
        (date(2026, 4, 6), HolidayWorkKind.HOLIDAY, "82.96"),
        (date(2026, 4, 6), HolidayWorkKind.NIGHT_HOLIDAY, "88.89"),
        # the sixth day: 7.29977 x 8 x 10%
        (date(2026, 3, 14), HolidayWorkKind.SATURDAY_SIXTH_DAY, "5.84"),
    ],
    ids=["sunday-day", "sunday-night", "holiday-day", "holiday-night", "sixth-day"],
)
def test_the_premium_of_the_day(day: date, kind: HolidayWorkKind, amount: str) -> None:
    """Eight hours at the percentage of art. 11."""
    event = HolidayWorkEvent(day, hours=_EIGHT, kind=kind)

    assert _paid(_run(event, month=day.month)) == Decimal(amount)


@pytest.mark.parametrize(
    ("before", "amount"),
    # 2 x 7.29977 x (1.25 + 1.30) / 2 and x 1.30
    [(47, "18.61"), (48, "18.98")],
    ids=["across-48th", "above-48th"],
)
def test_weekday_overtime_above_the_48th_hour(before: int, amount: str) -> None:
    """25% up to the 48th hour of the week, 30% from the 49th."""
    event = OvertimeEvent(
        date(2026, 3, 12),
        hours=Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        weekly_hours_before=Decimal(before),
    )

    assert _paid(_run(event)) == Decimal(amount)


def test_the_supplementary_hours_of_a_part_time() -> None:
    """20 hours of 40: 2 x 7.29977 x 1.38 = 20.15, the hour of a full time."""
    event = OvertimeEvent(
        date(2026, 3, 12), hours=Decimal(2), kind=OvertimeKind.SUPPLEMENTARY
    )
    result = _run(
        event,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert _paid(result) == Decimal("20.15")


@pytest.mark.parametrize(
    ("service", "week", "amount"),
    [
        # 1262.86 / 26 x 10% and x 15%
        ("recovered", 6, "4.86"),
        ("recovered_after_seven_days", 6, "7.29"),
        # 1262.86 / 22 x 10%
        ("recovered", 5, "5.74"),
    ],
    ids=["recovered", "late-recovery", "recovered-five-days"],
)
def test_a_rest_day_worked(service: str, week: int, amount: str) -> None:
    """Art. 14: a share of the daily pay for the day, whatever its hours."""
    event = HolidayWorkEvent(
        date(2026, 3, 15),
        hours=_EIGHT,
        kind=HolidayWorkKind.REST_DAY,
        service=service,
    )

    assert _paid(_run(event, full_time_week_days=week)) == Decimal(amount)


@pytest.mark.parametrize(
    ("week", "amount"),
    [(6, "49.29"), (5, "58.25")],
    ids=["six-days", "five-days"],
)
def test_ognissanti_on_the_sunday_rest(week: int, amount: str) -> None:
    """Art. 18: 1 November 2026 is a Sunday, 1281.43 / 26 or / 22 more."""
    result = _run(month=11, full_time_week_days=week)

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday")
    ] == [Decimal(amount)]
