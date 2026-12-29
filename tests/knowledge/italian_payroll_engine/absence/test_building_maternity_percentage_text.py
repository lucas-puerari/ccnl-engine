"""Building trade, Art. 18: the 18.5% of the Cassa Edile in the maternity leave.

ANCE, coordinated text of 2025 (PDF p. 19): "La maggiorazione lorda del 18,5% deve
essere calcolata anche durante l'assenza dal lavoro per malattia, infortunio sul
lavoro, malattia professionale, per congedo di maternità nei limiti della
conservazione del posto"; Confapi Aniem of 15 April 2025 (PDF p. 43) says the same,
the texts of the cooperatives and of the crafts do not name the leave.  Level 3 of
the PMI: (1,414.38 + 520.00) / 173 = 11.1814 an hour; the 176 hours of March 2026
make 1,967.92, 18.5% of it 364.07; the 96 from the 16th 198.58, of which 152.42
(14.2%) to the Cassa.  ANCE: (1,452.56 + 519.16) / 173 = 11.3972, 371.09 and 202.41.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census(
    "edilizia-ance",
    "edilizia-artigianato-cna",
    "edilizia-cooperative-ancpl",
    "edilizia-pmi-confapi-aniem",
)


def _accrued(ccnl_id: str, first: date, hours: int) -> list[Decimal]:
    result = building_payslip(
        f"{ccnl_id} 3 operaio",
        hours=hours,
        events=(MaternityLeaveEvent(first, date(2026, 6, 30)),),
    )
    return [i.amount for i in result.pay_items if "_maternity" in i.item_id]


@pytest.mark.parametrize(
    ("ccnl_id", "gross"),
    [("edilizia-ance", "371.09"), ("edilizia-pmi-confapi-aniem", "364.07")],
    ids=["edilizia-ance", "edilizia-pmi-confapi-aniem"],
)
def test_a_whole_month_accrues_it(ccnl_id: str, gross: str) -> None:
    """The gross 18.5%: the net bears its own contributions and taxes."""
    earned = _accrued(ccnl_id, date(2026, 3, 1), 0)
    assert (len(earned), earned[0]) == (2, Decimal(gross))


@pytest.mark.parametrize(
    ("ccnl_id", "gross", "net"),
    [
        ("edilizia-ance", "202.41", "155.37"),
        ("edilizia-pmi-confapi-aniem", "198.58", "152.42"),
    ],
    ids=["edilizia-ance", "edilizia-pmi-confapi-aniem"],
)
def test_part_of_the_month_accrues_the_conventional_net(
    ccnl_id: str, gross: str, net: str
) -> None:
    """Twelve working days, 96 hours."""
    earned = _accrued(ccnl_id, date(2026, 3, 16), 80)
    assert earned == [Decimal(gross), Decimal(net)]


@pytest.mark.parametrize(
    "ccnl_id", ["edilizia-artigianato-cna", "edilizia-cooperative-ancpl"]
)
def test_the_other_texts_do_not_name_the_leave(ccnl_id: str) -> None:
    """Sickness and injury alone."""
    assert _accrued(ccnl_id, date(2026, 3, 16), 80) == []
