"""Acconciatura: by hand, the pieces another payroll program lacks.

March 2026, level 3, ten employees, 30,000 of income in 2025: the facts of the
validation packet of the ordinary month.  The pay is the 1,472.00 of the table of
the renewal of 20 May 2024; INPS raises the base to 58.13 x 26 = 1,511.38 (circ.
6/2026, p. 3), taken as 1,511.

- FSBA, regulation of 11 September 2024, art. 3 (p. 2): "0,60% [...] di cui 1/4
  per il lavoratore e 3/4 per il datore di lavoro", up to fifteen employees.
- EBNA, accord of 17 December 2021 (pp. 2-3): "pari ad euro 11,65 mensili per
  dodici mensilità".  SAN.ARTI., art. 9 bis of the renewal of 10 October 2022.
- INPS solidarity (D.L. 103/1991 art. 9-bis): 10% of the 10.42 and of the 43.84
  a year of the EBNA quota that pay for services.
- L. 199/2025 art. 1 c. 7: 5% on the 163.00 of the renewal, 1,472.00 less the
  1,309.00 of April 2024, out of the IRPEF base.
- L. 207/2024 art. 1 c. 4: 4.8% between 15,000 and 20,000 of income, on the pay
  of the month (AdE circ. 4/E of 2025, pp. 14-15), without those 163.00.
"""

from __future__ import annotations

import json
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.rounding.policies import money
from tests.knowledge.italian_payroll_engine.period.validation_packet.runner import (
    FOLDER,
    compute_result,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_PACKET = "acconciatura-estetica-confartigianato_ordinary_month.json"
_BASE = Decimal(1511)
_RENEWAL = Decimal("163.00")
#: 1,472.00 less 9.34% of 1,511 and less the 163.00 of the renewal.
_TAXABLE = Decimal("1167.87")


@pytest.fixture(scope="module")
def march() -> PeriodResult:
    """Return March 2026 of the packet.

    Returns:
        The run.
    """
    packet = json.loads((FOLDER / _PACKET).read_text(encoding="utf-8"))
    return compute_result(packet["inputs"])


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.replace("_2026-03-regular", ""): i.amount for i in result.pay_items
    }


def test_the_contributions_on_the_minimum_base(march: PeriodResult) -> None:
    """9.19% and 0.15% of 1,511 from the worker, 0.45% of FSBA from the firm."""
    parts = {c.name: c.amount for c in march.contribution_breakdown.components}

    assert parts["solidarity_fund_employee"] == money(_BASE * 15 / 10000)
    assert parts["solidarity_fund_employer"] == money(_BASE * 45 / 10000)
    assert _items(march)["inps_employee"] == Decimal("138.86") + Decimal("2.27")


def test_the_two_funds_and_the_solidarity_on_them(march: PeriodResult) -> None:
    """11.65 and 10.42 to the funds, 0.37 and 1.04 to INPS."""
    items = _items(march)

    assert items["ebna_er"] == money(Decimal("139.80") / 12) == Decimal("11.65")
    assert items["ebna_solidarity"] == money(Decimal("43.84") / 12 / 10)
    assert items["sanarti_er"] == Decimal("10.42")
    assert items["sanarti_solidarity"] == Decimal("1.04")


def test_the_renewal_leaves_the_irpef_base(march: PeriodResult) -> None:
    """5% of 163.00; 23% of 1,167.87 less the work deduction of the month.

    The income of the year is thirteen payments of 1,309.00 less 141.13 in January,
    February and March and less 9.34% of 1,472.00 in the other ten, 15,218.76:
    1910 + 1190 x (28,000 - income) / 13,000.
    """
    income = 13 * Decimal("1309.00") - 3 * Decimal("141.13")
    income -= 10 * Decimal("1472.00") * 934 / 10000
    share = Decimal("0.9831")
    deduction = money((1910 + 1190 * share) * 31 / 365)
    five = [
        e.amount
        for e in march.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    ]

    assert money(income) == Decimal("15218.76")
    assert 0 <= (28000 - income) / 13000 - share < Decimal("0.0001")
    assert five == [money(_RENEWAL / 20)] == [Decimal("8.15")]
    irpef = _items(march)["irpef"]
    assert irpef == money(_TAXABLE * 23 / 100) - deduction == Decimal("7.03")


def test_the_exempt_sum_on_the_pay_of_the_month(march: PeriodResult) -> None:
    """4.8% of 1,167.87 is 56.06, and the net 1,371.75."""
    exempt = money(_TAXABLE * 48 / 1000)

    assert _items(march)["somma_esente"] == exempt == Decimal("56.06")
    assert march.period_net == (
        Decimal("1472.00") - Decimal("141.13") - Decimal("15.18") + exempt
    )
