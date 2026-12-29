"""Sequence arts. 4-5: only table pay and locally set performance awards."""

from datetime import date
from decimal import Decimal
from typing import TypedDict

import pytest

from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


class _Options(TypedDict):
    ccnl_id: str
    level_code: str
    category: WorkerCategory
    employment_period: EmploymentPeriod


def test_tabular_only_until_university_awards_performance() -> None:
    """Sequence arts. 4-5, PDF p. 6; 2026 B2, PDF p. 22.

    34,537.80 / 12 = 2,878.15. If EUR 90 is awarded from third-party
    receipts and EUR 35 from statutory resources for individual or
    organizational performance, the caller reports EUR 125, not an area
    fund or an automatic amount. This does not change the tabular base.
    """
    options: _Options = {
        "ccnl_id": "universita-tecnologi-aran",
        "level_code": "TECNOLOGO",
        "category": WorkerCategory.IMPIEGATO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
    }
    ordinary = commercio_run(**options)
    awarded = commercio_run(
        BonusEvent(date(2026, 3, 10), Decimal(90)),
        BonusEvent(date(2026, 3, 11), Decimal(35)),
        **options,
    )
    assert [
        i.amount for i in ordinary.pay_items if i.kind == "base_salary_earning"
    ] == [Decimal("2878.15")]
    assert awarded.period_gross - ordinary.period_gross == Decimal(125)
    assert [i.amount for i in awarded.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("2878.15")
    ]
