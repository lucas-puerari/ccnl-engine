"""2013 arts. 20 and 121; 2023 renewal p. 27; 2013 art. 129.

At level 4 in April 2026 the monthly minimum is EUR 1,468.88.
An unpaid day would deduct EUR 1,468.88 / 26 = EUR 56.50;
two hours would deduct 2 * EUR 1,468.88 / 173 = EUR 16.98.
Authorised paid time instead leaves that ordinary salary intact.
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
    ("leave", "hours", "days", "deduction"),
    [
        pytest.param("court-witness", "8", 1, "56.50", id="court-witness"),
        pytest.param("union-assembly", "2", None, "16.98", id="union-assembly"),
        pytest.param("union-committee", "2", None, "16.98", id="union-committee"),
        pytest.param("union-rsa", "2", None, "16.98", id="union-rsa"),
        pytest.param("union-rsu", "2", None, "16.98", id="union-rsu"),
        pytest.param(
            "safety-representative", "2", None, "16.98", id="safety-representative"
        ),
        pytest.param("prenatal-visit", "2", None, "16.98", id="prenatal-visit"),
        pytest.param("disabled-relative", "24", 3, "169.49", id="disabled-relative"),
        pytest.param(
            "disabled-worker-hourly", "2", None, "16.98", id="disabled-worker-hourly"
        ),
    ],
)
def test_authorised_paid_time_keeps_the_month_whole(
    leave: str, hours: str, days: int | None, deduction: str
) -> None:
    """The caller verifies eligibility; no unpaid absence is sent for paid time."""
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
            date(2026, 4, 10),
            Decimal(hours),
            end_date=date(2026, 4, 12) if days == 3 else date(2026, 4, 10),
            working_days=days,
        ),
        **fields,  # type: ignore[arg-type]
    )
    assert leave in {
        "court-witness",
        "union-assembly",
        "union-committee",
        "union-rsa",
        "union-rsu",
        "safety-representative",
        "prenatal-visit",
        "disabled-relative",
        "disabled-worker-hourly",
    }
    assert paid.period_gross == Decimal("1468.88")
    assert paid.unpaid_absence_deduction == 0
    assert unpaid.unpaid_absence_deduction == Decimal(deduction)
