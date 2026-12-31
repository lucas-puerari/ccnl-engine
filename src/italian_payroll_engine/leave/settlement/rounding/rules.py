"""The ferie of a year of hire or termination rounded up at the settlement.

Logistica Confetra art. 24 c. 3: "Per il personale entrato in servizio o
cessatone in corso d'anno, il conteggio per dodicesimi sarà fatto con
arrotondamento alla mezza giornata superiore."  Autoscuole art. 22 c. 5
rounds the ferie paid at the end "al secondo decimale superiore".  A full
year accrues whole days, so only a year served in part moves; the run that
closes the employment rounds every ferie balance it pays.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import ROUND_CEILING, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.leave.balance.models import LeaveAccount
    from italian_payroll_engine.leave.models import LeaveRules

__all__ = ["rounded_ferie"]

#: Twelfths of a day.
_DAY = Decimal(12)


def rounded_ferie(account: LeaveAccount, rules: LeaveRules | None) -> LeaveAccount:
    """Return ``account`` with the ferie accrued rounded up to the CCNL step.

    Returns:
        The account with every unsettled ferie balance rounded up when the
        CCNL rounds them, else ``account`` unchanged.
    """
    accrual = None if rules is None else rules.ferie_accrual
    if accrual is None or accrual.settlement_step is None:
        return account
    step = accrual.settlement_step * _DAY
    rounded = (
        replace(
            b,
            accrued_twelfths=(b.accrued_twelfths / step).to_integral_value(
                rounding=ROUND_CEILING
            )
            * step,
        )
        for b in account.unsettled()
        if b.bucket is LeaveBucket.FERIE
    )
    return account.with_balances(*rounded)
