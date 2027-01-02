"""Every field of the item, posting and decision of a refunded expense."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import (
    EventEffect,
    FringeThreshold,
    _EventHandlerCtx,
)
from italian_payroll_engine.events import (
    DocumentedRefund,
    FuelMileage,
    TravelAllowanceEvent,
)
from italian_payroll_engine.pay_item.facade import CompetencePeriod, TravelAllowanceItem
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.travel.handlers import _handle_travel_allowance
from italian_payroll_engine.variable_pay.travel.models import TravelTerms

_DAY = date(2026, 3, 10)
_FIAVET = "agenzie-viaggio-fiavet"


def _context(agreement: str | None) -> _EventHandlerCtx:
    work = None if agreement is None else load_ccnl(agreement).work_rules
    return _EventHandlerCtx(
        evt_id="refund",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=_DAY,
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=_DAY),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        travel_allowance=load_variable_pay_rules(2026).travel_allowance,
        ccnl_travel=None if work is None else TravelTerms(work.travel_allowance, "t"),
    )


def _refund(code: str, amount: str, exempt: str) -> TravelAllowanceEvent:
    refund = DocumentedRefund(code, Decimal(amount), Decimal(exempt))
    return TravelAllowanceEvent(_DAY, 3, True, "none", documented_refund=refund)


def test_decision_names_the_clause_and_the_rounded_split() -> None:
    """EUR 135.555 is paid as 135.56 and EUR 100.004 exempt as 100.00."""
    work = load_ccnl(_FIAVET).work_rules
    assert work is not None
    assert work.travel_allowance is not None
    ctx = _context(_FIAVET)
    effect = _handle_travel_allowance(
        _refund("mission_expenses", "135.555", "100.004"), ctx
    )
    (decision,) = effect.decisions
    assert decision.capability == "travel_allowance"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "documented_expense_refund"
    assert (
        decision.rule
        == "work_rules.travel_allowance.documented_refunds.mission_expenses"
    )
    assert decision.rule_version == ctx.hourly.version
    clause = work.travel_allowance.documented_refunds["mission_expenses"]
    assert decision.source == clause.location
    assert dict(decision.inputs) == {
        "refund_code": "mission_expenses",
        "expense": Decimal("135.56"),
        "exempt": Decimal("100.00"),
    }
    assert decision.amount == Decimal("35.56")
    assert effect.items[0].quantity == Decimal(3)


def test_unknown_clause_names_the_day_and_the_feature() -> None:
    """The error carries the event date, the feature and the code asked for."""
    ctx = _context(_FIAVET)
    with pytest.raises(MissingRuleError) as raised:
        _handle_travel_allowance(_refund("unknown", "10", "0"), ctx)
    assert "no documented refund clause 'unknown'" in str(raised.value)
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "travel_allowance"


def _meals(agreement: str | None, *, outside: bool) -> EventEffect:
    event = TravelAllowanceEvent(
        _DAY,
        3,
        outside,
        "one",
        mission_hours=Decimal(13),
        eligible_meal_expenses=Decimal(50),
    )
    return _handle_travel_allowance(event, _context(agreement))


@pytest.mark.parametrize(
    ("outside", "taxable"), [(True, "0"), (False, "132.78")], ids=["away", "local"]
)
def test_meal_refund_of_three_days(outside: bool, taxable: str) -> None:
    """3 x 44.26 = EUR 132.78, taxed in full only inside the municipality."""
    effect = _meals("sanita-aran", outside=outside)
    (item,) = effect.items
    assert isinstance(item, TravelAllowanceItem)
    assert item.amount == effect.intents[0].amount == Decimal("132.78")
    assert item.taxable_amount == Decimal(taxable)
    assert item.exempt_amount == Decimal("132.78") - Decimal(taxable)
    assert effect.inps_delta == effect.irpef_delta == Decimal(taxable)
    (decision,) = effect.decisions
    assert decision.reason_code == "documented_meal_refund"
    assert dict(decision.inputs) == {
        "meal_reimbursement": Decimal("132.78"),
        "outside_municipality": str(outside).lower(),
    }
    assert decision.amount == Decimal(taxable)


@pytest.mark.parametrize("agreement", [None, _FIAVET])
def test_meal_refund_without_a_clause(agreement: str | None) -> None:
    """No contract terms, or terms without a meal cap, cannot price a receipt."""
    with pytest.raises(MissingRuleError) as raised:
        _meals(agreement, outside=True)
    assert "the CCNL has no documented meal cap" in str(raised.value)
    assert raised.value.detail == "the CCNL has no documented meal cap"
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "travel_allowance"


@pytest.mark.parametrize(
    ("agreement", "special", "message"),
    [
        (
            None,
            False,
            "the CCNL of the run has no travel allowance amounts: state daily_amount",
        ),
        (
            "afam-aran",
            False,
            "the CCNL of the run has no travel allowance amounts: state daily_amount",
        ),
        (_FIAVET, True, "the CCNL has no special mission allowance"),
    ],
)
def test_daily_amount_without_a_rule(
    agreement: str | None, special: bool, message: str
) -> None:
    """The error of an unpriced day carries its date and its feature."""
    event = TravelAllowanceEvent(_DAY, 1, True, "none", special_mission=special)
    with pytest.raises(MissingRuleError) as raised:
        _handle_travel_allowance(event, _context(agreement))
    assert message in str(raised.value)
    assert raised.value.detail == message
    assert raised.value.as_of == _DAY
    assert raised.value.feature == "travel_allowance"


@pytest.mark.parametrize(("ceiling", "taxable"), [("42.00", "0.00"), ("41.99", "0.01")])
def test_fuel_refund_decision_uses_its_own_rule_and_exemption(
    ceiling: str, taxable: str
) -> None:
    """A 100 km trip returns 36 fuel plus 6 tolls; only the exemption is capped."""
    agreement = "sanita-privata-aiop-aris"
    work = load_ccnl(agreement).work_rules
    assert work is not None
    assert work.travel_allowance is not None
    rule = work.travel_allowance.fuel_mileage
    assert rule is not None
    event = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "none",
        distance_km=Decimal(100),
        fuel_mileage=FuelMileage(
            fuel_price=Decimal("1.8"), tolls=Decimal(6), exempt_limit=Decimal(ceiling)
        ),
    )
    effect = _handle_travel_allowance(event, _context(agreement))
    (decision,) = effect.decisions
    assert decision.rule == "work_rules.travel_allowance.fuel_mileage"
    assert decision.reason_code == "fuel_mileage_refund"
    assert decision.source == rule.provenance.location
    assert decision.amount == Decimal(taxable)
    assert effect.items[0].amount == effect.intents[0].amount == Decimal("42.00")
