"""School gross recovery after a paid hold or uncertified study leave."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"


def _march(*events: WorkEvent) -> PeriodResult:
    """Calculate March 2026 for a full-time school collaborator.

    Returns:
        The regular payroll with the stated corrections.
    """
    return commercio_run(
        *events,
        ccnl_id=_ID,
        level_code="COLLABORATORE_SCOLASTICO",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


def test_final_sanction_recovers_only_the_day_paid_in_february() -> None:
    """Art. 26(2) p. 40: EUR 1,603.39 less EUR 90 twice = EUR 1,423.39.

    One sanctioned day was paid in February. March has one new unpaid day
    at six hours times EUR 15, with no second deduction for February.
    """
    result = _march(
        ArrearsEvent(
            date(2026, 3, 10),
            Decimal(90),
            reference_period=PeriodId(2026, 2),
            recover_overpayment=True,
        ),
        AbsenceEvent(
            date(2026, 3, 11),
            Decimal(6),
            hourly_rate=Decimal(15),
            suspends_accrual=True,
            no_pay_due=True,
            reason="disciplinary_suspension",
        ),
    )
    assert result.unpaid_absence_deduction == 90
    assert gross_before_public_tfr(result, paid=True) == Decimal("1423.39")
    assert [
        line.amount
        for line in result.decisions
        if line.reason_code == "gross_pay_recovery"
    ] == [Decimal(-90)]


def test_uncertified_study_leave_recovers_known_overpayment() -> None:
    """Art. 37(5) p. 60: EUR 1,603.39 less EUR 100 = EUR 1,503.39."""
    result = _march(
        ArrearsEvent(
            date(2026, 3, 10),
            Decimal(100),
            reference_period=PeriodId(2026, 2),
            recover_overpayment=True,
        ),
    )
    assert result.unpaid_absence_deduction == 0
    assert gross_before_public_tfr(result, paid=True) == Decimal("1503.39")
    assert [
        entry.amount
        for entry in result.ledger_entries
        if entry.account == "cash_earnings"
        and entry.pay_item_kind == "contract_renewal_arrears"
    ] == [Decimal(-100)]
