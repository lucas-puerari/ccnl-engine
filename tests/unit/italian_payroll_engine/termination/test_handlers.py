"""The TFR payout the caller states, posted by the event of the termination."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import SEVERANCE_WITHHOLDING
from italian_payroll_engine.termination.handlers import _handle_termination_tfr
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
)

_ENDED = date(2026, 3, 31)


def test_a_stated_payout_is_posted_with_its_separate_tax() -> None:
    """10,000.10 at 23%: 2,300.023, 2,300.02 of separate tax."""
    event = TerminationTFREvent(
        _ENDED, amount=Decimal("10000.10"), separate_tax_rate=Decimal("0.23")
    )

    effect = _handle_termination_tfr(event, handler_context(None))

    (item,) = effect.items
    assert (item.item_id, item.amount, item.payment_date) == (
        "notice-1",
        Decimal("10000.10"),
        date(2026, 3, 27),
    )
    paid, tax = effect.intents
    assert (paid.account, paid.amount, paid.remittance_code) == (
        AccountKind.TFR_SETTLEMENT,
        Decimal("10000.10"),
        None,
    )
    assert (tax.account, tax.amount, tax.remittance_code) == (
        AccountKind.SEPARATE_TAX,
        Decimal("2300.02"),
        SEVERANCE_WITHHOLDING,
    )
    assert paid.policy_decision_id == tax.policy_decision_id


def test_a_settlement_the_run_computes_is_not_posted_here() -> None:
    """No payout stated: the run settles it after the amounts."""
    effect = _handle_termination_tfr(TerminationTFREvent(_ENDED), handler_context(None))

    assert effect == EventEffect()
