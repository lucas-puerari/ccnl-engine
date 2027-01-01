"""The tier of a banked hour: what it credits and what it is paid with.

Hourly quota: 1683.10 / 170 = 9.900588; two hours with the 30% of the tier and
the 5% for hours left unrested: 19.801176 x 1.35 = 26.73.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.bank.models import OvertimeBank
from italian_payroll_engine.leave.bank.services import accrue_banked, bank_payout
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.settlement.models import SettlementTerms
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.types import OvertimeKind

_BANK = LeaveBucket.BANCA_ORE
_CLAUSE = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_PRICED = OvertimeBank(
    bucket=_BANK,
    year_end=_CLAUSE,
    kind_premiums={OvertimeKind.WEEKDAY: Decimal("0.30")},
    unused_extra=Decimal("0.05"),
)
_TWO_HOURS = LeaveBalance(
    _BANK, 2026, Decimal(24), Decimal(0), premium_twelfths=Decimal("7.2")
)


def _rules(bank: OvertimeBank) -> LeaveRules:
    return LeaveRules(default_annual_days=Decimal(22), banked_overtime=bank)


def _terms(rules: LeaveRules) -> SettlementTerms:
    return SettlementTerms(
        leave=LeaveTerms(rules, "ccnl/x", "1"),
        monthly_pay=Decimal("1683.10"),
        hourly_divisor=Decimal(170),
        part_time_ratio=None,
        competence_period=CompetencePeriod(year=2026, month=12),
        payment_date=date(2026, 12, 27),
        tag="run",
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=date(2026, 12, 1)),
    )


def _credited(bank: OvertimeBank) -> LeaveBalance:
    """Bank one hour of weekday overtime paid at 125%.

    Returns:
        The balance of the bank.
    """
    event = OvertimeEvent(
        date(2026, 3, 10),
        Decimal(1),
        kind=OvertimeKind.WEEKDAY,
        banked=True,
        multiplier=Decimal("1.25"),
        hourly_rate=Decimal(10),
    )
    account = accrue_banked(LeaveAccount(), _rules(bank), (event,), CCNLOvertimeBands())
    return account.balance(_BANK, 2026)


@pytest.mark.parametrize("after", [None, 9], ids=["on-the-deadline", "rolling"])
def test_the_hours_left_are_paid_with_the_premium_of_their_tier(
    after: int | None,
) -> None:
    """December pays the two weekday hours with 30% and 5%."""
    bank = _PRICED.model_copy(update={"payout_after_months": after})
    balance = _TWO_HOURS
    if after is not None:
        balance = LeaveBalance(
            _BANK,
            2026,
            Decimal(24),
            Decimal(0),
            premium_twelfths=Decimal("7.2"),
            accrual_month=3,
        )
    paid = bank_payout(
        LeaveAccount((balance,)), _terms(_rules(bank)), PeriodId(2026, 12)
    )

    assert paid is not None
    assert [i.amount for i in paid.items] == [Decimal("26.73")]


def test_hours_without_their_tier_name_the_opening_field() -> None:
    """An imported balance has to state the premium of its hours."""
    account = LeaveAccount((LeaveBalance(_BANK, 2026, Decimal(24), Decimal(0)),))
    with pytest.raises(InvalidInputError) as caught:
        bank_payout(account, _terms(_rules(_PRICED)), PeriodId(2026, 12))
    assert caught.value.field == "LeaveBalance.premium_twelfths"
    assert caught.value.feature == "leave"


def test_hours_over_the_annual_limit_name_the_overtime_hours() -> None:
    """A second hour on a bank of one hour a year."""
    bank = OvertimeBank(bucket=_BANK, year_end=_CLAUSE, max_hours_per_year=Decimal(1))
    event = OvertimeEvent(date(2026, 3, 10), Decimal(2), banked=True)
    with pytest.raises(InvalidInputError) as caught:
        accrue_banked(LeaveAccount(), _rules(bank), (event,))
    assert caught.value.field == "OvertimeEvent.hours"
    assert caught.value.feature == "leave"


def test_a_tier_bonus_credits_the_paid_tier_and_the_bonus() -> None:
    """One hour at 125% and a bonus of 4% is 1.3 hours, 15.6 twelfths."""
    bank = OvertimeBank(bucket=_BANK, year_end=_CLAUSE, tier_bonus=Decimal("0.04"))
    assert _credited(bank).accrued_twelfths == Decimal("15.6")


def test_an_overtime_cashout_bank_keeps_the_premium_paid() -> None:
    """The 25% of the hour, twelve times: 3."""
    bank = OvertimeBank(bucket=_BANK, year_end=_CLAUSE, cashout_overtime=True)
    assert _credited(bank).premium_twelfths == Decimal(3)


def test_a_bank_without_priced_hours_keeps_no_premium() -> None:
    """One hour is one hour, with nothing to pay on top."""
    balance = _credited(OvertimeBank(bucket=_BANK, year_end=_CLAUSE))
    assert balance.accrued_twelfths == Decimal(12)
    assert balance.premium_twelfths is None
