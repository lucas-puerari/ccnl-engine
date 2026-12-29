"""2014 art. 59 PDF p. 62, art. 22 law 56/87 hire only.

The March 2024 tabular minima are EUR 1,549.71 (wood D) and EUR 1,628.71
(stone 5). A caller-confirmed trainee takes 90%, EUR 1,394.74 and
EUR 1,465.84, losing EUR 154.97 and EUR 162.87 a month respectively.
A worker not hired under art. 22 keeps the entire table minimum.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.rules import entry_level
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("sector", "level_code", "minimum", "trainee"),
    [
        ("legno", "D", "1549.71", "1394.74"),
        ("lapidei", "5", "1628.71", "1465.84"),
    ],
    ids=["legno-D", "lapidei-5"],
)
def test_six_month_trainee_minimum(
    sector: str, level_code: str, minimum: str, trainee: str
) -> None:
    """The attested hire gets 90% through month six, then the full minimum."""
    ccnl, _ = with_subsector(
        load_ccnl(_ID), sector, WorkerCategory.OPERAIO, level_code=level_code
    )
    level = next(item for item in ccnl.levels if item.code == level_code)
    assert level.base_salary.value_at(date(2024, 3, 1)) == Decimal(minimum)
    assert entry_level(
        ccnl, level, False, date(2024, 3, 1), date(2024, 3, 1)
    ).base_salary.value_at(date(2024, 3, 1)) == Decimal(minimum)
    assert entry_level(
        ccnl, level, True, date(2024, 3, 1), date(2024, 3, 1)
    ).base_salary.value_at(date(2024, 3, 1)) == Decimal(trainee)
    assert entry_level(
        ccnl, level, True, date(2024, 3, 1), date(2024, 9, 1)
    ).base_salary.value_at(date(2024, 3, 1)) == Decimal(minimum)
