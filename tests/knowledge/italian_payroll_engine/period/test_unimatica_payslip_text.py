"""Informatica PMI (Unimatica): by hand, the pieces another payroll program lacks.

March 2026, level 3, twenty employees, 30,000 of income in 2025: the facts of the
validation packet of the ordinary month.  The pay is 1,761.59 of minimo, 530.40 of
contingenza and 10.33 of EDR, 2,302.32.

- Art. 7 of the printed edition of 2021: Enfea Salute "euro 120,00 anno (euro 10,00
  mese)", at the employer's charge; the bilateral bodies 72.00 a year.
- INPS solidarity (D.L. 103/1991 art. 9-bis): 10% of the 10.00.
- L. 199/2025 art. 1 c. 7: 5% on the two tranches of the renewal of 8 April 2025
  (CNEL 216350, p. 12), 69.23 from January 2025 and 69.23 from January 2026, out of
  the IRPEF base.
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

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_PACKET = "informatica-pmi-unimatica_ordinary_month.json"
_PAY = Decimal("2302.32")
_WORKER = Decimal("218.46")
_RENEWAL = Decimal("138.46")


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


def test_the_funds_and_the_solidarity(march: PeriodResult) -> None:
    """10.00 and 6.00 to the funds, 1.00 to INPS."""
    items = _items(march)

    assert items["enfea_salute_er"] == Decimal("10.00")
    assert items["enfea_salute_solidarity"] == Decimal("1.00")
    assert items["bilateralita_confapi_er"] == money(Decimal(72) / 12)


def test_the_renewal_leaves_the_irpef_base(march: PeriodResult) -> None:
    """5% of 138.46; brackets on 1,945.40 less the work deduction of the month.

    The income of the year is 25,290.20: 1910 + 1190 x (28,000 - income) / 13,000,
    and 65 more between 25,000 and 35,000.
    """
    taxable = _PAY - _WORKER - _RENEWAL
    share = Decimal("0.2084")
    work = money((1910 + 1190 * share + 65) * 31 / 365)
    further = money(Decimal(1000) * 31 / 365)
    five = [
        e.amount
        for e in march.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    ]

    assert (28000 - Decimal("25290.20")) / 13000 - share < Decimal("0.0001")
    assert taxable == Decimal("1945.40")
    assert five == [money(_RENEWAL / 20)] == [Decimal("6.92")]
    irpef = _items(march)["irpef"]
    assert irpef == money(taxable * 23 / 100) - work - further == Decimal("173.71")


def test_the_net(march: PeriodResult) -> None:
    """The pay less INPS, IRPEF and the 5%."""
    assert march.period_net == _PAY - _WORKER - Decimal("180.63")
