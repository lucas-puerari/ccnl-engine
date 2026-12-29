"""Commercio Confcommercio art. 201, maternity in the 2026 text (PDF p. 215).

During the congedo di maternità of the first and second paragraph (the
months before and after the birth, five in all) the employer tops the INPS
indemnity of 80% up to 100% of the net monthly pay.

Art. 204 (PDF p. 221): "per le festività cadenti nel periodo di assenza
obbligatoria e facoltativa, la lavoratrice ha diritto a un'indennità
integrativa di quella a carico dell'INPS [...] in modo da raggiungere
complessivamente il 100% (cento per cento) della quota giornaliera della
retribuzione di fatto".

June 2026, level IV at 1,823.00: the quota is 70.11 (its elements rounded one
by one).  INPS pays 1,701.47 for the 30 days, 56.72 a day, already above the net pay, so
the month has no ordinary top-up; 2 June, a Tuesday, takes 70.11 - 56.72 =
13.39.  In the optional leave INPS pays 638.05, 21.27 a day: 70.11 - 21.27 =
48.84.  1 November is a Sunday: 1,858.00 / 26 = 71.46 less 1,734.13 / 30 =
57.80 is 13.66, and the quota of art. 157 for 1 and 4 November is paid apart.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import MaternityLeaveEvent, ParentalLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_WORK = load_ccnl("commercio-confcommercio").work_rules
_ABSENCE = None if _WORK is None else _WORK.insured_absence


@pytest.mark.census("commercio-confcommercio")
def test_the_maternity_top_up_of_art_201() -> None:
    """100% of the net pay for the five months of the compulsory leave."""
    assert _ABSENCE is not None
    maternity = _ABSENCE.maternity

    assert maternity is not None
    assert maternity.integration_rate == Decimal(1)
    assert maternity.net_basis is True
    assert maternity.integration_months == 5


@pytest.mark.census("commercio-confcommercio")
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
def test_the_holidays_of_art_204(
    month: int, leave: MaternityLeaveEvent | ParentalLeaveEvent, top_up: str
) -> None:
    """The holiday reaches the whole daily quota, INPS included."""
    result = commercio_run(leave, month=month, category=WorkerCategory.IMPIEGATO)
    employer = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]

    assert employer == [Decimal(top_up)]


@pytest.mark.census("commercio-confcommercio")
def test_the_sunday_quota_of_art_157_is_paid_apart() -> None:
    """1 and 4 November: 142.92 beside the top-up of the leave."""
    leave = MaternityLeaveEvent(date(2026, 9, 1), date(2027, 1, 31))
    result = commercio_run(leave, month=11, category=WorkerCategory.IMPIEGATO)

    assert amounts(result, "sunday_holiday") == [Decimal("142.92")]


@pytest.mark.census("commercio-confcommercio")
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
    result = commercio_run(
        leave,
        month=6,
        category=WorkerCategory.IMPIEGATO,
    )
    employer = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]

    assert employer == [Decimal(top_up)]
