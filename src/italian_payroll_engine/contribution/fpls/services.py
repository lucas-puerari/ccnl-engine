"""Sickness and maternity ceiling of an FPLS fixed term.

INPS circ. 6/2026 par. 10.4: the sickness and maternity contributions of a
fixed-term FPLS worker fall on the daily pay up to a ceiling (120 euro in
2026); the employer pays them at the whole rate and recovers the excess in
the UniEmens flow (codes R808 and R809).  Maintainer decision of
2026-12-06: the run charges the net, the ceiling times the FPLS days of the
run, with no line of its own.
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.contribution.results import ContributionBreakdown
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["fpls_days", "with_minor_ceiling"]

_ZERO = Decimal(0)
#: Component of the breakdown the employer share of the run is settled in.
_EMPLOYER_COMPONENT = "non_ivs_employer"


def fpls_days(ctx: RunContext) -> Decimal | None:
    """Return the FPLS days of a fixed-term run under the ceiling.

    The days of a month (``days_per_month``, 26) times the share of its
    calendar days the employment covers, for any run kind: an extra month
    paid apart takes the days of its month of payment.

    Returns:
        The days, ``None`` when the sector carries no ceiling or the
        contract is not fixed-term.
    """
    inps = ctx.contract.year_rules.inps
    fpls = None if inps is None else inps.fpls
    if (
        fpls is None
        or fpls.fixed_term_minor_ceiling is None
        or not isinstance(ctx.request.contract_type, FixedTerm)
    ):
        return None
    year, month = ctx.request.period_id.year, ctx.request.period_id.month
    length = calendar.monthrange(year, month)[1]
    first, last = date(year, month, 1), date(year, month, length)
    period = ctx.request.employment_period
    if period is not None:
        first = max(first, period.started_on)
        last = last if period.ended_on is None else min(last, period.ended_on)
    employed = max(0, (last - first).days + 1)
    return Decimal(fpls.days_per_month) * employed / length


def with_minor_ceiling(
    inp: _AmountsInput, breakdown: ContributionBreakdown, base: Decimal
) -> ContributionBreakdown:
    """Return ``breakdown`` net of the sickness and maternity above the ceiling.

    The excess of ``base`` over the ceiling times :attr:`_AmountsInput.fpls_days`
    is recovered at the sickness and at the maternity rate, each to cents
    like its UniEmens credit, from the employer share.

    Returns:
        ``breakdown`` without days, a ceiling or an excess; else the copy
        whose employer total and non-IVS employer component are net.
    """
    inps = inp.rules.inps
    fpls = None if inps is None else inps.fpls
    ceiling = None if fpls is None else fpls.fixed_term_minor_ceiling
    if inp.fpls_days is None or ceiling is None:
        return breakdown
    excess = base - ceiling.daily * inp.fpls_days
    if excess <= _ZERO:
        return breakdown
    credit = money(excess * ceiling.sickness_rate) + money(
        excess * ceiling.maternity_rate
    )
    components = tuple(
        replace(c, amount=c.amount - credit) if c.name == _EMPLOYER_COMPONENT else c
        for c in breakdown.components
    )
    return replace(
        breakdown, employer=breakdown.employer - credit, components=components
    )
