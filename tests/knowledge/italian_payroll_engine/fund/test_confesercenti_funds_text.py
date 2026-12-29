"""Confesercenti: the omitted funds, ASTER and the CO.RE.SI. (text of 2026).

- Arts. 24, 106 and 108 (pp. 33, 70-71): the element of an omitted fund
  "rientra nella retribuzione di fatto, di cui all'art. 212": 0.30% of the paga
  base, 16.00 and 37.00.
- Art. 106 (p. 69) enrols at ASTER every permanent worker "ad esclusione dei
  quadri"; protocol 1 (p. 337) applies it to the operatori di vendita.
- Art. 46 (p. 46): the CO.RE.SI. "a carico dei Lavoratori [...] è fissata nella
  misura dello 0,10%" of the pay, but for a written refusal; the rate of the
  employer is left blank.

By hand, level IV, 1,823.00 a month: 1,781.68 x 0.30% = 5.35; 10 hours of
overtime 1,823.00 / 168 x 1.15 x 10 = 124.79, and 16 / 168 x 10 = 0.95 more
without ASTER; 0.10% of 1,823.00 = 1.82, the overtime left out.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import OvertimeEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("terziario-confesercenti")


def _run(level: str, *funds: str) -> PeriodResult:
    return commercio_run(
        OvertimeEvent(date(2026, 3, 10), Decimal(10)),
        ccnl_id="terziario-confesercenti",
        level_code=level,
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset(funds)
        ),
    )


@pytest.mark.parametrize(
    ("level", "paid", "fund", "element"),
    [
        ("IV", ("aster",), "ebt", "5.35"),
        ("IV", ("ebt",), "aster", "16.00"),
        ("OV1", ("ebt",), "aster", "16.00"),
        ("Q", ("ebt",), "quas", "37.00"),
    ],
    ids=["ebt", "aster", "sales-operator", "quas"],
)
def test_the_element_of_an_omitted_fund(
    level: str, paid: tuple[str, ...], fund: str, element: str
) -> None:
    """Paid as an allowance of the month."""
    result = _run(level, *paid)

    assert amounts(result, f"allowance_{fund}_element") == [Decimal(element)]


@pytest.mark.parametrize(
    ("paid", "overtime"), [(("ebt", "aster"), "124.79"), (("ebt",), "125.74")]
)
def test_the_overtime_hour_holds_the_element(
    paid: tuple[str, ...], overtime: str
) -> None:
    """The hour, not the 15%."""
    assert amounts(_run("IV", *paid), "2026-03-regular_evt0") == [Decimal(overtime)]


def test_the_sales_operators_are_enrolled_at_aster() -> None:
    """13.00 of the employer with 1.30 of solidarity, 2.00 of the worker."""
    assert amounts(_run("OV1", "ebt", "aster"), "aster") == [
        Decimal("13.00"),
        Decimal("1.30"),
        Decimal("2.00"),
    ]


def test_the_coresi_is_withheld_when_the_employer_names_it() -> None:
    """0.10% of the monthly pay; nothing of the employer, whose rate is blank."""
    named = _run("IV", "ebt", "aster", "coresi")

    assert amounts(named, "coresi") == [Decimal("1.82")]
    assert amounts(_run("IV", "ebt", "aster"), "coresi") == []
