"""SMI signed 2022 PDF pp. 171-172: non-CIG employer-ordered stops.

At level 3 EUR 1,853.17 monthly, an eight-hour employer-ordered stop
retains EUR 1,853.17, not EUR 1,853.17 minus EUR 84.24 (8/176).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("role", "reason"),
    [
        ("cotton_cylinder_printer", "cotton_employer_interruption"),
        ("cotton_spinning_assistant_aide", "cotton_employer_interruption"),
        ("cotton_finishing_cylinder_printer", "cotton_employer_interruption"),
        ("silk_finishing_superspecialist", "silk_finishing_employer_interruption"),
    ],
)
def test_ordered_interruption_retains_full_pay(role: str, reason: str) -> None:
    """The eight unworked hours are paid without a CIG payment."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({role}),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(
            AbsenceEvent(
                date(2026, 3, 10), Decimal(8), no_pay_due=False, reason=reason
            ),
        ),
    )
    assert result.period_gross == Decimal("1853.17")
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("0.00")]
