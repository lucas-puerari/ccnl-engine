"""Direct checks of standby rule selection and payment rates."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import StandbyEvent, StandbyKind
from italian_payroll_engine.working_time.standby.handlers import (
    StandbyTerms,
    _band_pay,
    _flat_pay,
    _rules_of,
    _turn_pay,
)
from italian_payroll_engine.working_time.standby.models import StandbyRules
from tests.unit.italian_payroll_engine.working_time.standby.test_handlers import (
    _BEFORE,
    _DAY,
    _band,
    _constant,
)


@pytest.mark.parametrize(
    "scenario", ["no_terms", "no_rules", "no_band", "band", "turn"]
)
def test_rules_of(scenario: str) -> None:
    """A turn takes precedence over a band, and a missing rule carries context."""
    band = _band()
    rules = StandbyRules(
        bands=(band,),
        call_fee=_constant("2"),
        in_tfr_base=False,
        turn_rate=_constant("30") if scenario == "turn" else None,
    )
    level = "Z" if scenario == "no_band" else "A"
    terms = StandbyTerms(
        None if scenario == "no_rules" else rules, level, "sample", "v2"
    )
    event = StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(3))
    if scenario in {"band", "turn"}:
        assert _rules_of(event, terms) == (rules, band if scenario == "band" else None)
        return
    with pytest.raises(MissingRuleError) as raised:
        _rules_of(event, None if scenario == "no_terms" else terms)
    error = raised.value
    assert (error.as_of, error.feature, error.ruleset, error.remediation) == (
        _DAY,
        "standby",
        None if scenario == "no_terms" else "sample",
        "pay the standby as a bonus with the CCNL amount",
    )
    assert error.detail == (
        "level 'Z' is in no standby band of the CCNL"
        if scenario == "no_band"
        else "the CCNL of the run has no standby rates"
    )


@pytest.mark.parametrize(
    ("day", "hours", "minimum", "calls", "expected"),
    [
        (_BEFORE, "4", "3", 0, "20.00"),
        (_DAY, "4", "3", 0, "22.00"),
        (_DAY, "3", "3", 0, "18.00"),
        (_DAY, "6", "3", 0, "30.00"),
        (_DAY, "2", "3", 0, None),
        (_DAY, "7", "3", 0, None),
        (_DAY, "4", None, 0, None),
        (_DAY, "4", "3", 1, None),
    ],
)
def test_turn_pay(
    day: date,
    hours: str,
    minimum: str | None,
    calls: int,
    expected: str | None,
) -> None:
    """Five per hour, 10% more for short turns from July, with an 18 floor."""
    rules = StandbyRules(
        in_tfr_base=False,
        turn_rate=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=_BEFORE,
                    valid_until=None,
                    value=Decimal(30),
                ),
            )
        ),
        turn_hours=Decimal(6),
        minimum_turn_hours=None if minimum is None else Decimal(minimum),
        short_turn_premium=Decimal("0.10"),
        short_turn_premium_from=_DAY,
        minimum_turn_pay=Decimal(18),
    )
    event = StandbyEvent(day, StandbyKind.HOURS, Decimal(hours), calls)
    if expected is not None:
        assert _turn_pay(event, rules, "sample") == (Decimal(5), Decimal(expected))
        return
    with pytest.raises(MissingRuleError) as raised:
        _turn_pay(event, rules, "sample")
    error = raised.value
    assert (error.as_of, error.feature, error.ruleset) == (day, "standby", "sample")
    assert (
        error.detail
        == "the CCNL turn rate requires a permitted turn duration without calls"
    )
    assert (
        error.remediation
        == "state a permitted on-call turn; report interventions separately"
    )


@pytest.mark.parametrize(
    ("kind", "label", "rate", "calls", "expected"),
    [
        (
            StandbyKind.RESIDENTIAL_DAY,
            "a day of residential standby",
            "5.005",
            0,
            "15.02",
        ),
        (StandbyKind.RESIDENTIAL_DAY, "a day of residential standby", "5.005", 1, None),
        (
            StandbyKind.RESIDENTIAL_MONTH,
            "a month of residential standby",
            None,
            0,
            None,
        ),
    ],
)
def test_flat_pay(
    kind: StandbyKind,
    label: str,
    rate: str | None,
    calls: int,
    expected: str | None,
) -> None:
    """Round after multiplication, and reject absent rates or calls."""
    rules = StandbyRules(
        in_tfr_base=False,
        turn_rate=_constant("30"),
        residential_day_rate=None if rate is None else _constant(rate),
    )
    event = StandbyEvent(_DAY, kind, Decimal(3), calls)
    if expected is not None:
        assert rate is not None
        assert _flat_pay(event, rules, "sample") == (Decimal(rate), Decimal(expected))
        return
    with pytest.raises(MissingRuleError) as raised:
        _flat_pay(event, rules, "sample")
    error = raised.value
    assert (error.as_of, error.feature, error.ruleset, error.remediation) == (
        _DAY,
        "standby",
        "sample",
        "report the work of a call as overtime with its own event",
    )
    assert error.detail == f"the CCNL pays no flat amount for {label} with no calls"


@pytest.mark.parametrize(
    "scenario", ["hour", "holiday_hour", "month", "no_divisor", "fee_gap"]
)
def test_band_pay(scenario: str) -> None:
    """Hourly pay divides the day rate, not the call fee; gaps identify the rule."""
    band = _band()
    fee = (
        _constant("2.003")
        if scenario != "fee_gap"
        else TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 7, 2),
                    valid_until=None,
                    value=Decimal(2),
                ),
            )
        )
    )
    rules = StandbyRules(
        bands=(band,),
        call_fee=fee,
        in_tfr_base=False,
        hourly_divisor=None if scenario == "no_divisor" else Decimal(5),
    )
    kind = {
        "holiday_hour": StandbyKind.HOLIDAY_HOURS,
        "month": StandbyKind.MONTH,
    }.get(scenario, StandbyKind.HOURS)
    event = StandbyEvent(_DAY, kind, Decimal(5))
    if scenario == "hour":
        assert _band_pay(event, rules, band, "sample") == (
            Decimal("1.001"),
            Decimal("5.01"),
            Decimal("2.003"),
        )
        return
    with pytest.raises(MissingRuleError) as raised:
        _band_pay(event, rules, band, "sample")
    error = raised.value
    assert (error.as_of, error.feature, error.ruleset) == (_DAY, "standby", "sample")
    assert (
        error.detail
        == {
            "holiday_hour": (
                "the CCNL sets no pay for an hour of standby on a holiday: state days"
            ),
            "month": "the CCNL sets no pay for a month of standby: state days",
            "no_divisor": (
                "the CCNL pays standby by the day only: state days, not hours"
            ),
            "fee_gap": "the rule starts on 2026-07-02",
        }[scenario]
    )
