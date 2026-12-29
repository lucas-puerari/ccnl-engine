"""Pulizia artigianato: overtime, nights, holidays and the allowances by the hour.

CCNL of 18 September 2014, PDF pages.

- Art. 20 (p. 11): the sixth day at the whole hourly pay and 20%.
- Art. 21 (p. 12): 10% on the hours over 40 of a flexible week.
- Art. 22 (p. 12): the overtime hour at the whole monthly pay, 25% by day, 50% by
  night, 65% on a holiday, 75% on a holiday night; ordinary work on a holiday
  50%, at night 20% in rotating shifts and 30% out of them.  The premiums are on
  the tabellare and "la maggiore assorbe la minore".
- Art. 28 (pp. 17-18): the overtime banked with its premium in hours, 5% more.
- Art. 30 (p. 18): 7% of a day for a rest day moved late.
- Art. 34 (p. 19): the hour is a 173rd of the month, the day a 22nd or a 26th.
- Art. 62 (pp. 36-37): 125, 92, 315, 75 and 60 lire an hour.

By hand, level 5 in March 2026: 1,444.26 / 173 = 8.348324 the hour, 1,304.97 /
173 = 7.543179 the hour of the tabellare.  Eight hours are 66.7866 and 60.3454.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_DAY = date(2026, 3, 10)
_EIGHT = Decimal(8)
_SUPERMINIMO = (
    IndividualElement(
        "superminimo", Decimal(173), absorbable=False, as_of=date(2026, 1, 1)
    ),
)


def _run(*events: WorkEvent, **worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(
        *events,
        ccnl_id="pulizia-artigianato-confartigianato",
        level_code="5",
        **worker,
    )


def _paid(event: WorkEvent, **worker: Any) -> Decimal:  # noqa: ANN401
    return sum(amounts(_run(event, **worker), "2026-03-regular_evt0"), Decimal(0))


def _base(result: PeriodResult) -> Any:  # noqa: ANN401
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


def _service(name: str, hours: int) -> ShiftWorkEvent:
    return ShiftWorkEvent(
        _DAY, hours=Decimal(hours), kind=ShiftKind.DAY, service=name, regular=True
    )


def test_the_month_is_the_week_of_forty_hours() -> None:
    """173 hours of 8.348324: 1,444.26, with no event."""
    assert _run().period_gross == Decimal("1444.26")


@pytest.mark.parametrize(
    ("kind", "plain", "superminimo"),
    [
        pytest.param(OvertimeKind.WEEKDAY, "81.87", "89.87", id="weekday"),
        pytest.param(OvertimeKind.NIGHT, "96.96", "104.96", id="night"),
        pytest.param(OvertimeKind.HOLIDAY, "106.01", "114.01", id="holiday"),
        pytest.param(
            OvertimeKind.NIGHT_HOLIDAY, "112.05", "120.05", id="holiday-night"
        ),
        pytest.param(OvertimeKind.MULTIWEEK, "6.68", "7.48", id="flexible-week"),
    ],
)
def test_eight_hours_over_the_week(
    kind: OvertimeKind, plain: str, superminimo: str
) -> None:
    """66.7866 and a share of 60.3454; the flexible hours 10% of 66.7866.

    A superminimo of 173 euro raises the hour by one euro and no premium of art.
    22; the 10% of art. 21 is on the whole hour.
    """
    event = OvertimeEvent(_DAY, _EIGHT, kind=kind)

    assert _paid(event) == Decimal(plain)
    assert _paid(event, individual_elements=_SUPERMINIMO) == Decimal(superminimo)


def test_the_overtime_of_a_vertical_part_time() -> None:
    """Art. 25 e) (2022, p. 10): three days of eight hours, as at full time."""
    event = OvertimeEvent(_DAY, _EIGHT, kind=OvertimeKind.WEEKDAY)
    week = {
        "weekly_hours": WeeklyHours(Decimal(24)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }

    assert _paid(event, **week) == Decimal("81.87")


@pytest.mark.parametrize(
    ("event", "paid"),
    [
        pytest.param(
            HolidayWorkEvent(_DAY, hours=_EIGHT, regular=True), "96.96", id="holiday"
        ),
        pytest.param(
            HolidayWorkEvent(
                _DAY, hours=_EIGHT, kind=HolidayWorkKind.REST_DAY, regular=True
            ),
            "96.96",
            id="rest-day",
        ),
        pytest.param(
            HolidayWorkEvent(
                _DAY, hours=_EIGHT, kind=HolidayWorkKind.NIGHT_HOLIDAY, regular=True
            ),
            "96.96",
            id="holiday-night",
        ),
        pytest.param(
            HolidayWorkEvent(
                _DAY,
                hours=_EIGHT,
                kind=HolidayWorkKind.SATURDAY_SIXTH_DAY,
                regular=True,
            ),
            "78.86",
            id="sixth-day",
        ),
        pytest.param(
            NightShiftEvent(_DAY, hours=_EIGHT, regular=True), "18.10", id="night"
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT, regular=True),
            "12.07",
            id="rotating-night",
        ),
    ],
)
def test_eight_ordinary_hours(event: WorkEvent, paid: str) -> None:
    """66.79 and 50% or 20% of 60.3454; the nights add the premium alone.

    The premium of regular work is in the base of the TFR, as an allowance that
    is not occasional (art. 51, p. 30).
    """
    assert _paid(event) == Decimal(paid)
    assert _base(_run(event)) - _base(_run()) == Decimal(paid)


def test_the_overtime_is_out_of_the_tfr() -> None:
    """Art. 51 lists its elements "tassativamente" and has no overtime."""
    result = _run(OvertimeEvent(_DAY, _EIGHT, non_occasional=True))

    assert _base(result) == _base(_run())


@pytest.mark.parametrize(
    ("days", "paid"), [(5, "4.15"), (6, "3.51")], ids=["five-days", "six-days"]
)
def test_a_rest_day_moved_late(days: int, paid: str) -> None:
    """1,304.97 / 22 x 7% and 1,304.97 / 26 x 7%."""
    event = _service("riposo_spostato", 8)

    assert _paid(event, full_time_week_days=days) == Decimal(paid)


@pytest.mark.parametrize(
    ("service", "paid"),
    [
        pytest.param("scorie_altoforno", "6.46", id="slag"),
        pytest.param("reparti_industriali", "4.75", id="industrial"),
        pytest.param("ambienti_radioattivi", "16.27", id="radioactive"),
        pytest.param("sottosuolo", "3.87", id="underground"),
        pytest.param("metropolitana", "3.10", id="metro"),
    ],
)
def test_a_hundred_hours_of_an_allowance_in_lire(service: str, paid: str) -> None:
    """12,500, 9,200, 31,500, 7,500 and 6,000 lire over 1,936.27.

    Out of the TFR but for the last, whose statement excludes nothing.
    """
    event = _service(service, 100)
    counted = Decimal(paid) if service == "metropolitana" else Decimal(0)

    assert _paid(event) == Decimal(paid)
    assert _base(_run(event)) - _base(_run()) == counted
