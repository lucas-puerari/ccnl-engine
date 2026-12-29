"""Levels a quadro shares with the clerks: the category tells who is paid.

ANIA art. 92 (coordinated text of 15 December 2017, PDF 8ece93852140, pp. 105
and 106): "Per i lavoratori appartenenti al 6° livello Quadro è prevista
un'indennità economica", while the clerks of the Area professionale B,
"Posizione organizzativa 3 - 6° livello retributivo", have none.  Allegato 2/F
of 2026: 74.09 a month.

Tessile artigianato (text of 16 July 2024, PDF a42631366ff4) art. 29 (p. 28),
Settore Occhialeria: "6° livello impiegati/quadri"; art. 119 (p. 133): "al
personale con qualifica di quadro sarà riconosciuta una indennità di funzione
di Euro 20,66".
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.legal_scenario


def _gross(
    ccnl_id: str, level: str, category: WorkerCategory, subsector: str | None = None
) -> Decimal:
    return regular_period(
        month=5,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level,
            category=category,
            contract_type=Permanent(),
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
    ).period_gross


@pytest.mark.census("assicurazioni-ania")
def test_the_ania_quadro_of_the_sixth_level() -> None:
    """2,455.37 the clerk of position 3, 2,529.46 the quadro."""
    clerk = _gross("assicurazioni-ania", "L6", WorkerCategory.IMPIEGATO)
    quadro = _gross("assicurazioni-ania", "L6", WorkerCategory.QUADRO)

    assert (clerk, quadro) == (Decimal("2455.37"), Decimal("2529.46"))


def test_the_quadro_of_the_occhialeria() -> None:
    """1,977.64 the clerk of level 6, 1,998.30 the quadro."""
    ccnl_id = "tessile-moda-artigianato-confartigianato"
    clerk = _gross(ccnl_id, "6", WorkerCategory.IMPIEGATO, "occhialeria")
    quadro = _gross(ccnl_id, "6", WorkerCategory.QUADRO, "occhialeria")

    assert (clerk, quadro) == (Decimal("1977.64"), Decimal("1998.30"))
