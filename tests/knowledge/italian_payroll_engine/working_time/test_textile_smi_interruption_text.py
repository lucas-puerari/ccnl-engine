"""SMI renewal p. 27 and signed 2022 arts. 97, 106 pp. 100, 105.

At level 3 March 2026 ERN is EUR 1,853.17; 22 weekdays have 176 hours.
The first day sent home retains full pay, whether warned or not.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.absence.paid.models import paid_share
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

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


@pytest.mark.parametrize("category", list(WorkerCategory), ids=lambda c: c.value)
@pytest.mark.parametrize(
    "reason",
    ["work_interruption_first_day", "work_interruption_warned"],
    ids=["no-warning", "warned"],
)
def test_first_day_sent_home_keeps_full_pay(
    category: WorkerCategory, reason: str
) -> None:
    """a2: 8 x 1853.17 / 176 = EUR 84.24, fully paid; deduction EUR 0.00."""
    result = regular_period(
        employment=_worker(category),
        year=2026,
        month=3,
        events=(
            AbsenceEvent(
                date(2026, 3, 10),
                Decimal(8),
                no_pay_due=False,
                reason=reason,
            ),
        ),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("0.00")]
    assert result.period_gross == Decimal("1853.17")


def test_historical_first_day_keeps_eighty_percent() -> None:
    """T 90 before 2025: 8 x 1798.45 / 176 = EUR 81.75.

    20% withheld = EUR 16.35, so EUR 65.40 of those hours remains paid.
    """
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    assert work.absence_rules is not None
    rules = work.absence_rules.reasons
    historical = next(r for r in rules if r.reason == "work_interruption_unannounced")
    assert historical.categories == (WorkerCategory.OPERAIO,)
    assert historical.valid_until == date(2025, 1, 1)
    old = paid_share(rules, "work_interruption_unannounced", date(2024, 12, 10))
    new = paid_share(rules, "work_interruption_first_day", date(2025, 1, 1))
    assert old is not None
    assert old.share == Decimal("0.80")
    assert new is not None
    assert new.share == Decimal(1)
    assert paid_share(rules, "work_interruption_first_day", date(2024, 12, 31)) is None


def test_hours_kept_at_the_firm_remain_fully_paid() -> None:
    """a2: eight hours at the firm retain EUR 84.24 (8 x 1853.17 / 176).

    No absence event is entered for hours actually spent in the firm.
    """
    result = regular_period(ccnl_id="tessile-smi", level_code="3", year=2026, month=3)
    assert result.period_gross == Decimal("1853.17")
    assert not [item for item in result.pay_items if item.kind == "absence_deduction"]


def test_first_day_rule_does_not_extend_to_two_days() -> None:
    """a2: two days cannot claim the first-day exception (16 hours)."""
    category, end, hours = WorkerCategory.OPERAIO, date(2026, 3, 11), Decimal(16)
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
                    reason="work_interruption_first_day",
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
