"""2023 replacement union-rights article, PDF p. 5: unpaid elected office.

At level 4 in April 2026 a whole month out loses EUR 1,468.88.
DECLARED READING: the text does not suspend accrual, so the two
additional-month twelfths of EUR 1,468.88 / 12 each remain earned.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_elected_office_leave_deducts_pay_but_preserves_extra_months() -> None:
    """The caller verifies the elected office; wages are not payable."""
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "month": 4,
    }
    absent = commercio_run(
        AbsenceEvent(
            date(2026, 4, 1),
            Decimal(176),
            end_date=date(2026, 4, 30),
            working_days=22,
            no_pay_due=True,
            reason="elected_office_leave",
        ),
        **fields,  # type: ignore[arg-type]
    )
    present = commercio_run(**fields)  # type: ignore[arg-type]
    assert absent.unpaid_absence_deduction == Decimal("1468.88")
    assert [month.months for month in absent.extra_months] == [
        month.months for month in present.extra_months
    ]
