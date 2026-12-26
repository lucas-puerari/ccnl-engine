"""The contributions of the building crafts to the Cassa Edile, on the text of 2025.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...).  Art. 43
(p. 76): "2,25% sugli elementi della retribuzione di cui al punto 3 dell'Art. 25",
"per 5/6 a carico dei datori di lavoro e per 1/6 a carico dei lavoratori".
Allegato E (pp. 174-175): "0,18%" of the same elements "maggiorati del 23,45%",
from the firm and from the worker.  Table of p. 53: formazione e sicurezza 1%,
qualificazione del settore 0,20%, prepensionamenti 0,20%, FIO 0,10% (Art. 103,
p. 148: minimo, contingenza, EDR and ITS).  Allegato G-2025 (p. 251): FAQS, 2,00
a month "per ogni dipendente in forza a decorrere dal 1 ottobre 2025".

March 2026, 173 hours, level 3: 1,426.72 + 517.85 = 1,944.57.
- 0.375% = 7.29 and 1.875% = 36.46; 0.18% x 1.2345 = 0.22221% = 4.32 each;
- 1% = 19.45; 0.20% = 3.89 twice; 0.10% of 1,954.90 with the EDR = 1.95.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.compensation.individual.inputs import IndividualElement
from tests.knowledge.ccnl_engine.compensation.building_payslips import building_payslip

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_OPERAIO = "edilizia-artigianato-cna 3 operaio"
_FUNDS = (
    "cassa_edile_contributi",
    "quota_nazionale",
    "formazione_sicurezza",
    "fondo_qualificazione_settore",
    "fondo_prepensionamenti",
    "fondo_incentivo_occupazione",
    "faqs",
)


def _shares(
    worker: str,
    side: str,
    hours: int | None = None,
    individual: tuple[IndividualElement, ...] = (),
) -> dict[str, str]:
    result = building_payslip(worker, hours=hours, individual=individual)
    found: dict[str, str] = {}
    for item in result.pay_items:
        for code in _FUNDS:
            if item.item_id.startswith(code) and item.item_id.endswith(f"_{side}"):
                found[code] = str(item.amount)
    return found


def test_the_operaio_pays_two_contributions() -> None:
    """7.29 to the Cassa Edile and 4.32 of quota nazionale, off the net."""
    assert _shares(_OPERAIO, "emp", hours=173) == {
        "cassa_edile_contributi": "7.29",
        "quota_nazionale": "4.32",
    }


def test_the_firm_pays_seven() -> None:
    """The rates the national text fixes, on their own elements."""
    assert _shares(_OPERAIO, "er", hours=173) == {
        "cassa_edile_contributi": "36.46",
        "quota_nazionale": "4.32",
        "formazione_sicurezza": "19.45",
        "fondo_qualificazione_settore": "3.89",
        "fondo_prepensionamenti": "3.89",
        "fondo_incentivo_occupazione": "1.95",
        "faqs": "2.00",
    }


def test_a_superminimo_is_in_the_paga_base_di_fatto() -> None:
    """100.00 more: 2,044.57 for the point 3, but not for the FIO of Art. 103."""
    merit = IndividualElement("merito", Decimal(100))
    paid = _shares(_OPERAIO, "er", hours=173, individual=(merit,))
    assert paid["cassa_edile_contributi"] == "38.34"
    assert paid["fondo_incentivo_occupazione"] == "1.95"


def test_the_impiegati_have_the_faqs_alone() -> None:
    """The Casse Edili register the operai; the 2.00 are for each employee."""
    clerk = "edilizia-artigianato-cna 5 impiegato"
    assert _shares(clerk, "emp") == {}
    assert _shares(clerk, "er") == {"faqs": "2.00"}
