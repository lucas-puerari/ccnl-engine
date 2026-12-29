"""Banked overtime hours accrue to the PAR account of their year.

Unionmeccanica-Confapi art. 29 (p. 102): the banked rests are used and paid
like the PAR of art. 22.  Two banked hours on 10 March 2026 add 24 twelfths
(2 hours) to the rol balance of 2026; three on 2 January 2027 add 3 hours to
2027; hours not banked, and the events of another kind, add nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.services import accrue_banked
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.types import LeaveBucket


def _rules() -> LeaveRules:
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    return work.leave_rules


def _accrued(account: LeaveAccount, year: int) -> Decimal:
    return account.balance(LeaveBucket.ROL, year).accrued


def test_the_banked_hours_accrue_in_their_year() -> None:
    """2 hours to 2026, 3 to 2027; the unbanked hour and other events none."""
    events = (
        OvertimeEvent(date(2026, 3, 10), Decimal(2), banked=True),
        OvertimeEvent(date(2026, 3, 11), Decimal(1)),
        OvertimeEvent(date(2027, 1, 2), Decimal(3), banked=True),
        "not an event",
    )
    account = accrue_banked(LeaveAccount(), _rules(), events)
    assert _accrued(account, 2026) == Decimal(2)
    assert _accrued(account, 2027) == Decimal(3)
    assert account.balance(LeaveBucket.ROL, 2026).exact


def test_the_premium_turned_into_rest() -> None:
    """Two weekday hours at 1.3125 and one night hour, whose kind is not listed."""
    rules = _rules()
    assert rules.banked_overtime is not None
    bank = rules.banked_overtime.model_copy(
        update={"hours_credited": {OvertimeKind.WEEKDAY: Decimal("1.3125")}}
    )
    account = accrue_banked(
        LeaveAccount(),
        rules.model_copy(update={"banked_overtime": bank}),
        (
            OvertimeEvent(date(2026, 3, 10), Decimal(2), banked=True),
            OvertimeEvent(
                date(2026, 3, 11), Decimal(1), kind=OvertimeKind.NIGHT, banked=True
            ),
        ),
    )

    assert _accrued(account, 2026) == Decimal("3.625")


def test_no_bucket_keeps_the_account() -> None:
    """A CCNL that names no bucket leaves the banked hours out."""
    rules = _rules().model_copy(update={"banked_overtime": None})
    account = accrue_banked(
        LeaveAccount(),
        rules,
        (OvertimeEvent(date(2026, 3, 10), Decimal(2), banked=True),),
    )
    assert account == LeaveAccount()


def test_the_bucket_must_have_permits() -> None:
    """Banked hours on a bucket the CCNL grants no permits of are rejected."""
    data = _rules().model_dump()
    data["banked_overtime"] = {"bucket": "ex_festivita"}
    with pytest.raises(ValidationError, match="banked_overtime has no permits"):
        LeaveRules.model_validate(data)
