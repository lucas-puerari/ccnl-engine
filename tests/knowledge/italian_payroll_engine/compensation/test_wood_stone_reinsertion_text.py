"""2018 renewal PDF p. 20: permanent reinsertion pay.

First 12 months two ranks below the final level, next 12 months one rank below.
Signed March 2024 tables pp. 3 and 5 give wood B EUR 1,796.32, CS
EUR 1,718.25, C EUR 1,639.40 and stone 3 EUR 1,804.69, 4
EUR 1,692.42, 5 EUR 1,628.71. Wood B therefore loses EUR 156.92
in its first year, EUR 78.07 in the second; stone 3 loses EUR 175.98
and EUR 112.27. No wood rule may pick a stone level or vice versa.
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
    ("sector", "level_code", "first", "second", "full"),
    [
        ("legno", "B", "1639.40", "1718.25", "1796.32"),
        ("lapidei", "3", "1628.71", "1692.42", "1804.69"),
    ],
    ids=["legno", "lapidei"],
)
def test_reinsertion_sector_ladder(
    sector: str, level_code: str, first: str, second: str, full: str
) -> None:
    """The attested clause never crosses sectors or changes regular hires."""
    ccnl, _ = with_subsector(
        load_ccnl(_ID), sector, WorkerCategory.OPERAIO, level_code=level_code
    )
    level = next(lv for lv in ccnl.levels if lv.code == level_code)
    hired = date(2024, 3, 1)
    at = date(2024, 3, 1)
    assert level.base_salary.value_at(at) == Decimal(full)
    for chosen, clause, when, amount in (
        (False, None, hired, full),
        (True, "reinsertion", hired, first),
        (True, "reinsertion", date(2025, 3, 1), second),
        (True, "reinsertion", date(2026, 3, 1), full),
    ):
        paid = entry_level(ccnl, level, chosen, hired, when, clause)
        assert paid.base_salary.value_at(at) == Decimal(amount)
