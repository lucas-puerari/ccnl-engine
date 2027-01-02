"""Private pharmacies, work injury: art. 44 cc. 2 and 3, PDF pp. 20-21.

CCNL of 7 September 2021: "sarà integrato al 100%"; "Nel caso in cui l'indennità di
infortunio a carico dell'INAIL fosse superiore alla normale retribuzione, al
lavoratore sarà corrisposto quanto erogato dall'INAIL".  Declared reading: 100% is of
the normal pay, not of the average daily pay of INAIL, which holds the extra months.

Level 4 with one increment: 1,563.40 in an urban pharmacy, 1,522.71 in a
subsidised rural one; a day of INAIL is 1,563.40 / 173 x 40 / 6 x 14 / 12 = 70.29.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    STEPPED,
    both,
    pharmacist,
    pharmacy_run,
    total,
)

if TYPE_CHECKING:
    from decimal import Decimal


@both("1563.40", "1522.71")
def test_four_weeks_of_injury_keep_the_normal_pay(ccnl: str, amount: Decimal) -> None:
    """1 to 28 April: what the injury takes off is what it pays back."""
    injury = WorkInjuryEvent(date(2026, 4, 1), date(2026, 4, 28))
    result = pharmacy_run(pharmacist(ccnl, hired=STEPPED), 4, injury)
    kept = result.period_gross - result.unpaid_absence_deduction

    assert total(result, "evt0_intg") > 0
    assert kept == amount


@both("1634.19", "1591.66")
def test_a_higher_indemnity_stays_with_the_worker(ccnl: str, amount: Decimal) -> None:
    """May, past day 90 of an injury of 5 January: 31 days at 75%, no top-up.

    70.2877 x 0.75 x 31 = 1,634.19, above the 1,563.40 of the month.
    """
    injury = WorkInjuryEvent(date(2026, 1, 5), date(2026, 5, 31))
    result = pharmacy_run(pharmacist(ccnl, hired=STEPPED), 5, injury)

    assert total(result, "evt0_inail") == amount
    assert total(result, "evt0_intg") == 0
