"""Signed ABI arts. 46(7), 47(3), 64(7),(9), pp. 119, 120, 168-169.

An employer-authorised paid absence preserves the 3A1 March 2026 salary of
EUR 2,742.34. An unpaid day would instead deduct 13 x 2,742.34 / 360 =
EUR 99.03. Eligibility is determined by the firm, not inferred from hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    "reason",
    [
        "precautionary_suspension",
        "job_related_criminal_detention",
        "family_hospital",
        "certified_learning_disorder",
    ],
)
def test_approved_paid_absence_retains_the_whole_month(reason: str) -> None:
    """The signed paid protections preserve EUR 2,742.34, not EUR 2,643.31.

    Art. 46(7) requires active service and full pay, art. 47(3) pay for
    qualifying job-related detention, art. 64(7) hospital permits, and
    art. 64(9) approved certified school-year learning-disorder permits.
    The caller identifies the approved reason; duration caps are not tested.
    """
    day = date(2026, 3, 12)
    unpaid = AbsenceEvent(
        day,
        Decimal("7.4"),
        end_date=day,
        working_days=1,
        no_pay_due=True,
        suspends_accrual=False,
        reason=reason,
    )
    month = PayrollRun.regular(2026, 3)
    # AbsenceEvent is explicitly UNPAID. Approved paid time keeps the salary
    # and must not be sent as an unpaid-absence event.
    with_pay = _run("3A1", month)
    without_pay = _run("3A1", month, unpaid)
    assert with_pay.unpaid_absence_deduction == 0
    assert without_pay.unpaid_absence_deduction == Decimal("99.03")
    assert with_pay.period_gross == Decimal("2742.34")
