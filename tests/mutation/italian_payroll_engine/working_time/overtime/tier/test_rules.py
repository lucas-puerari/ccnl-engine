"""Hour tiers of the day, alone and together with those of the week and year.

Federmeccanica art. 7 (CCNL 2021, PDF p. 161): 25% for the "prime due ore"
of a day, 30% for the "ore successive"; radiotelevisive art. 44: occasional
overtime 33% for the first hour of the day, 34% after it, as past 48 hours a
week.  EUR 10 an hour throughout.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import DecisionOrigin
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import BonusEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from italian_payroll_engine.working_time.overtime.day.rules import DailyCount
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import (
    TIER_NOT_APPLIED,
    overtime_issues,
    resolve_overtime_rate,
)
from italian_payroll_engine.working_time.overtime.tier.rules import (
    TierPosition,
    tier_rate,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run
from tests.unit.italian_payroll_engine.builders import _series

_DAY = date(2026, 3, 10)
_METAL = "metalmeccanico-federmeccanica"


def _event(
    hours: str,
    kind: OvertimeKind = OvertimeKind.WEEKDAY,
    *,
    day: date = _DAY,
    week: str | None = None,
    year: str | None = None,
) -> OvertimeEvent:
    return OvertimeEvent(
        day,
        Decimal(hours),
        Decimal(10),
        kind=kind,
        weekly_hours_before=None if week is None else Decimal(week),
        yearly_overtime_hours_before=None if year is None else Decimal(year),
    )


def _band(
    code: str,
    rate: str,
    *,
    day: int | None = None,
    week: int | None = None,
    year: int | None = None,
    count: DailyCount = DailyCount.OVERTIME,
) -> OvertimeBand:
    return OvertimeBand(
        code=f"OT_{code}",
        description=code,
        kind=TimeSupplementKind.PERCENTAGE,
        rate=TimeSeries.model_validate(_series(rate)),
        hour_threshold_per_day=day,
        daily_count=count,
        hour_threshold_per_week=None if week is None else Decimal(week),
        hour_threshold_per_year=None if year is None else Decimal(year),
        applies_to_kinds=(WorkKind.WEEKDAY,),
    )


def _slices(event: OvertimeEvent, *bands: OvertimeBand) -> list[tuple[str, int]]:
    rate = resolve_overtime_rate(event, CCNLOvertimeBands(bands))
    return [(b.code.removeprefix("OT_"), int(hours)) for b, _, hours in rate.slices]


def _left_out(event: OvertimeEvent, *bands: OvertimeBand) -> list[str]:
    rate = resolve_overtime_rate(event, CCNLOvertimeBands(bands))
    assert {i.code for i in overtime_issues(event, rate)} == (
        {TIER_NOT_APPLIED} if rate.tiers else set()
    )
    return [b.code.removeprefix("OT_") for b, _ in rate.tiers]


def _paid(slug: str, level: str, *events: object) -> list[Decimal]:
    result = _run(*events, ccnl=(slug, level))
    assert TIER_NOT_APPLIED not in {i.code for i in result.issues}
    return [i.amount for i in result.pay_items if i.kind == "overtime_earning"]


@pytest.mark.parametrize(
    ("events", "pay"),
    [
        # One hour at 12.50, then one at 12.50 and one at 13.00.
        ((_event("1"), _event("2")), ["12.50", "25.50"]),
        # The day is over the two hours: 2 x 13.00.
        ((_event("3"), _event("2")), ["38.00", "26.00"]),
        # Another day starts again at 25%.
        ((_event("2"), _event("2", day=date(2026, 3, 11))), ["25.00", "25.00"]),
        # The caller's multiplier pays its event and its hours count.
        (
            (replace(_event("2"), multiplier=Decimal("1.25")), _event("1")),
            ["25.00", "13.00"],
        ),
        # Two daytime hours, then a night hour of a turnista at 45%.
        (
            (
                _event("2"),
                replace(_event("1", OvertimeKind.NIGHT), in_periodic_shift=True),
            ),
            ["25.00", "14.50"],
        ),
        # Two night hours, then a daytime hour at 30%.
        (
            (_event("2", OvertimeKind.NIGHT), _event("1")),
            ["30.00", "13.00"],
        ),
        # Other events of the day hold no overtime hour.
        (
            (BonusEvent(_DAY, Decimal(100), kind="contract_renewal"), _event("2")),
            ["25.00"],
        ),
    ],
    ids=[
        "crossing",
        "past",
        "two-days",
        "caller",
        "day-then-night",
        "night-then-day",
        "bonus",
    ],
)
def test_the_overtime_of_a_day_is_one_count(
    events: tuple[object, ...], pay: list[str]
) -> None:
    """Federmeccanica C3: each event starts where the day stands."""
    assert _paid(_METAL, "C3", *events) == [Decimal(p) for p in pay]


def test_banked_hours_count_in_the_day() -> None:
    """Metalmeccanica cooperative: 2 x 10 x 25% x 50% = 2.50, then 13.00."""
    events = (replace(_event("2"), banked=True), _event("1"))
    assert _paid("metalmeccanica-cooperative", "C3", *events) == [
        Decimal("2.50"),
        Decimal("13.00"),
    ]


def test_the_caller_decision_reports_the_amount_paid() -> None:
    """The second event, with the caller's rate, reads the same position."""
    result = _run(_event("2"), _event("1"), ccnl=(_METAL, "C3"))
    amounts = [
        d.amount
        for d in result.decisions
        if d.capability == "overtime" and d.origin is DecisionOrigin.CALLER_SUPPLIED
    ]
    assert amounts == [Decimal("25.00"), Decimal("13.00")]


