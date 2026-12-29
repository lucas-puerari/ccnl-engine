"""Signed base Art. 12 c. 10, PDF p. 39, minor's paid half-hour break.

The full January 2026 level I minimum is EUR 1,614.73 for an eight-hour
scheduled turn, including its half-hour paid break. For an adult, a day
shift adds 8 * 4% * (1,614.73 / 173) = EUR 2.99; the minor's paid break
absorbs that EUR 2.99 premium, not the underlying EUR 1,614.73 salary.
A rotating night retains 28% of eight hours plus EUR 10.38, EUR 31.29.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import ShiftWorkEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.inputs import ShiftKind
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("minor", "kind", "premium"),
    [
        (True, ShiftKind.DAY, "0.00"),
        (False, ShiftKind.DAY, "2.99"),
        (True, ShiftKind.NIGHT, "31.29"),
    ],
    ids=["minor-paid-break", "adult-day-premium", "minor-night-unaffected"],
)
def test_minor_break_is_paid_but_day_premium_absorbed(
    minor: bool, kind: ShiftKind, premium: str
) -> None:
    """The eight paid hours include the break; a minor has no 4% bonus."""
    worker = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        roles=frozenset({"minorenne_turnista"}) if minor else frozenset(),
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=worker,
        events=(
            ShiftWorkEvent(
                date(2026, 1, 7),
                hours=Decimal(8),
                kind=kind,
                shifts=1 if kind is ShiftKind.NIGHT else None,
            ),
        ),
    )
    (base,) = (i for i in result.pay_items if i.item_id.startswith("base_salary_"))
    assert base.amount == Decimal("1614.73")
    decisions = (d for d in result.decisions if d.capability == "shift_work")
    assert sum((d.amount or Decimal(0) for d in decisions), Decimal(0)) == Decimal(
        premium
    )
