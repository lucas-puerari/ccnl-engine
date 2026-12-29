"""Research back pay: CCNL 2019-2021 arts. 27 c. 8 and 28 c. 4, pp. 40-41.

For one past month of level VI service in 2026, the monthly table is
EUR 2,170.13. An acquitted worker previously paid the 50% precautionary
allowance, EUR 1,085.07 (rounded), is owed EUR 1,085.06 more if no
presence-based amounts or sanctions apply. A reinstated worker who
received no pay is owed EUR 2,170.13. The body supplies the prior-pay
reconciliation and period as arrears; no fictitious attendance is added.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


@pytest.mark.parametrize(
    ("reason", "prior_paid", "due"),
    [
        ("criminal_acquittal", "1085.07", "1085.06"),
        ("reinstatement", "0", "2170.13"),
    ],
)
def test_reconciled_month_of_back_pay(reason: str, prior_paid: str, due: str) -> None:
    """The caller's reconciliation pays salary less the amount already paid."""
    assert reason in {"criminal_acquittal", "reinstatement"}
    event = ArrearsEvent(
        date(2026, 3, 10),
        Decimal(due),
        reference_period=PeriodId(2026, 2),
    )
    result = commercio_run(
        event,
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
    )
    assert Decimal("2170.13") - Decimal(prior_paid) == Decimal(due)
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "contract_renewal_arrears"
        ),
        Decimal(0),
    ) == Decimal(due)
