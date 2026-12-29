"""2013 art. 74, PDF p. 56: ten minutes of the GPG shift are paid."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_shift_break_is_paid_without_reducing_the_month() -> None:
    """An eight-hour April shift retains EUR 1,468.88, not ten minutes less."""
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "month": 4,
    }
    paid = commercio_run(**fields)  # type: ignore[arg-type]
    unpaid = commercio_run(
        AbsenceEvent(date(2026, 4, 7), Decimal("0.1666666667"), no_pay_due=True),
        **fields,  # type: ignore[arg-type]
    )
    assert paid.period_gross == Decimal("1468.88")
    assert paid.unpaid_absence_deduction == 0
    assert unpaid.unpaid_absence_deduction == Decimal("1.42")
