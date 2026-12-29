"""The run that pays the banked hours left, and what it leaves alone.

Hourly quota: 1683.10 / 170 = 9.900588; two hours 19.80, one hour 9.90.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.bank.models import OvertimeBank
from italian_payroll_engine.leave.bank.services import BANKED_OVERTIME_LATE, bank_payout
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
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

_BANK, _ROL = LeaveBucket.BANCA_ORE, LeaveBucket.ROL
_OWN = OvertimeBank(
    bucket=_BANK,
    year_end=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    in_tfr=False,
)
_TWO_HOURS, _NONE = Decimal(24), Decimal(0)


def _rules(bank: OvertimeBank | None) -> LeaveRules:
    return LeaveRules(
        default_annual_days=Decimal(22),
        permits=(
            PermitRules(bucket=_ROL, annual_hours=(PermitHours(hours=Decimal(32)),)),
        ),
        banked_overtime=bank,
    )


def _terms(rules: LeaveRules | None) -> SettlementTerms:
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


def _account(*balances: LeaveBalance) -> LeaveAccount:
    return LeaveAccount(balances)


def test_december_pays_the_bank_and_nothing_else() -> None:
    """Two hours are paid, out of the TFR; the permits keep their balance."""
    account = _account(
        LeaveBalance(_ROL, 2026, _TWO_HOURS, _NONE),
        LeaveBalance(_BANK, 2026, _TWO_HOURS, _NONE),
    )
    paid = bank_payout(account, _terms(_rules(_OWN)), PeriodId(2026, 12))
    assert paid is not None
    assert [(i.item_id, i.amount) for i in paid.items] == [
        ("leave_banca_ore_run", Decimal("19.80"))
    ]
    assert (paid.inps_base, paid.irpef_base, paid.tfr_base) == (
        Decimal("19.80"),
        Decimal("19.80"),
        _NONE,
    )
    assert paid.account.balance(_BANK, 2026).settled
    assert not paid.account.balance(_ROL, 2026).settled
    assert paid.decision.rule == "ccnl/x:work_rules.leave_rules.banked_overtime"
    assert paid.decision.capability == "leave"


@pytest.mark.parametrize(
    ("month", "years"), [(12, [2025, 2026]), (11, [2025]), (1, [2025])]
)
def test_the_years_a_run_pays(month: int, years: list[int]) -> None:
    """December closes its year; any run pays the hours of the years before."""
    account = _account(
        *(LeaveBalance(_BANK, y, _TWO_HOURS, _NONE) for y in (2025, 2026, 2027))
    )
    paid = bank_payout(account, _terms(_rules(_OWN)), PeriodId(2026, month))
    assert paid is not None
    assert [b.year for b in paid.account.balances if b.settled] == years
    assert paid.issues == (BANKED_OVERTIME_LATE,)


def test_the_hours_of_the_year_give_no_notice() -> None:
    """The December of their year pays them on time."""
    account = _account(LeaveBalance(_BANK, 2026, _TWO_HOURS, _NONE))
    paid = bank_payout(account, _terms(_rules(_OWN)), PeriodId(2026, 12))
    assert paid is not None
    assert paid.issues == ()


def test_the_late_payment_is_a_notice() -> None:
    """It tells how to pay the hours in their year and does not stop the run."""
    assert BANKED_OVERTIME_LATE.code == "banked_overtime_paid_late"
    assert not BANKED_OVERTIME_LATE.blocks
    assert BANKED_OVERTIME_LATE.status is CalculationStatus.PROVISIONAL
    assert BANKED_OVERTIME_LATE.capability == "leave"
    assert "calculate that month again" in BANKED_OVERTIME_LATE.message


@pytest.mark.parametrize(
    "balance",
    [
        LeaveBalance(_BANK, 2026, _TWO_HOURS, _TWO_HOURS),
        LeaveBalance(_BANK, 2026, _TWO_HOURS, _NONE, settled=True),
        LeaveBalance(_ROL, 2026, _TWO_HOURS, _NONE),
    ],
    ids=["rested", "already-paid", "permits"],
)
def test_nothing_left_pays_nothing(balance: LeaveBalance) -> None:
    """Hours rested, already paid or of another bucket give no payment."""
    terms = _terms(_rules(_OWN))
    assert bank_payout(_account(balance), terms, PeriodId(2026, 12)) is None


@pytest.mark.parametrize(
    "rules",
    [None, _rules(None), _rules(OvertimeBank(bucket=_ROL))],
    ids=["no-rules", "no-bank", "with-the-permits"],
)
def test_a_ccnl_without_an_own_account(rules: LeaveRules | None) -> None:
    """No rules, no bank, or a bank kept with the permits: nothing here."""
    account = _account(LeaveBalance(_ROL, 2025, _TWO_HOURS, _NONE))
    assert bank_payout(account, _terms(rules), PeriodId(2026, 12)) is None


def test_hours_rested_beyond_the_bank_are_not_paid() -> None:
    """One hour rested more than banked: incomplete, and nothing is paid."""
    over = LeaveBalance(_BANK, 2025, _TWO_HOURS, Decimal(36))
    paid = bank_payout(_account(over), _terms(_rules(_OWN)), PeriodId(2026, 12))
    assert paid is not None
    assert paid.items == ()
    assert paid.decision.status is CalculationStatus.INCOMPLETE
    assert paid.decision.reason_code == "leave_taken_beyond_accrual"
    (issue,) = paid.issues
    assert (issue.code, issue.capability) == ("leave_taken_beyond_accrual", "leave")
    assert issue.message.startswith("banca_ore: 1.00 hours taken beyond the accrual")


def test_the_own_account_is_a_bucket_of_the_rules() -> None:
    """The rests taken from it have a balance; its TFR rule is its own."""
    rules = _rules(_OWN)
    assert rules.buckets == {_ROL, _BANK}
    assert rules.settlement_in_tfr(_BANK, policy=True) is False
    assert rules.settlement_in_tfr(_ROL, policy=True) is True
    assert _rules(None).buckets == {_ROL}


def test_an_unknown_account_is_not_paid() -> None:
    """Imported without the leave: the payment is incomplete."""
    account = LeaveAccount((LeaveBalance(_BANK, 2026, _TWO_HOURS, _NONE),), known=False)
    paid = bank_payout(account, _terms(_rules(_OWN)), PeriodId(2026, 12))
    assert paid is not None
    assert [i.code for i in paid.issues] == ["leave_history_unknown"]


_MAY = OvertimeBank(
    bucket=_BANK,
    year_end=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    pay_month=5,
    carry_years=1,
)


@pytest.mark.parametrize(
    ("month", "years", "late"),
    [(4, [2024], True), (5, [2024, 2025], True), (6, [2024, 2025], True)],
)
def test_the_hours_carried_into_the_next_year(
    month: int, years: list[int], late: bool
) -> None:
    """May pays the hours of the year before; those of 2026 wait for May 2027."""
    account = _account(
        *(LeaveBalance(_BANK, y, _TWO_HOURS, _NONE) for y in (2024, 2025, 2026))
    )
    paid = bank_payout(account, _terms(_rules(_MAY)), PeriodId(2026, month))
    assert paid is not None
    assert [b.year for b in paid.account.balances if b.settled] == years
    assert (paid.issues == (BANKED_OVERTIME_LATE,)) is late


@pytest.mark.parametrize(("month", "late"), [(4, None), (5, False), (6, True)])
def test_the_month_that_pays_on_time(month: int, late: bool | None) -> None:
    """Nothing before May, no notice in May, a notice after it."""
    account = _account(LeaveBalance(_BANK, 2025, _TWO_HOURS, _NONE))
    paid = bank_payout(account, _terms(_rules(_MAY)), PeriodId(2026, month))
    assert (None if paid is None else bool(paid.issues)) is late
