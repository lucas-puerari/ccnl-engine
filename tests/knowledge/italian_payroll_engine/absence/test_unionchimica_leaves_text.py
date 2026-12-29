"""Unionchimica art. 46 B: maternity, and the day of paternity of the employer.

Text of 2009 (PDF p. 218), repeated by the renewal of 5 December 2023 (p. 12):
"un'integrazione salariale, in aggiunta al trattamento previsto dalla legge,
fino a raggiungere il 100% della normale retribuzione di fatto per i primi 5
mesi di assenza".  The same renewal: "Il congedo di paternità obbligatorio [...]
della durata dieci giorni lavorativi, è incrementato, a far data dal 1°gennaio
2024 di una giornata retribuita a carico azienda".

Level D, 2,267.00 a month.  INPS pays 80% of the daily pay with its share of the
tredicesima: 2,267.00 x 13/12 / 30 = 81.8639, x 80% = 65.4911 a day.

- A month of leave: 65.4911 x 30 = 1,964.73, and 302.27 to the whole pay.
- A leave from 15 April: the fifth month ends on 14 September, so 14 days:
  (2,267.00 / 30 - 65.4911) x 14 = 10.07556 x 14 = 141.06.
- A day of paternity is 2,267.00 / 25 = 90.68, withheld and paid back.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.events import MaternityLeaveEvent, PaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run, ccnl="chimica-affini-pmi-unionchimica", level="D", hired=date(2025, 1, 1)
)


def test_the_pay_is_whole_for_five_months_of_maternity() -> None:
    """INPS pays 1,964.73 of September and the firm the other 302.27."""
    month = run(9, MaternityLeaveEvent(date(2026, 7, 1), date(2026, 11, 30)))

    assert paid(month, "_inps") == Decimal("1964.73")
    assert paid(month, "_intg") == Decimal("302.27")


def test_the_top_up_ends_with_the_fifth_month() -> None:
    """A leave from 15 April: fourteen days of September, no day of October."""
    leave = MaternityLeaveEvent(date(2026, 4, 15), date(2026, 10, 31))

    assert paid(run(9, leave), "_intg") == Decimal("141.06")
    assert paid(run(10, leave), "_intg") == 0


def _paternity(count: int) -> PaternityLeaveEvent:
    first = date(2026, 9, 1)
    days = (first + timedelta(days=n) for n in range(28))
    return PaternityLeaveEvent(tuple(d for d in days if d.weekday() < 5)[:count])


def test_the_employer_pays_the_eleventh_day_of_paternity() -> None:
    """Ten days of the law with INPS, the eleventh whole."""
    month = run(9, _paternity(11))

    assert paid(month, "_ownabs") == paid(month, "_own") == Decimal("90.68")
    assert paid(run(9, _paternity(10)), "_own") == 0


def test_a_twelfth_day_of_paternity_is_refused() -> None:
    """Neither the law nor the CCNL pays it."""
    with pytest.raises(InvalidInputError, match="the 1 the CCNL adds in force"):
        run(9, _paternity(12))
