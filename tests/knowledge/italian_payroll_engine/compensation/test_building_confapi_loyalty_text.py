"""Edilizia PMI Confapi Aniem art. 65: the premio di fedelta of the impiegati.

PDF p. 96: after twenty years of uninterrupted service "va corrisposto,
annualmente, un premio di fedelta pari ad una mensilita", paid on the
anniversary of the hire.  Level 7 impiegato hired on 15 April 2000: minimo
2,175.96, contingenza 535.12 and EDR 10.33, 2,721.41 in April 2026 and
nothing in March.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("edilizia-pmi-confapi-aniem")
@pytest.mark.parametrize(
    ("month", "awards"),
    [(3, []), (4, ["2721.41"])],
    ids=["before-the-anniversary", "anniversary"],
)
def test_a_month_of_pay_each_year_past_twenty(month: int, awards: list[str]) -> None:
    """The premio follows the anniversary of the hire."""
    result = commercio_run(
        month=month,
        ccnl_id="edilizia-pmi-confapi-aniem",
        level_code="7",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2000, 4, 15)),
        seniority=None,
    )

    assert [
        i.amount for i in result.pay_items if i.kind == "loyalty_premium_earning"
    ] == [Decimal(a) for a in awards]
