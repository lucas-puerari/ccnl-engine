"""Fiavet signed 2019 arts. 105, 125, 184, 186 and telework annex art. 6."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DocumentedRefund, TravelAllowanceEvent
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("code", "receipts", "gross", "exempt"),
    [
        ("mission_expenses", (45, 80, 5), 130, 130),
        ("probation_out_of_province", (42, 38), 80, 80),
        ("recalled_from_leave", (46, 29), 75, 75),
        ("transfer_return", (60, 53), 113, 113),
        ("telework_communication", (16, 9), 25, 0),
    ],
    ids=["mission", "probation", "recall", "transfer", "telework"],
)
def test_approved_receipts_are_repaid_in_full_without_a_daily_cap(
    code: str, receipts: tuple[int, ...], gross: int, exempt: int
) -> None:
    """The sum of approved receipts pays in cash; the caller classifies exemption."""
    day = date(2026, 3, 10)
    refund = TravelAllowanceEvent(
        day,
        1,
        code != "telework_communication",
        "none",
        documented_refund=DocumentedRefund(
            code, Decimal(sum(receipts)), Decimal(exempt)
        ),
    )
    # The mission also gets its independent EUR 9.47 diaria (1640.69 / 26 x 15%).
    events = (
        (
            refund,
            TravelAllowanceEvent(
                day, 1, True, "both", hours_away=Decimal(24), tfr_base="none"
            ),
        )
        if code == "mission_expenses"
        else (refund,)
    )
    result = run("regular", 3, ccnl=_AGREEMENT, events=events)
    travel = [i for i in result.pay_items if isinstance(i, TravelAllowanceItem)]
    assert (travel[0].amount, travel[0].exempt_amount, travel[0].taxable_amount) == (
        Decimal(gross),
        Decimal(exempt),
        Decimal(gross - exempt),
    )
    assert [i.amount for i in travel[1:]] == (
        [Decimal("9.47")] if code == "mission_expenses" else []
    )
    (decision,) = [
        d for d in result.decisions if d.reason_code == "documented_expense_refund"
    ]
    assert decision.inputs["refund_code"] == code
    assert decision.source is not None
