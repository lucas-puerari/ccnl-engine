"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 51 (p. 72), Art. 55 (p. 87).

Art. 51: 'sono determinati negli importi di cui alla colonna C della Tabella 1.'
Tabella 1 (p. 104): 'Nuovi tabellari annui (x 13 mensilità)'; column D is
column C divided by 13 and rounded to cents. Column D is a full month's base.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.unit.italian_payroll_engine.builders import year_plan

_CCNL = "sanita-privata-aiop-aris"
_TABLE = (
    ("A", "19076.87", "1467.45"),
    ("A1", "19583.77", "1506.44"),
    ("A2", "20076.61", "1544.35"),
    ("A3", "20366.74", "1566.67"),
    ("A4", "20698.45", "1592.19"),
    ("B", "20538.24", "1579.86"),
    ("B1", "21119.03", "1624.54"),
    ("B2", "21701.69", "1669.36"),
    ("B3", "22070.85", "1697.76"),
    ("B4", "22535.97", "1733.54"),
    ("C", "23446.87", "1803.61"),
    ("C1", "24142.86", "1857.14"),
    ("C2", "24976.26", "1921.25"),
    ("C3", "25793.28", "1984.10"),
    ("C4", "26992.95", "2076.38"),
    ("D", "25400.25", "1953.87"),
    ("D1", "26298.28", "2022.94"),
    ("D2", "27101.99", "2084.77"),
    ("D3", "27912.57", "2147.12"),
    ("D4", "28729.73", "2209.98"),
    ("DS", "27314.09", "2101.08"),
    ("DS1", "28343.32", "2180.26"),
    ("DS2", "29400.32", "2261.56"),
    ("DS3", "30489.88", "2345.38"),
    ("DS4", "31434.60", "2418.05"),
    ("E", "31332.86", "2410.22"),
    ("E1", "38172.27", "2936.33"),
    ("E2", "46207.05", "3554.39"),
)

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


@pytest.mark.parametrize(
    ("level", "annual", "monthly"), _TABLE, ids=[row[0] for row in _TABLE]
)
def test_tabellare_in_a_full_month(level: str, annual: str, monthly: str) -> None:
    """Annual column C divided by 13 gives the March 2026 base salary."""
    expected = Decimal(monthly)
    assert (Decimal(annual) / 13).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    ) == expected
    rule = load_ccnl(_CCNL).level_by_code(level).base_salary
    assert rule.value_at(date(2020, 7, 1)) == expected
    assert amounts(commercio_run(ccnl_id=_CCNL, level_code=level), "base_salary") == [
        expected
    ]


def test_eadr_is_paid_inside_the_minimum() -> None:
    """Art. 55: 'sono conglobati e ricompresi'; A1 gross is 19,583.77 / 13."""
    result = commercio_run(ccnl_id=_CCNL, level_code="A1")
    assert amounts(result, "base_salary") == [Decimal("1506.44")]
    assert result.period_gross == Decimal("1506.44")


@pytest.mark.parametrize(
    ("hire_day", "expected"),
    [(16, "1004.29"), (17, "878.76")],
    ids=["16-days", "15-days"],
)
def test_thirteenth_hire_month_boundary(hire_day: int, expected: str) -> None:
    """Art. 66 (p. 96), 'superiore a 15 giorni': eight or seven twelfths of A1."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="A1",
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(date(2026, 5, hire_day)),
    )
    assert result.period_gross == Decimal(expected)


def test_thirteenth_combines_tabellare_and_frozen_ria() -> None:
    """Art. 66 (p. 96): 1,506.44 + 100 of RIA, not 35 of other personal pay."""
    period = EmploymentPeriod(date(1990, 1, 1))
    ria = IndividualElement(code="frozen_ria", monthly=Decimal(100), extra_months=True)
    other = IndividualElement(
        code="other_personal", monthly=Decimal(35), extra_months=False
    )
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="A1",
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=period,
        individual_elements=(ria, other),
    )
    assert result.period_gross == Decimal("1606.44")


def test_frozen_ria_is_the_held_amount_not_a_new_increment() -> None:
    """Art. 56 (p. 88): 100 held at 31 Dec 1993, still 100 over the A1 minimum."""
    period = EmploymentPeriod(date(1990, 1, 1))
    ria = IndividualElement(code="frozen_ria", monthly=Decimal(100), absorbable=False)
    without = commercio_run(ccnl_id=_CCNL, level_code="A1", employment_period=period)
    with_ria = commercio_run(
        ccnl_id=_CCNL,
        level_code="A1",
        employment_period=period,
        individual_elements=(ria,),
    )
    assert without.period_gross == Decimal("1506.44")
    assert with_ria.period_gross == Decimal("1606.44")


def test_the_thirteenth_is_paid_on_16_december() -> None:
    """Art. 66 pp. 95-96: "da corrispondersi alla data del 16 dicembre"."""
    plan = year_plan(2026, _CCNL, "D")
    payments = {
        str(p.run_id): p.payment_date
        for p in PayrollEngine.bundled().plan_payments(plan)
    }
    assert payments["2026-12-thirteenth"] == date(2026, 12, 16)
