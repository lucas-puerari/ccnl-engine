"""Pulizia artigianato: the work injury.

CCNL of 18 September 2014, pp. 26-27: "l'azienda integra, a partire dal 1°
giorno di assenza, l'indennità per inabilità temporanea erogata dall'INAIL ai
sensi di legge, fino a raggiungere il 100% della retribuzione globale netta".

By hand, level 5 with three increments, 1,444.26 a month: a day is 1,444.26 / 26
= 55.5485.  The average daily pay of INAIL is 1,444.26 / 173 x 40 / 6 x 13 / 12 =
60.2934; INAIL pays 60% to day 90 and 75% after it (art. 68 D.P.R. 1124/1965),
free of the 9.19% the worker pays INPS. With 20 employees, FSBA's 0.25%
share gives a divisor of 1 - 0.0919 - 0.0025 = 0.9056:

- injury of 2 March 2026: 25 days deducted, 1,388.71, of which three of waiting,
  166.64, whole; 26 days x 36.1761 = 940.58, worth 940.58 / 0.9056 =
  1,038.62 gross, of the 22 days 1,222.07: the employer adds 183.45;
- April: 30 x 36.1761 = 1,085.28, worth 1,198.41 of 1,444.26: 245.85;
- June: 30 x 45.2201 = 1,356.60, worth 1,498.01, more than the pay: the worker
  keeps the excess and the employer adds nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("month", "last", "paid"),
    [
        (
            3,
            31,
            {"abs": "1388.71", "crnz": "166.64", "inail": "940.58", "intg": "183.45"},
        ),
        (4, 30, {"abs": "1444.26", "inail": "1085.28", "intg": "245.85"}),
        (6, 30, {"abs": "1444.26", "inail": "1356.60"}),
    ],
    ids=["march", "april", "june-past-day-90"],
)
def test_the_injury_reaches_the_whole_net_pay(
    month: int, last: int, paid: dict[str, str]
) -> None:
    """The whole net pay from the first day, whatever the length."""
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 2), date(2026, month, last)),
        month=month,
        ccnl_id="pulizia-artigianato-confartigianato",
        level_code="5",
    )

    assert {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    } == {k: Decimal(v) for k, v in paid.items()}
