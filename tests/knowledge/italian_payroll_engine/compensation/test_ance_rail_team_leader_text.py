"""Edilizia ANCE operai: the team leader of the railway track works.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pp.
61-62, level 3: "una maggiorazione del 10% sugli elementi della retribuzione di
cui al punto 3) dell'art. 24 spettanti all'operaio specializzato [...] Quando la
mansione di caposquadra si esercita su più gruppi di operai la maggiorazione è
riconosciuta nella misura del 14%".

March 2026, 176 hours at level 3: 11.40 x 176 = 2,006.40, and at Napoli
253.26 more of indennità territoriale, 2,259.66.  Art. 24 n. 4 (p. 30) puts the
supplement in the base of the 18.5%: 371.18 and 14% more, 423.14.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")

_ONE = "caposquadra"
_SEVERAL = "caposquadra_armamento_piu_gruppi"


@pytest.mark.parametrize(
    ("role", "province", "supplement", "cassa"),
    [
        (_ONE, None, "200.59", "408.29"),
        (_ONE, "IT-NA", "225.92", "459.83"),
        (_SEVERAL, None, "280.83", "423.14"),
        # 18.5% of 2,259.66 x 1.14 = 476.55
        (_SEVERAL, "IT-NA", "316.28", "476.55"),
    ],
    ids=["one_group", "one_group_napoli", "several_groups", "several_groups_napoli"],
)
def test_the_team_leader(
    role: str, province: str | None, supplement: str, cassa: str
) -> None:
    """10% of the elements of point 3 for one group, 14% for more."""
    items = building_payslip(
        f"edilizia-ance 3 operaio {role}", hours=176, province=province
    ).pay_items
    paid = [i.amount for i in items if i.item_id.startswith("allowance_CAPOSQUADRA")]
    assert paid == [Decimal(supplement)]
    assert [i.amount for i in items if i.item_id.startswith("cassa_edile_2026")] == [
        Decimal(cassa)
    ]
