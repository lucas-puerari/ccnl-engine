"""2008 university agreement art. 17, PDF p. 14: a short strike costs hours.

Sequence art. 2 PDF p. 4 grants the university legal rule, not its pay.
March 2026 entry tabellare is EUR 2,878.15, 2025-2027 Table B2 PDF
p. 22. Two hours x 2,878.15 / 156 = EUR 36.90, not a whole day.
"""

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_two_strike_hours_deduct_only_the_hours() -> None:
    """The caller reports actual strike duration, not a full-day absence."""
    hired = date(2026, 2, 25)
    worker: dict[str, Any] = {
        "ccnl_id": "universita-tecnologi-aran",
        "level_code": "TECNOLOGO",
        "employment_period": EmploymentPeriod(hired),
        "seniority": SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    }
    plain = commercio_run(**worker)
    strike = commercio_run(
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(2),
            hourly_rate=Decimal("2878.15") / 156,
            reason="strike",
            no_pay_due=False,
        ),
        **worker,
    )
    assert plain.period_gross == strike.period_gross == Decimal("2878.15")
    assert [
        item.amount for item in strike.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("36.90")]