def test_the_rule_of_the_tier_paid_is_cited() -> None:
    """An event past the two hours cites the band of the "ore successive"."""
    result = _run(_event("2"), _event("1"), ccnl=(_METAL, "C3"))
    rules = [
        d.rule
        for d in result.decisions
        if d.reason_code == "ccnl_overtime_band_applied"
    ]
    assert [r.partition("[")[2] for r in rules] == ["OT_DIURNO]", "OT_DIURNO_EXTRA]"]


def test_a_total_put_on_one_date_keeps_the_first_tier() -> None:
    """25 hours on a date: 25 x 12.50 = 312.50 and the 30% band reported."""
    event = _event("25")
    bands = CCNLOvertimeBands.of(load_ccnl(_METAL), 2026)
    rate = resolve_overtime_rate(event, bands)
    assert rate.multiplier == Decimal("1.25")
    assert rate.slices == ()
    assert [b.code for b, _ in rate.tiers] == ["OT_DIURNO_EXTRA"]


@pytest.mark.parametrize(
    ("week", "slices", "left_out"),
    [
        (None, [("DIURNO", 1), ("DIURNO_OCCASIONALE", 2)], ["DIURNO_OLTRE_48"]),
        (
            "46",
            [("DIURNO", 1), ("DIURNO_OCCASIONALE", 1), ("DIURNO_OLTRE_48", 1)],
            [],
        ),
        ("47", [("DIURNO", 1), ("DIURNO_OLTRE_48", 2)], []),
    ],
)
def test_the_day_and_the_week_split_the_same_event(
    week: str | None, slices: list[tuple[str, int]], left_out: list[str]
) -> None:
    """Radiotelevisive art. 44, 3 occasional hours after ``week`` hours.

    Past both thresholds at the same 34% the hour is paid once.
    """
    rules = load_ccnl("radiotelevisive-televisivo").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = rules.time_supplements.overtime_bands
    assert _slices(_event("3", week=week), *bands) == slices
    assert _left_out(_event("3", week=week), *bands) == left_out


_BASE = _band("BASE", "0.10")


@pytest.mark.parametrize(
    ("week", "slices", "left_out"),
    [
        # Daily after 1 h, weekly after 3 h: the later of the two.
        ("45", [("BASE", 3), ("BOTH", 1)], []),
        # Weekly reached at once, daily after 1 h.
        ("48", [("BASE", 1), ("BOTH", 3)], []),
        (None, [], ["BOTH"]),
    ],
)
def test_a_band_with_both_thresholds_needs_both(
    week: str | None, slices: list[tuple[str, int]], left_out: list[str]
) -> None:
    """A band past 1 hour of the day and 48 of the week, on 4 hours."""
    both = _band("BOTH", "0.50", day=1, week=48)
    assert _slices(_event("4", week=week), _BASE, both) == slices
    assert _left_out(_event("4", week=week), _BASE, both) == left_out


def test_a_daily_tier_never_lowers_the_weekly_one() -> None:
    """Past 48 weekly hours at 40% a daily tier of 20% pays nothing more."""
    bands = (_BASE, _band("DAY", "0.20", day=1), _band("WEEK", "0.40", week=48))
    assert _slices(_event("3", week="46"), *bands) == [
        ("BASE", 1),
        ("DAY", 1),
        ("WEEK", 1),
    ]


def test_the_highest_daily_tier_reached_is_paid() -> None:
    """20% after one hour, 30% after three, whatever their order."""
    bands = (_band("THREE", "0.30", day=3), _BASE, _band("ONE", "0.20", day=1))
    assert _slices(_event("4"), *bands) == [("BASE", 1), ("ONE", 2), ("THREE", 1)]


