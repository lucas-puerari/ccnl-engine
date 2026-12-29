"""2013 art. 132 p. 93: hospitalised child interrupts parental ferie."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_child_in_hospital_preserves_the_booked_ferie_day() -> None:
    """The caller replaces the second booked day with unpaid child sickness.

    At level 4, April 2026, 1,468.88 / 26 = EUR 56.50 less pay;
    the April 8 ferie day is saved instead of consumed.
    """
    fields: dict[str, object] = {
        "month": 4,
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2025, 1, 1)),
    }
    planned = commercio_run(
        LeaveTakenEvent(date(2026, 4, 7), LeaveBucket.FERIE, Decimal(2)),
        **fields,  # type: ignore[arg-type]
    )
    hospital = commercio_run(
        LeaveTakenEvent(date(2026, 4, 7), LeaveBucket.FERIE, Decimal(1)),
        AbsenceEvent(
            date(2026, 4, 8),
            Decimal(8),
            reason="child_sickness",
            no_pay_due=True,
            working_days=1,
        ),
        **fields,  # type: ignore[arg-type]
    )
    assert hospital.unpaid_absence_deduction == Decimal("56.50")
    (before,) = (b for b in planned.leave_balances if b.bucket is LeaveBucket.FERIE)
    (after,) = (b for b in hospital.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert after.residual_twelfths - before.residual_twelfths == Decimal(12)
