"""Pulizia artigianato: by hand, the pieces another payroll program lacks.

March 2026, level 5, ten employees, 30,000 of income in 2025: the facts of the
validation packet of the ordinary month.  The pay is 1,304.97 of tabellare and
88.17 of special allowance, 1,393.14; INPS raises the base to 58.13 x 26 =
1,511.38 (circ. 6/2026, p. 3), taken as 1,511.

- FSBA, regulation of 11 September 2024, art. 3 (p. 2): "0,60% [...] di cui 1/4
  per il lavoratore e 3/4 per il datore di lavoro", up to fifteen employees.
- EBNA, accord of 17 December 2021 (pp. 2-3): "pari ad euro 11,65 mensili per
  dodici mensilità".  SAN.ARTI., regulation, art. 7: "euro 10,42 mensili".
- INPS solidarity (D.L. 103/1991 art. 9-bis): 10% of the 10.42 and of the 43.84
  a year of the EBNA quota that pay for services.
- L. 199/2025 art. 1 c. 7: 5% on the 40.00 of the renewal of 17 December 2025,
  1,304.97 less 1,264.97, out of the IRPEF base.
- L. 207/2024 art. 1 c. 4: 4.8% between 15,000 and 20,000 of income, on the pay
  of the month (AdE circ. 4/E of 2025, pp. 14-15), without those 40.00.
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

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_PACKET = "pulizia-artigianato-confartigianato_ordinary_month.json"
_BASE = Decimal(1511)
_WORKER = Decimal("2.27")
#: 1,393.14 less 9.34% of 1,511 and less the 40.00 of the renewal.
_TAXABLE = Decimal("1212.01")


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


def test_the_wage_integration_fund_on_the_minimum_base(march: PeriodResult) -> None:
    """0.15% and 0.45% of 1,511: 2.27 and 6.80."""
    parts = {c.name: c.amount for c in march.contribution_breakdown.components}

    assert parts["solidarity_fund_employee"] == _WORKER == money(_BASE * 15 / 10000)
    assert parts["solidarity_fund_employer"] == money(_BASE * 45 / 10000)
    assert _items(march)["inps_employee"] == money(_BASE * 919 / 10000) + _WORKER


def test_the_two_funds_and_the_solidarity_on_them(march: PeriodResult) -> None:
    """11.65 and 10.42 to the funds, 0.37 and 1.04 to INPS."""
    items = _items(march)

    assert items["ebna_er"] == money(Decimal("139.80") / 12) == Decimal("11.65")
    assert items["ebna_solidarity"] == money(Decimal("43.84") / 12 / 10)
    assert items["sanarti_er"] == Decimal("10.42")
    assert items["sanarti_solidarity"] == Decimal("1.04")


def test_the_renewal_leaves_the_irpef_base(march: PeriodResult) -> None:
    """5% of 40.00; 23% of 1,212.01 less the work deduction of the month.

    The income of the year is 15,788.83: 1910 + 1190 x (28,000 - income) / 13,000.
    """
    share = Decimal("0.9393")
    deduction = money((1910 + 1190 * share) * 31 / 365)
    five = [
        e.amount
        for e in march.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    ]

    assert (28000 - Decimal("15788.83")) / 13000 - share < Decimal("0.0001")
    assert five == [money((Decimal("1304.97") - Decimal("1264.97")) / 20)]
    irpef = _items(march)["irpef"]
    assert irpef == money(_TAXABLE * 23 / 100) - deduction == Decimal("21.61")


def test_the_exempt_sum_on_the_pay_of_the_month(march: PeriodResult) -> None:
    """4.8% of 1,212.01 is 58.18, and the net 1,286.58."""
    exempt = money(_TAXABLE * 48 / 1000)

    assert _items(march)["somma_esente"] == exempt == Decimal("58.18")
    assert march.period_net == (
        Decimal("1393.14") - Decimal("141.13") - Decimal("23.61") + exempt
    )
