"""2023 replacement pp. 23-24; 2013 art. 125 p. 84: unpaid leave.

One April 2026 month at GPG level 4 loses EUR 1,468.88. Formation
leave and the six-month post-comporto extension explicitly exclude
seniority, so each also loses EUR 244.81 in additional-month twelfths.
DECLARED READING: the text of special authorised leave says only unpaid,
so the worker keeps EUR 244.81 accrual in that month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("reason", "suspended", "month_loss"),
    [
        ("special_authorised_leave", False, 0),
        ("training_leave", True, 1),
        ("post_comporto_leave", True, 1),
    ],
    ids=["special", "training", "post-comporto"],
)
def test_an_unpaid_month_and_its_accrual(
    reason: str, suspended: bool, month_loss: int
) -> None:
    """The caller verifies entitlement, duration and clinical documentation."""
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "month": 4,
    }
    present = commercio_run(**fields)  # type: ignore[arg-type]
    absent = commercio_run(
        AbsenceEvent(
            date(2026, 4, 1),
            Decimal(176),
            end_date=date(2026, 4, 30),
            working_days=22,
            no_pay_due=True,
            suspends_accrual=suspended,
            reason=reason,
        ),
        **fields,  # type: ignore[arg-type]
    )
    assert absent.unpaid_absence_deduction == Decimal("1468.88")
    assert [m.months for m in absent.extra_months] == [
        m.months - month_loss for m in present.extra_months
    ]
