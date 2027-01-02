"""Direct tests of documented meal caps and mutually exclusive mission inputs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock, patch

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.handlers import (
    _daily_amount,
    _meal_refund,
)
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.rules import band_daily_amount
from italian_payroll_engine.variable_pay.travel.validators import check_mission_payment
from italian_payroll_engine.working_time.travel.receipts.rules import meal_daily

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_DAY = date(2026, 3, 10)
_BLANK = CalculationDecision(
    capability="travel_allowance",
    status=CalculationStatus.FINAL,
    reason_code="blank",
    rule="blank",
    rule_version="2026",
)


def _clause() -> CcnlTravelAllowance:
    work = load_ccnl("sanita-aran").work_rules
    assert work is not None
    assert work.travel_allowance is not None
    return work.travel_allowance


@pytest.mark.parametrize(
    ("hours", "cost", "amount"),
    [("7", "25", "0"), ("9", "20", "20"), ("13", "50", "44.26")],
)
def test_meal_daily(hours: str, cost: str, amount: str) -> None:
    """The reimbursement is never above the receipt or the cap."""
    rule = _clause().mission_expenses
    assert rule is not None
    event = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "one",
        mission_hours=Decimal(hours),
        eligible_meal_expenses=Decimal(cost),
    )
    assert meal_daily(event, rule) == Decimal(amount)


def test_ordinary_duration_band_keeps_fixed_cash() -> None:
    """Separating mission expenses does not change ordinary band selection."""
    clause = _clause()
    mission = clause.mission_expenses
    assert mission is not None
    bands = clause.model_copy(
        update={"mission_expenses": None, "bands": mission.meal_caps}
    )
    terms = cast("TravelTerms", Mock(ruleset="test"))
    event = TravelAllowanceEvent(_DAY, 1, True, "none", hours_away=Decimal(13))
    assert band_daily_amount(event, bands, terms) == Decimal("44.26")


def test_meal_cap_requires_mission_duration() -> None:
    """An approved receipt alone does not choose the meal cap."""
    rule = _clause().mission_expenses
    assert rule is not None
    event = TravelAllowanceEvent(
        _DAY, 1, True, "one", eligible_meal_expenses=Decimal(25)
    )
    with pytest.raises(InvalidInputError, match="mission_hours"):
        meal_daily(event, rule)


def test_competing_mission_payments_are_rejected() -> None:
    """The special flat rate replaces actual expense reimbursements."""
    ordinary = TravelAllowanceEvent(_DAY, 1, True, "none")
    check_mission_payment(ordinary)
    with pytest.raises(InvalidInputError, match="not both"):
        TravelAllowanceEvent(
            _DAY,
            1,
            True,
            "one",
            eligible_meal_expenses=Decimal(20),
            special_mission=True,
        )


def test_optional_mission_clause_only_pays_the_special_rate_when_selected() -> None:
    """An ordinary trip must not earn the rate for unavailable facilities."""
    terms = Mock(spec=TravelTerms)
    terms.resolved.return_value = _clause()
    ordinary = TravelAllowanceEvent(_DAY, 1, True, "none")
    assert _daily_amount(ordinary, cast("TravelTerms", terms)) == 0
    terms.resolved.return_value = _clause().model_copy(
        update={"mission_expenses": None}
    )
    special = TravelAllowanceEvent(_DAY, 1, True, "none", special_mission=True)
    with pytest.raises(MissingRuleError, match="special mission"):
        _daily_amount(special, cast("TravelTerms", terms))


@pytest.mark.parametrize("available", ["no-terms", "no-rule", "no-cap"])
def test_meal_refund_requires_a_contractual_cap(available: str) -> None:
    """A documented expense is not interpreted as a flat travel allowance."""
    terms = None if available == "no-terms" else Mock(spec=TravelTerms)
    if terms is not None:
        terms.resolved.return_value = (
            _clause().model_copy(update={"mission_expenses": None})
            if available == "no-cap"
            else None
        )
    ctx = Mock(ccnl_travel=terms)
    event = TravelAllowanceEvent(
        _DAY, 1, True, "one", eligible_meal_expenses=Decimal(25)
    )
    with pytest.raises(MissingRuleError, match="documented meal cap"):
        _meal_refund(event, cast("_EventHandlerCtx", ctx))


@pytest.mark.parametrize("outside", [True, False])
def test_meal_refund_keeps_cash_but_taxes_local_receipts(*, outside: bool) -> None:
    """Two approved days at the capped amount are taxable only when local."""
    terms = Mock(spec=TravelTerms)
    terms.resolved.return_value = _clause()
    ctx = cast("_EventHandlerCtx", Mock(ccnl_travel=terms))
    event = TravelAllowanceEvent(
        _DAY,
        2,
        outside,
        "one",
        mission_hours=Decimal(9),
        eligible_meal_expenses=Decimal(30),
    )
    path = "italian_payroll_engine.variable_pay.travel.handlers"
    with (
        patch(f"{path}._refund") as refund,
        patch(f"{path}._tax", return_value=(Mock(), 2026)),
        patch(f"{path}.TravelAllowanceAssessment.decision", return_value=_BLANK),
    ):
        assert _meal_refund(event, ctx) is refund.return_value
    taxable = Decimal(0) if outside else Decimal("44.52")
    decision = replace(
        _BLANK,
        reason_code="documented_meal_refund",
        inputs={
            "meal_reimbursement": Decimal("44.52"),
            "outside_municipality": "true" if outside else "false",
        },
        amount=taxable,
    )
    refund.assert_called_once_with(
        event, ctx, Decimal("44.52"), Decimal("44.52") - taxable, decision
    )
