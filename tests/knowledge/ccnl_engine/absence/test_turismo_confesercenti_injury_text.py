"""Turismo Confesercenti: the work injury and the holidays in an absence.

CNEL 246905.  Art. 174 c. 3, PDF p. 128: "Salvo quanto previsto per ciascun
comparto nella parte speciale", the day of the injury whole and "sessanta per
cento [...] per i tre giorni successivi".  Arts. 323 (p. 215), 367 (p. 239) and
388 (p. 250), pubblici esercizi, beaches and day hotels: "fino a raggiungere il
cento per cento della retribuzione, sin dal giorno in cui si verifica
l'infortunio".  Art. 134 c. 4, p. 96: a holiday in an injury is "una giornata di
retribuzione contrattuale"; c. 5: the same holidays in the compulsory maternity
have "una indennità integrativa di quella a carico dell'INPS".

Level 4, hurt on Monday 7 September 2026, absent to the 30th: 20 days from
Monday to Saturday, three of carenza and 17 after; INAIL 60% of 40 / 6 hours of
172 a month, that is of 1 / 25.8, for 20 calendar days.

- Hotels, 1,695.69 a month, 65.2188 a day: carenza 60% x 3 = 117.40; INAIL
  788.69 and no top-up.
- Pubblici esercizi and the like, 1,692.69, 65.1035 a day: carenza 195.31;
  INAIL 787.30; 17 x 65.1035 - 787.30 = 319.46.
- Agencies, 1,680.69: 116.36 and 781.72, no top-up.

Hotels, hurt on 2 December, absent to the 8th and then to the 7th: 8 December
is worth 65.22, INAIL 39.43 and 25.79 of the employer.
Maternity from 1 July: INPS pays 1,695.69 x 14 / 12 x 80% / 30 = 52.75 a day in
November; Sunday 1 November is brought to 65.22: 12.47.  4 October and 8
December 2026 are 12.47 each too.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import MaternityLeaveEvent, WorkInjuryEvent
from tests.knowledge.ccnl_engine.turismo_cases import run

pytestmark = pytest.mark.census("turismo-confesercenti")

_PUBLIC = {"crnz": "195.31", "inail": "787.30", "intg": "319.46"}
_SMALL = {"crnz": "194.92", "inail": "785.73", "intg": "318.83"}


def _paid(
    event: WorkInjuryEvent | MaternityLeaveEvent, month: int, subsector: str | None
) -> dict[str, str]:
    result = run(
        "regular",
        month,
        ccnl="turismo-confesercenti",
        events=(event,),
        employer={"subsector": subsector},
    )
    return {
        i.item_id.rsplit("_", 1)[1]: str(i.amount)
        for i in result.pay_items
        if "_evt0_" in i.item_id and not i.item_id.endswith("_abs")
    }


@pytest.mark.parametrize(
    ("subsector", "paid"),
    [
        (None, {"crnz": "117.40", "inail": "788.69"}),
        ("agenzie_viaggio", {"crnz": "116.36", "inail": "781.72"}),
        ("pubblici_esercizi", _PUBLIC),
        ("ristorazione_collettiva", _PUBLIC),
        ("stabilimenti_balneari", _PUBLIC),
        ("alberghi_diurni", _PUBLIC),
        ("aziende_minori", _SMALL),
        ("stabilimenti_balneari_terza_quarta_categoria", _SMALL),
    ],
    ids=[
        "hotels",
        "agency",
        "public",
        "catering",
        "beach",
        "day-hotel",
        "small",
        "small-beach",
    ],
)
def test_each_section_pays_its_own_injury(
    subsector: str | None, paid: dict[str, str]
) -> None:
    """The carenza at 60% or whole, and the top-up of the special parts."""
    injury = WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 30))
    assert _paid(injury, 9, subsector) == paid


def test_a_holiday_in_an_injury_is_a_whole_day() -> None:
    """Art. 134 c. 4: 8 December in an injury of a hotel."""
    totals = [
        sum(
            Decimal(v)
            for v in _paid(
                WorkInjuryEvent(date(2026, 12, 2), date(2026, 12, last)), 12, None
            ).values()
        )
        for last in (7, 8)
    ]
    assert totals[1] - totals[0] == Decimal("65.22")


@pytest.mark.parametrize("month", [10, 11, 12], ids=["october", "november", "december"])
def test_a_holiday_in_the_maternity_is_a_whole_day(month: int) -> None:
    """Art. 134 c. 5: 4 October, 1 November and 8 December 2026."""
    leave = MaternityLeaveEvent(date(2026, 7, 1), date(2026, 12, 10))
    assert _paid(leave, month, None)["intg"] == "12.47"
