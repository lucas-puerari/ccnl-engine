"""Research agreement, 2024 Art. 125 and joint declaration 8, pp. 149-150.

Only certified impossibility not attributable to the worker permits payment at
termination. Art. 6 cc. 2-5 of the 2002 agreement, p. 30, grants 30 days
annually before three years. The 2026 salary table C3, p. 24, gives
EUR 2,170.13 monthly for level VI. One accrued month is 30/12 days;
using the existing derived 1/30 daily convention gives EUR 180.84.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


def test_termination_pays_only_certified_leave() -> None:
    """2024 Art. 125 pp. 149-150: certified leave pays 2.5/30 of EUR 2,170.13."""
    for eligible, amount, missing in (
        (None, Decimal(0), True),
        (False, Decimal(0), True),
        (True, Decimal("180.84"), False),
    ):
        result = commercio_run(
            ccnl_id="enti-ricerca-aran",
            level_code="VI",
            employment_period=EmploymentPeriod(
                date(2026, 3, 1),
                date(2026, 3, 31),
                ended_by=TerminationCause.RESIGNATION,
                leave_cashout_eligible=eligible,
            ),
        )
        paid = sum(
            (
                item.amount
                for item in result.pay_items
                if item.item_id.startswith("leave_ferie_")
            ),
            Decimal(0),
        )
        assert paid == amount
        assert (
            any(
                issue.code == "leave_cashout_eligibility_not_declared"
                for issue in result.issues
            )
            is missing
        )
