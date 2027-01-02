"""Part-time supplementary hours past a yearly share of the agreed hours.

Federmeccanica (CCNL 5 February 2021, p. 58): 10% up to 50% of the normal
annual part-time hours, 20% past it; Logistica Confetra art. 56 cc. 16-17:
18% up to 30% of the agreed hours, 40% past it.  With 1040 agreed hours
the shares end at 520 and 312 hours.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.period.context.agreement.week.services import (
    with_role_hours,
)
from italian_payroll_engine.working_time.overtime.day.rules import DayEvents
from italian_payroll_engine.working_time.overtime.supplementary.rules import (
    DailyShare,
    ExcessRate,
    SupplementaryExcess,
    excess_rate,
    missing_fact,
    with_daily_share,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_DAY = date(2026, 3, 10)
_ANNUAL = Decimal(1040)
_SUPPLEMENTARY = OvertimeKind.SUPPLEMENTARY


def _rule(slug: str) -> SupplementaryExcess:
    rules = load_ccnl(slug).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    rule = rules.time_supplements.supplementary_excess
    assert rule is not None
    return rule


def _event(before: Decimal | None, annual: Decimal | None = _ANNUAL) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY,
        hours=Decimal(10),
        kind=_SUPPLEMENTARY,
        supplementary_hours_before=before,
        agreed_annual_hours=annual,
    )


@pytest.mark.parametrize(
    ("slug", "before", "past"),
    [
        ("metalmeccanico-federmeccanica", Decimal(500), Decimal(0)),
        ("metalmeccanico-federmeccanica", Decimal(515), Decimal(5)),
        ("metalmeccanico-federmeccanica", Decimal(600), Decimal(10)),
        ("logistica-trasporto-confetra", Decimal(300), Decimal(0)),
        ("logistica-trasporto-confetra", Decimal(310), Decimal(8)),
    ],
)
def test_only_the_hours_past_the_share_take_the_higher_rate(
    slug: str, before: Decimal, past: Decimal
) -> None:
    """The hours of the event beyond the share of the agreed annual hours."""
    excess = excess_rate(_event(before), _rule(slug))
    assert excess is not None
    assert excess.hours == past
    assert not excess.unknown


def test_night_supplementary_hours_take_the_same_yearly_excess() -> None:
    """The night kind crosses the yearly share at the same hour."""
    night = replace(_event(Decimal(515)), kind=OvertimeKind.SUPPLEMENTARY_NIGHT)
    assert excess_rate(night, _rule("metalmeccanico-federmeccanica")) == excess_rate(
        _event(Decimal(515)), _rule("metalmeccanico-federmeccanica")
    )


def test_without_the_facts_the_split_is_unknown() -> None:
    """No earlier hours or no annual hours: the split cannot be made."""
    rule = _rule("logistica-trasporto-confetra")
    for event in (_event(None), _event(Decimal(10), None)):
        excess = excess_rate(event, rule)
        assert excess is not None
        assert excess.unknown


@pytest.mark.parametrize(
    ("other", "value"),
    [("monthly", True), ("annual_when_stated", True), ("full_time_week", Decimal(40))],
)
def test_weekly_share_rejects_another_measure(other: str, value: object) -> None:
    """The weekly share must not be mixed with a month, a year or the full week."""
    fields = _rule("logistica-trasporto-confetra").model_dump()
    fields.update({"weekly": True, other: value})
    with pytest.raises(ValidationError, match="weekly supplementary share cannot"):
        SupplementaryExcess.model_validate(fields)


@pytest.mark.parametrize("mode", ["no-context", "cross-month", "within-week"])
def test_weekly_share_uses_the_counter_of_the_week(mode: str) -> None:
    """A 20-hour week has five base hours; four earlier leave one below."""
    rule = _rule("logistica-trasporto-confetra").model_copy(
        update={"share": Decimal("0.25"), "weekly": True}
    )
    event = replace(_event(Decimal(900)), event_date=date(2026, 4, 1))
    if mode == "within-week":
        event = replace(event, weekly_supplementary_hours_before=Decimal(4))
    day = None if mode == "no-context" else DayEvents(overtime=(event,))
    result = excess_rate(event, rule, day=day, agreed_weekly=Decimal(20))
    if mode == "within-week":
        assert result == ExcessRate(Decimal(9), Decimal(5), Decimal("0.40"))
    else:
        assert result == ExcessRate(rate=Decimal("0.40"), unknown=True)


def test_monthly_share_ignores_annual_hours() -> None:
    """The selected rule requires the agreed hours of its own period."""
    annual = _rule("logistica-trasporto-confetra")
    monthly = annual.model_copy(update={"monthly": True, "share": Decimal("0.25")})
    event = _event(Decimal(19))
    assert annual.agreed_hours_fact == "agreed_annual_hours"
    assert monthly.agreed_hours_fact == "agreed_monthly_hours"
    unknown = excess_rate(event, monthly)
    assert unknown is not None
    assert unknown.unknown
    priced = excess_rate(replace(event, agreed_monthly_hours=Decimal(80)), monthly)
    assert priced is not None
    assert not priced.unknown
    assert (priced.threshold, priced.hours) == (Decimal(20), Decimal(9))


@pytest.mark.parametrize(
    ("monthly", "annual_when_stated", "month_hours", "expected"),
    [
        (False, False, 80, 800),
        (True, False, None, None),
        (True, True, None, 800),
        (True, True, 80, 80),
    ],
)
def test_agreed_hours_select_the_period_of_the_threshold(
    monthly: bool,
    annual_when_stated: bool,
    month_hours: int | None,
    expected: int | None,
) -> None:
    """Annual hours are a fallback only for monthly rules with that variant."""
    rule = _rule("logistica-trasporto-confetra").model_copy(
        update={"monthly": monthly, "annual_when_stated": annual_when_stated}
    )
    event = replace(
        _event(Decimal(0), Decimal(800)),
        agreed_monthly_hours=None if month_hours is None else Decimal(month_hours),
    )
    assert rule.agreed_hours(event) == (None if expected is None else Decimal(expected))


def test_other_overtime_or_dates_are_not_supplementary() -> None:
    """Weekday overtime, a CCNL without the clause, a day before it."""
    rule = _rule("logistica-trasporto-confetra")
    weekday = OvertimeEvent(
        _DAY, hours=Decimal(2), supplementary_hours_before=Decimal(0)
    )
    early = OvertimeEvent(date(2024, 12, 31), hours=Decimal(2), kind=_SUPPLEMENTARY)
    assert excess_rate(weekday, rule) is None
    assert excess_rate(_event(Decimal(0)), None) is None
    assert excess_rate(early, rule) is None


@pytest.mark.parametrize(
    ("daily", "share"),
    [
        ("2", "0.5"),
        ("4", "0.5"),
        ("4.01", "0.3"),
        ("5", "0.3"),
        ("6", "0.2"),
        ("6.01", "0.1"),
        (None, "0.1"),
    ],
)
@pytest.mark.census("chimica-farmaceutica-federchimica")
def test_the_share_follows_the_hours_of_the_day(daily: str | None, share: str) -> None:
    """Chimica art. 3 D 10; the longest day when the hours are not stated."""
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    own = with_daily_share(ccnl, None if daily is None else Decimal(daily))
    assert own.work_rules is not None
    assert own.work_rules.time_supplements is not None
    rule = own.work_rules.time_supplements.supplementary_excess
    assert rule is not None
    assert (rule.share, rule.daily_shares) == (Decimal(share), ())
    limit = _ANNUAL * Decimal(share)
    found = excess_rate(_event(limit - 4), rule)
    assert found is not None
    assert (found.hours, found.threshold) == (Decimal(6), limit)


def test_a_flat_share_does_not_follow_the_day() -> None:
    """Federmeccanica, and a CCNL without the clause, the premiums or the rules."""
    flat = load_ccnl("metalmeccanico-federmeccanica")
    assert flat.work_rules is not None
    none = flat.work_rules.model_copy(update={"time_supplements": None})
    bare = flat.model_copy(update={"work_rules": None})
    empty = flat.model_copy(update={"work_rules": none})
    for ccnl in (flat, bare, empty, load_ccnl("commercio-confcommercio")):
        assert with_daily_share(ccnl, Decimal(4)) is ccnl
    assert _rule("metalmeccanico-federmeccanica").share_of(None) == Decimal("0.5")


_A, _B = (
    DailyShare(up_to=Decimal(4), share=Decimal("0.5")),
    DailyShare(up_to=Decimal(6), share=Decimal("0.2")),
)
_LONG = DailyShare(up_to=None, share=Decimal("0.1"))


@pytest.mark.parametrize(
    ("share", "daily", "why"),
    [
        (None, (), "a share or daily_shares, not both"),
        (Decimal("0.5"), (_A, _LONG), "a share or daily_shares, not both"),
        (None, (_A, _B), "go up by hours, and the last has no limit"),
        (None, (_B, _A, _LONG), "go up by hours, and the last has no limit"),
        (None, (_A, _A, _LONG), "go up by hours, and the last has no limit"),
        (None, (_A, _LONG, _LONG), "alone has no limit"),
    ],
)
def test_the_shares_a_clause_refuses(
    share: Decimal | None, daily: tuple[DailyShare, ...], why: str
) -> None:
    """One measure, in order, with one share of no limit at the end."""
    rule = _rule("metalmeccanico-federmeccanica")
    fields = {
        "share": share,
        "daily_shares": daily,
        "rate": rule.rate,
        "provenance": rule.provenance,
    }
    with pytest.raises(ValidationError, match=why):
        SupplementaryExcess.model_validate(fields)


@pytest.mark.parametrize(
    ("weekly", "pattern", "week_days", "share"),
    [
        (20, None, None, "0.5"),
        (25, None, None, "0.3"),
        (25, None, 6, "0.3"),
        (24, None, None, "0.3"),
        (24, None, 6, "0.5"),
        (24, (8, 8, 8, 0, 0, 0, 0), 6, "0.1"),
        (24, (6, 6, 6, 6, 0, 0, 0), None, "0.2"),
        (None, None, None, "0.1"),
    ],
)
@pytest.mark.census("chimica-farmaceutica-federchimica")
def test_the_hours_of_a_day(
    weekly: int | None,
    pattern: tuple[int, ...] | None,
    week_days: int | None,
    share: str,
) -> None:
    """The weekly hours over the days worked, else those of the week, else five."""
    days = None if pattern is None else tuple(Decimal(h) for h in pattern)
    request = SimpleNamespace(
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        full_time_week_days=week_days,
        work_pattern=None if days is None else WorkPattern(days),
        held_roles=frozenset(),
        employer=SimpleNamespace(subsector=None),
    )
    ccnl = with_role_hours(
        load_ccnl("chimica-farmaceutica-federchimica"),
        cast("PeriodCalculationRequest", request),
        None,
    )
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    rule = ccnl.work_rules.time_supplements.supplementary_excess
    assert rule is not None
    assert rule.share == Decimal(share)


def test_a_missing_fact_of_the_year_is_an_issue_of_the_overtime() -> None:
    """The issue is filed under the overtime capability."""
    issue = missing_fact("code", "supplementary_hours_before")

    assert (issue.capability, issue.fact) == ("overtime", "supplementary_hours_before")


def test_an_unknown_split_still_shows_the_higher_rate() -> None:
    """The premium of the hours past the share is read even without them."""
    rule = _rule("metalmeccanico-federmeccanica")

    excess = excess_rate(_event(None), rule)

    assert excess is not None
    assert excess.rate == rule.rate.value_at(_DAY)


def _weekly(**update: object) -> SupplementaryExcess:
    rule = _rule("metalmeccanico-federmeccanica")
    fields = {
        "share": Decimal("0.85"),
        "full_time_week": Decimal(40),
        "rate": rule.rate,
        "provenance": rule.provenance,
    }
    return SupplementaryExcess.model_validate(fields | update)


@pytest.mark.parametrize(
    ("before", "past"), [(20, 0), (24, 0), (32, 8), (36, 10), (None, None)]
)
def test_a_weekly_limit_counts_every_hour_of_the_week(
    before: int | None, past: int | None
) -> None:
    """Ten hours and a limit of 34, 85% of 40; the yearly facts are not read."""
    rule = _weekly()
    event = replace(
        _event(Decimal(0)),
        weekly_hours_before=None if before is None else Decimal(before),
    )

    excess = excess_rate(event, rule)

    assert excess is not None
    assert excess.unknown is (past is None)
    assert excess.hours == Decimal(past or 0)
    assert excess.threshold == (Decimal(0) if past is None else Decimal(34))
    assert rule.hours_before_fact == "weekly_hours_before"


def test_a_yearly_limit_counts_the_supplementary_hours() -> None:
    """The hours of the week say nothing of the share of a year."""
    rule = _rule("metalmeccanico-federmeccanica")
    event = replace(_event(Decimal(515)), weekly_hours_before=Decimal(30))

    assert rule.full_time_week is None
    assert rule.hours_before(event) == Decimal(515)
    assert rule.hours_before_fact == "supplementary_hours_before"


@pytest.mark.parametrize(
    "update",
    [{"monthly": True}, {"share": None, "daily_shares": (_A, _LONG)}],
    ids=["monthly", "by-the-day"],
)
def test_a_share_of_the_week_is_of_no_other_period(update: dict[str, object]) -> None:
    """One period alone holds the limit."""
    with pytest.raises(ValidationError) as raised:
        _weekly(**update)

    assert raised.value.errors()[0]["msg"] == (
        "Value error, a share of the full-time week is not monthly nor by the day"
    )
