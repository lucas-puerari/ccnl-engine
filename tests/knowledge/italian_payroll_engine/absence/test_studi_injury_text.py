"""The work injury of the Studi professionali, arts. 123 and 124.

CCNL Studi professionali, testo ufficiale April 2026, PDF sha256 35cc1ec44a28,
p. 118: the employer pays "l'intera retribuzione per la giornata in cui avviene
l'infortunio" and "il 60% [...] per i tre giorni successivi", then tops the
INAIL indemnity up "fino a raggiungere il 75% [...] della retribuzione media
giornaliera, calcolata con le modalità stabilite dallo stesso INAIL"; a holiday
reaches 100% of the daily pay.  "Si applica anche nei confronti dei lavoratori
apprendisti".

Level 3 hired in 2020: 1,706.37 + 44.00 = 1,750.37 a month. A contractual day
is 1,750.37 / 26 = 67.3219; the average daily pay of INAIL is 1,750.37 / 170 x
40 / 6 x 14 / 12 = 80.0823, the 13th and the 14th included, on every calendar
day. INAIL pays 60% to the 90th day, 75% after it (art. 68 D.P.R. 1124/1965):

- injury of 2 March 2026: 3 x 60% x 67.3219 = 121.18; from 6 to 31 March 26 days
  at 15% of 80.0823 = 312.32;
- April: 30 days, 360.37, and Easter Monday from 75% of 80.0823, 60.06, to
  67.32, 7.26, and Saturday 25 April, 7.26: 374.89;
- June: every day is past the 90th, no top-up but for 2 June, 7.26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


@pytest.mark.parametrize(
    ("month", "last", "waiting", "top_up"),
    [(3, 31, "121.18", "312.32"), (4, 30, "0", "374.89"), (6, 30, "0", "7.26")],
    ids=["march", "april-holidays", "june-past-day-90"],
)
def test_the_top_up_reaches_the_average_daily_pay_of_inail(
    month: int, last: int, waiting: str, top_up: str
) -> None:
    """15% of INAIL's daily pay on the calendar days it pays at 60%."""
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 2), date(2026, month, last)),
        month=month,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
    )
    paid = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}
    assert paid.get("crnz", Decimal(0)) == Decimal(waiting)
    assert paid["intg"] == Decimal(top_up)
