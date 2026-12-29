"""Hotels with one and two stars: by hand, what another payroll program lacks.

March 2026, level 5, twenty employees, 30,000 of income in 2025: the facts of
the validation packet of the ordinary month.  The table of the program stops at
October 2015, 1,430.65; the rest is in the signed texts.

- Renewal of 18 January 2014, art. 152 c. 2 (p. 18): 1,447.07 from
  April 2016.  Agreement of 5 July 2024, art. 152 c. 2 (p. 43): 1,513.73 from
  July 2024, 1,551.24 from June 2025.
- Art. 23 c. 3 (p. 13), an employer that does not pay the EBNT: "un elemento
  distinto della retribuzione non assorbibile, pari allo 0,60% della paga base
  conglobata".  Art. 163 c. 10 (p. 48), one that does not pay the FAST: "un
  elemento distinto della retribuzione, non assorbibile, pari a 14,00 euro
  lordi".  Both "utile [...] incluso il trattamento di fine rapporto".
- D.Lgs. 148/2015 above fifteen employees: CIGS 0.90% (art. 23 c. 1-bis) and FIS
  0.80% (art. 29 c. 8), a third to the worker.
- L. 199/2025 art. 1 c. 7: 5% on the increases of the renewal of 2024, out of
  the IRPEF base.
- L. 207/2024 art. 1 c. 4: 4.8% between 15,000 and 20,000 of income, on the pay
  of the month (AdE circ. 4/E of 2025, pp. 14-15), without those increases.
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

pytestmark = pytest.mark.census("turismo-federalberghi-alberghi-minori")

_PACKET = "turismo-federalberghi-alberghi-minori_ordinary_month.json"
_BASE = Decimal("1551.24")
#: 1,551.24 less the 1,447.07 of April 2016: the increases of 2024 and 2025.
_RENEWAL = Decimal("104.17")
#: 1,574.55 less 153.67 of INPS and less the increases.
_TAXABLE = Decimal("1316.71")


def _march(level: str = "5") -> PeriodResult:
    packet = json.loads((FOLDER / _PACKET).read_text(encoding="utf-8"))
    category = "quadro" if level in {"A", "B"} else "impiegato"
    return compute_result({
        **packet["inputs"],
        "level_code": level,
        "category": category,
    })


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.replace("_2026-03-regular", ""): i.amount for i in result.pay_items
    }


@pytest.mark.parametrize(
    ("level", "base"),
    [
        ("A", "2355.58"),
        ("B", "2181.02"),
        ("1", "2031.35"),
        ("2", "1857.29"),
        ("3", "1752.19"),
        ("4", "1653.98"),
        ("5", "1551.24"),
        ("6s", "1491.89"),
        ("6", "1470.66"),
        ("7", "1378.29"),
    ],
)
def test_the_pay_of_every_level_since_june_2025(level: str, base: str) -> None:
    """Column of June 2025 of art. 152 c. 2, read on the image of p. 43."""
    assert _items(_march(level))["base_salary"] == Decimal(base)


def test_the_two_elements_of_an_employer_outside_the_funds() -> None:
    """0.60% of 1,551.24 is 9.31, and 14.00: the gross is 1,574.55."""
    march = _march()
    items = _items(march)

    assert items["allowance_ebnt_element"] == money(_BASE * 6 / 1000) == Decimal("9.31")
    assert items["allowance_fast_element"] == Decimal("14.00")
    assert march.period_gross == _BASE + Decimal("9.31") + Decimal("14.00")


def test_the_wage_integration_rates_since_2022() -> None:
    """9.19% of IVS, a third of 0.80% and of 0.90%: 9.75667% of 1,575, 153.67."""
    rate = Decimal("0.0919") + (Decimal("0.0080") + Decimal("0.0090")) / 3

    assert _items(_march())["inps_employee"] == money(1575 * rate)


def test_the_renewal_leaves_the_irpef_base() -> None:
    """5% of 104.17; 23% of 1,316.71 less the work deduction of the month.

    The income of the year is 18,433.94: 1910 + 1190 x (28,000 - income) / 13,000.
    """
    march = _march()
    income = _TAXABLE * 14
    share = Decimal("0.7358")
    deduction = money((1910 + 1190 * share) * 31 / 365)
    five = [
        e.amount
        for e in march.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    ]

    assert _BASE - Decimal("1447.07") == _RENEWAL
    assert 0 <= (28000 - income) / 13000 - share < Decimal("0.0001")
    assert five == [money(_RENEWAL / 20)] == [Decimal("5.21")]
    irpef = _items(march)["irpef"]
    assert irpef == money(_TAXABLE * 23 / 100) - deduction == Decimal("66.25")


def test_the_exempt_sum_on_the_pay_of_the_month() -> None:
    """4.8% of 1,316.71 is 63.20, and the net 1,412.62."""
    march = _march()
    exempt = money(_TAXABLE * 48 / 1000)

    assert _items(march)["somma_esente"] == exempt == Decimal("63.20")
    assert march.period_net == (
        Decimal("1574.55") - Decimal("153.67") - Decimal("71.46") + exempt
    )
