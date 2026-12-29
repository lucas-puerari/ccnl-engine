"""2023 replacement p. 42: child illness, no contractual wage or accrual.

At level 4 in April 2026 the monthly pay is EUR 1,468.88. A whole
month of child illness has EUR 0 wage, no ferie, extra months or TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_month_caring_for_a_sick_child_excludes_deferred_pay() -> None:
    """The signed text excludes ferie, extra months and TFR, not seniority."""
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "month": 4,
    }
    away = commercio_run(
        AbsenceEvent(
            date(2026, 4, 1),
            Decimal(176),
            end_date=date(2026, 4, 30),
            working_days=22,
            reason="child_sickness",
            no_pay_due=True,
        ),
        **fields,  # type: ignore[arg-type]
    )
    regular = commercio_run(**fields)  # type: ignore[arg-type]
    assert away.unpaid_absence_deduction == Decimal("1468.88")
    assert [x.months for x in away.extra_months] == [
        x.months - 1 for x in regular.extra_months
    ]
    assert [b.accrued for b in away.leave_balances if b.accrued] == []
    assert sum(amounts(away, "tfr"), Decimal(0)) == 0
