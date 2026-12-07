"""The ferie of a year of hire or termination rounded up to the half day.

Logistica Confetra art. 24 c. 3: "Per il personale entrato in servizio o
cessatone in corso d'anno, il conteggio per dodicesimi sarà fatto con
arrotondamento alla mezza giornata superiore."  A full year accrues whole
days, so only a year served in part moves; the run that closes the
employment rounds every ferie balance it pays.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import ROUND_CEILING, Decimal
from typing import TYPE_CHECKING

from ccnl_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from ccnl_engine.leave.balance.models import LeaveAccount
    from ccnl_engine.leave.models import LeaveRules

__all__ = ["rounded_ferie"]

#: Twelfths of half a day.
_HALF_DAY = Decimal(6)


def rounded_ferie(account: LeaveAccount, rules: LeaveRules | None) -> LeaveAccount:
    """Return ``account`` with the ferie accrued rounded up to the half day.

    Returns:
        The account with every unsettled ferie balance rounded up when the
        CCNL rounds them, else ``account`` unchanged.
    """
    accrual = None if rules is None else rules.ferie_accrual
    if accrual is None or not accrual.half_day_rounding:
        return account
    rounded = (
        replace(
            b,
            accrued_twelfths=(b.accrued_twelfths / _HALF_DAY).to_integral_value(
                rounding=ROUND_CEILING
            )
            * _HALF_DAY,
        )
        for b in account.unsettled()
        if b.bucket is LeaveBucket.FERIE
    )
    return account.with_balances(*rounded)
