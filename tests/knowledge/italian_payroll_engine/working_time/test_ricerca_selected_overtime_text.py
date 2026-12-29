"""Research bodies: art. 34(3)(o) p. 38 and art. 19(15) p. 61.

The 200-hour individual ceiling admits exceptional locally agreed exceptions.
The employer states its hourly overtime rate: three supplementary hours at
EUR 20 per hour pay EUR 60, the same as three authorized overtime hours.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


def test_annual_ceiling_notices_but_pays_hours_worked() -> None:
    """Art. 34(3)(o) p. 38: 199 + 2 = 201, above 200 hours."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 3, 10),
            Decimal(2),
            hourly_rate=Decimal(20),
            multiplier=Decimal(1),
            annual_overtime_hours_before=Decimal(199),
        ),
        ccnl_id="enti-ricerca-aran",
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    assert [i.amount for i in result.pay_items if i.kind == "overtime_earning"] == [
        Decimal(40)
    ]
    assert "overtime_annual_limit_passed" in {issue.code for issue in result.issues}


def test_supplementary_hours_use_locally_set_overtime_rate() -> None:
    """Art. 19(15) p. 61: 3 hours at employer rate EUR 20 = EUR 60."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 3, 10),
            Decimal(3),
            hourly_rate=Decimal(20),
            multiplier=Decimal(1),
            kind=OvertimeKind.SUPPLEMENTARY,
        ),
        ccnl_id="enti-ricerca-aran",
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    assert [i.amount for i in result.pay_items if i.kind == "overtime_earning"] == [
        Decimal(60)
    ]