@pytest.mark.parametrize("week", [None, "40"])
def test_a_tier_on_the_hours_worked_stays_out(week: str | None) -> None:
    """``DailyCount.WORKED``: the ordinary hours of the day are not known."""
    worked = _band("WORKED", "0.20", day=1, count=DailyCount.WORKED)
    event = _event("3", week=week)
    rate = resolve_overtime_rate(event, CCNLOvertimeBands((_BASE, worked)))
    assert rate.multiplier == Decimal("1.10")
    assert _left_out(event, _BASE, worked) == ["WORKED"]


def test_each_tier_of_the_day_counts_its_own_hours() -> None:
    """One hour of overtime done, nine worked: 15% past two, 20% past nine.

    The third hour of overtime is the twelfth of the day: 20% pays more than
    15% from the first.  At 7.5 hours worked the 20% waits for one hour and a
    half, the 15% for one.
    """
    overtime = _band("SECOND", "0.15", day=2)
    worked = _band("NINTH", "0.20", day=9, count=DailyCount.WORKED)
    bands = CCNLOvertimeBands((_BASE, overtime, worked))
    first = _event("1")
    for before, expected in (
        ("9", [("OT_NINTH", Decimal(1)), ("OT_NINTH", Decimal(2))]),
        (
            "7.5",
            [
                ("OT_BASE", 1),
                ("OT_SECOND", Decimal("0.5")),
                ("OT_NINTH", Decimal("1.5")),
            ],
        ),
    ):
        event = replace(_event("3"), daily_hours_before=Decimal(before))
        placed = bands.placing((first, event), Weekday.SUNDAY)
        rate = resolve_overtime_rate(event, placed)
        assert [(b.code, h) for b, _, h in rate.slices] == expected
        assert rate.tiers == ()


def test_the_hours_worked_place_a_tier_next_to_the_year() -> None:
    """20% past nine hours worked, 25% past 100 of the year; 3 h after 98."""
    bands = CCNLOvertimeBands((
        _BASE,
        _band("YEAR", "0.25", year=100),
        _band("NINTH", "0.20", day=9, count=DailyCount.WORKED),
    ))
    event = replace(_event("3", year="98"), daily_hours_before=Decimal(8))
    rate = resolve_overtime_rate(event, bands)
    assert [(b.code, h) for b, _, h in rate.slices] == [
        ("OT_BASE", Decimal(1)),
        ("OT_NINTH", Decimal(1)),
        ("OT_YEAR", Decimal(1)),
    ]


def test_the_day_splits_next_to_the_year() -> None:
    """20% past 100 yearly hours, 15% past one hour of the day; 3 h after 98.

    A weekly tier has no place next to the yearly ones and is reported.
    """
    bands = (
        _BASE,
        _band("DAY", "0.15", day=1),
        _band("YEAR", "0.20", year=100),
        _band("WEEK", "0.40", week=48),
    )
    event = _event("3", year="98")
    assert _slices(event, *bands) == [("BASE", 1), ("DAY", 1), ("YEAR", 1)]
    assert _left_out(event, *bands) == ["WEEK"]


@pytest.mark.parametrize("week", [None, "40"])
def test_a_daily_tier_alone_does_not_cover_the_first_hour(week: str | None) -> None:
    """No band for the first hour: the event is rejected, not guessed."""
    only = CCNLOvertimeBands((_band("DAY", "0.20", day=1),))
    with pytest.raises(MissingRuleError, match="overtime band"):
        resolve_overtime_rate(_event("2", week=week), only)


def test_an_uncovered_first_hour_says_when_and_what_to_do() -> None:
    """Only a daily tier: the error carries the date and the way out."""
    only = _band("DAY", "0.20", day=1)
    position = TierPosition(None, daily=Decimal(0))

    with pytest.raises(MissingRuleError, match="covers the start") as raised:
        tier_rate(_event("2"), [(only, Decimal("0.20"))], position)

    error = raised.value
    assert (error.as_of, error.feature) == (_DAY, "overtime")
    assert error.remediation == "Supply covered overtime hours or a multiplier."


def test_yearly_hours_do_not_move_a_weekly_scale() -> None:
    """No band counts the year: 48 weekly hours reach the weekly tier."""
    week = _band("WEEK", "0.40", week=48)

    assert _slices(_event("2", week="48", year="200"), _BASE, week) == [("WEEK", 2)]


def test_a_tier_from_the_first_hour_of_the_week_beats_the_plain_band() -> None:
    """A threshold of one hour, reached at five, whatever the order of the bands."""
    first = _band("FIRST", "0.20", week=1)

    assert _slices(_event("2", week="5"), first, _BASE) == [("FIRST", 2)]
