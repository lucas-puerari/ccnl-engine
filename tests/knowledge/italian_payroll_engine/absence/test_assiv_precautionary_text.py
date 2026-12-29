"""2013 art. 102, PDF p. 72: precautionary suspension keeps normal pay.

Level 4, April 2026: EUR 1,468.88 is due. Six unpaid disciplinary
suspension days instead lose 6 * 1,468.88 / 26 = EUR 338.97.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_precautionary_suspension_retains_pay() -> None:
    """The caller submits no unpaid event for a precautionary suspension."""
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "month": 4,
    }
    precautionary = commercio_run(**fields)  # type: ignore[arg-type]
    disciplinary = commercio_run(
        AbsenceEvent(
            date(2026, 4, 8),
            Decimal(48),
            end_date=date(2026, 4, 13),
            working_days=6,
            no_pay_due=True,
            reason="disciplinary_suspension",
        ),
        **fields,  # type: ignore[arg-type]
    )
    assert precautionary.period_gross == Decimal("1468.88")
    assert precautionary.unpaid_absence_deduction == 0
    assert disciplinary.unpaid_absence_deduction == Decimal("338.97")
