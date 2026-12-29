"""SMI arts. 83, 97 and 106, signed 2022 PDF pp. 90, 100, 105.

At level 3 the March 2026 monthly ERN is EUR 1,853.17; 22 working
weekdays have 176 hours. An unwarned first day of eight lost hours
costs 20% x 8 x 1853.17 / 176 = EUR 16.85. Employer-ordered suspension
of a clerk or intermediate does not reduce the monthly salary.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.events import AbsenceEvent
from ccnl_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(category: WorkerCategory) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=category,
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


def test_first_day_sent_home_unwarned_keeps_eighty_percent() -> None:
    """The absence is the eight hours lost, not time retained at the plant."""
    result = regular_period(
        employment=_worker(WorkerCategory.OPERAIO),
        year=2026,
        month=3,
        events=(
            AbsenceEvent(
                date(2026, 3, 10),
                Decimal(8),
                no_pay_due=False,
                reason="work_interruption_unannounced",
            ),
        ),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("16.85")]


@pytest.mark.parametrize(
    ("category", "end", "hours"),
    [
        (WorkerCategory.IMPIEGATO, date(2026, 3, 10), Decimal(8)),
        (WorkerCategory.OPERAIO, date(2026, 3, 11), Decimal(16)),
    ],
    ids=["clerk", "two-days"],
)
def test_unannounced_first_day_does_not_leak(
    category: WorkerCategory, end: date, hours: Decimal
) -> None:
    """The eighty percent is only for operai on the first day."""
    with pytest.raises(InvalidInputError):
        regular_period(
            employment=_worker(category),
            year=2026,
            month=3,
            events=(
                AbsenceEvent(
                    date(2026, 3, 10),
                    hours,
                    end_date=end,
                    no_pay_due=False,
                    reason="work_interruption_unannounced",
                ),
            ),
        )


def test_employer_ordered_clerk_suspension_retains_salary() -> None:
    """Art. 106: no unpaid absence is supplied for employer-ordered downtime."""
    result = regular_period(
        employment=_worker(WorkerCategory.IMPIEGATO), year=2026, month=3
    )
    assert result.period_gross == Decimal("1853.17")
    assert not [item for item in result.pay_items if item.kind == "absence_deduction"]
