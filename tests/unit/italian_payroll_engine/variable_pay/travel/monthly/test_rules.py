"""The first day of the monthly receipts, and the events that are no mission."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.travel.inputs import DocumentedRefund
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.monthly.rules import monthly_receipts

_RULES = present(present(load_ccnl("bancari-abi").work_rules).travel_allowance)
_START = present(_RULES.monthly_mission_receipts).effective_from
_RATE = Decimal("79.40")
_DAY = TravelAllowanceEvent(_START, 1, True, "none", documented_expenses=Decimal(30))


def _terms(event: TravelAllowanceEvent) -> TravelTerms:
    return TravelTerms(_RULES, "abi", events=(event,), category=WorkerCategory.QUADRO)


def test_the_receipts_apply_from_their_first_day_on() -> None:
    """One day on the day the clause starts: no diaria, the 30 of the receipt."""
    assert monthly_receipts(_DAY, _terms(_DAY), _RATE) == (1, Decimal(30))


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"mileage_reimbursement": Decimal(20)}, id="mileage"),
        pytest.param(
            {"documented_refund": DocumentedRefund("ticket", Decimal(20), Decimal(20))},
            id="refund",
        ),
        pytest.param(
            {"not_travelled": True, "outside_municipality": False}, id="not-travelled"
        ),
    ],
)
def test_a_payment_that_is_no_mission_day_takes_no_receipt(
    changes: dict[str, object],
) -> None:
    """Refunds and days not travelled are left to their own rule."""
    event = replace(_DAY, documented_expenses=None, **changes)  # type: ignore[arg-type]

    assert monthly_receipts(event, _terms(event), _RATE) == (0, Decimal(0))
