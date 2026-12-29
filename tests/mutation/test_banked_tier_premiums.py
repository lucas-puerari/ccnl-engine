"""Unused banked hours retain their own tiers; other banks are unchanged."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.bank.services import accrue_banked, bank_premiums
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate

_BANK = LeaveBucket.BANCA_ORE


def test_twenty_five_percent_is_not_promoted_to_twenty_eight() -> None:
    """The first tier is still 25%, and rest consumes it before the 28% tier."""
    work = load_ccnl("vigilanza-privata-assiv").work_rules
    assert work is not None
    assert work.leave_rules is not None
    bank = work.leave_rules.banked_overtime
    assert bank is not None
    opening = LeaveAccount()
    first = opening.credited(
        _BANK, 2026, Decimal(12), exact=True, premium=Decimal("0.25")
    )
    both = first.credited(_BANK, 2026, Decimal(12), exact=True, premium=Decimal("0.28"))
    assert both.balance(_BANK, 2026).premium_twelfths == Decimal("6.36")
    assert bank_premiums(both, bank) == {_BANK: Decimal("0.315")}
    rested = both.taken(_BANK, 2026, Decimal(1))
    assert rested.balance(_BANK, 2026).premium_twelfths == Decimal("3.36")
    assert bank_premiums(rested, bank) == {_BANK: Decimal("0.33")}
    assert bank_premiums(rested.taken(_BANK, 2026, Decimal(1)), bank) == {}
    unknown = LeaveAccount((LeaveBalance(_BANK, 2026, Decimal(12), Decimal(0)),))
    with pytest.raises(InvalidInputError, match="need their overtime tier"):
        bank_premiums(unknown, bank)
    unsuitable = OvertimeEvent(
        date(2026, 6, 10),
        Decimal(1),
        kind=OvertimeKind.SUPPLEMENTARY,
        banked=True,
    )
    with pytest.raises(InvalidInputError, match="no overtime tier"):
        accrue_banked(LeaveAccount(), work.leave_rules, (unsuitable,))


def test_bank_without_tier_rules_keeps_old_pay() -> None:
    """The old bank shares of other agreements still use their own rates."""
    agreement = load_ccnl("autoscuole-unasca")
    assert agreement.work_rules is not None
    assert agreement.work_rules.leave_rules is not None
    bank = agreement.work_rules.leave_rules.banked_overtime
    assert bank is not None
    assert bank_premiums(LeaveAccount(), bank) == {}
    event = OvertimeEvent(date(2026, 6, 10), Decimal(1), banked=True)
    bands = CCNLOvertimeBands.of(agreement, 2026, "4")
    assert resolve_overtime_rate(event, bands).multiplier == Decimal("1.15")
    assert bank.kind_premiums.get(OvertimeKind.WEEKDAY) is None
