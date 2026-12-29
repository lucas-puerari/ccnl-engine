"""2013 art. 98 p. 68: serious family leave loses pay and all accrual.

Level 4 in April 2026 receives EUR 1,468.88, which is EUR 0 for an
entire unpaid month. Its thirteenth and fourteenth each lose 1/12.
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


def test_serious_family_leave_has_no_pay_or_accrual() -> None:
    """The signed exclusion covers ordinary pay, deferred months and TFR."""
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
            suspends_accrual=True,
            reason="serious_family_leave",
        ),
        **fields,  # type: ignore[arg-type]
    )
    regular = commercio_run(**fields)  # type: ignore[arg-type]
    assert regular.period_gross == Decimal("1468.88")
    assert absent.unpaid_absence_deduction == Decimal("1468.88")
    assert [x.months for x in absent.extra_months] == [
        x.months - 1 for x in regular.extra_months
    ]
    assert [b.accrued for b in absent.leave_balances if b.accrued] == []
    assert sum(amounts(absent, "tfr"), Decimal(0)) == 0
