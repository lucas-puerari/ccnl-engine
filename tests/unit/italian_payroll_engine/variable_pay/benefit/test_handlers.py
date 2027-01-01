"""An exempt welfare benefit posts its value without being treated as cash."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.event.handlers import FringeThreshold
from italian_payroll_engine.events import WelfareEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod, WelfareItem
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.variable_pay.benefit.handlers import _handle_welfare
from tests.unit.italian_payroll_engine.event.builders import event_context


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
