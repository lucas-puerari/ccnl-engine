"""Documented mileage amounts are caller facts, not daily travel allowances."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod, TravelAllowanceItem
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.travel.handlers import _handle_travel_allowance
from tests.knowledge.italian_payroll_engine.employment.builders import march_run


@pytest.mark.parametrize("outside", [True, False], ids=["away", "local"])
def test_documented_refund_posts_exact_item_intent_and_decision(outside: bool) -> None:
    """Two approved days at EUR 17.35 cost EUR 34.70, with no taxable pay.

    This is reimbursement of documented travel, not a daily allowance. The
    locality affects the decision input but not the exemption or cash amount.
    """
    day = date(2026, 3, 10)
    event = TravelAllowanceEvent(
        day,
        2,
        outside_municipality=outside,
        meals_lodging="none",
        mileage_reimbursement=Decimal("34.70"),
    )
    ctx = _EventHandlerCtx(
        evt_id="vehicle-1",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=day),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        travel_allowance=load_variable_pay_rules(2026).travel_allowance,
    )

    effect = _handle_travel_allowance(event, ctx)

    assert len(effect.items) == 1
    item = effect.items[0]
    assert isinstance(item, TravelAllowanceItem)
    assert item.item_id == "vehicle-1"
    assert item.competence_period == CompetencePeriod(year=2026, month=3)
    assert item.payment_date == date(2026, 3, 28)
    assert item.quantity == Decimal(2)
    assert (item.amount, item.exempt_amount, item.taxable_amount) == (
        Decimal("34.70"),
        Decimal("34.70"),
        Decimal(0),
    )
    assert len(effect.intents) == 1
    intent = effect.intents[0]
    assert (
        intent.entry_id,
        intent.source_item_id,
        intent.pay_item_kind,
        intent.account,
        intent.amount,
        intent.policy_decision_id,
    ) == (
        "cash_vehicle-1",
        "vehicle-1",
        "travel_allowance_item",
        AccountKind.CASH_EARNINGS,
        Decimal("34.70"),
        "it/earning/travel_allowance",
    )
    assert len(effect.decisions) == 1
    decision = effect.decisions[0]
    assert decision.capability == "travel_allowance"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "documented_vehicle_refund"
    assert decision.rule == "tax/variable-pay-rules/2026"
    assert decision.rule_version == "2026.1"
    assert dict(decision.inputs) == {
        "mileage_reimbursement": Decimal("34.70"),
        "outside_municipality": "true" if outside else "false",
    }
    assert decision.amount == Decimal(0)
    assert effect.inps_delta == effect.irpef_delta == effect.tfr_delta == Decimal(0)
    assert effect.issues == []


def test_refund_without_ruleset_uses_the_run_tax_year() -> None:
    """A refund assessed under unversioned caps cites the run's tax year."""
    day = date(2026, 3, 10)
    rules = load_variable_pay_rules(2026).travel_allowance.model_copy(
        update={"ruleset": None}
    )
    ctx = _EventHandlerCtx(
        evt_id="vehicle-2",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=day),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        travel_allowance=rules,
    )
    event = TravelAllowanceEvent(
        day,
        1,
        outside_municipality=True,
        meals_lodging="none",
        mileage_reimbursement=Decimal("12.40"),
    )

    effect = _handle_travel_allowance(event, ctx)

    assert len(effect.decisions) == 1
    decision = effect.decisions[0]
    assert decision.rule == "travel_allowance"
    assert decision.rule_version == "2026"
    assert decision.reason_code == "documented_vehicle_refund"
    assert dict(decision.inputs) == {
        "mileage_reimbursement": Decimal("12.40"),
        "outside_municipality": "true",
    }
    assert decision.amount == Decimal(0)


def test_refund_is_cash_but_not_taxable_outside_municipality() -> None:
    """EUR 30 refunded outside the comune leaves the taxable bases unchanged."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="none",
        mileage_reimbursement=Decimal(30),
    )
    paid = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO, event)
    without = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO)
    refund = [i for i in paid.pay_items if isinstance(i, TravelAllowanceItem)]
    assert [(i.amount, i.taxable_amount) for i in refund] == [(Decimal(30), Decimal(0))]
    assert paid.period_gross - without.period_gross == Decimal(30)
    assert paid.tax_computation.ordinary_tax == without.tax_computation.ordinary_tax


def test_local_vehicle_refund_is_exempt_too() -> None:
    """Art. 51 c. 5 TUIR from 2025: EUR 30 of documented own-car cost is exempt."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=False,
        meals_lodging="none",
        mileage_reimbursement=Decimal(30),
    )
    paid = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO, event)
    without = march_run("enti-ricerca-aran", "VIII", WorkerCategory.IMPIEGATO)
    refund = [i for i in paid.pay_items if isinstance(i, TravelAllowanceItem)]
    assert [(i.taxable_amount, i.exempt_amount) for i in refund] == [
        (Decimal(0), Decimal(30))
    ]
    assert paid.tax_computation.ordinary_tax == without.tax_computation.ordinary_tax
    assert paid.progressives.inps_base == without.progressives.inps_base


@pytest.mark.parametrize("amount", [Decimal(0), Decimal(-1)])
def test_refund_must_be_positive(amount: Decimal) -> None:
    """Zero or negative approved costs cannot become a refund."""
    with pytest.raises(InvalidInputError):
        TravelAllowanceEvent(
            date(2026, 3, 10),
            1,
            outside_municipality=True,
            meals_lodging="none",
            mileage_reimbursement=amount,
        )


def test_refund_cannot_be_a_daily_allowance_too() -> None:
    """A refund of EUR 30 cannot be added twice as an allowance of EUR 30."""
    with pytest.raises(InvalidInputError):
        TravelAllowanceEvent(
            date(2026, 3, 10),
            1,
            outside_municipality=True,
            meals_lodging="none",
            daily_amount=Decimal(30),
            mileage_reimbursement=Decimal(30),
        )
