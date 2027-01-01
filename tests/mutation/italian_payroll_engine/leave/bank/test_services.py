"""Banked overtime hours accrue to the PAR account of their year.

Unionmeccanica-Confapi art. 29 (p. 102): the banked rests are used and paid
like the PAR of art. 22.  Two banked hours on 10 March 2026 add 24 twelfths
(2 hours) to the rol balance of 2026; three on 2 January 2027 add 3 hours to
2027; hours not banked, and the events of another kind, add nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.bank.services import accrue_banked, bank_premiums
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.leave.bank.models import OvertimeBank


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


def _bank(**updates: object) -> OvertimeBank:
    """Return the own bank of the rules, with the given fields replaced.

    Returns:
        The bank of the CCNL, changed.
    """
    bank = _rules().banked_overtime
    assert bank is not None
    return bank.model_copy(update=updates)


def _with_bank(**updates: object) -> LeaveRules:
    """Return the rules of the CCNL with its bank changed.

    Returns:
        The rules, with the bank of :func:`_bank`.
    """
    return _rules().model_copy(update={"banked_overtime": _bank(**updates)})


def _leave_year_from_april(rules: LeaveRules) -> LeaveRules:
    """Return the rules with a leave year that starts on 1 April.

    Returns:
        The rules, whose ferie year of April 2026 is the one ending in 2027.
    """
    accrual = rules.ferie_accrual
    assert accrual is not None
    return rules.model_copy(
        update={"ferie_accrual": accrual.model_copy(update={"first_month": 4})}
    )


def test_an_april_hour_counts_in_the_leave_year_it_ends_in() -> None:
    """With a leave year from 1 April, 10 April 2026 is in the year 2027.

    A March hour stays in 2026.  Both are banked, two hours each.
    """
    rules = _leave_year_from_april(_rules())
    events = (
        OvertimeEvent(date(2026, 4, 10), Decimal(2), banked=True),
        OvertimeEvent(date(2026, 3, 10), Decimal(2), banked=True),
    )

    account = accrue_banked(LeaveAccount(), rules, events)

    assert _accrued(account, 2027) == Decimal(2)
    assert _accrued(account, 2026) == Decimal(2)


def test_a_bank_with_a_payout_counts_the_calendar_year() -> None:
    """A bank paid after months of age keeps the calendar year of the hour.

    10 April 2026 stays in 2026 although the leave year starts on 1 April.
    """
    rules = _leave_year_from_april(_rules()).model_copy(
        update={
            "banked_overtime": _bank(
                payout_after_months=12, bucket=LeaveBucket.BANCA_ORE
            )
        }
    )

    account = accrue_banked(
        LeaveAccount(),
        rules,
        (OvertimeEvent(date(2026, 4, 10), Decimal(2), banked=True),),
    )

    assert account.balance(LeaveBucket.BANCA_ORE, 2026, 4).accrued == Decimal(2)
    assert account.balance(LeaveBucket.BANCA_ORE, 2027, 4).accrued == Decimal(0)


def test_a_tier_premium_is_kept_on_the_hours_credited() -> None:
    """Two weekday hours at a premium of 0.25: 24 twelfths, 6 twelfths of premium."""
    rules = _with_bank(kind_premiums={OvertimeKind.WEEKDAY: Decimal("0.25")})

    account = accrue_banked(
        LeaveAccount(),
        rules,
        (OvertimeEvent(date(2026, 3, 10), Decimal(2), banked=True),),
    )

    balance = account.balance(LeaveBucket.ROL, 2026)
    assert balance.premium_twelfths == Decimal(6)


def test_the_annual_limit_counts_only_the_bank_bucket() -> None:
    """Nine hours of holidays in 2026 do not use up a bank of ten hours a year.

    Two more banked hours are within the limit: 2 hours on the bank bucket.
    """
    rules = _with_bank(max_hours_per_year=Decimal(10))
    holidays = LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(108), Decimal(0))
    account = LeaveAccount().with_balances(holidays)

    result = accrue_banked(
        account,
        rules,
        (OvertimeEvent(date(2026, 3, 10), Decimal(2), banked=True),),
    )

    assert _accrued(result, 2026) == Decimal(2)


def test_an_empty_year_adds_no_tier_to_the_premium() -> None:
    """Only the hours still owed of the bank carry a premium: 24 twelfths at 0.25.

    A 2025 balance with no hour left has no tier, and does not need one.
    """
    rules = _with_bank(kind_premiums={OvertimeKind.WEEKDAY: Decimal("0.25")})
    bank = rules.banked_overtime
    assert bank is not None
    account = LeaveAccount().credited(
        LeaveBucket.ROL, 2026, Decimal(24), exact=True, premium=Decimal("0.25")
    )
    account = account.with_balances(
        LeaveBalance(LeaveBucket.ROL, 2025, Decimal(0), Decimal(0))
    )

    premiums = bank_premiums(account, bank)

    assert premiums == {LeaveBucket.ROL: Decimal("0.25") + bank.unused_extra}
