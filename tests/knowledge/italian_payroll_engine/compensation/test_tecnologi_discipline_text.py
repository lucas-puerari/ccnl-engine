"""University technologists: disciplinary fine and unpaid suspension.

Sequence 24 February 2026 arts. 2-3, PDF pp. 4-5, and table A p. 9;
2019-2021 agreement arts. 24(1)(c)-(e), 25(3)-(4), PDF pp. 34-37.
All economic treatment comes from the sequence, not university-area allowances.
From March 2026 the entry-band monthly tabellare is EUR 2,878.15.
Four hours at 2,878.15 / 156 = EUR 73.80. A two-day suspension,
where the caller states the actual sanction and daily quota, costs
2 x 2,878.15 / 30 = EUR 191.88 (rounding at the final cent).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import AbsenceEvent, DisciplinaryFineEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_four_hour_fine_ceiling_and_caller_imposed_suspension() -> None:
    """The capped fine is separate from wages.

    Period gross is 2,878.15 - 57.56 (2,878.15 x .80 x .025) = 2,820.59.
    """
    worker: dict[str, Any] = {
        "ccnl_id": "universita-tecnologi-aran",
        "level_code": "TECNOLOGO",
        "category": WorkerCategory.IMPIEGATO,
        "employment_period": EmploymentPeriod(date(2026, 2, 25)),
        "seniority": SeniorityFact.since(
            date(2026, 2, 25), SenioritySource.EMPLOYER_RECORDS
        ),
    }
    fine = commercio_run(
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal("73.80")), **worker
    )
    assert fine.period_gross == Decimal("2820.59")
    assert next(
        item.amount
        for item in fine.pay_items
        if item.item_id.endswith("disciplinary_fine_2026-03-regular")
    ) == Decimal("73.80")

    suspension = commercio_run(
        AbsenceEvent(
            date(2026, 3, 2),
            Decimal(2),
            hourly_rate=Decimal("2878.15") / 30,
            end_date=date(2026, 3, 3),
            no_pay_due=True,
            suspends_accrual=True,
            reason="disciplinary_suspension",
        ),
        **worker,
    )
    assert suspension.unpaid_absence_deduction == Decimal("191.88")
