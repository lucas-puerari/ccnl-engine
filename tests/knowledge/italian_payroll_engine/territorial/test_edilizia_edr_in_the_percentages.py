"""The EDR in the 4.95% and the 18.5% of the operai, province by province.

CCNL edilizia industria, coordinated text of 2025, art. 24: point 3 does not
name the EDR, and the note to the article keeps "eventuali specifiche
discipline in atto a livello locale".  The hourly tables show the practice:
Padova prints 0,64 and 2,40 on 12,95, the total with the EDR of 0,06; Como
says it of the ferie and gratifica natalizia alone; Napoli prints 2,55, the
18.5% of the pay and festività without it.

Level 3 from 1 March 2026: 1,452.56 + 519.16 a month, EDR 10.33, each over 173
in cents: 8.40, 3.00 and 0.06.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.territorial.loaders import load_territorial_tables
from italian_payroll_engine.territorial.percentage.rules import with_counted_allowances
from italian_payroll_engine.territorial.rules import table_for
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")


@pytest.mark.parametrize(
    ("province", "riposi", "cassa"),
    [
        # (8.40 + 3.00 + 0.06 + 1.49) x 176 = 2,279.20
        ("IT-PD", "112.82", "421.65"),
        # 18.5% with the EDR, 4.95% without: the ITS of 1.52
        ("IT-CO", "112.56", "422.63"),
        # (8.40 + 3.00 + 0.06 + 1.45) x 176 = 2,272.16, Matera: 12.91 an hour
        ("IT-MT", "112.47", "420.35"),
        # (8.40 + 3.00 + 1.439) x 176 = 2,259.66, the EDR out
        ("IT-NA", "111.85", "418.04"),
    ],
    ids=["both", "cassa_alone", "matera", "neither"],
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


def test_torino_counts_the_mensa_in_the_cassa_edile() -> None:
    """Accord of 31 May 2023, p. 12: the mensa "da destinarsi a GNF".

    Not on a payslip: the amount read ends with 2025.
    """
    table = table_for(load_territorial_tables("edilizia-industria"), "IT-TO")
    assert table is not None
    hourly = with_counted_allowances(
        load_ccnl("edilizia-ance"), table
    ).parameters.hourly_pay
    assert hourly is not None
    bases = {p.code: p.base_allowances for p in hourly.percentages}
    assert "mensa" in bases["CASSA_EDILE"]
    assert "mensa" not in bases["RIPOSI_ANNUI"]
    assert "EDR" not in bases["CASSA_EDILE"]
