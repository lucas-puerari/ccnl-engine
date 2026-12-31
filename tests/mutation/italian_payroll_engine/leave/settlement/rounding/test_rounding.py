"""The ferie accrued round up to the step of the CCNL when the employment ends."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.settlement.rounding.rules import rounded_ferie
from italian_payroll_engine.leave.types import LeaveBucket


def _rules(step: str | None) -> LeaveRules:
    settlement_step = None if step is None else Decimal(step)
    return LeaveRules(
        default_annual_days=Decimal(22),
        ferie_accrual=FerieAccrual(settlement_step=settlement_step),
    )


_ACCOUNT = LeaveAccount((
    LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(110), Decimal(24)),
    LeaveBalance(LeaveBucket.EX_FESTIVITA, 2026, Decimal(161), Decimal(0)),
))


@pytest.mark.parametrize(
    ("step", "twelfths"),
    [("0.5", "114"), ("0.01", "110.04"), ("1", "120")],
    ids=["half-day", "hundredth", "day"],
)
def test_the_ferie_accrued_round_up(step: str, twelfths: str) -> None:
    """110 twelfths are 9.1667 days: 9.5, 9.17 or 10; the permits stay."""
    ferie, permits = rounded_ferie(_ACCOUNT, _rules(step)).balances
    assert (ferie.accrued_twelfths, ferie.taken_twelfths) == (
        Decimal(twelfths),
        Decimal(24),
    )
    assert permits == _ACCOUNT.balances[1]


@pytest.mark.parametrize(
    "rules",
    [None, _rules(None), LeaveRules(default_annual_days=Decimal(22))],
    ids=["no-rules", "no-step", "no-accrual"],
)
def test_an_account_without_a_step_stays(rules: LeaveRules | None) -> None:
    """Nothing rounds the ferie when the CCNL does not say so."""
    assert rounded_ferie(_ACCOUNT, rules) is _ACCOUNT
