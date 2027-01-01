"""A programme of flexibility whose first month the employer did not state."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.flexibility.services import flexibility_payout
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.leave.settlement.models import SettlementTerms


def test_no_permit_is_paid_without_the_programme_month() -> None:
    """Studi: the programme year is not the calendar year, so nothing is due."""
    work = present(load_ccnl("studi-professionali-confprofessioni").work_rules)
    flex = present(present(work.leave_rules).flexibility)
    account = LeaveAccount((
        LeaveBalance(LeaveBucket.FLESSIBILITA, 2026, Decimal(18), Decimal(0)),
    ))
    terms = cast("SettlementTerms", SimpleNamespace())

    assert flexibility_payout(account, flex, terms, None, (2027, 6)) is None
