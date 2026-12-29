"""Carta (Assocarta): the sick days that count, and the pay past the 180th.

Art. 70 of the renewal signed on 28 July 2021 (CNEL 138131), p. 42, and the
article of the impiegati (printed text, p. 88): 12 months of comporto, the whole
pay to day 180 and half for six months, over the 36 months before each day.
"Nel computo dei limiti [...] non saranno conteggiate: a) Le assenze dovute a
ricovero ospedaliero [...] c) I periodi di assenza continuativa superiori ad un
mese, entro il limite complessivo di 90 giorni.  I periodi di assenza non
superiori a 3 giorni vengono computati in misura doppia [...] Sono fatti salvi
i primi 4 eventi".  Of the half: "non può sommarsi all'indennità I.N.P.S."

Level C1, 2,130.11 a month.  The illness of Monday 8 June 2026 to Tuesday 30 has
20 days from Monday to Saturday, 1,554.15 of pay, 77.71 each:

- after 157 days in twelve absences, six of them of three days: the fifth and
  the sixth short one add 6, so 163, and the days up to 24 June are within 180.
  An impiegato, without INPS in industry, has 15 days whole and 5 half: 1,359.88;
- after one illness of 200 days 110 count, and none after 200 in hospital: the
  whole 1,554.15.  In eight absences of 25 all count: half, 777.08;
- an operaio past day 180 has half of the three waiting days, 116.56, and
  nothing beside INPS on the others.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

pytestmark = pytest.mark.census("carta-cartone-assocarta")


def _episode(first: date, days: int, *, hospital: bool = False) -> SicknessEpisode:
    last = first + timedelta(days=days - 1)
    return SicknessEpisode(
        f"e{first.isoformat()}",
        first,
        last,
        hospital_stays=((first, last),) if hospital else (),
        serious_illness=False,
        excluded_comporto_days=(),
    )


def _earlier(*lengths: int, hospital: bool = False) -> tuple[SicknessEpisode, ...]:
    found: list[SicknessEpisode] = []
    first = date(2024, 3, 4)
    for days in lengths:
        found.append(_episode(first, days, hospital=hospital))
        first += timedelta(days=days + 20)
    return tuple(found)


def _paid(category: WorkerCategory, earlier: tuple[SicknessEpisode, ...]) -> Decimal:
    result = run(
        6,
        _episode(date(2026, 6, 8), 23),
        ccnl="carta-cartone-assocarta",
        level="C1",
        category=category,
        hired=date(2020, 1, 1),
        week=(39, 39),
        earlier=earlier,
    )
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.endswith(("_evt0_intg", "_evt0_crnz"))
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("category", "earlier", "expected"),
    [
        pytest.param(
            IMPIEGATO,
            _earlier(20, 20, 20, 20, 3, 3, 3, 3, 3, 3, 30, 29),
            "1359.88",
            id="short-absences",
        ),
        pytest.param(IMPIEGATO, _earlier(200), "1554.15", id="one-long-illness"),
        pytest.param(IMPIEGATO, _earlier(*[25] * 8), "777.08", id="eight-illnesses"),
        pytest.param(
            IMPIEGATO, _earlier(*[25] * 8, hospital=True), "1554.15", id="in-hospital"
        ),
        pytest.param(OPERAIO, _earlier(*[25] * 8), "116.56", id="operaio-with-inps"),
    ],
)
def test_the_days_that_count_set_the_pay(
    category: WorkerCategory, earlier: tuple[SicknessEpisode, ...], expected: str
) -> None:
    """Half the pay after 180 days counted, and never on top of INPS."""
    assert _paid(category, earlier) == Decimal(expected)
