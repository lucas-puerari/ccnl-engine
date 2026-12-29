"""Multiservizi of the cooperatives: by hand, what another program lacks.

March 2026, level 2, twenty employees, 30,000 of income in 2025: the facts of
the validation packet of the ordinary month.  The pay is 819.21 of tabellare,
513.96 of contingenza and 10.33 of EDR, 1,343.50; INPS raises the base to
58.13 x 26 = 1,511.38 (circ. 6/2026, p. 3), taken as 1,511.

- CIGS, D.Lgs. 148/2015 art. 23 c. 1-bis, above fifteen employees: "0,90 per
  cento [...] di cui lo 0,30 per cento è a carico del lavoratore".
- FIS, art. 29 c. 8, above five employees: "0,80 per cento"; a third to the
  worker, two to the employer (art. 33 c. 1).
- ASIM, art. 69 (text of 2021, p. 80): "€ 6,00 mensili" of the employer.
  ONBSI, art. 66 (p. 29): "€ 0,50 a carico del datore di lavoro e di € 0,50 a
  carico del lavoratore mensili".
- INPS solidarity (D.L. 103/1991 art. 9-bis): 10% of the 6.00 of ASIM.
- L. 199/2025 art. 1 c. 7: 5% on the 40.00 of the renewal of 13 June 2025,
  819.21 less 779.21, out of the IRPEF base.  The 10.00 up to 779.21 are the
  fifth tranche of the renewal of 2021 and stay in it.
- L. 207/2024 art. 1 c. 4: 4.8% between 15,000 and 20,000 of income, on the pay
  of the month (AdE circ. 4/E of 2025, pp. 14-15), without those 40.00.
"""

from __future__ import annotations

import json
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.rounding.policies import money
from tests.knowledge.italian_payroll_engine.period.validation_packet.runner import (
    FOLDER,
    compute,
    compute_result,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("multiservizi-cooperative-confapi")

_PACKET = "multiservizi-cooperative-confapi_ordinary_month.json"
_BASE = Decimal(1511)
#: 1,343.50 less 147.42 of INPS and less the 40.00 of the renewal.
_TAXABLE = Decimal("1156.08")


def _inputs() -> dict[str, Any]:
    packet = json.loads((FOLDER / _PACKET).read_text(encoding="utf-8"))
    inputs: dict[str, Any] = packet["inputs"]
    return inputs


@pytest.fixture(scope="module")
def march() -> PeriodResult:
    """Return March 2026 of the packet.

    Returns:
        The run.
    """
    return compute_result(_inputs())


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.replace("_2026-03-regular", ""): i.amount for i in result.pay_items
    }


def test_the_rates_in_force_from_2022_on_the_minimum_base(march: PeriodResult) -> None:
    """9.19% + 0.80%/3 + 0.30% of the worker; 39.87% in all.

    The whole is 33.00 of IVS, 5.17 of the other funds, 0.80 of FIS and 0.90
    of CIGS: INPS takes it as one amount, and the employer owes the rest.
    """
    worker = Decimal("9.19") + Decimal("0.80") / 3 + Decimal("0.30")
    whole = Decimal(33) + Decimal("5.17") + Decimal("0.80") + Decimal("0.90")
    items = _items(march)

    assert items["inps_employee"] == money(_BASE * worker / 100) == Decimal("147.42")
    assert money(_BASE * whole / 100) == Decimal("602.44")
    assert items["inps_employer"] == Decimal("602.44") - Decimal("147.42")


@pytest.mark.parametrize(
    ("headcount", "worker", "employer"),
    [
        # Six to fifteen: FIS at 0.80% without CIGS.
        (15, "142.89", "446.55"),
        # Up to five: FIS at 0.50%.
        (5, "141.38", "443.52"),
    ],
)
def test_the_size_of_the_firm_sets_the_two_rates(
    headcount: int, worker: str, employer: str
) -> None:
    """The CIGS starts above fifteen employees; 0.60 is the solidarity."""
    outputs = ["employee_contributions", "employer_contributions"]
    found = compute({**_inputs(), "headcount": headcount}, outputs)

    assert list(found.values()) == [Decimal(worker), Decimal(employer)]


def test_the_two_funds_and_the_solidarity(march: PeriodResult) -> None:
    """6.00 and 0.50 of the employer, 0.50 of the worker, 0.60 to INPS."""
    items = _items(march)

    assert items["asim_er"] == Decimal("6.00")
    assert items["asim_solidarity"] == Decimal("0.60")
    assert items["onbsi_er"] == items["onbsi_emp"] == Decimal("0.50")


def test_the_renewal_leaves_the_irpef_base(march: PeriodResult) -> None:
    """5% of 40.00; 23% of 1,156.08 less the work deduction of the month.

    The income of the year is 16,364.85: three months at 1,343.50 less 147.42,
    eleven payments at 1,343.50 less 9.75667%, less 40.00 x 14.
    The deduction is 1910 + 1190 x (28,000 - income) / 13,000.
    """
    paid = 3 * (Decimal("1343.50") - Decimal("147.42"))
    ahead = 11 * Decimal("1343.50") - Decimal("1441.89")
    share = Decimal("0.8950")
    deduction = money((1910 + 1190 * share) * 31 / 365)
    five = [
        e.amount
        for e in march.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    ]

    income = paid + ahead - 14 * 40
    assert income == Decimal("16364.85")
    assert 0 <= (28000 - income) / 13000 - share < Decimal("0.0001")
    assert five == [money((Decimal("819.21") - Decimal("779.21")) / 20)]
    irpef = _items(march)["irpef"]
    assert irpef == money(_TAXABLE * 23 / 100) - deduction == Decimal("13.22")


def test_the_exempt_sum_on_the_pay_of_the_month(march: PeriodResult) -> None:
    """4.8% of 1,156.08 is 55.49, and the net 1,235.85."""
    exempt = money(_TAXABLE * 48 / 1000)

    assert _items(march)["somma_esente"] == exempt == Decimal("55.49")
    assert march.period_net == (
        Decimal("1343.50")
        - Decimal("147.42")
        - Decimal("15.22")
        - Decimal("0.50")
        + exempt
    )
