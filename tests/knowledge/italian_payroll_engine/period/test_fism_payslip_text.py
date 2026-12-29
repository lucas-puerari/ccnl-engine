"""FISM: by hand, what another payroll program lacks in its March payslips.

March 2026, ten employees, 30,000 of income in 2025: the facts of the three packets
of the ordinary month, an auxiliary of level I, a teacher of level VI, a coordinator
of level VII.  The pay is the minimo of art. 42 B (p. 33): 1,447.95, 1,659.55 and
1,824.19; before the renewal of 28 May 2025 it was 1,381.82, 1,584.55 and 1,740.88.

- FIS, D.Lgs. 148/2015 art. 29 c. 8, above five employees: "0,80 per cento"; a third
  to the worker, two to the employer (art. 33 c. 1).
- Health fund, art. 45 bis (p. 35): 7.00 a month of the employer until June 2026, and
  the 10% of INPS solidarity on it (D.L. 103/1991 art. 9-bis).
- INPS minimum: 58.13 x 26 = 1,511.38, above the pay of level I, taken as 1,511.
- L. 199/2025 art. 1 c. 7: 5% on the increment of the renewal, out of the IRPEF base.
- L. 207/2024 art. 1 c. 4: 4.8% between 15,000 and 20,000 of income, on the pay of the
  month (AdE circ. 4/E of 2025, pp. 14-15); c. 6: a further 1,000 a year of deduction
  above 20,000, 84.93 for the 31 days.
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
    compute_result,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("scuole-materne-fism")

_AUXILIARY = "ordinary_month_auxiliary"
_TEACHER = "ordinary_month"
_COORDINATOR = "ordinary_month_coordinator"


def _run(packet: str, **facts: Any) -> PeriodResult:  # noqa: ANN401
    path = FOLDER / f"scuole-materne-fism_{packet}.json"
    inputs = json.loads(path.read_text(encoding="utf-8"))["inputs"]
    return compute_result(inputs | facts)


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


def _substitute(result: PeriodResult) -> list[Decimal]:
    account = AccountKind.SUBSTITUTE_TAX
    return [e.amount for e in result.ledger_entries if e.account is account]


@pytest.mark.parametrize(
    ("packet", "base", "worker", "employer"),
    [
        (_AUXILIARY, 1511, "142.89", "445.95"),
        (_TEACHER, 1660, "156.98", "489.92"),
        (_COORDINATOR, 1824, "172.49", "538.32"),
    ],
)
def test_the_rates_in_force_from_2022(
    packet: str, base: int, worker: str, employer: str
) -> None:
    """9.19% + 0.80% / 3 of the worker; 33.00 + 5.17 + 0.80 = 38.97% in all."""
    items = _items(_run(packet))
    rate = Decimal("9.19") + Decimal("0.80") / 3
    whole = money(base * Decimal("38.97") / 100)

    assert items["inps_employee"] == money(base * rate / 100) == Decimal(worker)
    assert items["inps_employer"] == whole - Decimal(worker) == Decimal(employer)


def test_the_health_fund_and_its_solidarity() -> None:
    """7.00 of the employer and 0.70 to INPS."""
    found = [i.amount for i in _run(_TEACHER).pay_items if "asi_scuola" in i.item_id]

    assert found == [Decimal("7.00"), Decimal("0.70")]


@pytest.mark.parametrize(
    ("packet", "month", "increment", "five"),
    [
        (_AUXILIARY, 3, "66.13", "3.31"),
        (_TEACHER, 3, "75.00", "3.75"),
        (_COORDINATOR, 3, "83.31", "4.17"),
        # From 1 September the 40.00 of the renewal of 7 July 2026 are in it too.
        (_TEACHER, 9, "115.00", "5.75"),
    ],
)
def test_the_two_renewals_leave_the_irpef_base(
    packet: str, month: int, increment: str, five: str
) -> None:
    """5% of all that the two renewals added to the minimo of 2023."""
    result = _run(packet, month=month)

    assert _substitute(result) == [money(Decimal(increment) / 20)] == [Decimal(five)]


def test_the_tax_and_the_net_of_the_teacher() -> None:
    """23% of 1,427.57 less the deduction of March: 92.72; the net is 1,474.62.

    The deduction of the year is 1910 + 1190 x (28,000 - income) / 13,000 on an
    income of 18,558.83: 2,774.18, and 235.62 for 31 days of 365.
    """
    result = _run(_TEACHER)
    base = Decimal("1659.55") - Decimal("156.98") - Decimal("75.00")
    income = 3 * base + 10 * (Decimal("1659.55") * (1 - Decimal("0.09456667")) - 75)
    share = Decimal("0.7262")
    exempt = money(base * 48 / 1000)

    assert money(income) == Decimal("18558.83")
    assert 0 <= (28000 - income) / 13000 - share < Decimal("0.0001")
    tax = money(base * 23 / 100) - money((1910 + 1190 * share) * 31 / 365)
    assert _items(result)["irpef"] == tax == Decimal("92.72")
    assert _items(result)["somma_esente"] == exempt == Decimal("68.52")
    assert result.period_net == base + 75 - tax - Decimal("3.75") + exempt
    assert result.period_net == Decimal("1474.62")


def test_the_coordinator_has_the_deduction_and_not_the_sum() -> None:
    """Above 20,000 of income: 84.93 of deduction for March, no exempt sum."""
    result = _run(_COORDINATOR)
    base = Decimal("1824.19") - Decimal("172.49") - Decimal("83.31")
    more = money(Decimal(1000) * 31 / 365)
    work = money(Decimal("2606.63") * 31 / 365)

    assert more == Decimal("84.93")
    assert "somma_esente" not in _items(result)
    tax = money(base * 23 / 100) - work - more
    assert abs(_items(result)["irpef"] - tax) <= Decimal("0.01")
    assert result.period_net == Decimal("1593.12")
