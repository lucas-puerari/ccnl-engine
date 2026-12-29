"""Industria turistica: work injury, maternity and the daily pay.

CCNL of 14 November 2016, PDF pages.  Art. 124, p. 129: "Salvo quanto previsto
per ciascun comparto nella parte speciale [...] l'intera retribuzione per la
giornata in cui avviene l'infortunio ed una indennità pari al sessanta per cento
della normale retribuzione giornaliera per i tre giorni successivi".  Arts. 243,
249 and 289, pp. 204, 213 and 233 (beaches, entertainment, pubblici esercizi):
"fino a raggiungere il cento per cento della retribuzione, sin dal giorno in cui
si verifica l'infortunio".  Art. 86, p. 105: "A tutto il personale assente nelle
giornate di festività, per [...] infortunio, dovrà essere corrisposta una
giornata di retribuzione".  Art. 108, p. 117: "dividendo la retribuzione mensile
per ventisei".  Renewal of 21 December 2024, p. 34: "per un periodo di cinque
mesi, ad un'integrazione [...] cento per cento della retribuzione giornaliera
netta".

Level C2, 1,706.59 a month, 65.6381 a day over 26.

- Hurt on Monday 7 September 2026, away to the 30th: three days at 60%, 118.15,
  or whole, 196.91.  INAIL, 1,706.59 / 172 x 40 / 6 x 14 / 12 for the 13th
  and 14th x 60% = 46.3028 a calendar day, twenty days: 926.06.  Seventeen
  days Monday to Saturday from the 11th, 1,115.85, less 926.06: 189.79.
  Travel firms on their own table, 1,686.59, 64.87 a day: 116.77, and INAIL
  45.7602 a day, 915.20 for twenty days.  Entertainment, art. 246 (p. 211),
  1,831.56, 70.4446 a day: 211.33; INAIL 49.6935 a day, 993.87; the seventeen
  days 1,197.56 less 993.87: 203.69.
- 8 December in an injury of a hotel: 65.6381 - 46.3028 = 19.34.
- Maternity from 1 July after a month paid 1,000.00: INPS 933.33, over 1 less
  the 9.7565% of the worker 1,034.24; 1,706.59 - 1,034.24 = 672.35 for
  November, the fifth month.  Sunday 1 November reaches a whole day: 65.64 -
  31.11 of INPS - 22.41 of the top-up = 12.12; in all 684.47.  December has 8
  December alone: 65.64 - 31.11 = 34.53.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    MaternityLeaveEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_PLAIN = {"crnz": "118.15", "inail": "926.06"}
_TRAVEL = {"crnz": "116.77", "inail": "915.20"}
_FULL = {"crnz": "196.91", "inail": "926.06", "intg": "189.79"}
_SHOWS = {"crnz": "211.33", "inail": "993.87", "intg": "203.69"}


def _paid(event: WorkEvent, month: int, subsector: str | None = None) -> dict[str, str]:
    result = run(
        "regular",
        month,
        ccnl="industria-turistica-federturismo",
        events=(event,),
        employment={"level_code": "C2", "category": WorkerCategory.IMPIEGATO},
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
        ("strutture_alberghiere", _PLAIN),
        ("imprese_viaggi_turismo", _TRAVEL),
        ("aria_aperta", _PLAIN),
        ("parchi", _PLAIN),
        ("stabilimenti_balneari", _FULL),
        ("aziende_intrattenimento", _SHOWS),
        ("pubblici_esercizi", _FULL),
    ],
    ids=[
        "hotels",
        "travel",
        "open-air",
        "parks",
        "beach",
        "entertainment",
        "public",
    ],
)
def test_each_section_pays_its_own_injury(subsector: str, paid: dict[str, str]) -> None:
    """The carenza at 60% or whole, and the top-up of three special parts."""
    injury = WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 30))
    assert _paid(injury, 9, subsector) == paid


def test_a_holiday_in_an_injury_is_a_whole_day() -> None:
    """8 December, the INAIL share of the day netted."""
    injury = WorkInjuryEvent(date(2026, 12, 2), date(2026, 12, 8))
    assert _paid(injury, 12, "strutture_alberghiere")["intg"] == "19.34"


def test_the_maternity_is_topped_up_for_five_months() -> None:
    """November to its last day; in the sixth month the holiday alone."""
    leave = MaternityLeaveEvent(
        date(2026, 7, 1),
        date(2026, 12, 10),
        maternity_base_pay=InpsSicknessBase(Decimal(1000), Decimal(0)),
    )
    assert _paid(leave, 11)["intg"] == "684.47"
    assert _paid(leave, 12)["intg"] == "34.53"


def test_a_day_of_unpaid_absence_is_a_twenty_sixth() -> None:
    """Art. 108: the month over 26."""
    result = run(
        "regular",
        11,
        ccnl="industria-turistica-federturismo",
        events=(AbsenceEvent(date(2026, 11, 10), Decimal(8), working_days=1),),
        employment={"level_code": "C2"},
    )
    assert abs(amount(result, "_evt0")) == Decimal("65.64")
