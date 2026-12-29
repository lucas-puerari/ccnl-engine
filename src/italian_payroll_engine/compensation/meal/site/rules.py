"""The exempt part of the indennità sostitutiva di mensa of a site worker.

TUIR art. 51 c. 2 lett. c): the indennità sostitutive delle somministrazioni
di vitto paid to the workers of a building site ("addetti ai cantieri
edili") are not income up to 5.29 EUR a day, for IRPEF and, the base of the
contributions following the TUIR (art. 12 L. 153/1969), for INPS.  The CCNL
names the allowances that are such an indennità
(``parameters.site_meal_codes``, the provincial mensa of the edilizia
tables); the run takes out of both bases the paid amount up to the daily cap
times the days of presence at the site, ``PeriodFacts.site_presence_days``,
or for an operaio ``PeriodFacts.presence_days`` when the site days are not
stated.  The cap is read on the month as a whole: exact when every day pays
the same amount, as the daily and hourly tables do on full days.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["SITE_DAYS_UNKNOWN", "site_meal_exempt", "site_meal_issue"]

#: Issue of a site meal allowance paid on days the run does not count.
SITE_DAYS_UNKNOWN = "site_meal_days_unknown"
_ZERO = Decimal(0)


def _paid(ctx: RunContext) -> Decimal:
    codes = ctx.contract.ccnl.parameters.site_meal_codes
    return sum(
        (
            amount
            for allowance, amount in ctx.chain.allowances
            if allowance.code in codes
        ),
        _ZERO,
    )


def _days(ctx: RunContext) -> int | None:
    request = ctx.request
    if request.site_presence_days is not None:
        return request.site_presence_days
    if ctx.worker_category is WorkerCategory.OPERAIO:
        return request.presence_days
    return None


def site_meal_exempt(ctx: RunContext) -> Decimal:
    """Return the part of the site meal allowances outside the bases.

    Returns:
        The paid amount up to the daily cap times the days at the site;
        zero without such an allowance, without the cap of the year or
        without the days.
    """
    rules = ctx.var_pay_rules.site_meal
    paid = _paid(ctx)
    days = _days(ctx)
    if rules is None or not paid or days is None:
        return _ZERO
    return min(paid, money(rules.daily_cap * days))


def site_meal_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a site meal allowance whose days are not known.

    Returns:
        A provisional, non-blocking issue naming ``site_presence_days`` when
        the run pays a site meal allowance and counts no day at the site:
        the allowance is then taxed in full.
    """
    if not _paid(ctx) or _days(ctx) is not None:
        return None
    return CalculationIssue(
        code=SITE_DAYS_UNKNOWN,
        capability="territorial_supplement",
        message=(
            "the indennità sostitutiva di mensa of a site worker is exempt up "
            "to the daily cap of TUIR art. 51 c. 2 lett. c) on the days at "
            "the site, which are not stated: it is taxed in full; state "
            "PeriodFacts.site_presence_days"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.FACT,
        fact="site_presence_days",
        blocks=False,
    )
