"""Private pharmacies, the 13th and the 14th: arts. 61, 62 and 63.

CCNL of 7 September 2021, PDF pp. 25-26.  The tredicesima is a month of the
retribuzione di fatto and the quattordicesima one without the EDR of 10.33, due in 13
months (art. 54 e, p. 24).

Level 4 with one increment: 1,563.40 in an urban pharmacy, 1,522.71 in a
subsidised rural one.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    CompetenceYearPlan,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
)
from italian_payroll_engine.events import MaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    EMPLOYER,
    STEPPED,
    both,
    pharmacist,
    pharmacy_run,
)

if TYPE_CHECKING:
    from decimal import Decimal


@both("1563.40", "1522.71")
def test_the_thirteenth_is_a_month_of_pay(ccnl: str, amount: Decimal) -> None:
    """Art. 62 c. 1: "una mensilità della retribuzione di fatto"."""
    run = PayrollRun.thirteenth(2026, 12)
    result = pharmacy_run(pharmacist(ccnl, hired=STEPPED), 12, run=run)

    assert result.period_gross == amount


@both("1553.07", "1512.38")
def test_the_fourteenth_is_a_month_of_june(ccnl: str, amount: Decimal) -> None:
    """Art. 63: 1 July, the pay "al 30 giugno immediatamente precedente"; no EDR."""
    run = PayrollRun.fourteenth(2026, 6)
    result = pharmacy_run(
        pharmacist(ccnl, hired=STEPPED), 6, run=run, paid_on=date(2026, 7, 1)
    )

    assert result.period_gross == amount


@both("1042.27", "1015.15")
def test_the_months_of_maternity_give_a_fifth_of_the_thirteenth(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 62, last paragraph: "aliquota corrispondente al 20%".

    Leave from 1 February to 30 June 2026: 1,563.40 x (7 + 5 x 0.20) / 12
    = 1,042.27, and 1,015.14 in a rural pharmacy, a cent more for the parts.
    """
    leave = MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30))
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=pharmacist(ccnl, hired=STEPPED),
            employer=EMPLOYER,
            periods={m: PeriodFacts(events=(leave,)) for m in range(2, 7)},
        )
    )
    (thirteenth,) = (
        r
        for r in year.period_results
        if r.run is not None and r.run.run_id == "2026-12-thirteenth"
    )

    assert thirteenth.period_gross == amount
