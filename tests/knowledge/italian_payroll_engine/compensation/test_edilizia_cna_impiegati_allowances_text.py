"""Building crafts, impiegati: the allowances of the duties and of the titles.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.
Minimi of 2026: level 3 1,426.72, level 4 1,533.88, level 5 1,646.04; ex
contingenza of level 5 522.91.

- Art. 54 (p. 87): 8% of minimo and ex contingenza, 2,168.95: 173.52;
- Art. 51 (p. 86): 25% of the same and of the premio di produzione: 542.24;
- Art. 53 b (pp. 86-87): 7.75 a month in a tunnel, absorbed by a superminimo;
- Art. 77 (p. 120): 5% of the minimo to a graduate of level 5, 82.30; 8% to a
  diplomato of the third category, 114.14 at level 3 and 122.71 at level 4.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import OvertimeEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_CNA = "edilizia-artigianato-cna"


def _items(worker: str, **facts: object) -> dict[str, Decimal]:
    result = building_payslip(f"{_CNA} {worker}", **facts)  # type: ignore[arg-type]
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("worker", "code", "pay"),
    [
        ("5 impiegato cash_handler_with_error_liability", "CASH_HANDLING", "173.52"),
        ("1 impiegato cash_handler_with_error_liability", "CASH_HANDLING", "128.79"),
        ("1 impiegato lavori_galleria", "GALLERIA", "7.75"),
        ("5 impiegato direttivo_senza_limitazione_orario", "DIRETTIVO", "542.24"),
        ("5 impiegato lavori_galleria", "GALLERIA", "7.75"),
        ("5 impiegato laureato_tecnico_amministrativo", "LAUREATO", "82.30"),
        ("3 impiegato diplomato_tecnico_amministrativo", "DIPLOMATO", "114.14"),
        ("4 impiegato diplomato_tecnico_amministrativo", "DIPLOMATO", "122.71"),
    ],
)
def test_the_allowance_of_the_role(worker: str, code: str, pay: str) -> None:
    """A month of the allowance the article sets."""
    assert _items(worker)[f"allowance_{code}"] == Decimal(pay)


def test_a_superminimo_absorbs_the_tunnel() -> None:
    """Art. 53: "assorbite [...] anche da superminimi in atto"."""
    given = IndividualElement(
        "superminimo", Decimal(50), absorbable=True, as_of=date(2026, 3, 1)
    )
    worker = "5 impiegato lavori_galleria"
    paid = _items(worker, individual=(given,))
    assert paid.get("allowance_GALLERIA", Decimal(0)) == 0


@pytest.mark.parametrize(
    ("role", "pay"),
    [
        ("", "169.25"),
        # n. 10 of art. 48 in the signed text is not in the list of art. 57
        (" cash_handler_with_error_liability", "169.25"),
        # (2,168.95 + 82.30) / 173 x 10 x 1.35
        (" laureato_tecnico_amministrativo", "175.68"),
    ],
    ids=["plain", "cash", "graduate"],
)
def test_the_overtime_hour(role: str, pay: str) -> None:
    """Art. 57: elements 1, 2, 3, 4, 7 and 8 of art. 48."""
    event = OvertimeEvent(event_date=date(2026, 3, 10), hours=Decimal(10))
    worker = f"{_CNA} 5 impiegato{role}"
    plain = building_payslip(worker)
    paid = building_payslip(worker, events=(event,))
    assert paid.period_gross - plain.period_gross == Decimal(pay)


def test_the_premio_annuo_counts_from_july() -> None:
    """Art. 64: hired on 1 September 2025, ten twelfths at 30 June 2026.

    2,179.28 a month with the EDR: 1,816.07.
    """
    run = PayrollRun.fourteenth(2026, 6)
    result = building_payslip(f"{_CNA} 5 impiegato", 6, run=run, hired=date(2025, 9, 1))
    assert result.period_gross == Decimal("1816.07")


@pytest.mark.parametrize(
    ("role", "gross"),
    [("", "2179.28"), (" cash_handler_with_error_liability", "2352.80")],
    ids=["plain", "cash"],
)
def test_the_tredicesima_is_on_the_elements_1_to_12(role: str, gross: str) -> None:
    """Art. 63: the month with the cash handling, n. 9."""
    run = PayrollRun.thirteenth(2026, 12)
    result = building_payslip(f"{_CNA} 5 impiegato{role}", 12, run=run)
    assert result.period_gross == Decimal(gross)
