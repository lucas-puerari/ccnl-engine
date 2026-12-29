"""Confesercenti: the ordinary night work of art. 154 (text of 2026, pp. 117-118).

"le ore di lavoro ordinario prestato di notte, intendendosi per tali quelle
effettuate dalle ore 22 alle ore 6 del mattino, verranno retribuite con quota
oraria della retribuzione di fatto di cui all'art. 212 maggiorata del 15%".

By hand, level IV in March 2026 with two scatti: 1,257.46 + 524.22 + 2 x 20.66 =
1,823.00.  Eight hours: 1,823.00 / 168 x 8 x 0.15 = 13.02; with a superminimo of
200 the retribuzione di fatto is 2,023.00 and the premium 14.45.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_SUPERMINIMO = IndividualElement(
    "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
)


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("elements", "amount"),
    [((), "13.02"), ((_SUPERMINIMO,), "14.45")],
    ids=["table", "superminimo"],
)
def test_the_night_of_art_154(
    elements: tuple[IndividualElement, ...], amount: str
) -> None:
    """Eight ordinary hours of the night of 10 March."""
    result = commercio_run(
        NightShiftEvent(date(2026, 3, 10), hours=Decimal(8)),
        ccnl_id="terziario-confesercenti",
        level_code="IV",
        individual_elements=elements,
    )
    (paid,) = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == Decimal(amount)
