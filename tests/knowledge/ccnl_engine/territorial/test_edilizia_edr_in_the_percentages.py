"""The EDR in the 4.95% and the 18.5% of the operai, province by province.

CCNL edilizia industria, coordinated text of 2025, art. 24: point 3 does not
name the EDR, and the note to the article keeps "eventuali specifiche
discipline in atto a livello locale".  The hourly tables show the practice:
Padova prints 0,64 and 2,40 on 12,95, the total with the EDR of 0,06; Como
says it of the ferie and gratifica natalizia alone; Napoli prints 2,55, the
18.5% of the pay and festività without it.

Level 3 from 1 March 2026: 1,452.56 + 519.16 a month, EDR 10.33, all over 173.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine import PayrollRun
from tests.knowledge.ccnl_engine.compensation.building_payslips import building_payslip

pytestmark = pytest.mark.census("edilizia-ance")


@pytest.mark.parametrize(
    ("province", "riposi", "cassa"),
    [
        # (1,982.05 / 173 + 1.49) x 176 = 2,278.66
        ("IT-PD", "112.79", "421.55"),
        # 18.5% with the EDR, 4.95% without: the ITS of 1.52
        ("IT-CO", "112.53", "422.53"),
        # (1,971.72 / 173 + 1.439) x 176 = 2,259.17, the EDR out
        ("IT-NA", "111.83", "417.95"),
    ],
    ids=["both", "cassa_alone", "neither"],
)
def test_the_percentages_of_a_province(province: str, riposi: str, cassa: str) -> None:
    """176 hours of an operaio specializzato."""
    result = building_payslip("edilizia-ance 3 operaio", hours=176, province=province)
    paid = {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}
    assert paid["riposi_annui"] == Decimal(riposi)
    assert paid["cassa_edile"] == Decimal(cassa)


def test_the_impiegati_have_no_such_percentages() -> None:
    """The table of Vicenza adds nothing to a monthly pay."""
    result = building_payslip(
        "edilizia-ance-impiegati 3 impiegato",
        province="IT-VI",
        run=PayrollRun.regular(2026, 3),
    )
    assert not [i for i in result.pay_items if i.item_id.startswith("cassa_edile")]
