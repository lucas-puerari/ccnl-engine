"""2023 renewal pp. 23, 25-27: paid family, donor and civic time.

At level 4 in April 2026 the full monthly minimum is EUR 1,468.88;
one unpaid working day instead deducts 1,468.88 / 26 = EUR 56.50.
Three unpaid days deduct EUR 169.49; eleven deduct EUR 621.45.
The signed clauses keep ordinary pay for the authorised time, so no
unpaid AbsenceEvent is sent for it. Eligibility is checked by the caller.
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
    ("leave", "hours", "working_days", "end_day", "deduction"),
    [
        pytest.param("bereavement", 24, 3, 10, "169.49", id="bereavement"),
        pytest.param("blood", 8, 1, 8, "56.50", id="blood"),
        pytest.param("marrow", 16, 2, 9, "112.99", id="marrow"),
        pytest.param("election", 16, 2, 9, "112.99", id="election"),
        pytest.param("marriage", 88, 11, 22, "621.45", id="marriage"),
    ],
)
def test_a_paid_day_keeps_the_month_whole(
    leave: str, hours: int, working_days: int, end_day: int, deduction: str
) -> None:
    """Leave duration changes the lost pay if it were wrongly made unpaid."""
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "month": 4,
    }
    paid = commercio_run(**fields)  # type: ignore[arg-type]
    unpaid = commercio_run(
        AbsenceEvent(
            date(2026, 4, 8),
            Decimal(hours),
            end_date=date(2026, 4, end_day),
            working_days=working_days,
            no_pay_due=True,
        ),
        **fields,  # type: ignore[arg-type]
    )
    assert leave in {"bereavement", "blood", "marrow", "election", "marriage"}
    assert paid.period_gross == Decimal("1468.88")
    assert paid.unpaid_absence_deduction == 0
    assert unpaid.unpaid_absence_deduction == Decimal(deduction)
