"""Unionchimica art. 3 (renewal of 8 March 2019, PDF p. 11): the short contract.

"il periodo di conservazione del posto per malattia e infortunio non sul lavoro
per i lavoratori con contratto a tempo determinato non in prova, è pari a un
quarto della durata del contratto, fino a un massimo di 6 mesi di comporto".

A contract of three months from 1 August 2026: 21, 22 and 22 weekdays, no weekday
holiday, 65 working days; a quarter is 16.25, 17 days.  An impiegato of level D
ill all September: the seventeenth working day is the 23rd.  From Monday to
Saturday there are 20 days up to it, 20 x 2,267.00 / 25 = 1,813.60; the days after
it are without pay.  A permanent worker has the whole 2,267.00 of the month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import SicknessEpisode
from ccnl_engine.inputs import FixedTerm
from tests.knowledge.ccnl_engine.federmeccanica_cases import IMPIEGATO, paid, run

_ILL = SicknessEpisode(
    "september", date(2026, 9, 1), date(2026, 9, 30), hospital_stays=()
)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("contract", "firm"),
    [(FixedTerm(planned_months=3), "1813.60"), (None, "2267.00")],
    ids=["three-months", "permanent"],
)
def test_the_pay_ends_with_a_quarter_of_the_contract(
    contract: FixedTerm | None, firm: str
) -> None:
    """Seventeen working days of a contract of sixty-five."""
    month = run(
        9,
        _ILL,
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        category=IMPIEGATO,
        hired=date(2026, 8, 1),
        fixed_term=contract,
    )

    assert paid(month, "_crnz") + paid(month, "_intg") == Decimal(firm)
