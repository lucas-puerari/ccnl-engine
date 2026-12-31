"""Direct checks of weather-stop validation, valuation and postings."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.weather import handlers
from italian_payroll_engine.absence.insured.weather.inputs import (
    WeatherStopDay,
    WeatherStopEvent,
)
from italian_payroll_engine.absence.insured.weather.services import WeatherTerms
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.facade import AbsenceIntegrationItem, MaternityItem
from italian_payroll_engine.types import present
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_D = Decimal
_MARCH = date(2026, 3, 1)
_LAST = date(2026, 3, 31)
_EVENT = WeatherStopEvent(
    (
        WeatherStopDay(date(2026, 3, 3), _D(8), _D(3)),
        WeatherStopDay(date(2026, 3, 4), _D(2), _D(2)),
        WeatherStopDay(date(2026, 3, 5), _D(6)),
    ),
    pending_hours=_D(148),
)


def _context(maximum: str, *, partial: bool = False) -> _EventHandlerCtx:
    """Use a 15 gross hour with 14.25 retained in TFR.

    Returns:
        The insured event context with controlled guarantee rates.
    """
    ctx = context()
    insured = ctx.insured
    assert insured is not None
    work = load_ccnl("edilizia-ance").work_rules
    assert work is not None
    assert work.insured_absence is not None
    rules = work.insured_absence.weather_stop
    assert rules is not None
    weather = WeatherTerms(rules, _D(15), _D("14.25"), _D(40), 5, _MARCH)
    start = date(2026, 4, 1) if maximum == "future" else _MARCH
    missing = maximum == "gap"
    row = ValidityPeriod(
        valid_from=start,
        valid_until=None,
        value=None if missing else _D(1760 if maximum == "future" else maximum),
        gap_kind=SalaryGapKind.MISSING if missing else None,
    )
    wage = insured.rates.wage_guarantee.model_copy(
        update={
            "rate": _D(".8"),
            "worker_share": _D(".1"),
            "weather_maximum": TimeSeries(periods=(row,)),
        }
    )
    rates = insured.rates.model_copy(update={"wage_guarantee": wage})
    return replace(
        ctx,
        insured=replace(
            insured,
            employed=(date(2026, 3, 2) if partial else _MARCH, _LAST),
            weather=weather,
            rules=work.insured_absence,
            rates=rates,
            rule="ccnl/fixture",
            rule_version="1",
        ),
    )


@pytest.mark.parametrize(
    ("maximum", "partial", "hourly", "advance", "site", "amount"),
    [
        ("1760", False, "10", "18", "15", "33"),
        ("5000", False, "12", "21.60", "9", "30.60"),
        ("1760", True, "10.15", "18.28", "14.54", "32.82"),
    ],
)
def test_weather_posting(
    maximum: str, *, partial: bool, hourly: str, advance: str, site: str, amount: str
) -> None:
    """Two hours advanced at 90%; three on-site hours at the gross difference."""
    ctx = _context(maximum, partial=partial)
    terms = present(present(ctx.insured).weather)
    result = handlers._handle_weather_stop(_EVENT, ctx)
    insurer, employer = result.items
    assert insurer.item_id == f"{ctx.evt_id}_inps"
    assert employer.item_id == f"{ctx.evt_id}_site"
    assert isinstance(insurer, MaternityItem)
    assert isinstance(employer, AbsenceIntegrationItem)
    assert (insurer.amount, insurer.absence_days) == (_D(advance), _D(2))
    assert (employer.amount, employer.absence_days) == (_D(site), _D(3))
    assert (result.inps_delta, result.irpef_delta, result.tfr_delta, result.cover) == (
        _D(site),
        _D(amount),
        _D(228),
        DayCover.INSURER,
    )
    (decision,) = result.decisions
    assert (
        decision.rule,
        decision.rule_version,
        decision.reason_code,
        decision.status,
    ) == (
        "ccnl/fixture.weather_stop",
        "1",
        "ccnl_treatment_applied",
        CalculationStatus.FINAL,
    )
    assert decision.amount == _D(amount)
    assert decision.source == terms.rules.provenance.location
    assert dict(decision.inputs) == {
        "hours": _D(16),
        "pending_hours": _D(148),
        "advanced_hours": _D(2),
        "hour_pay": _D(15),
        "hour_integration": _D(hourly),
        "advance": _D(advance),
        "on_site_hours": _D(3),
        "employer_difference": _D(site),
    }
    (issue,) = result.issues
    assert (issue.code, issue.fact, issue.status, issue.blocks) == (
        "weather_stop_on_site_unknown",
        "on_site",
        CalculationStatus.INCOMPLETE,
        True,
    )


@pytest.mark.parametrize(
    ("case", "code"),
    [
        ("gap", "weather_stop_maximum_unknown"),
        ("future", "weather_stop_maximum_unknown"),
        ("no_terms", "weather_stop_not_modelled"),
    ],
)
def test_unsupported_stops_post_only_an_issue(case: str, code: str) -> None:
    """No wage guarantee can be valued without both a clause and a maximum."""
    ctx = _context("1760" if case == "no_terms" else case)
    insured = ctx.insured
    assert insured is not None
    if case == "no_terms":
        ctx = replace(ctx, insured=replace(insured, weather=None))
    result = handlers._handle_weather_stop(_EVENT, ctx)
    (issue,) = result.issues
    assert (issue.code, issue.fact, issue.capability) == (code, None, "weather_stop")
    assert (issue.status, issue.cause, issue.blocks) == (
        CalculationStatus.INCOMPLETE,
        IssueCause.RULE,
        True,
    )
    assert not result.items
    assert not result.decisions


@pytest.mark.parametrize(
    "case",
    [
        "other_cause",
        "days_in_year",
        "daily_pay_before",
        "short",
        "too_many",
        "no_insured",
        "no_span",
    ],
)
def test_invalid_facts(case: str) -> None:
    """Check invalid site facts and the two span guards before dispatch."""
    ctx = _context("1760")
    event, field = _EVENT, f"WeatherStopEvent.{case}"
    if case == "other_cause":
        event = replace(event, other_cause=True)
    elif case == "days_in_year":
        event = replace(event, days_in_year=0)
    elif case == "daily_pay_before":
        event = replace(event, daily_pay_before=_D(1))
    elif case in {"short", "too_many"}:
        field = "WeatherStopEvent.days"
        stops = (
            (WeatherStopDay(_MARCH, _D(".5")),)
            if case == "short"
            else tuple(WeatherStopDay(date(2026, 3, d), _D(23)) for d in range(1, 9))
        )
        event = replace(event, days=stops)
    else:
        field = "WeatherStopEvent"
        insured = ctx.insured
        assert insured is not None
        ctx = replace(
            ctx,
            insured=None if case == "no_insured" else replace(insured, employed=None),
        )
    with pytest.raises(InvalidInputError) as caught:
        handlers._handle_weather_stop(event, ctx)
    assert (caught.value.code, caught.value.field, caught.value.feature) == (
        "invalid_input",
        field,
        "weather_stop",
    )


def test_stated_zero_site_hours_do_not_ask_for_a_fact() -> None:
    """The long stop was spent off-site and gets just the INPS advance."""
    event = WeatherStopEvent((WeatherStopDay(date(2026, 3, 5), _D(6), _D(0)),))
    result = handlers._handle_weather_stop(event, _context("1760"))
    (item,) = result.items
    assert (item.kind, item.amount) == ("maternity_item", _D(54))
    assert not result.issues


def test_farm_clause_is_dispatched_before_site_checks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The CISOA branch receives the original farm event and terms."""
    ctx = _context("1760")
    insured = ctx.insured
    assert insured is not None
    work = load_ccnl("operai-agricoli-florovivaisti").work_rules
    assert work is not None
    rules = work.insured_absence
    assert rules is not None
    assert rules.farm_stop is not None
    insured = replace(insured, rules=rules, weather=None)
    ctx = replace(ctx, insured=insured)
    event = replace(_EVENT, days_in_year=0)
    settled = EventEffect(tfr_delta=_D(15))
    farm = Mock(return_value=settled)
    monkeypatch.setattr(handlers, "farm_stop", farm)
    assert handlers._handle_weather_stop(event, ctx) is settled
    farm.assert_called_once_with(event, insured, rules.farm_stop, ctx)
