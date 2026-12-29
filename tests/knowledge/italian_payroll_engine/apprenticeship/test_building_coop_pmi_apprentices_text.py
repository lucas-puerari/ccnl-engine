"""Building cooperatives and PMI: the pay of the apprentices, March 2026.

Cooperatives: Art. 31 as agreed in April 2019 (PDF pp. 5-8).  Professional 72, 72, 78,
78, 85 and 90% by semester, to levels 2 to 7; first level on level 2 with a diploma, on
level 1 for the rest, 65 to 90%; third level 70 to 90%; 40 hours of school, 20 of
training at 10% and 100 of work are 0.6375 of the share.  Level 3 1,445.31 + 519.54 +
10.33 = 1,975.18, level 2 1,824.68, level 1 1,659.27.

PMI: Art. 94 F-I of the text of 15 April 2025 (PDF pp. 163-165).  Groups 1 and 2 on
level 3, 1,414.38 + 520.00; groups 3 and 4 on level 2, 1,272.94 + 517.16; the EDR of
10.33 whole.  74% is 1,431.44 and 1,324.68, and 10.33.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_CO, _PM = "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"


def _fixed(worker: str, contract: Apprentice) -> Decimal:
    hours = 173 if "operaio" in worker else None
    result = building_payslip(worker, hours=hours, apprentice=contract)
    kept = ("base_salary", "allowance_CONTINGENZA", "allowance_EDR")
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith(kept)), Decimal(0)
    )


@pytest.mark.parametrize(
    ("track", "months", "monthly"),
    [
        ("standard", 0, "1422.13"),
        ("standard", 12, "1540.64"),
        ("standard", 24, "1678.90"),
        ("standard", 30, "1777.67"),
        ("standard", 36, "1975.18"),
        ("lavorazioni_artistiche", 36, "1777.67"),
        ("lavorazioni_artistiche", 48, "1975.18"),
    ],
)
def test_the_professional_apprentice_of_a_cooperative(
    track: str, months: int, monthly: str
) -> None:
    """The share of 1,975.18, each element to the cent."""
    paid = _fixed(f"{_CO} 3 operaio", Apprentice(months, track=track))
    assert abs(paid - Decimal(monthly)) <= Decimal("0.01")


def test_the_eighth_level_is_not_reached_by_an_apprentice() -> None:
    """Accord of 18 July 2018, p. 24: no level 8 for who is hired later."""
    reached = {
        level for t in load_ccnl(_CO).apprenticeship for level in t.destination_levels
    }
    assert reached == {"2", "3", "4", "5", "6", "7"}


@pytest.mark.parametrize(
    ("track", "months", "monthly"),
    [
        # 0.6375 x 65% and 90% of 1,824.68; of 1,659.27; 70% of 2,271.20
        ("diploma_ifts", 0, "756.10"),
        ("diploma_ifts", 36, "1046.91"),
        ("qualifica_altri", 0, "687.56"),
        ("alta_formazione_ricerca", 0, "1013.52"),
    ],
)
def test_the_dual_apprentice_of_a_cooperative(
    track: str, months: int, monthly: str
) -> None:
    """The hours of work at the share, those of the training in the firm at 10%."""
    programme = (
        ApprenticeshipProgramme.THIRD_LEVEL
        if track.startswith("alta")
        else ApprenticeshipProgramme.FIRST_LEVEL
    )
    hours = DualHours(Decimal(40), Decimal(20), Decimal(100))
    contract = Apprentice(months, track=track, programme=programme, hours=hours)
    paid = _fixed(f"{_CO} 5 impiegato", contract)
    assert abs(paid - Decimal(monthly)) <= Decimal("0.02")


@pytest.mark.parametrize(
    ("worker", "months", "monthly"),
    [
        ("5 operaio", 0, "1441.77"),
        ("4 operaio", 0, "1441.77"),
        ("3 operaio", 0, "1441.77"),
        ("2 operaio", 0, "1335.01"),
        ("7 impiegato", 0, "1441.77"),
        ("4 impiegato", 0, "1441.77"),
        ("3 impiegato", 0, "1335.01"),
        ("2 impiegato", 0, "1335.01"),
        ("5 operaio", 59, "1867.33"),
        ("3 operaio", 50, "1867.33"),
        ("3 operaio", 51, "1944.71"),
        ("2 operaio", 18, "1514.01"),
        ("2 operaio", 35, "1728.83"),
        ("3 impiegato", 47, "1728.83"),
    ],
)
def test_the_groups_of_the_pmi(worker: str, months: int, monthly: str) -> None:
    """74%, 84% in the fourth semester of the group 4, 96% in the last one."""
    paid = _fixed(f"{_PM} {worker}", Apprentice(months))
    assert abs(paid - Decimal(monthly)) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("worker", "track", "months", "monthly"),
    [
        ("2 operaio", "gruppo_3_operai", 18, "1424.51"),
        ("5 operaio", "specialistico_1sp", 0, "1519.15"),
        ("4 operaio", "specialistico_2sp", 44, "1867.33"),
        ("3 operaio", "specialistico_3sp", 41, "1770.62"),
    ],
)
def test_the_named_groups_of_the_pmi(
    worker: str, track: str, months: int, monthly: str
) -> None:
    """79% of level 2; 78, 96 and 91% of level 3."""
    paid = _fixed(f"{_PM} {worker}", Apprentice(months, track=track))
    assert abs(paid - Decimal(monthly)) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("worker", "track", "months", "monthly"),
    [
        ("2 operaio", "contratto_ante_aprile_2024_livello_2", 6, "1531.92"),
        ("3 operaio", "contratto_ante_aprile_2024", 0, "1557.83"),
        ("3 operaio", "contratto_ante_aprile_2024", 30, "1847.99"),
        ("5 impiegato", "contratto_ante_aprile_2024", 30, "2058.81"),
        ("3 operaio", "contratto_ante_aprile_2024", 36, "1944.71"),
    ],
)
def test_a_contract_of_the_pmi_signed_before_april_2024(
    worker: str, track: str, months: int, monthly: str
) -> None:
    """Accord of 12 November 2014 (p. 30): shares of the level of destination.

    85% of 1,790.10; 80 and 95% of 1,934.38; 95% of 2,156.29; the EDR whole.
    """
    paid = _fixed(f"{_PM} {worker}", Apprentice(months, track=track))
    assert abs(paid - Decimal(monthly)) <= Decimal("0.01")
