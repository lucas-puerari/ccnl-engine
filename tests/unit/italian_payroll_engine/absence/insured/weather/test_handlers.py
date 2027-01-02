"""Weather-stop valuation and input limits at the event handler."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.weather.handlers import _handle_weather_stop
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WeatherStopDay, WeatherStopEvent
from italian_payroll_engine.inputs import ContributableHours, EmploymentPeriod
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

D = Decimal
_DAY = date(2026, 3, 11)
# ANCE level 3: minimum, contingenza, EDR, and 23.45% on the first two.
_HOUR = (D("1971.72") * D("1.2345") + D("10.33")) / 173


def _site_context(
    event: WeatherStopEvent, *, level: str = "3", partial: bool = False
) -> _EventHandlerCtx:
    """Use the March ANCE schedule, with an optional mid-month hire.

    Returns:
        The event context with the actual building-site terms.
    """
    req = replace(
        _req(3, event, slug="edilizia-ance", level=level),
        ordinary_hours_worked=ContributableHours(D(0)),
        employment_period=EmploymentPeriod(date(2026, 3, 10)) if partial else None,
    )
    return event_context(req)


def _stop(hours: str, *, site: Decimal | None = None) -> WeatherStopEvent:
    """Return a March stop with the given hours and time spent on site.

    Returns:
        One stopped day, with two advance hours still available under art. 9.
    """
    return WeatherStopEvent((WeatherStopDay(_DAY, D(hours), site),), D(148))


@pytest.mark.parametrize("partial", [False, True])
def test_advance_uses_the_capped_hour_and_site_pay_makes_up_the_difference(
    *, partial: bool
) -> None:
    """ANCE arts. 8-9: advance 2 of 8 stopped hours, and top up 3 hours on site."""
    event = _stop("8", site=D(3))
    ctx = _site_context(event, partial=partial)
    effect = _handle_weather_stop(event, ctx)
    # INPS msg. 17610/2012: a partial month uses Mon-Sat at 40/6.
    workable = 26 * D(40) / 6 if partial else D(22 * 8)
    covered = D("1708.44") / workable
    advance = (2 * covered * D(".9416")).quantize(D(".01"))
    difference = (3 * (_HOUR - covered)).quantize(D(".01"))
    insurer, employer = effect.items
    assert insurer.kind == "maternity_item"
    assert employer.kind == "absence_integration_item"
    assert (insurer.amount, insurer.absence_days) == (advance, D(2))
    assert (employer.amount, employer.absence_days) == (difference, D(3))
    assert (effect.inps_delta, effect.irpef_delta, effect.cover) == (
        difference,
        advance + difference,
        DayCover.INSURER,
    )
    # Art. 33 excludes the EDR from TFR, but counts all eight stopped hours.
    assert effect.tfr_delta == ((_HOUR - D("10.33") / 173) * 8).quantize(D(".01"))
    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule.endswith("work_rules.insured_absence.weather_stop")
    assert decision.rule_version
    assert decision.source is not None
    assert decision.reason_code == "ccnl_treatment_applied"
    assert decision.inputs == {
        "hours": D(8),
        "pending_hours": D(148),
        "advanced_hours": D(2),
        "hour_pay": _HOUR.quantize(D(".01")),
        "hour_integration": covered.quantize(D(".01")),
        "advance": advance,
        "on_site_hours": D(3),
        "employer_difference": difference,
    }
    assert decision.amount == advance + difference
    assert not effect.issues


def test_wages_below_the_ceiling_take_eighty_percent() -> None:
    """Level 1 earns 11.6928 per hour, so 80% is below 1708.44/176."""
    event = _stop("4", site=D(4))
    effect = _handle_weather_stop(event, _site_context(event, level="1"))
    advance = (D("11.6928") * D(".8") * D(".9416") * 2).quantize(D(".01"))
    difference = (D("11.6928") * D(".2") * 4).quantize(D(".01"))
    assert {i.kind: i.amount for i in effect.items} == {
        "maternity_item": advance,
        "absence_integration_item": difference,
    }


@pytest.mark.parametrize("hours", ["1.99", "2", "2.01"])
def test_unknown_time_on_site_only_blocks_after_two_hours(hours: str) -> None:
    """Art. 8 requires the on-site time only when the stop exceeds two hours."""
    event = _stop(hours)
    effect = _handle_weather_stop(event, _site_context(event))
    (item,) = effect.items
    assert item.kind == "maternity_item"
    assert item.amount == (
        D("1708.44") / 176 * min(D(hours), D(2)) * D(".9416")
    ).quantize(D(".01"))
    if hours == "2.01":
        (issue,) = effect.issues
        assert (issue.code, issue.fact, issue.status, issue.blocks) == (
            "weather_stop_on_site_unknown",
            "on_site",
            CalculationStatus.INCOMPLETE,
            True,
        )
        assert "1 day(s) of a long stop from 2026-03-11" in issue.message
    else:
        assert not effect.issues


@pytest.mark.parametrize(
    ("case", "code", "words"),
    [
        ("no_clause", "weather_stop_not_modelled", "no clause on the weather stops"),
        (
            "gap",
            "weather_stop_maximum_unknown",
            "no monthly maximum of the wage guarantee on 2026-03-01",
        ),
        (
            "future",
            "weather_stop_maximum_unknown",
            "no monthly maximum of the wage guarantee on 2026-03-01",
        ),
    ],
)
def test_no_posting_if_a_rule_is_missing(case: str, code: str, words: str) -> None:
    """No clause or no published maximum gives a blocking rule issue, not pay."""
    event = _stop("4")
    ctx = _site_context(event) if case != "no_clause" else event_context(_req(3, event))
    if case != "no_clause":
        terms = present(ctx.insured)
        row = ValidityPeriod(
            valid_from=date(2026, 4 if case == "future" else 3, 1),
            valid_until=None,
            value=D("1708.44") if case == "future" else None,
            gap_kind=None if case == "future" else SalaryGapKind.MISSING,
        )
        guarantee = terms.rates.wage_guarantee.model_copy(
            update={"weather_maximum": TimeSeries(periods=(row,))}
        )
        rates = terms.rates.model_copy(update={"wage_guarantee": guarantee})
        ctx = replace(ctx, insured=replace(terms, rates=rates))
    effect = _handle_weather_stop(event, ctx)
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.cause, issue.status, issue.blocks) == (
        code,
        IssueCause.RULE,
        CalculationStatus.INCOMPLETE,
        True,
    )
    assert words in issue.message


def _month_stop(last_hours: str) -> WeatherStopEvent:
    """Build a stop over every Mon-Fri workday of March.

    Returns:
        The event with eight hours each day except the given amount on the last.
    """
    weekdays = (
        date(2026, 3, i) for i in range(1, 32) if date(2026, 3, i).weekday() < 5
    )
    return WeatherStopEvent(
        tuple(
            WeatherStopDay(day, D(last_hours) if day.day == 31 else D(8), D(0))
            for day in weekdays
        )
    )


@pytest.mark.parametrize(
    ("event", "field", "words"),
    [
        (
            replace(_stop("4"), other_cause=True),
            "other_cause",
            "only for the CISOA of a farm worker",
        ),
        (
            replace(_stop("4"), days_in_year=0),
            "days_in_year",
            "only for the CISOA of a farm worker",
        ),
        (
            replace(_stop("4"), daily_pay_before=D(50)),
            "daily_pay_before",
            "only for the CISOA of a farm worker",
        ),
        (
            _stop(".49"),
            "days",
            "a stop of at most 0.5 hours in the day is not counted (2026-03-11)",
        ),
        (
            _stop(".5"),
            "days",
            "a stop of at most 0.5 hours in the day is not counted (2026-03-11)",
        ),
        (
            _month_stop("8.01"),
            "days",
            "176.01 hours of stop, the month holds 176",
        ),
    ],
    ids=[
        "other-cause",
        "year-to-date",
        "prior-pay",
        "below-minimum",
        "minimum",
        "past-month-hours",
    ],
)
def test_invalid_site_facts(event: WeatherStopEvent, field: str, words: str) -> None:
    """A site accepts neither farm facts, short stops nor hours beyond the month."""
    with pytest.raises(InvalidInputError) as error:
        _handle_weather_stop(event, _site_context(event))
    assert (error.value.field, error.value.feature) == (
        f"WeatherStopEvent.{field}",
        "weather_stop",
    )
    assert words in str(error.value)


@pytest.mark.parametrize("amount", [".51", "7.99", "8"])
def test_workable_limit_and_short_stop_boundary(amount: str) -> None:
    """Just over half an hour qualifies; up to the month's 176 hours are accepted."""
    event = _stop(amount, site=D(0)) if amount == ".51" else _month_stop(amount)
    effect = _handle_weather_stop(event, _site_context(event))
    (decision,) = effect.decisions
    assert decision.inputs["hours"] == (D(168) if D(amount) > 1 else D(0)) + D(amount)
    assert not effect.issues


def test_farm_days_use_cisoa_instead_of_building_site_rules() -> None:
    """The farm dispatch accepts days_in_year and produces a day deduction."""
    event = WeatherStopEvent((WeatherStopDay(_DAY, D("6.5")),), days_in_year=0)
    req = replace(
        _req(3, event, slug="operai-agricoli-florovivaisti", level="Area2"),
        employer=EmployerProfile(headcount=Headcount(10), subsector="agricoli"),
    )
    effect = _handle_weather_stop(event, event_context(req))
    (decision,) = effect.decisions
    assert decision.rule.endswith(".farm_stop")
    assert decision.inputs["days"] == D(1)
    assert decision.inputs["deduction"] == (D("1330.25") / 26).quantize(D(".01"))
    assert [(i.code, i.blocks) for i in effect.issues] == [
        ("farm_stop_requirement", False)
    ]
