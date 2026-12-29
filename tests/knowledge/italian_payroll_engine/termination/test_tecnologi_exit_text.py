"""Technologist thirteenth and single end-of-service accrual."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")
_ID = "universita-tecnologi-aran"


def test_thirteenth_is_the_technologist_tabular_month() -> None:
    """Sequence table A p. 9; 2026 art. 8/B2 pp. 9/22.

    34,537.80 / 12 = EUR 2,878.15 in March 2026, also the full
    thirteenth after twelve qualifying months, not the area table.
    """
    result = commercio_run(
        run=PayrollRun.thirteenth(2026, 12),
        month=12,
        ccnl_id=_ID,
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        i.amount
        for i in result.pay_items
        if i.item_id == "base_salary_2026-12-thirteenth"
    ] == [Decimal("2878.15")]


def test_probation_exit_keeps_accrued_thirteenth() -> None:
    """2008 art. 20(9) p. 17: March rateo 2,878.15 / 12 = 239.85.

    Exit after an actual March month during probation preserves this rateo.
    """
    end = date(2026, 3, 31)
    result = commercio_run(
        ccnl_id=_ID,
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(
            date(2026, 3, 1), end, TerminationCause.RESIGNATION, probation_until=end
        ),
    )
    assert [
        i.amount for i in result.pay_items if "extra_month_thirteenth" in i.item_id
    ] == [Decimal("239.85")]
