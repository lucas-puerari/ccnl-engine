"""DMO arts. 180 and 183, maternity in the Testo Unico of 29 September 2025.

Art. 180 c. 9 (PDF p. 54): "Per i soli periodi indicati nel primo e secondo
comma del presente articolo" the employer tops the INPS indemnity up to 100%
of the net pay: the two months before the expected birth and the three after
it, or one and four.  C. 3, not among them, extends the leave up to seven
months after the birth.

Art. 183 c. 12 (p. 56): "per le festività cadenti nel periodo di assenza
obbligatoria e facoltativa" the worker reaches "complessivamente il 100% (cento
per cento) della quota giornaliera della retribuzione di fatto".

June 2026, level IV at 1,823.00: the quota is 70.11 (its elements rounded one
by one).  INPS pays 1,701.47 for the 30 days, 56.72 a day, already above the
net pay, so the month has no ordinary top-up; 2 June, a Tuesday, takes 70.11 -
56.72 = 13.39.  In the optional leave INPS pays 638.05, 21.27 a day: 70.11 -
21.27 = 48.84.  1 November is a Sunday: 1,858.00 / 26 = 71.46 less 1,734.13 /
30 = 57.80 is 13.66, and the quota of art. 137 is paid apart.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.events import MaternityLeaveEvent, ParentalLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("dmo-federdistribuzione")


def _top_up(leave: MaternityLeaveEvent | ParentalLeaveEvent, month: int) -> Decimal:
    result = commercio_run(
        leave,
        month=month,
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    (amount,) = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]
    return amount


@pytest.mark.parametrize(
    ("month", "leave", "top_up"),
    [
        (6, MaternityLeaveEvent(date(2026, 4, 1), date(2026, 8, 31)), "13.39"),
        (11, MaternityLeaveEvent(date(2026, 9, 1), date(2027, 1, 31)), "13.66"),
        (
            6,
            ParentalLeaveEvent(
                date(2026, 6, 1),
                date(2026, 6, 30),
                date(2025, 6, 1),
                ParentalLeaveTaken(90, 0, 0),
            ),
            "48.84",
        ),
    ],
    ids=["compulsory", "compulsory-sunday", "optional"],
)
def test_the_holidays_of_art_183(
    month: int, leave: MaternityLeaveEvent | ParentalLeaveEvent, top_up: str
) -> None:
    """The holiday reaches the whole daily quota, INPS included."""
    assert _top_up(leave, month) == Decimal(top_up)


@pytest.mark.parametrize(
    ("end", "top_up"),
    [(date(2026, 6, 10), "15.44"), (date(2026, 6, 20), "15.45")],
    ids=["birth_on_the_day", "ten_days_late"],
)
def test_the_top_up_lasts_five_calendar_months(end: date, top_up: str) -> None:
    """A leave from 10 January is topped up to 9 June, the 151st day.

    To 10 June the pay lost is 631.03 for ten days, 63.103 a day.  INPS pays
    56.7156, which stands for 56.7156 / (1 - 0.0975667) = 62.8474 of gross:
    0.2557 a day is missing.  Eight days, 2.05, and 13.39 of 2 June.
    The day of the birth and the ones after it are not topped up, since the
    event does not tell a late birth from an extension of the leave.
    """
    leave = MaternityLeaveEvent(date(2026, 1, 10), end)

    assert _top_up(leave, 6) == Decimal(top_up)
