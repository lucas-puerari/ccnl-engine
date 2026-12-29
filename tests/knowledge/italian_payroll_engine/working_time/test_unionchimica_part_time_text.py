"""Unionchimica art. 4, renewal of 26 July 2016 (PDF p. 7): the part-time hours.

- "Le prestazioni supplementari, comprese nel limite quantitativo [30% dell'orario
  riferito all'anno], saranno retribuite con la maggiorazione del 16%"; "Le
  prestazioni eccedenti [...] con una maggiorazione del 50%".
- "Per le ore prestate in orari diversi da quello iniziale [...] una maggiorazione
  del 10%"; the hours added "con la maggiorazione del 10%".
- With less than five working days of notice "sono pari al 20%".

Level D, 2,267.00 over 175 = 12.954286 an hour, ten hours 129.54:

- supplementary 129.54 x 1.16 = 150.27; past the 30%, x 1.50 = 194.31.  With 1,040
  hours a year the limit is 312: from 308, four hours at 16% and six at 50%,
  12.954286 x (4 x 1.16 + 6 x 1.50) = 176.70.
- moved, the premium alone: 12.95, or 25.91 on short notice.
- added: 129.54 x 1.10 = 142.50, or x 1.20 = 155.45 on short notice.

"comprensiva dell'incidenza [su] tutti gli istituti": no part of it in the TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_WEEK = {
    "level_code": "D",
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal("37.5")),
}


def _paid(kind: OvertimeKind, before: int | None = None) -> Decimal:
    event = OvertimeEvent(
        date(2026, 9, 8),
        Decimal(10),
        kind=kind,
        supplementary_hours_before=None if before is None else Decimal(before),
        agreed_annual_hours=None if before is None else Decimal(1040),
    )
    month = run(
        "regular",
        9,
        ccnl="chimica-affini-pmi-unionchimica",
        events=(event,),
        employment=_WEEK,
    )
    return amount(month, "_evt0")


@pytest.mark.parametrize(
    ("before", "due"), [(0, "150.27"), (308, "176.70"), (312, "194.31")]
)
def test_the_supplementary_hours_take_16_then_50_percent(before: int, due: str) -> None:
    """16% up to 30% of the hours of the year, 50% past them."""
    assert _paid(OvertimeKind.SUPPLEMENTARY, before) == Decimal(due)


@pytest.mark.parametrize(
    ("kind", "due"),
    [
        (OvertimeKind("elastica_collocazione"), "12.95"),
        (OvertimeKind("elastica_collocazione_breve_preavviso"), "25.91"),
        (OvertimeKind("elastica_aumento"), "142.50"),
        (OvertimeKind("elastica_aumento_breve_preavviso"), "155.45"),
    ],
    ids=["moved", "moved-short-notice", "added", "added-short-notice"],
)
def test_the_hours_of_an_elastic_clause(kind: OvertimeKind, due: str) -> None:
    """The hours moved take the premium alone, the added ones the hour too."""
    assert _paid(kind) == Decimal(due)
