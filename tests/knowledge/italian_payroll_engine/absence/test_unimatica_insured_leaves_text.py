"""Informatica PMI (Unimatica): the whole pay in the maternity and the injury.

Art. 53 of the printed edition of 2021 (p. 100): "Durante il periodo di
astensione obbligatoria dal lavoro, le lavoratrici hanno diritto alla
retribuzione intera, con deduzione di quanto percepiscono allo stesso titolo
dall'INPS".  Injury (agreement of 9 July 2018, p. 76): "a partire dal giorno
seguente l'infortunio [...] fino a raggiungere il 100% della retribuzione
giornaliera normale di fatto"; the INAIL indemnity is not advanced.

Level 5, hired in 2020, 2,065.18 + 40.29 = 2,105.47 a month.

- Maternity, all of June 2026: INPS 2,105.47 x 13 / 12 x 80% = 1,824.74, the
  firm 280.73.
- A day is 7.8 hours, the fifth of the 39 the CCNL defines for the ferie, over 169:
  97.175.  Injury of Monday 7 September to Friday 18: nine days off from the day
  after, 874.58; the three waiting days whole, 291.53; INAIL pays the eight days
  from the 11th, 60% of 2,105.47 / 169 x 39 / 6 x 13 / 12 = 52.64 a day, 421.09;
  the firm brings the six payable days, 583.05, to the whole pay: 161.96.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    MaternityLeaveEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


def _lines(event: WorkEvent, month: int, category: WorkerCategory) -> dict[str, str]:
    result = commercio_run(
        event,
        month=month,
        ccnl_id="informatica-pmi-unimatica",
        level_code="5",
        category=category,
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: str(i.amount)
        for i in result.pay_items
        if "_evt0" in i.item_id
    }


@pytest.mark.parametrize("month", [6, 9], ids=["first-month", "fourth-month"])
def test_the_maternity_leave_has_the_whole_pay(month: int) -> None:
    """The top-up lasts as long as the leave."""
    leave = MaternityLeaveEvent(date(2026, 6, 1), date(2026, 10, 31))

    assert _lines(leave, month, WorkerCategory.IMPIEGATO) == {
        "abs": "2105.47",
        "inps": "1824.74",
        "intg": "280.73",
    }


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO])
def test_the_injury_has_the_whole_pay_from_the_day_after(
    category: WorkerCategory,
) -> None:
    """Art. 71 of the operai, which art. 79 extends to the impiegati."""
    injury = WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 18))

    assert _lines(injury, 9, category) == {
        "abs": "874.58",
        "crnz": "291.53",
        "intg": "161.96",
    }


@pytest.mark.parametrize(
    ("absent", "expected"),
    [
        pytest.param(23, "2105.47", id="whole-month"),
        pytest.param(22, "2008.29", id="one-day-worked"),
        pytest.param(1, "97.18", id="one-day-absent"),
    ],
)
def test_the_absences_take_no_more_than_the_month(absent: int, expected: str) -> None:
    """July 2026 has 23 working days: 23 x 97.18 is over the monthly pay.

    A day worked is paid 97.18, a day.
    """
    days = [date(2026, 7, 1) + timedelta(days=n) for n in range(31)]
    working = [day for day in days if day.isoweekday() < 6]
    result = commercio_run(
        *(AbsenceEvent(d, hours=Decimal("7.8")) for d in working[:absent]),
        month=7,
        ccnl_id="informatica-pmi-unimatica",
        level_code="5",
        category=WorkerCategory.IMPIEGATO,
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )
    off = [i.amount for i in result.pay_items if "_evt" in i.item_id]

    assert sum(off) == Decimal(expected)
