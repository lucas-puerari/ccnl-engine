"""Area comunicazione: a holiday on a Sunday, and 4 October.

Signed text of 2018, arts. 59 (operai, pp. 51-52) and 64 (impiegati, p. 54): the
operaio has a sixth of the week, the impiegato a 26th of the month, for each day
of a closed list.  4 October, a holiday of the law from 2026, is not of the list.

Level 4: 1,808.56 in October 2026, 1,848.56 in November.  1 November is
a Sunday, and art. 64 alone pays the impiegato a "festività la cui celebrazione è
spostata alla domenica" too, that of 4 November.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CCNL = "comunicazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("category", "month", "extra"),
    [
        (WorkerCategory.OPERAIO, 10, "0"),
        (WorkerCategory.IMPIEGATO, 10, "0"),
        (WorkerCategory.OPERAIO, 11, "71.24"),
        (WorkerCategory.IMPIEGATO, 11, "142.20"),
    ],
    ids=["operaio-october", "impiegato-october", "operaio", "impiegato"],
)
def test_a_holiday_on_a_sunday(
    category: WorkerCategory, month: int, extra: str
) -> None:
    """6.6667 hours of 10.6853 for one day; two days of 71.10."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="4",
        category=category,
        month=month,
        employment_period=EmploymentPeriod(date(2025, 6, 1), None),
    )

    minimo = {10: Decimal("1808.56"), 11: Decimal("1848.56")}[month]
    assert result.period_gross - minimo == Decimal(extra)
