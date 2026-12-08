"""A bilateral fund event in the INPS base: the Cassa Edile share of the CCNL.

10.00 of the worker and 30.33 of the employer: at 15% (L. 153/1969 art. 12
c. 6) 6.0495, 6.05 to the cent; without a share, nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.employment.context.models import EffectiveDateContext
from ccnl_engine.event.allocation.services import _process_events
from ccnl_engine.event.facade import BilateralFundEvent
from ccnl_engine.pay_item.facade import CompetencePeriod
from ccnl_engine.pay_item.loaders import load_policy_resolver
from ccnl_engine.pay_item.policies import PolicyContext
from ccnl_engine.variable_pay.benefit.handlers import fringe_threshold_of
from ccnl_engine.variable_pay.loaders import load_variable_pay_rules

_PAYMENT = date(2026, 3, 28)
_EVENT = BilateralFundEvent(
    event_date=date(2026, 3, 31),
    employee_amount=Decimal("10.00"),
    employer_amount=Decimal("30.33"),
)


def _inps_base(share: Decimal | None = None) -> Decimal:
    period = CompetencePeriod(year=2026, month=3)
    dates = EffectiveDateContext.from_period(2026, 3, _PAYMENT)
    context = PolicyContext(year=2026, as_of=date(2026, 3, 1))
    threshold = fringe_threshold_of(
        load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
    )
    args = (period, _PAYMENT, "t", dates, load_policy_resolver(), context, threshold)
    if share is None:
        totals, items, _ = _process_events((_EVENT,), *args)
    else:
        totals, items, _ = _process_events((_EVENT,), *args, cassa_edile_share=share)
    assert sorted(i.amount for i in items) == [Decimal("10.00"), Decimal("30.33")]
    return totals.inps_base


def test_no_share_puts_nothing_in_the_base() -> None:
    """A CCNL without a Cassa Edile: the contributions are no pay."""
    assert _inps_base() == 0


@pytest.mark.parametrize(
    ("share", "base"),
    [("0.15", "6.05"), ("1", "40.33"), ("0", "0")],
)
def test_the_share_of_both_amounts_joins_the_base(share: str, base: str) -> None:
    """The share of the worker and employer amounts, to the cent."""
    assert _inps_base(Decimal(share)) == Decimal(base)
