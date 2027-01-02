"""Welfare and fringe benefit event effects on pay and non-cash postings."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.events import FringeEvent, WelfareEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    CompetencePeriod,
    FringeBenefitItem,
    WelfareItem,
)
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.variable_pay.benefit.handlers import (
    _handle_fringe,
    _handle_welfare,
)
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect


def test_welfare_records_one_non_cash_posting_and_leaves_the_pay_bases_unchanged() -> (
    None
):
    """The welfare policy accounts for €72.50 without IRPEF, INPS or TFR."""
    cp = CompetencePeriod(year=2026, month=3)
    payment = date(2026, 3, 27)
    threshold = FringeThreshold(
        Decimal(1000), False, Decimal(2000), 2026, "l207-2024", "2026"
    )
    ctx = event_context(
        cp,
        payment,
        bundled_policies(),
        PolicyContext(year=2026, as_of=payment),
        threshold,
    )
    effect = _handle_welfare(
        WelfareEvent(date(2026, 3, 2), Decimal("72.50")), replace(ctx, evt_id="voucher")
    )
    (item,) = effect.items
    assert isinstance(item, WelfareItem)
    assert (item.quantity, item.amount) == (Decimal(1), Decimal("72.50"))
    assert (item.item_id, item.competence_period, item.payment_date) == (
        "voucher",
        cp,
        payment,
    )
    (posting,) = effect.intents
    assert (posting.entry_id, posting.source_item_id, posting.pay_item_kind) == (
        "ncb_voucher",
        "voucher",
        "welfare_item",
    )
    assert (posting.account, posting.amount) == (
        AccountKind.NON_CASH_BENEFITS,
        Decimal("72.50"),
    )
    assert posting.policy_decision_id == "it/benefit/welfare"
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal(0),
    ) * 3


@pytest.fixture
def crossing_effect() -> EventEffect:
    """Apply a €75 benefit after €950 exempt, crossing the 2026 €1,000 limit.

    Returns:
        The effect of the event that takes the year's benefit value to €1,025.
    """
    payment = date(2026, 3, 27)
    ctx = event_context(
        CompetencePeriod(year=2026, month=3),
        payment,
        bundled_policies(),
        PolicyContext(year=2026, as_of=payment),
        FringeThreshold(Decimal(1000), False, Decimal(2000), 2026, "l207-2024", "2026"),
    )
    opening = replace(ctx, evt_id="benefit", cumulative_fringe=Decimal(950))
    return _handle_fringe(FringeEvent(date(2026, 3, 2), Decimal(75)), opening)


def test_fringe_item_shows_one_benefit_with_its_annual_assessment(
    crossing_effect: EventEffect,
) -> None:
    """One €75 benefit crosses €1,000 and makes the full €1,025 taxable."""
    (item,) = crossing_effect.items
    assert isinstance(item, FringeBenefitItem)
    assert (item.quantity, item.amount) == (Decimal(1), Decimal(75))
    assert (item.threshold_annual, item.ytd_total, item.taxable_amount) == (
        Decimal(1000),
        Decimal(1025),
        Decimal(1025),
    )


def test_fringe_posting_uses_the_benefit_value_and_fringe_policy(
    crossing_effect: EventEffect,
) -> None:
    """The non-cash posting records €75, not the €1,025 taxable value."""
    (posting,) = crossing_effect.intents
    assert (posting.account, posting.amount) == (
        AccountKind.NON_CASH_BENEFITS,
        Decimal(75),
    )
    assert posting.pay_item_kind == "fringe_benefit_item"
    assert posting.policy_decision_id == "it/benefit/fringe"


def test_fringe_crossing_adds_earlier_exempt_value_to_the_pay_bases(
    crossing_effect: EventEffect,
) -> None:
    """AdE circ. 4/E/2025 par. 2.7: €75 + €950 enters INPS and IRPEF."""
    assert crossing_effect.inps_delta == crossing_effect.irpef_delta == Decimal(1025)
    assert crossing_effect.fringe_inps == crossing_effect.fringe_irpef == Decimal(1025)
    assert crossing_effect.fringe_value == Decimal(75)


def test_fringe_crossing_updates_both_running_totals(
    crossing_effect: EventEffect,
) -> None:
    """Record €950 + €75 of benefits and €0 + €1,025 already taxed."""
    assert crossing_effect.new_cumulative_fringe == Decimal(1025)
    assert crossing_effect.new_cumulative_taxed == Decimal(1025)


def test_fringe_crossing_emits_the_retroactive_tax_decision(
    crossing_effect: EventEffect,
) -> None:
    """The decision explains that taxing €1,025 includes €950 from earlier events."""
    (decision,) = crossing_effect.decisions
    assert decision.capability == "fringe_benefit"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "above_threshold_retroactive"
    assert decision.amount == Decimal(1025)
    assert decision.inputs["retroactive_amount"] == Decimal(950)
