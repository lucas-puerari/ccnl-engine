"""Notice of Sunday overtime stated on the weekly rest day of the run.

Metalmeccanico Federmeccanica art. 7: the Sunday of who rests on another day
35%, at night 55%; the rest day, as a holiday, 55% and 75%.  Commercio
art. 149: 30% on the Sunday and on the rest day alike.  15 March 2026 is a
Sunday, 16 March a Monday.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationStatus, IssueCause
from ccnl_engine.employment.rest_day.inputs import Weekday
from ccnl_engine.event.facade import OvertimeEvent, OvertimeKind
from ccnl_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from ccnl_engine.working_time.overtime.models import CCNLOvertimeBands
from ccnl_engine.working_time.overtime.policies import resolve_overtime_rate
from ccnl_engine.working_time.overtime.rest_day.rules import rest_day_notices

_SUNDAY = date(2026, 3, 15)
_FEDER = "metalmeccanico-federmeccanica"


def _bands(
    slug: str = _FEDER, rest: Weekday | None = Weekday.SUNDAY
) -> CCNLOvertimeBands:
    bands = CCNLOvertimeBands.of(load_ccnl(slug), 2026, roles=frozenset())
    return bands if rest is None else bands.placing((), rest)


def _codes(
    bands: CCNLOvertimeBands,
    kind: OvertimeKind = OvertimeKind.SUNDAY,
    day: date = _SUNDAY,
    multiplier: str | None = None,
) -> list[str]:
    stated = None if multiplier is None else Decimal(multiplier)
    event = OvertimeEvent(day, Decimal(4), multiplier=stated, kind=kind)
    rate = resolve_overtime_rate(event, bands)
    return [i.code for i in rest_day_notices(event, rate, bands)]


@pytest.mark.parametrize(
    ("kind", "message"),
    [
        (
            OvertimeKind.SUNDAY,
            (
                "2026-03-15 is the weekly rest day of the run "
                "(Employment.weekly_rest_day, Sunday unless stated), and overtime of "
                "kind sunday is that of a worker who rests on another day: send kind "
                "rest_day, or state the day of the rest"
            ),
        ),
        (
            OvertimeKind.NIGHT_SUNDAY,
            (
                "2026-03-15 is the weekly rest day of the run "
                "(Employment.weekly_rest_day, Sunday unless stated), and overtime of "
                "kind night_sunday is that of a worker who rests on another day: send "
                "kind night_holiday (night, where the CCNL does not pay the rest day "
                "like a holiday), or state the day of the rest"
            ),
        ),
    ],
)
def test_the_notice_names_the_right_kind(kind: OvertimeKind, message: str) -> None:
    """The notice is provisional and stops no run."""
    bands = _bands()
    event = OvertimeEvent(_SUNDAY, Decimal(4), kind=kind)
    (issue,) = rest_day_notices(event, resolve_overtime_rate(event, bands), bands)
    assert issue.code == "sunday_overtime_on_the_weekly_rest_day"
    assert issue.message == message
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.capability == "overtime"
    assert issue.cause is IssueCause.CONDITION


def test_a_rest_on_another_day_has_no_notice() -> None:
    """The kind is the right one, and so it is when the rest is not known."""
    assert _codes(_bands(rest=Weekday.TUESDAY)) == []
    assert _codes(_bands(rest=None)) == []


def test_the_day_is_the_one_of_the_event() -> None:
    """A rest on Monday: the kind stated on a Monday is on the rest day."""
    monday = date(2026, 3, 16)
    assert len(_codes(_bands(rest=Weekday.MONDAY), day=monday)) == 1
    assert _codes(_bands(), day=monday) == []


def test_another_kind_has_no_notice() -> None:
    """The rest day stated as such is right."""
    assert _codes(_bands(), OvertimeKind.REST_DAY) == []


def test_a_rate_of_the_caller_has_no_notice() -> None:
    """The kind does not set the pay."""
    assert _codes(_bands(), multiplier="1.35") == []


def test_the_same_pay_has_no_notice() -> None:
    """Commercio pays 30% on both days."""
    assert _codes(_bands("commercio-confcommercio")) == []


@pytest.mark.parametrize(
    ("amount", "notices"), [("20.00", 1), ("18.00", 0)], ids=["other", "same"]
)
def test_the_amount_of_an_hour_is_compared(amount: str, notices: int) -> None:
    """Bands in EUR per hour have the same multiplier, 1."""
    bands = _bands()
    day = next(b for b in bands.bands if WorkKind.SUNDAY in b.applies_to_kinds)
    fixed = {"kind": TimeSupplementKind.INDENNITA_PER_HOUR}

    def paying(kind: WorkKind, value: str) -> OvertimeBand:
        period = day.rate.periods[0].model_copy(update={"value": Decimal(value)})
        rate = day.rate.model_copy(update={"periods": [period]})
        return day.model_copy(
            update={**fixed, "applies_to_kinds": (kind,), "rate": rate}
        )

    hourly = CCNLOvertimeBands((
        paying(WorkKind.SUNDAY, "18.00"),
        paying(WorkKind.REST_DAY, amount),
    )).placing((), Weekday.SUNDAY)
    assert len(_codes(hourly)) == notices


def test_a_rest_day_the_ccnl_does_not_pay_is_told() -> None:
    """No rate for the rest day: the kind sent is wrong all the same."""
    bands = _bands()
    sunday = tuple(b for b in bands.bands if "sunday" in b.applies_to_kinds)
    assert len(_codes(CCNLOvertimeBands(sunday).placing((), Weekday.SUNDAY))) == 1


def test_a_rest_day_that_needs_the_roles_does_not_stop_the_run() -> None:
    """The band of a role pays the rest day: the event sent has its rate."""
    bands = replace(_bands(), unstated_role_kinds=frozenset({"rest_day"}))
    assert len(_codes(bands)) == 1
