"""Turismo, the rules of the qualified staff hold for the apprentice.

2010 scan p. 95, art. 65 c. 1; p. 90, art. 58 c. 3, now c. 3 of art. 9 of the
accord of 17 April 2012: "La retribuzione netta dell'apprendista non potrà
superare - per effetto delle minori trattenute contributive - la retribuzione
netta del lavoratore non apprendista di analogo livello".

- Eight hours on Christmas 2026 in the first year, 80% of 1,695.69 =
  1,356.55: the hours 1,356.552 / 172 x 8 = 63.10 and 20% of them, 12.62
  (small hotels 1,351.18, 62.85 and 12.57).
- The fourth year at 95%: 1,660.69 x 0.95 = 1,577.66 (1,571.28), under the
  net pay of the qualified worker, so the cap takes nothing off.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)


@pytest.mark.parametrize(
    ("ccnl", "month", "hours", "premium"),
    [
        (MAIN, "1356.55", "63.10", "12.62"),
        (SMALL, "1351.18", "62.85", "12.57"),
    ],
    ids=[MAIN, SMALL],
)
def test_the_holiday_work_of_an_apprentice(
    ccnl: str, month: str, hours: str, premium: str
) -> None:
    """The premium of art. 220 on the pay of the apprentice."""
    christmas = HolidayWorkEvent(date(2026, 12, 25), hours=Decimal(8))
    worker = {"contract_type": Apprentice(months_elapsed=0), "roles": frozenset()}
    result = run("regular", 12, ccnl=ccnl, events=(christmas,), employment=worker)

    assert amount(result, "base_salary_2026-12-regular") == Decimal(month)
    assert amount(result, "_evt0_hours") == Decimal(hours)
    assert amount(result, "_evt0") == Decimal(premium)


@pytest.mark.parametrize(
    ("ccnl", "month"), [(MAIN, "1577.66"), (SMALL, "1571.28")], ids=[MAIN, SMALL]
)
def test_the_net_cap_takes_nothing_off_the_fourth_year(ccnl: str, month: str) -> None:
    """95% of the qualified pay is under the cap of the net pay."""
    worker = {"contract_type": Apprentice(months_elapsed=36)}
    result = run("regular", 3, ccnl=ccnl, employment=worker)

    assert result.period_gross == Decimal(month)
