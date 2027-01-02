"""Private pharmacies, the 13th and the 14th: arts. 61, 62 and 63.

CCNL of 7 September 2021, PDF pp. 25-26.  The tredicesima is a month of the
retribuzione di fatto and the quattordicesima one without the EDR of 10.33, due in 13
months (art. 54 e, p. 24).

Level 4 with one increment: 1,563.40 in an urban pharmacy, 1,522.71 in a
subsidised rural one.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    CompetenceYearPlan,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
)
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import CommissionFacts
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    EMPLOYER,
    STEPPED,
    both,
    pharmacist,
    pharmacy_run,
)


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
    assert _in_maternity(ccnl, "2026-12-thirteenth") == amount


def _in_maternity(ccnl: str, run_id: str) -> Decimal:
    leave = MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30))
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=pharmacist(ccnl, hired=STEPPED),
            employer=EMPLOYER,
            periods={m: PeriodFacts(events=(leave,)) for m in range(2, 7)},
        )
    )
    (extra_month,) = (
        r for r in year.period_results if r.run is not None and r.run.run_id == run_id
    )
    return extra_month.period_gross


@both("905.96", "882.23")
def test_the_months_of_maternity_give_no_fourteenth(ccnl: str, amount: Decimal) -> None:
    """Art. 63, last paragraph (p. 26): "Nessun obbligo" for the same months.

    Leave from 1 February to 30 June 2026: 1,553.07 x 7 / 12 = 905.96, and
    1,512.38 x 7 / 12 = 882.22 in a rural pharmacy, a cent more for the parts:
    569.53 + 300.65 + 12.05.
    """
    assert _in_maternity(ccnl, "2026-06-fourteenth") == amount


@both("1683.40", "1642.71")
def test_the_commissions_are_in_the_thirteenth(ccnl: str, amount: Decimal) -> None:
    """Art. 62 c. 3: the average of the year, 120.00 a month, 1,563.40 + 120.00."""
    worker = replace(
        pharmacist(ccnl, hired=STEPPED), roles=frozenset({"commission_paid"})
    )
    result = pharmacy_run(
        worker,
        12,
        run=PayrollRun.thirteenth(2026, 12),
        commission=CommissionFacts(twelve_month_average=Decimal(120)),
    )

    assert result.period_gross == amount


@both("1673.07", "1632.38")
def test_the_commissions_are_in_the_fourteenth(ccnl: str, amount: Decimal) -> None:
    """Art. 63: the average of the last twelve months, 1,553.07 + 120.00."""
    worker = replace(
        pharmacist(ccnl, hired=STEPPED), roles=frozenset({"commission_paid"})
    )
    result = pharmacy_run(
        worker,
        6,
        run=PayrollRun.fourteenth(2026, 6),
        paid_on=date(2026, 7, 1),
        commission=CommissionFacts(twelve_month_average=Decimal(120)),
    )

    assert result.period_gross == amount


@both("994.37", "953.68")
def test_an_older_extra_month_is_taken_off_the_fourteenth(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 63: "la differenza" for who had it "alla data dell'entrata in vigore".

    Hired in 2020, three increments: 1,594.37 less the 600.00 of the older month;
    nothing is taken off for a hire after 1 November 2021.
    """
    older, newer = (
        pharmacy_run(
            replace(
                pharmacist(ccnl, hired=hired), prior_extra_month_amount=Decimal(600)
            ),
            6,
            run=PayrollRun.fourteenth(2026, 6),
            paid_on=date(2026, 7, 1),
        )
        for hired in (date(2020, 1, 1), STEPPED)
    )

    assert older.period_gross == amount
    assert newer.period_gross > 1500
