"""Area Meccanica artigianato: illness and injury in the sectors of Sezione II and III.

EBNA print of 2026.  Orafi and Restauro, art. 71 (p. 210): "fino al 100% della
retribuzione di fatto netta [...] Le integrazioni di cui sopra saranno corrisposte
per la durata massima di 150 giorni".  Odontotecnica, art. 86 (p. 230): "fino al 100%
della retribuzione di fatto", the gross pay, for 150 days too.

Level 4 of Odontotecnica, March 2026: 1643.52 a month, 9.50012 an hour, 76.00
a day of eight hours; a week of 380.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    crafts_run,
    posted,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")


@pytest.mark.parametrize(
    ("last", "inps", "top_up", "waiting"),
    [
        (15, "76.00", "75.99", None),
        (16, "114.00", "113.99", "228.01"),
        (18, "190.00", "190.00", "228.01"),
    ],
    ids=["7-days", "8-days", "10-days"],
)
def test_an_illness_of_a_dental_technician(
    last: int, inps: str, top_up: str, waiting: str | None
) -> None:
    """From Monday 9 March: INPS pays 50% from the fourth day, the firm the rest.

    The firm brings the pay to the gross 100%, with no lordizzazione.  Past 7 days
    it pays the three waiting days too, 24 hours of 9.50012: the text prints "7
    (sette) giorni 9 (nove) giorni", read as the more favourable one.
    """
    episode = sickness_episode("s", date(2026, 3, 9), date(2026, 3, last))
    paid = posted(crafts_run(episode, sector="odontotecnica"))
    assert paid["evt0_inps"] == Decimal(inps)
    assert paid["evt0_intg"] == Decimal(top_up)
    assert paid.get("evt0_crnz") == (None if waiting is None else Decimal(waiting))


def test_an_injury_of_a_dental_technician() -> None:
    """Injury of Wednesday 4 March, recovered on the 13th.

    5 and 6 March are two waiting days of work: 152.00.  From the 9th to the 13th
    five days are 380.00; INAIL pays six days, from the 8th, at 60% of 380.00 / 6 x
    13 / 12 = 68.61, that is 247.00: the firm adds 133.00, on the gross pay.
    """
    event = WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 13))
    paid = posted(crafts_run(event, sector="odontotecnica"))
    assert paid["evt0_crnz"] == Decimal("152.00")
    assert paid["evt0_intg"] == Decimal("133.00")


@pytest.mark.parametrize(
    ("sector", "month", "topped"),
    [
        ("odontotecnica", 1, True),
        ("odontotecnica", 3, False),
    ],
)
def test_the_top_up_of_an_injury_ends_on_the_150th_day(
    sector: str, month: int, *, topped: bool
) -> None:
    """Injured on 1 October 2025: the 150th day is 28 February 2026."""
    event = WorkInjuryEvent(date(2025, 10, 1), date(2026, 3, 31))
    paid = posted(crafts_run(event, sector=sector, month=month))
    assert ("evt0_intg" in paid) is topped
