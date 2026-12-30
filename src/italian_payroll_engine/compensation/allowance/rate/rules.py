"""Scale the rate of an allowance quoted per hour.

An allowance quoted per hour (the indennità territoriale di settore and the
EVR of the edilizia provincial tables) carries a zero monthly placeholder
that the run replaces with the rate times the paid hours
(:func:`~italian_payroll_engine.compensation.allowance.hourly.rules.pay_hourly_allowances`):
a share of its pay is a share of its rate.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.compensation.models import Allowance

__all__ = ["apprentice_share", "scaled_rate"]


def scaled_rate(allowance: Allowance, factor: Decimal) -> Allowance:
    """Return ``allowance`` with its hourly rate times ``factor``.

    Returns:
        ``allowance`` itself when not quoted per hour; otherwise a copy
        whose every valued period of the hourly rate is multiplied by
        ``factor``, unrounded (the run rounds the rate times the hours
        once), a gap period kept as it is.
    """
    if allowance.hourly is None:
        return allowance
    rate = TimeSeries(
        periods=tuple(
            p if p.value is None else p.model_copy(update={"value": p.value * factor})
            for p in allowance.hourly.periods
        )
    )
    return allowance.model_copy(update={"hourly": rate})


def apprentice_share(
    allowance: Allowance, value: Decimal, percentage: Decimal
) -> tuple[Allowance, Decimal]:
    """Return ``allowance`` and its monthly ``value`` for an apprentice.

    A percentage apprenticeship reduces an allowance whose
    ``apprenticeship_pct_relevant`` is ``True``: its monthly value and, when
    quoted per hour, its rate (CCNL Edilizia art. 92: the percentages of the
    retribuzione including the indennità territoriale di settore and the
    EVR, quoted per hour in the provincial tables).

    Returns:
        ``allowance`` and ``value`` unchanged when the percentage does not
        reduce it; otherwise :func:`scaled_rate` of the allowance and
        ``value`` times ``percentage``, rounded to the cent.
    """
    if not allowance.apprenticeship_pct_relevant:
        return allowance, value
    return scaled_rate(allowance, percentage), money(value * percentage)
