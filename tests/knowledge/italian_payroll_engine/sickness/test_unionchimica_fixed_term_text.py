"""Unionchimica arts. 3 and 45: the sickness of a fixed-term contract.

Art. 3 (renewal of 8 March 2019, PDF p. 11):

"il periodo di conservazione del posto per malattia e infortunio non sul lavoro
per i lavoratori con contratto a tempo determinato non in prova, è pari a un
quarto della durata del contratto, fino a un massimo di 6 mesi di comporto".

A contract of three months from 1 August 2026: 21, 22 and 22 weekdays, no weekday
holiday, 65 working days; a quarter is 16.25, 17 days.  An impiegato of level D
ill all September: the seventeenth working day is the 23rd.  From Monday to
Saturday there are 20 days up to it, 20 x 2,267.00 / 25 = 1,813.60; the days after
it are without pay.  A permanent worker has the whole 2,267.00 of the month.

Art. 45 B (text of 2009, p. 209): "Per i lavoratori assunti a tempo determinato, il
diritto a percepire i trattamenti previsti dal presente articolo a carico
dell'azienda è limitato al periodo indennizzato dall'INPS".  A contract of a year,
ill from 3 August 2026 after 40 days of work: INPS pays 40 days (D.L. 463/1983 art.
5 c. 1), up to 11 September.  Ten days of September from Monday to Saturday, 10 x
90.68 = 906.80: for an operaio two thirds of INPS, 604.47, and 302.33 of the firm.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import FixedTerm
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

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


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("category", "worked", "contract", "inps", "firm"),
    [
        (OPERAIO, 40, FixedTerm(planned_months=12), "604.47", "302.33"),
        (IMPIEGATO, 40, FixedTerm(planned_months=12), "0", "906.80"),
        (OPERAIO, None, None, "1511.18", "755.82"),
    ],
    ids=["operaio", "impiegato", "permanent"],
)
def test_the_firm_pays_no_longer_than_inps(
    category: WorkerCategory,
    worked: int | None,
    contract: FixedTerm | None,
    inps: str,
    firm: str,
) -> None:
    """The fortieth day of the illness is the last one paid."""
    ill = SicknessEpisode(
        "summer",
        date(2026, 8, 3),
        date(2026, 9, 30),
        has_dependants=True,
        hospital_stays=(),
        prior_worked_days=worked,
    )
    month = run(
        9,
        ill,
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        category=category,
        hired=date(2026, 6, 1),
        probation_until=date(2026, 7, 15),
        fixed_term=contract,
    )

    assert paid(month, "_inps") == Decimal(inps)
    assert paid(month, "_intg") == Decimal(firm)
