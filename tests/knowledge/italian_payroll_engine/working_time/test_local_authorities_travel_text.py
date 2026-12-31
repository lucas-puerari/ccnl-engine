"""Local authorities mission receipts and the exceptional flat payment."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import DocumentedRefund, TravelAllowanceEvent
from italian_payroll_engine.inputs import PublicEndOfService
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")
_D = Decimal


def _run(*events: TravelAllowanceEvent, month: int = 3) -> PeriodResult:
    """Use a full month's Istruttore salary and public INADEL TFR.

    Returns:
        The payroll result for the selected month and mission events.
    """
    return commercio_run(
        *events,
        month=month,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )


def _assert_refund(event: TravelAllowanceEvent, gross: str, taxable: str) -> None:
    """Separate repayment from the contribution and tax bases of salary."""
    reference = _run(month=event.event_date.month)
    result = _run(event, month=event.event_date.month)
    (item,) = [i for i in result.pay_items if isinstance(i, TravelAllowanceItem)]
    assert (item.amount, item.exempt_amount, item.taxable_amount) == (
        _D(gross),
        _D(gross) - _D(taxable),
        _D(taxable),
    )
    assert result.paid_gross - reference.paid_gross == _D(gross)
    assert result.contribution_breakdown == reference.contribution_breakdown
    assert result.closing_state.cash.earnings.taxable == (
        reference.closing_state.cash.earnings.taxable + _D(taxable)
    )


@pytest.mark.parametrize(
    ("day", "hours", "receipts", "pay"),
    [
        (28, "8", "30", "22.26"),
        (28, "12", "18", "18"),
        (28, "13", "60", "44.26"),
        (29, "12", "30", "24.48"),
        (29, "13", "60", "48.68"),
    ],
    ids=["old-one", "actual-cost", "old-two", "new-one", "new-two"],
)
def test_meal_receipt_cap(day: int, hours: str, receipts: str, pay: str) -> None:
    """Art. 57(1)(c-d), p. 68 and Art. 44(1), p. 54: min(receipt, cap)."""
    event = TravelAllowanceEvent(
        date(2026, 10, day),
        1,
        True,
        "one",
        mission_hours=_D(hours),
        eligible_meal_expenses=_D(receipts),
    )
    _assert_refund(event, pay, "0")


def test_special_mission() -> None:
    """Art. 57(5), p. 69: two approved remote days at 25.82, not receipts."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10), 2, True, "none", special_mission=True
    )
    _assert_refund(event, "51.64", "0")


def test_continuous_mission_limit_cuts_only_days_after_day_240() -> None:
    """Art. 57(8), p. 69: days 239-241 pay 2 x 25.82 instead of 3 x 25.82."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10), 3, True, "none", mission_day=239, special_mission=True
    )
    _assert_refund(event, "51.64", "0")
    (decision,) = [
        d for d in _run(event).decisions if d.reason_code == "continuous_mission_limit"
    ]
    assert decision.inputs == {"limit": "240", "declared_days": "3", "paid_days": "2"}
    assert decision.source is not None


@pytest.mark.parametrize(
    ("day", "amounts"), [(240, [Decimal("44.26")]), (241, [])], ids=["last", "past"]
)
def test_meal_receipt_is_not_paid_after_the_mission_limit(
    day: int, amounts: list[Decimal]
) -> None:
    """A 60 euro receipt is capped at 44.26 on day 240 and unpaid on day 241."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        True,
        "one",
        mission_day=day,
        mission_hours=Decimal(24),
        eligible_meal_expenses=Decimal(60),
    )
    base, result = _run(), _run(event)
    assert [
        i.amount for i in result.pay_items if isinstance(i, TravelAllowanceItem)
    ] == (amounts)
    assert result.paid_gross - base.paid_gross == sum(amounts)
    assert result.contribution_breakdown == base.contribution_breakdown


@pytest.mark.parametrize(
    ("code", "costs"),
    [
        ("shared_assignment", (19, 12)),
        ("leave_recall", (36, 44, 80)),
        ("training_travel", (16, 21)),
    ],
    ids=["shared-assignment", "leave-recall", "training"],
)
def test_approved_travel_costs(code: str, costs: tuple[int, ...]) -> None:
    """Arts. 18(4), 28(13), 37(7), pp. 28, 40, 53: 31, 160, 37, respectively."""
    total = _D(sum(costs))
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        True,
        "none",
        documented_refund=DocumentedRefund(code, total, total),
    )
    _assert_refund(event, str(total), "0")
    (decision,) = [
        d for d in _run(event).decisions if d.reason_code == "documented_expense_refund"
    ]
    assert decision.inputs["refund_code"] == code
    assert decision.source is not None
