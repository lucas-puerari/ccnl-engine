"""Materiali da costruzione Confapi, lapidei: the renewal of 25 November 2026.

- A) (p. 20): "i minimi contrattuali (comprensivi di Contingenza, EDR e super
  minimo collettivo al parametro 100)": 1 October 2026, 1 March 2027 and
  1 October 2027.  The month pays the printed total: level 5 2.145,18, of
  which 10.33 is EDR; level 8 1.719,46, of which 10.33 and 7.75.
- The minimo of 30 September 2026 is the one of January 2025: level 1
  2.805,79 = 2795.46 + 10.33.
- Art. 21 (p. 5) adds "4 ottobre (San Francesco Patrono d'Italia)", a Sunday
  in 2026: one 25th of the month for the lapidei.  Level 5: 2145.18 / 25 =
  85.81.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_LAPIDEI = "materiali-costruzione-lapidei-confapi"
_PRINTED = {
    "8": ("1719.46", "1785.63", "1807.69"),
    "7": ("1927.86", "2005.95", "2031.98"),
    "6": ("2048.70", "2133.41", "2161.64"),
    "5": ("2145.18", "2235.18", "2265.18"),
    "4": ("2235.40", "2332.02", "2364.23"),
    "3": ("2348.61", "2450.52", "2484.49"),
    "2": ("2764.63", "2889.71", "2931.40"),
    "1": ("2991.08", "3130.05", "3176.38"),
}
_STARTS = (date(2026, 10, 1), date(2027, 3, 1), date(2027, 10, 1))


def _month(level: str, month: int) -> PeriodResult:
    return regular_period(
        month=month,
        employment=Employment(
            ccnl_id=_LAPIDEI,
            level_code=level,
            contract_type=Permanent(),
            category=WorkerCategory.OPERAIO if level != "1" else WorkerCategory.QUADRO,
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
        ),
    )


def _paid(result: PeriodResult, *kinds: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind in kinds), Decimal(0))


@pytest.mark.parametrize("level", list(_PRINTED))
def test_the_three_tables_of_the_renewal(level: str) -> None:
    """The stored minimo and the elements held apart make the printed total."""
    data = next(lv for lv in load_ccnl(_LAPIDEI).levels if lv.code == level)
    apart = Decimal("18.08") if level == "8" else Decimal("10.33")
    totals = tuple(data.base_salary.value_at(day) + apart for day in _STARTS)
    assert totals == tuple(Decimal(value) for value in _PRINTED[level])


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
@pytest.mark.parametrize(
    ("level", "month", "minimo"),
    [("1", 9, "2795.46"), ("5", 11, "2134.85"), ("8", 11, "1701.38")],
    ids=["one_september", "five_november", "eight_november"],
)
def test_the_pay_of_a_month(level: str, month: int, minimo: str) -> None:
    """September keeps the table of January 2025, November has the new one."""
    assert _paid(_month(level, month), "base_salary_earning") == Decimal(minimo)


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_the_fourth_of_october_2026_is_a_sunday_holiday() -> None:
    """One 25th of 2145.18 beside the EDR: 10.33 + 85.81."""
    assert _paid(_month("5", 10), "fixed_allowance_earning") == Decimal("96.14")
