"""The maternity top-up of six CCNLs, for five months of the calendar.

- Alimentari PMI, art. 12 (PDF p. 55): "fino a raggiungere il 100% della
  retribuzione mensile di fatto netta per i primi cinque mesi di assenza
  obbligatoria".
- Ceramica, piastrelle (PDF p. 57) and sanitaria (p. 62), art. 39: "fino a
  raggiungere il 100% della normale retribuzione globale di fatto per i primi
  cinque mesi di assenza".
- Contoterzismo, art. 32 (PDF p. 30): "Il datore di lavoro garantirà e anticiperà
  il 100 % della retribuzione in caso di maternità per i 5 mesi".
- Legno and lapidei artigianato, art. 51 (PDF p. 50): "Nel periodo di congedo di
  maternità (cinque mesi) [...] fino a garantire il 100% della retribuzione di
  fatto netta".
- Autoferrotranvieri, agreement of 27 November 2000, art. 8: "per un periodo
  complessivo non superiore a 5 mesi [...] in modo da raggiungere il 100% della
  quota giornaliera della retribuzione spettante".

A leave from 1 July to 10 December 2026: all of November is topped up, December
has the INPS indemnity alone.  INPS pays 80% of the month with the ratei:

- Alimentari PMI level 5, 2,098.06, the month before 1,500.00: 1,500 x 14 / 12 x
  80% = 1,400.00, over 0.9051 = 1,546.79; 551.27.
- Ceramica D2, 1,982.15 x 13 / 12 x 80% = 1,717.86; 264.29.
- Ceramica sanitaria D2, 1,906.02: 1,651.88; 254.14.
- Contoterzismo level 4, 1,827.82 x 14 / 12 x 80% = 1,705.97; 121.85.
- Legno B, 1,941.22: 1,682.39, over 0.9056 = 1,857.76; 83.46.
  The divisor is 1 - 0.0919 INPS - 0.0025 FSBA (20 employees).
- Autoferrotranvieri 143, 1,701.81 x 14 / 12 x 80% = 1,588.36; 113.45.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_LOWER = InpsSicknessBase(Decimal(1500), Decimal(0))


def _lines(
    ccnl_id: str, level: str, month: int, base: InpsSicknessBase | None
) -> dict[str, Decimal]:
    leave = MaternityLeaveEvent(
        date(2026, 7, 1), date(2026, 12, 10), maternity_base_pay=base
    )
    result = run(
        "regular",
        month,
        ccnl=ccnl_id,
        events=(leave,),
        employment={"level_code": level, "category": WorkerCategory.IMPIEGATO},
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.parametrize(
    ("ccnl_id", "level", "base", "inps", "top_up"),
    [
        ("alimentari-pmi-unionalimentari", "5", _LOWER, "1400.00", "551.27"),
        ("ceramica-industria-confindustria", "D2", None, "1717.86", "264.29"),
        (
            "ceramica-sanitaria-stoviglieria-confindustria",
            "D2",
            None,
            "1651.88",
            "254.14",
        ),
        ("contoterzismo-caiagromec", "4", None, "1705.97", "121.85"),
        ("legno-lapidei-artigianato-confartigianato", "B", None, "1682.39", "83.46"),
        ("autoferrotranvieri-internavigatori", "143", None, "1588.36", "113.45"),
    ],
    ids=[
        "alimentari-pmi-unionalimentari",
        "ceramica-industria-confindustria",
        "ceramica-sanitaria-stoviglieria-confindustria",
        "contoterzismo-caiagromec",
        "legno-lapidei-artigianato-confartigianato",
        "autoferrotranvieri-internavigatori",
    ],
)
def test_the_top_up_lasts_five_months(
    ccnl_id: str, level: str, base: InpsSicknessBase | None, inps: str, top_up: str
) -> None:
    """November to its last day; December has the INPS indemnity alone."""
    november = _lines(ccnl_id, level, 11, base)
    assert (november["inps"], november["intg"]) == (Decimal(inps), Decimal(top_up))
    assert set(_lines(ccnl_id, level, 12, base)) == {"abs", "inps"}
