"""Turismo arts. 228 cc. 4-5 and 278 cc. 4-5, 2010 scan pp. 184 and 203.

"L'integrazione non è dovuta se l'INPS non riconosce per qualsiasi motivo
l'indennità a suo carico"; "Il periodo di carenza [...] è a carico del
lavoratore per il primo giorno ed a carico del datore di lavoro per i
successivi due giorni.  Nel caso però che la malattia sia riconosciuta per il
periodo eccedente i detti tre giorni l'intero periodo di carenza sarà a
carico del datore di lavoro."

Level 4, sick from Monday 2 to Sunday 15 March 2026: a day is 1,660.69 / 26 =
63.873 (small hotels 1,653.98 / 26 = 63.615).

- Recognised: three waiting days, 191.62 (190.84), and the integration.
- Denied: two waiting days, 127.75 (127.23), and nothing else.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

_MONTH = {MAIN: Decimal("1660.69"), SMALL: Decimal("1653.98")}


@pytest.mark.parametrize(
    ("ccnl", "recognised", "waiting", "integrated"),
    [
        (MAIN, True, "191.62", True),
        (SMALL, True, "190.84", True),
        (MAIN, None, "191.62", True),
        (MAIN, False, "127.75", False),
        (SMALL, False, "127.23", False),
    ],
)
def test_a_sickness_inps_denies_has_no_integration(
    ccnl: str, recognised: bool | None, waiting: str, integrated: bool
) -> None:
    """The first day stays on the worker and no other day is integrated."""
    base = InpsSicknessBase(
        theoretical_pay=_MONTH[ccnl], recurring_annual=Decimal(0), paid_days=26
    )
    episode = SicknessEpisode(
        "s",
        date(2026, 3, 2),
        date(2026, 3, 15),
        inps_recognized=recognised,
        inps_base=base,
    )
    result = run(
        "regular",
        3,
        ccnl=ccnl,
        events=(episode,),
        employment={"category": WorkerCategory.OPERAIO},
    )
    paid = {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert paid["crnz"] == Decimal(waiting)
    assert ("intg" in paid, "inps" in paid) == (integrated, integrated)
