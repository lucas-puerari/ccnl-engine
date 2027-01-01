"""Farm-stop postings and the limits on a day of CISOA."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.weather.farm.handlers import farm_stop
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    WeeklyHours,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect

D = Decimal
_DAYS = "WeatherStopEvent.days"
_REQUIREMENT = (
    "INPS pays the CISOA subject to more than 180 days of work a year at the "
    "same firm (L. 457/1972 art. 8 c. 3) and takes it back otherwise"
)


def _effect(
    event: WeatherStopEvent,
    *,
    fixed: bool = False,
    part_time: bool = False,
    hired: date | None = date(2026, 1, 1),
    has_chain: bool = True,
) -> EventEffect:
    """Use a real Area 2 agricultural request.

    Returns:
        The effect of the farm handler alone.
    """
    req = _req(
        event.event_date.month,
        event,
        slug="operai-agricoli-florovivaisti",
        level="Area2",
    )
    req = replace(
        req,
        employer=EmployerProfile(headcount=Headcount(10), subsector="agricoli"),
        employment_period=EmploymentPeriod(hired) if hired is not None else None,
        weekly_hours=WeeklyHours(D(24)) if part_time else None,
        full_time_weekly_hours=WeeklyHours(D(39)) if part_time else None,
    )
    if fixed:
        req = replace(
            req,
            contract_type=FixedTerm(renewals=0),
            ordinary_hours_worked=ContributableHours(D(100)),
        )
    ctx = event_context(req)
    terms = present(ctx.insured)
    if not has_chain:
        terms = replace(terms, hourly_chain=None)
    return farm_stop(event, terms, present(present(terms.rules).farm_stop), ctx)


def _stop(
    month: int,
    day: int,
    hours: str = "6.5",
    *,
    used: int | None = 0,
    other: bool = False,
    before: Decimal | None = None,
    pending: int = 0,
) -> WeatherStopEvent:
    """Build a single stopped day.

    Returns:
        The event in 2026 with the stated CISOA facts.
    """
    return WeatherStopEvent(
        (WeatherStopDay(date(2026, month, day), D(hours)),),
        D(pending),
        days_in_year=used,
        other_cause=other,
        daily_pay_before=before,
    )


@pytest.mark.parametrize(
    ("event", "fixed", "field", "message"),
    [
        (
            _stop(3, 10, pending=1),
            False,
            "WeatherStopEvent.pending_hours",
            "only for a building site, the CISOA is advanced whole",
        ),
        (_stop(3, 8), False, _DAYS, "no CISOA is due on a Sunday (2026-03-08)"),
        (_stop(6, 2), False, _DAYS, "no CISOA is due on a paid holiday (2026-06-02)"),
        (
            _stop(3, 10, "6.49"),
            False,
            _DAYS,
            "the CISOA is due for a whole day of 6.50 hours (2026-03-10)",
        ),
        (
            _stop(7, 20, "3.24"),
            False,
            _DAYS,
            "the CISOA is due for half a day of 6.50 hours (2026-07-20)",
        ),
        (
            _stop(3, 10, used=90),
            False,
            _DAYS,
            "the CISOA lasts 90 days a year and 90 are used",
        ),
        (
            _stop(6, 30),
            True,
            _DAYS,
            (
                "a fixed-term worker has the CISOA only for the weather stops "
                "from 2026-07-01 to the eve of 2027-01-01: "
                "leave the hours out of those worked"
            ),
        ),
    ],
    ids=[
        "pending",
        "sunday",
        "holiday",
        "short-advance",
        "short-direct",
        "91st-day",
        "fixed-before-july",
    ],
)
def test_refuses_days_outside_cisoa(
    event: WeatherStopEvent, field: str, message: str, *, fixed: bool
) -> None:
    """The handler identifies the offending field and the applicable CISOA rule."""
    with pytest.raises(InvalidInputError) as error:
        _effect(event, fixed=fixed)
    assert (error.value.field, error.value.feature) == (field, "weather_stop")
    assert str(error.value) == f"{field}: {message}"


@pytest.mark.parametrize(("hours", "used"), [("6.50", 89), ("6.51", 88)])
def test_advance_and_ccnl_top_up(hours: str, used: int) -> None:
    """A whole day is 1330.25/26; CISOA adds ratei then takes 80% of 94.16%."""
    effect = _effect(_stop(3, 10, hours, used=used))
    # Art. 64: 10% of the contractual day. INPS includes 2 extra months.
    daily = D("1330.25") / 26
    lost = daily.quantize(D(".01"))
    advance = (daily * 14 / 12 * D(".80") * D(".9416")).quantize(D(".01"))
    top_up = (daily / 10).quantize(D(".01"))
    assert [(i.kind, i.amount, i.quantity) for i in effect.items] == [
        ("absence_deduction", lost, D(1)),
        ("maternity_item", advance, D(1)),
        ("absence_integration_item", top_up, D(1)),
    ]
    assert [i.item_id for i in effect.items] == [
        "evt0_days",
        "evt0_inps",
        "evt0_top_up",
    ]
    assert (effect.tfr_delta, effect.cover) == (D(0), DayCover.INSURER)
    (decision,) = effect.decisions
    assert (decision.capability, decision.status, decision.reason_code) == (
        "weather_stop",
        CalculationStatus.FINAL,
        "ccnl_treatment_applied",
    )
    assert decision.rule.endswith("work_rules.insured_absence.farm_stop")
    assert decision.rule_version
    assert decision.source is not None
    assert decision.inputs == {
        "days": D(1),
        "deduction": lost,
        "advance": advance,
        "contractual_wage": lost,
        "top_up": top_up,
    }
    assert decision.amount == advance + top_up
    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.cause, issue.blocks) == (
        "farm_stop_requirement",
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
        False,
    )
    assert "more than 180 days of work a year at the same firm" in issue.message
    assert "six months" not in issue.message
    assert (issue.capability, issue.message) == ("weather_stop", _REQUIREMENT)


@pytest.mark.parametrize("hours", ["3.25", "3.26"])
def test_direct_half_day_for_fixed_term(hours: str) -> None:
    """From 1 July INPS pays a fixed-term half day; the employer adds 10% and TFR."""
    effect = _effect(_stop(7, 1, hours, used=90), fixed=True)
    # 1398.09/26/2 is 26.89 of hypothetical pay and 2.69 of top-up.
    (item,) = effect.items
    assert item.kind == "absence_integration_item"
    assert (item.amount, item.absence_days) == (
        D("2.69"),
        D(".5"),
    )
    assert effect.tfr_delta == D("26.89")
    assert effect.issues == []
    (decision,) = effect.decisions
    assert (decision.reason_code, decision.inputs["advance"], decision.amount) == (
        "paid_by_inps",
        D(0),
        D("2.69"),
    )


def test_part_time_schedule_and_contractual_wage() -> None:
    """24/39 of a six-day week: two hours are half a day, paid on 24/39 of the wage."""
    effect = _effect(_stop(7, 20, "2"), part_time=True)
    (decision,) = effect.decisions
    assert decision.inputs["days"] == D(".5")
    # 1398.09 x 24/39 / 26 / 2 x 10% rounds to 1.65.
    assert (decision.inputs["deduction"], decision.amount, effect.tfr_delta) == (
        D("16.55"),
        D("1.65"),
        D(0),
    )


@pytest.mark.parametrize(
    ("day", "hired", "blocks"),
    [
        (14, date(2026, 1, 1), False),
        (15, date(2026, 1, 1), False),
        (16, date(2026, 1, 1), True),
        (16, date(2026, 4, 1), False),
        (16, None, True),
    ],
)
def test_unstated_days_only_block_if_ninety_could_be_exceeded(
    day: int, hired: date | None, *, blocks: bool
) -> None:
    """April 14-16 are possible days 89-91 since January, excluding Sundays."""
    effect = _effect(_stop(4, day, used=None), hired=hired)
    assert [(i.code, i.blocks) for i in effect.issues] == [
        *([("farm_stop_days_unknown", True)] if blocks else []),
        ("farm_stop_requirement", False),
    ]
    if blocks:
        issue = effect.issues[0]
        assert (issue.status, issue.fact) == (
            CalculationStatus.INCOMPLETE,
            "days_in_year",
        )
        assert "90 days a year" in issue.message
        assert issue.capability == "weather_stop"


@pytest.mark.parametrize("before", [None, D(50)])
def test_advance_after_minimum_changes(before: Decimal | None) -> None:
    """June raises the minimum; the advance uses the earlier wage if supplied."""
    effect = _effect(_stop(6, 10, before=before))
    (decision,) = effect.decisions
    daily = D("1398.09") / 26 if before is None else before
    advance = (daily * 14 / 12 * D(".80") * D(".9416")).quantize(D(".01"))
    assert decision.inputs["advance"] == advance
    assert [(i.code, i.blocks) for i in effect.issues] == [
        ("farm_stop_requirement", False),
        *([("farm_stop_pay_before_unknown", True)] if before is None else []),
    ]
    if before is None:
        issue = effect.issues[1]
        assert (issue.fact, issue.status, issue.cause) == (
            "daily_pay_before",
            CalculationStatus.PROVISIONAL,
            IssueCause.FACT,
        )
        assert "the pay of this month is used" in issue.message
        assert issue.capability == "weather_stop"
        assert issue.message.startswith(
            "INPS measures the CISOA on the pay of the month before, "
            "when the minimo was another:"
        )


def test_other_cause_still_advanced_in_july() -> None:
    """The direct window is for weather only; other causes add the six-month warning."""
    effect = _effect(_stop(7, 20, other=True))
    (issue,) = effect.issues
    assert (issue.code, issue.blocks) == ("farm_stop_requirement", False)
    assert issue.message == (
        _REQUIREMENT
        + "; past six months in a row a ceiling applies, which the run does not read"
    )
    (decision,) = effect.decisions
    assert decision.inputs["advance"] == (
        D("1398.09") / 26 * 14 / 12 * D(".80") * D(".9416")
    ).quantize(D(".01"))


def test_two_direct_stops_add_a_half_day_and_a_whole_day() -> None:
    """3.25 + 6.50 hours give 1.5 days, 1398.09 x 1.5/26 = 80.66 of TFR pay."""
    event = _stop(7, 1, "3.25")
    event = replace(
        event, days=(*event.days, WeatherStopDay(date(2026, 7, 2), D("6.50")))
    )
    effect = _effect(event, fixed=True)
    (decision,) = effect.decisions
    assert decision.inputs["days"] == D("1.5")
    assert (effect.tfr_delta, decision.amount) == (D("80.66"), D("8.07"))


def test_advance_can_use_monthly_pay_without_a_contractual_wage_chain() -> None:
    """1330.25/26 is still deducted; CISOA is 51.163... x 14/12 x 80% x 94.16%."""
    effect = _effect(_stop(3, 10), has_chain=False)
    assert [(i.kind, i.amount) for i in effect.items] == [
        ("absence_deduction", D("51.16")),
        ("maternity_item", D("44.96")),
    ]
    (decision,) = effect.decisions
    assert decision.inputs["top_up"] == 0
