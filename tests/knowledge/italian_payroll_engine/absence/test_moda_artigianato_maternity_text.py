"""Area Tessile/Moda, Chimica/Ceramica artigianato, art. 65: the maternity top-up.

Signed text of 16 July 2024 (PDF a42631366ff4, pp. 86-87): "durante il periodo di
astensione obbligatoria dal lavoro, e comunque per un periodo di 5 mesi [...] fino a
garantire il 100% della retribuzione di fatto netta mensile"; chimica "durante il
periodo di assenza obbligatoria"; ceramica "per i primi 5 mesi di assenza".

A leave from 1 July to 10 December 2026, the pay of September.  INPS pays 80% of
the month with the rateo of the thirteenth, and the part of the net target it covers
is that amount in cents over 0.9056 (9.19% INPS, 0.25% FSBA for 20 employees):

- level 3, 1,551.03 x 13 / 12 x 80% = 1,344.23, over 0.9056 1,484.35; 66.68;
- chimica level 3, 1,649.46: 1,429.53, 1,578.54; 70.92;
- ceramica level D, 1,621.73: 1,405.50, 1,552.01; 69.72.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _lines(subsector: str | None, month: int) -> dict[str, str]:
    result = run(
        "regular",
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        events=(MaternityLeaveEvent(date(2026, 7, 1), date(2026, 12, 10)),),
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": WorkerCategory.OPERAIO,
        },
        employer={"subsector": subsector},
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: str(i.amount)
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.parametrize(
    ("subsector", "inps", "top_up"),
    [
        (None, "1344.23", "66.68"),
        ("chimica", "1429.53", "70.92"),
        ("ceramica", "1405.50", "69.72"),
    ],
)
def test_the_net_pay_is_whole_for_five_months(
    subsector: str | None, inps: str, top_up: str
) -> None:
    """September topped up; December, the sixth month, has INPS alone."""
    september = _lines(subsector, 9)
    assert (september["inps"], september["intg"]) == (inps, top_up)
    assert set(_lines(subsector, 12)) == {"abs", "inps"}
