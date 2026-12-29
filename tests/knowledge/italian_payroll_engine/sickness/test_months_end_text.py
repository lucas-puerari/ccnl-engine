"""Months of a sickness or injury that end in a shorter month.

Art. 2963 c. 5 c.c.: "Se nel mese di scadenza manca tale giorno, il termine si
compie con l'ultimo giorno dello stesso mese".

- Commercio, operatori di vendita, protocol art. 12: eight months of comporto
  from 31 March 2026 end on 30 November, all its 26 days at half pay: OV1,
  1,682.77 / 2 = 841.39;
- Gomma plastica art. 39 c. 9: three months of an injury of 30 March, from the
  day after it, end on 30 June: level I, 1,614.73 and the 30.00 of Annex 1
  (p. 99, in art. 19 c. 2) less the INAIL, 1,644.73 / 173 x 40 / 6 x 13 / 12 =
  68.6625 a day, 28 days at 60% and two at 75%: 1,256.52 / 0.9051 = 1,388.27.
  The top-up is 256.46.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_END = date(2026, 12, 31)
_SICK = SicknessEpisode("s", date(2026, 3, 31), _END)
_INJURY = WorkInjuryEvent(date(2026, 3, 30), _END)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "category", "event", "month", "top_up"),
    [
        (
            "commercio-confcommercio",
            "OV1",
            WorkerCategory.IMPIEGATO,
            _SICK,
            11,
            "841.39",
        ),
        (
            "gomma-plastica-federazione-gomma-plastica",
            "I",
            WorkerCategory.OPERAIO,
            _INJURY,
            6,
            "256.46",
        ),
    ],
    ids=["commercio", "gomma"],
)
def test_the_last_day_of_the_shorter_month_is_paid(
    ccnl_id: str,
    level: str,
    category: WorkerCategory,
    event: SicknessEpisode | WorkInjuryEvent,
    month: int,
    top_up: str,
) -> None:
    """The top-up of the month the period ends in, its last day included."""
    result = commercio_run(
        event,
        month=month,
        ccnl_id=ccnl_id,
        level_code=level,
        category=category,
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )

    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]
    assert paid == [Decimal(top_up)]
