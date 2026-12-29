"""FIPE arts. 131 c. 4, 133 c. 5, 250 and 266, 2018 scan pp. 102, 104, 168, 176.

Beach establishments and day hotels: INPS and "una integrazione [...] pari al
28 per cento della retribuzione", which "non è dovuta se l'INPS non riconosce
per qualsiasi motivo l'indennità a suo carico" (c. 3).  The holiday is owed on
its own: "dovrà essere corrisposta una giornata di retribuzione contrattuale".

Level 4 in November 2026: a day is 1,692.69 / 26 = 65.1035, 65.10; the 28% is
65.1035 x 0.28 = 18.229, 18.23.  Sick from Sunday 1 to Wednesday 4 November, the
fourth day after the three of the waiting period.  The base of INPS is 65.1035 +
1,692.69 x 2 / 300 = 76.388, its half 38.19 (art. 250 c. 1 a): "pari al 50 per
cento della retribuzione per i giorni di malattia dal quarto al ventesimo").

- Recognized: 38.19 + 18.23 = 56.42, less than the day: the employer pays 65.10 -
  38.19 = 26.91.
- Denied: 65.10, the employer alone.  Before, nothing.
- Not stated: the same 38.19 and 26.91, the day being above INPS and the 28%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.fipe_cases import run

#: The INPS indemnity of the day: the one amount that hangs on its rate.
_INPS = Decimal("38.19")
_DAY = Decimal("65.10")
_SHARE = Decimal("18.23")
_BASE = InpsSicknessBase(
    theoretical_pay=Decimal("1692.69"), recurring_annual=Decimal(0), paid_days=26
)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize("subsector", ["stabilimenti_balneari", "alberghi_diurni"])
@pytest.mark.parametrize(
    ("recognized", "inps", "employer"),
    [
        (True, _INPS, max(_SHARE, _DAY - _INPS)),
        (False, Decimal(0), _DAY),
        (None, _INPS, _DAY - _INPS),
    ],
    ids=["recognized", "denied", "not-stated"],
)
def test_the_fourth_of_november_in_a_sickness(
    recognized: bool | None, inps: Decimal, employer: Decimal, subsector: str
) -> None:
    """The holiday reaches a whole day whatever INPS does."""
    episode = SicknessEpisode(
        "s",
        date(2026, 11, 1),
        date(2026, 11, 4),
        inps_recognized=recognized,
        inps_base=_BASE,
    )
    result = run(
        11,
        events=(episode,),
        employment={"category": WorkerCategory.OPERAIO},
        employer={"subsector": subsector},
    )
    paid = {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert paid.get("inps", Decimal(0)) == inps
    assert paid["intg"] == employer
