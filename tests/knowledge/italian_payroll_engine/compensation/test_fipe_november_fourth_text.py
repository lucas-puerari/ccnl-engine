"""FIPE art. 133 cc. 1 and 4 (CCNL 8 February 2018, PDF p. 103).

"Il trattamento del giorno della Unità Nazionale 4 Novembre, dichiarato non
più festivo agli effetti civili [...] è quello previsto dai commi seguenti";
"(4) Al lavoratore assente nella stessa giornata per riposo settimanale
dovrà essere corrisposta una giornata di retribuzione contrattuale senza
alcuna maggiorazione."  Level 4, weekly rest on Wednesday 4 November 2026:
1,692.69 / 26 = 65.10.  With the rest on Sunday, 4 November is a working day
and pays nothing more.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Weekday
from tests.knowledge.italian_payroll_engine.fipe_cases import run


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("rest", "amounts"),
    [(Weekday.WEDNESDAY, ["65.10"]), (Weekday.MONDAY, [])],
    ids=["rest-on-the-fourth", "rest-on-another-day"],
)
def test_the_fourth_of_november_on_the_rest_day(
    rest: Weekday, amounts: list[str]
) -> None:
    """One day of contractual pay when 4 November falls on the weekly rest."""
    result = run(11, weekly_rest_day=rest)
    paid = [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday_")
    ]

    assert paid == [Decimal(a) for a in amounts]
