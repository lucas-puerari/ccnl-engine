"""Unionmeccanica-Confapi 3 July 2017, art. 54 (pp. 133-134): the work injury.

"[...] una integrazione di quanto egli percepisce [...] fino al raggiungimento
del normale trattamento economico complessivo netto [...] per un periodo pari a
quanto previsto ai soli commi 2 e 3 del punto 3) trattamento economico
dell'articolo 55": 9, 13.5 or 18 months, 274, 411 or 548 days.

Level 5 of September 2026: minimo 2,245.87, EDR 10.33 and scatto 29.64 every
two years, 2,285.84 with one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
)

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_END = date(2026, 12, 31)


def test_the_injury_is_topped_up() -> None:
    """Injured on 7 September, back on the 28th.

    The three waiting days whole: 3 x 2,285.84 / 26 = 263.75.  INAIL gives,
    for 17 days at 60%, 2,285.84 / 173 x 40 / 6 x 13 / 12 x 0.6 x 17 = 973.35
    and the employer tops it up: without the clause the month was 1,608.69 net.
    """
    injury = WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 27))
    result = run(9, injury)

    assert paid(result, "_crnz") == Decimal("263.75")
    assert paid(result, "_inail") == Decimal("973.35")
    assert paid(result, "_intg") > 0
    assert result.period_net > Decimal("1608.69")


def test_the_raise_of_the_line_workers_in_an_injury() -> None:
    """Art. 7 XI a) (p. 43): the 30% for the ten days of point V.

    2,803.35 a month, 107.821 a day of 26, and 1,193.72 / 17 = 70.219 a day of
    INAIL.  To the tenth day 6 x 107.821 - 7 x 70.219 / 0.9051 = 103.86; the
    eight days after it are due without the 30%, 8 x 87.917 = 703.34, less
    than the 10 x 70.219 / 0.9051 = 775.81 of INAIL.
    """
    injury = WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 27))
    result = run(9, injury, roles=frozenset({"stesura_linee"}))

    assert paid(result, "_crnz") == Decimal("323.46")
    assert paid(result, "_inail") == Decimal("1193.72")
    assert paid(result, "_intg") == Decimal("103.86")


@pytest.mark.parametrize(
    ("hired", "injured"),
    [
        pytest.param(date(2025, 6, 1), date(2025, 12, 31), id="up-to-three-years"),
        pytest.param(date(2022, 6, 1), date(2025, 8, 16), id="from-three-to-six"),
        pytest.param(date(2019, 1, 1), date(2025, 4, 1), id="over-six"),
    ],
)
def test_the_length_of_the_top_up(hired: date, injured: date) -> None:
    """The last whole day, 274, 411 or 548 after the injury, is 1 October 2026.

    October has a top-up for its first day, November none, and the employer
    goes on advancing INAIL's share ("sarà garantita l'erogazione delle
    spettanze", p. 134).
    """
    event = WorkInjuryEvent(injured, _END)
    october, november = (run(m, event, hired=hired) for m in (10, 11))

    assert paid(october, "_intg") > 0
    assert paid(november, "_intg") == 0
    assert paid(november, "_inail") > 1900


def test_an_apprentice_injured_in_the_probation() -> None:
    """Art. 10 (p. 48): art. 54 is for the "apprendista non in prova".

    Injured on 14 September 2026 in the probation: the waiting days at 60%,
    no top-up, and INAIL pays its 657.70 to the apprentice, which the run says.
    """
    result = run(
        9,
        WorkInjuryEvent(date(2026, 9, 14), date(2026, 9, 30)),
        hired=date(2026, 9, 1),
        probation_until=date(2026, 10, 30),
        apprentice=Apprentice(0, "professionalizzante_36"),
    )
    told = [i for i in result.issues if i.code == "injury_indemnity_paid_by_inail"]

    assert paid(result, "_crnz") == Decimal("139.83")
    assert paid(result, "_intg") == paid(result, "_inail") == 0
    assert len(told) == 1
    assert "657.70" in told[0].message
    assert not told[0].blocks


@pytest.mark.parametrize(
    ("until", "amount"),
    [
        pytest.param(date(2026, 11, 30), "0", id="in-the-probation"),
        pytest.param(date(2026, 9, 13), "1301.65", id="after-it"),
    ],
)
def test_a_sickness_in_the_probation(until: date, amount: str) -> None:
    """Art. 55 point 3 (p. 138): "al lavoratore, non in prova".

    An impiegato sick from 14 to 30 September: fifteen days of 2,256.20 / 26,
    1,301.65, which INPS does not pay.
    """
    result = run(
        9,
        SicknessEpisode("s", date(2026, 9, 14), date(2026, 9, 30)),
        category=IMPIEGATO,
        hired=date(2026, 9, 1),
        probation_until=until,
    )

    assert paid(result, "_crnz") + paid(result, "_intg") == Decimal(amount)
