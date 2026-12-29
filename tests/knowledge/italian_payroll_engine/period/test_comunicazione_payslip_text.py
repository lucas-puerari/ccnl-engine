"""Area comunicazione: by hand, the pieces another payroll program lacks.

March 2026, level 4, an operaio hired on 1 March by a firm of ten, 30,000 of income
in 2025: the facts of the validation packet of the ordinary month.  The pay is the
1,808.56 of the table of 25 November 2024 (p. 2); INPS takes it as 1,809.

- FSBA, regulation of 11 September 2024, art. 3 (p. 2): "0,60% [...] di cui 1/4
  per il lavoratore e 3/4 per il datore di lavoro", up to fifteen employees.
- EBNA, accord of 17 December 2021 (pp. 2-3): "pari ad euro 11,65 mensili per
  dodici mensilità".  SAN.ARTI., art. 18 (p. 17): "10,42 euro mensili".
- INPS solidarity (D.L. 103/1991 art. 9-bis): 10% of the 10.42 and of the 43.84
  a year of the EBNA quota that pay for services.
- L. 199/2025 art. 1 c. 7: 5% on the 160.00 of the renewal, 1,808.56 less the
  1,648.56 of November 2024, out of the IRPEF base.
- L. 207/2024 art. 1 c. 4: 4.8% between 15,000 and 20,000 of income, on the pay
  of the month (AdE circ. 4/E of 2025, pp. 14-15), without those 160.00.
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

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_PACKET = "comunicazione-artigianato-confartigianato_ordinary_month.json"
_PAY = Decimal("1808.56")
_BASE = Decimal(1809)
_RENEWAL = Decimal("160.00")
#: 1,808.56 less 9.34% of 1,809 and less the 160.00 of the renewal.
_TAXABLE = Decimal("1479.60")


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


def test_the_contributions(march: PeriodResult) -> None:
    """9.19% and 0.15% of 1,809 from the worker, 0.45% of FSBA from the firm."""
    parts = {c.name: c.amount for c in march.contribution_breakdown.components}

    assert parts["solidarity_fund_employee"] == money(_BASE * 15 / 10000)
    assert parts["solidarity_fund_employer"] == money(_BASE * 45 / 10000)
    assert _items(march)["inps_employee"] == Decimal("166.25") + Decimal("2.71")


def test_the_two_funds_and_the_solidarity_on_them(march: PeriodResult) -> None:
    """11.65 and 10.42 to the funds, 0.37 and 1.04 to INPS."""
    items = _items(march)

    assert items["ebna_er"] == money(Decimal("139.80") / 12) == Decimal("11.65")
    assert items["ebna_solidarity"] == money(Decimal("43.84") / 12 / 10)
    assert items["sanarti_er"] == Decimal("10.42")
    assert items["sanarti_solidarity"] == Decimal("1.04")


def test_the_renewal_leaves_the_irpef_base(march: PeriodResult) -> None:
    """5% of 160.00; 23% of 1,479.60 less the work deduction of the month.

    The income of the year is ten months and ten twelfths of the thirteenth of
    1,648.56, less 168.96 in March and 9.34% of 1,808.56 in the rest, 16,029.39:
    1910 + 1190 x (28,000 - income) / 13,000.
    """
    payments = Decimal(65) / 6
    income = payments * (_PAY - _RENEWAL) - Decimal("168.96")
    income -= (payments - 1) * money(_PAY * 934 / 10000)
    share = Decimal("0.9208")
    deduction = money((1910 + 1190 * share) * 31 / 365)
    five = [
        e.amount
        for e in march.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    ]

    assert money(income) == Decimal("16029.39")
    assert 0 <= (28000 - income) / 13000 - share < Decimal("0.0001")
    assert five == [money(_RENEWAL / 20)] == [Decimal("8.00")]
    irpef = _items(march)["irpef"]
    assert irpef == money(_TAXABLE * 23 / 100) - deduction == Decimal("85.03")


def test_the_exempt_sum_on_the_pay_of_the_month(march: PeriodResult) -> None:
    """4.8% of 1,479.60 is 71.02, and the net 1,617.59."""
    exempt = money(_TAXABLE * 48 / 1000)

    assert _items(march)["somma_esente"] == exempt == Decimal("71.02")
    assert (
        march.period_net
        == (_PAY - Decimal("168.96") - Decimal("93.03") + exempt)
        == Decimal("1617.59")
    )
