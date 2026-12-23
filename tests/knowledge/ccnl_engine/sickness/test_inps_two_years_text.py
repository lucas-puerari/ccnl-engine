"""INPS circ. 145/1993 point 6: a sickness across the new year.

"quando nell'anno di insorgenza dell'evento non e' stato raggiunto il massimo
assistibile annuo, la malattia in corso al 31 dicembre e' autonomamente
indennizzabile a partire dal 1' gennaio successivo, per un massimo di
ulteriori 180 giorni"; "quando [...] e' stato raggiunto prima del 31 dicembre,
il ripristino [...] non e' automatico, ma subordinato alle condizioni previste
dalla circolare n. 144/1988 (permanenza del rapporto di lavoro, con oneri
retributivi, sia pure limitati, a carico dell'azienda)".

April 2026, pay hired in 2010, a sickness of day 183 to 212 from 1 October 2025:

- Turismo (alberghi) level 4: 1,825.94 a month, INPS 66.66% = 1,217.17;
- Terme level 5: 1,520.91, INPS 1,013.84; the employer pays nothing past the
  sixth month, so a sickness from 1 May 2025, whose 180 days ended on 27
  October, starts again with a notice.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import SicknessEpisode
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

_UNPAID = "sickness_inps_new_year_unpaid"
_SUSPENDED = "sickness_inps_new_year_suspended"


@pytest.mark.parametrize(
    ("ccnl_id", "level", "start", "month", "inps", "notice"),
    [
        ("turismo-federalberghi", "4", date(2025, 10, 1), 4, "1217.17", None),
        ("turismo-federalberghi", "4", date(2025, 10, 1), 7, None, None),
        ("aziende-termali-federterme", "5", date(2025, 10, 1), 4, "1013.84", None),
        ("aziende-termali-federterme", "5", date(2025, 5, 1), 4, "1013.84", _UNPAID),
        ("aziende-termali-federterme", "5", date(2024, 10, 1), 4, None, None),
        ("edilizia-ance", "3", date(2025, 5, 1), 1, "1277.91", None),
    ],
    ids=[
        "below-180",
        "after-29-june",
        "terme-below-180",
        "terme-no-pay",
        "third-year",
        "operaio-edile-paid-by-the-hour",
    ],
)
def test_inps_pays_the_second_year(
    ccnl_id: str,
    level: str,
    start: date,
    month: int,
    inps: str | None,
    notice: str | None,
) -> None:
    """The INPS share of a month of 2026 and the notice of a job without pay."""
    result = commercio_run(
        SicknessEpisode("s", start, date(2026, 9, 30)),
        month=month,
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2010, 1, 1), None),
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_inps")]
    notices = [i.code for i in result.issues if i.code in {_UNPAID, _SUSPENDED}]

    assert paid == ([] if inps is None else [Decimal(inps)])
    assert notices == ([] if notice is None else [notice])
