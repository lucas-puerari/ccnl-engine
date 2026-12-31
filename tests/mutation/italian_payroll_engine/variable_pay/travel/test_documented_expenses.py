"""Direct checks of pricing a documented expense through the travel event."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import DocumentedRefund, TravelAllowanceEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod, TravelAllowanceItem
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.variable_pay.travel.handlers import _handle_travel_allowance
from italian_payroll_engine.variable_pay.travel.models import TravelTerms

_DAY = date(2026, 3, 10)
_REFUND = DocumentedRefund("mission_expenses", Decimal(135), Decimal(100))


def _context(terms: TravelTerms | None) -> _EventHandlerCtx:
    return _EventHandlerCtx(
        evt_id="expense",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=_DAY,
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=_DAY),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        ccnl_travel=terms,
    )


def _event(**facts: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {"documented_refund": _REFUND, **facts}
    return TravelAllowanceEvent(_DAY, 1, True, "none", **fields)  # type: ignore[arg-type]


def test_approved_expense_posts_the_stated_split_without_a_daily_cap() -> None:
    """Cash EUR 135; taxable EUR 35; no accrual on the reimbursement."""
    work = load_ccnl("agenzie-viaggio-fiavet").work_rules
    assert work is not None
    result = _handle_travel_allowance(
        _event(), _context(TravelTerms(work.travel_allowance, "test"))
    )
    (item,) = result.items
    assert isinstance(item, TravelAllowanceItem)
    assert (item.amount, item.exempt_amount, item.taxable_amount) == (
        Decimal(135),
        Decimal(100),
        Decimal(35),
    )
    assert result.intents[0].amount == Decimal(135)
    assert result.inps_delta == result.irpef_delta == Decimal(35)
    assert result.tfr_delta == 0
    assert result.decisions[0].reason_code == "documented_expense_refund"


@pytest.mark.parametrize("terms", [None, TravelTerms(None, "test")])
def test_unsupported_refund_has_no_contractual_basis(terms: TravelTerms | None) -> None:
    """Unlike ordinary mileage, a code-based refund requires a contract clause."""
    with pytest.raises(MissingRuleError, match="no documented refund clause"):
        _handle_travel_allowance(_event(), _context(terms))


@pytest.mark.parametrize(
    "facts",
    [
        {"daily_amount": Decimal(10)},
        {"mileage_reimbursement": Decimal(10)},
        {"documented_refund": Decimal(10)},
    ],
)
def test_actual_expenses_must_be_stated_separately(facts: dict[str, object]) -> None:
    """Amounts cannot silently displace other payments or omit their tax split."""
    with pytest.raises(InvalidInputError, match="separately"):
        _event(**facts)


def test_exempt_amount_cannot_exceed_the_expense() -> None:
    """Do not post negative taxable pay."""
    with pytest.raises(InvalidInputError, match="exempt_amount"):
        DocumentedRefund("mission_expenses", Decimal(20), Decimal(21))
