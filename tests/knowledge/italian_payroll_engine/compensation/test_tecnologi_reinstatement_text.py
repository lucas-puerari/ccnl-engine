"""2024 art. 28(4), PDF p. 43: reinstatement pays lost salary, not presence pay.

The university states the reconciliation. One wholly unpaid technologist month
at the 2026 sequence Table B2 rate is EUR 2,878.15 - EUR 0 = EUR 2,878.15.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_unpaid_month_reconciled_by_university() -> None:
    """The dated arrears event pays only the university's past-pay balance."""
    result = commercio_run(
        ArrearsEvent(
            date(2026, 3, 10),
            Decimal("2878.15"),
            reference_period=PeriodId(2026, 2),
        ),
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "contract_renewal_arrears"
        ),
        Decimal(0),
    ) == Decimal("2878.15")
