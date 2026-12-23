"""Gomma e plastica: an unpaid absence over the working hours of the month.

CCNL deposited as CNEL 138012, art. 20 (p. 46): c. 8 "Le quote relative alle
ore normali non lavorate, o comunque non retribuibili, nell'ambito dell'orario
contrattuale, saranno calcolate applicando al suddetto numero di ore il
coefficiente risultante dal seguente rapporto [...] 173 / ore lavorative del
mese"; c. 9 counts those hours "come se non ci fossero state assenze di alcun
genere (malattia, ferie, festività, ecc.)".  Art. 50 c. 2: "L'assenza, ancorché
giustificata o autorizzata, non consente la decorrenza della retribuzione".

Level F, 2026: 2,021.12 a month, 40 hours a week on five days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import AbsenceEvent
from tests.knowledge.ccnl_engine.support import regular_period

_CCNL = "gomma-plastica-federazione-gomma-plastica"


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
@pytest.mark.parametrize(
    ("first", "last", "days", "amount"),
    [
        (date(2026, 7, 1), date(2026, 7, 1), 1, "87.87"),
        (date(2026, 7, 1), date(2026, 7, 30), 22, "1933.25"),
        (date(2026, 2, 2), date(2026, 2, 6), 5, "505.28"),
        (date(2026, 6, 1), date(2026, 6, 5), 4, "367.48"),
    ],
    ids=["a day of July", "all July but a day", "a week of February", "2 June"],
)
def test_the_month_is_divided_by_its_working_hours(
    first: date, last: date, days: int, amount: str
) -> None:
    """2,021.12 x days / 23 in July, / 20 in February, / 22 in June.

    The 22 weekdays of June hold the holiday of the 2nd, which stays paid: the
    week of 1 June deducts four days.
    """
    event = AbsenceEvent(
        first,
        Decimal(8 * days),
        end_date=last,
        working_days=days,
        no_pay_due=True,
        suspends_accrual=True,
    )

    result = regular_period(
        ccnl_id=_CCNL,
        level_code="F",
        year=first.year,
        month=first.month,
        events=(event,),
    )

    (decision,) = (d for d in result.decisions if d.capability == "absence")
    assert result.period_gross == Decimal("2021.12")
    assert decision.amount == -Decimal(amount)
