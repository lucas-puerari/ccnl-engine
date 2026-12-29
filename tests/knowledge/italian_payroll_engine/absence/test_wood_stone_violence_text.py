"""2024 renewal, new violence-leave article, PDF p. 3.

The 2022 renewal left two months unpaid. The signed 2024 wording pays both
additional months at 30% of the contractual minimum, with no deferred accrual.
For wood D in October 2026: 1674.71 x 30% = EUR 502.41.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.accrual.rules import unaccrued_days
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import GenderViolenceLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize("month", [10, 11])
def test_two_additional_months_pay_thirty_percent_of_the_table(month: int) -> None:
    """Both added months are at 30%, not the unpaid 2022 wording."""
    days = tuple(
        date(2026, m, day)
        for m in range(10, month + 1)
        for day in range(1, 32 if m == 10 else 31)
        if date(2026, m, day).weekday() < 5
    )
    result = run(
        "regular",
        month,
        ccnl="legno-lapidei-artigianato-confartigianato",
        events=(GenderViolenceLeaveEvent(days=days, days_taken_before=Decimal(90)),),
        employment={"level_code": "D", "category": WorkerCategory.IMPIEGATO},
    )
    paid = [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0_own")
    ]
    assert paid == [Decimal("502.41")]
    # The additional month has no indirect or deferred accrual under p. 3.
    agreement = load_ccnl("legno-lapidei-artigianato-confartigianato")
    assert all(
        day
        in unaccrued_days(
            (GenderViolenceLeaveEvent(days=days, days_taken_before=Decimal(90)),),
            agreement,
        )
        for day in days
        if day.month == month
    )
    (ferie,) = (
        balance
        for balance in result.leave_balances
        if balance.bucket is LeaveBucket.FERIE
    )
    assert ferie.accrued == Decimal(0)
    (tfr,) = (
        entry.amount
        for entry in result.ledger_entries
        if entry.account == "tfr_accrual"
    )
    # November retains TFR for the separate Sunday holiday payment, not for leave.
    assert tfr == (Decimal(0) if month == 10 else Decimal("1.98"))
