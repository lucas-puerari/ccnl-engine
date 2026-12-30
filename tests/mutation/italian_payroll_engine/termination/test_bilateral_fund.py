"""A bilateral fund event in the INPS base: the Cassa Edile share of the CCNL.

10.00 of the worker and 30.33 of the employer: at 15% (L. 153/1969 art. 12
c. 6) 6.0495 enters the base and the worker's 10.00, withheld from a pay
already in it, leaves it: -3.9505, -3.95 to the cent; without a share,
nothing.  An event stated out of the share (the quote di adesione
contrattuale) moves nothing at any share, its amounts still posted, the
worker's in the base in full.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.context.models import EffectiveDateContext
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.allocation.services import _process_events
from italian_payroll_engine.event.facade import BilateralFundEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from tests.unit.italian_payroll_engine.event.builders import event_context

_PAYMENT = date(2026, 3, 28)
_EVENT = BilateralFundEvent(
    event_date=date(2026, 3, 31),
    employee_amount=Decimal("10.00"),
    employer_amount=Decimal("30.33"),
)


def _bases(
    share: Decimal | None = None, event: BilateralFundEvent = _EVENT
) -> tuple[Decimal, Decimal]:
    """Return the INPS and the IRPEF base the event moves.

    Returns:
        Both, after a check of the two amounts posted.
    """
    period = CompetencePeriod(year=2026, month=3)
    dates = EffectiveDateContext.from_period(2026, 3, _PAYMENT)
    context = PolicyContext(year=2026, as_of=date(2026, 3, 1))
    threshold = fringe_threshold_of(
        load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
    )
    base_ctx = event_context(
        period, _PAYMENT, load_policy_resolver(), context, threshold
    )
    if share is not None:
        base_ctx = replace(base_ctx, cassa_edile_share=share)
    totals, items, _ = _process_events((event,), base_ctx, "t", dates)
    assert sorted(i.amount for i in items) == [Decimal("10.00"), Decimal("30.33")]
    return totals.inps_base, totals.irpef_base


def _inps_base(
    share: Decimal | None = None, event: BilateralFundEvent = _EVENT
) -> Decimal:
    return _bases(share, event)[0]


def test_the_employer_part_is_income_when_the_event_says_so() -> None:
    """The Cassa extra legem of the farms: 30.33 more to tax, no INPS base."""
    assert _bases() == (Decimal(0), Decimal(0))
    taxed = replace(_EVENT, employer_amount_taxable=True)
    assert _bases(event=taxed) == (Decimal(0), Decimal("30.33"))


def test_no_share_puts_nothing_in_the_base() -> None:
    """A CCNL without a Cassa Edile: the contributions are no pay."""
    assert _inps_base() == 0


@pytest.mark.parametrize(
    ("share", "base"),
    [("0.15", "-3.95"), ("1", "30.33"), ("0.5", "10.17"), ("0", "0")],
)
def test_the_share_of_both_amounts_joins_the_base(share: str, base: str) -> None:
    """The share of both amounts less the worker amount, to the cent."""
    assert _inps_base(Decimal(share)) == Decimal(base)


def test_the_event_is_in_the_share_by_default() -> None:
    """Unless stated otherwise, the sums are paid to the Cassa."""
    assert _EVENT.in_cassa_edile_share is True


@pytest.mark.parametrize("share", ["0.15", "1"])
def test_an_event_out_of_the_share_adds_nothing(share: str) -> None:
    """The quote di adesione: posted, but nothing in the INPS base."""
    event = replace(_EVENT, in_cassa_edile_share=False)
    assert _inps_base(Decimal(share), event) == 0


def test_the_flag_is_a_bool() -> None:
    """A truthy non-bool is rejected, not read as in the share."""
    with pytest.raises(InvalidInputError, match="in_cassa_edile_share"):
        replace(_EVENT, in_cassa_edile_share=1)  # type: ignore[arg-type]
