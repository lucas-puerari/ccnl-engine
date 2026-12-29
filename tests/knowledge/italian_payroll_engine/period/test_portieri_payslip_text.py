"""Portieri Confedilizia: by hand, the pieces another payroll program lacks.

April 2026, two scatti, one employee: the facts of the three validation packets of
the ordinary month.  An A3 has 1,359.32 + 20.00, a C4 1,512.61 + 26.66, a D3
1,438.58 + 20.00.

- INPS: an A3 and a D3 are under the minimum of 58.13 a day, 1,511.38 for 26 days,
  1,511; a C4 has 1,539.  INPS circ. 194/2014, Tabella 7.20: the porters owe 8.84%,
  the office staff (C, D2 to D4, art. 110 c. 2) 9.19%.
- FIS, D.Lgs. 148/2015 art. 29 c. 8: 0.50% up to five employees, a third of it
  the worker's.
- Art. 6: 0.40% of the worker and 1.70% of the employer on the pay, not on the
  minimum of INPS.  Art. 113: 6.00 to the health fund, 10% of it to INPS (D.L.
  103/1991 art. 9-bis).
- IRPEF, an A3: 23% of 1,243.23 less 30/365 of the work deduction, 1910 + 1190 x
  (28,000 - 16,321.77) / 13,000.  L. 207/2024 art. 1 c. 4: 4.8% of 1,243.23.
"""

from __future__ import annotations

import json
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.pay_item.rounding.policies import money
from tests.knowledge.italian_payroll_engine.period.validation_packet.runner import (
    FOLDER,
    compute_result,
)
from tests.knowledge.italian_payroll_engine.portieri_cases import item

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_CCNL = "portieri-fabbricati-confedilizia"


def _april(packet: str) -> PeriodResult:
    text = (FOLDER / f"{_CCNL}_{packet}.json").read_text(encoding="utf-8")
    return compute_result(json.loads(text)["inputs"])


def _pay(result: PeriodResult) -> Decimal:
    return sum(
        (item(result, name) or Decimal(0) for name in ("base_salary", "seniority")),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("packet", "base", "rate", "ivs", "fis", "fund_worker", "fund_employer"),
    [
        ("ordinary_month", 1511, "8.84", "133.57", "2.52", "5.52", "23.45"),
        ("ordinary_month_office", 1539, "9.19", "141.43", "2.57", "6.16", "26.17"),
        ("ordinary_month_assistant", 1511, "9.19", "138.86", "2.52", "5.83", "24.80"),
    ],
    ids=["porter", "office", "assistant"],
)
def test_the_shares_of_the_worker(
    packet: str,
    base: int,
    rate: str,
    ivs: str,
    fis: str,
    fund_worker: str,
    fund_employer: str,
) -> None:
    """8.84% or 9.19% and a third of 0.50% to INPS; art. 6 on the pay."""
    result = _april(packet)
    parts = {c.name: c.amount for c in result.contribution_breakdown.components}
    pay = _pay(result)

    assert parts["ivs_employee"] == money(base * Decimal(rate) / 100) == Decimal(ivs)
    assert parts["non_ivs_employee"] == money(Decimal(base) / 600) == Decimal(fis)
    assert item(result, "assistenza_contrattuale_2026-04-regular_emp") == Decimal(
        fund_worker
    )
    assert money(pay * 4 / 1000) == Decimal(fund_worker)
    assert item(result, "assistenza_contrattuale_2026-04-regular_er") == Decimal(
        fund_employer
    )
    assert money(pay * 17 / 1000) == Decimal(fund_employer)
    assert item(result, "fondo_sanitario_portieri_2026-04-regular_er") == 6
    assert item(
        result, "fondo_sanitario_portieri_2026-04-regular_solidarity"
    ) == Decimal("0.60")


def test_the_net_pay_of_a_porter() -> None:
    """41.09 of IRPEF, 59.68 exempt, 5.52 of art. 6: 1,256.30."""
    result = _april("ordinary_month")
    taxable = Decimal("1379.32") - Decimal("133.57") - Decimal("2.52")
    deduction = (1910 + 1190 * Decimal("0.8983")) * 30 / 365
    irpef = money(taxable * 23 / 100) - money(deduction)
    exempt = money(taxable * 48 / 1000)

    assert item(result, "irpef") == irpef == Decimal("41.09")
    assert item(result, "somma_esente") == exempt == Decimal("59.68")
    assert (
        result.period_net
        == taxable - irpef + exempt - Decimal("5.52")
        == Decimal("1256.30")
    )
