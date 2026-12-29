"""Three building CCNLs: the elements the sick pay of the impiegati is made of.

- Artisans, art. 66: "da calcolare sugli elementi di cui ai nn. dall'1 all'8
  dell'Art. 48"; the mensa is n. 10, the other specific indemnities n. 12.
- Confapi Aniem, art. 66: nn. 1 to 9 of art. 45; the mensa is n. 11, the other
  specific indemnities n. 15.
- Cooperatives, art. 99: nn. 1 to 9 of art. 80; the other specific indemnities
  are n. 14.

A month of sickness has 21 working days: 168 hours of 173 of 160.00 + 90.00 are
242.77 less.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census(
    "edilizia-artigianato-cna",
    "edilizia-pmi-confapi-aniem",
    "edilizia-cooperative-ancpl",
)

_MAY = SicknessEpisode("may", date(2026, 5, 1), date(2026, 5, 31))


def _element(code: str, monthly: str) -> SecondLevelElement:
    return SecondLevelElement(
        code=code,
        monthly=Decimal(monthly),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=date(2025, 1, 1),
        extra_months=False,
    )


@pytest.mark.parametrize(
    ("worker", "month"),
    [
        pytest.param("edilizia-artigianato-cna 4 impiegato", "2064.33", id="cna"),
        pytest.param("edilizia-artigianato-cna 7Q quadro", "2903.57", id="cna-quadro"),
        pytest.param("edilizia-pmi-confapi-aniem 4 impiegato", "2055.65", id="confapi"),
        pytest.param(
            "edilizia-pmi-confapi-aniem 7 quadro quadro", "2861.41", id="confapi-quadro"
        ),
        pytest.param("edilizia-cooperative-ancpl 4 impiegato", "2085.77", id="coop"),
        pytest.param("edilizia-cooperative-ancpl 7Q quadro", "3097.71", id="coop-q"),
    ],
)
def test_the_mensa_and_the_trasporto_are_out_of_it(worker: str, month: str) -> None:
    """The rest of the pay is whole, the allowance of the quadri included."""
    elements = (_element("mensa", "160.00"), _element("trasporto", "90.00"))
    well = building_payslip(worker, 5, elements=elements)
    ill = building_payslip(worker, 5, elements=elements, events=(_MAY,))

    assert well.period_gross == Decimal(month) + 250
    assert ill.period_gross - ill.unpaid_absence_deduction == pytest.approx(
        Decimal(month) + 250 - Decimal("242.77"), abs=Decimal("0.01")
    )


def test_another_element_stays_in_it() -> None:
    """A premio of a territorial agreement is n. 4 of art. 48."""
    elements = (_element("premio_produzione", "250.00"),)
    ill = building_payslip(
        "edilizia-artigianato-cna 4 impiegato", 5, elements=elements, events=(_MAY,)
    )

    assert ill.period_gross - ill.unpaid_absence_deduction == Decimal("2314.33")
