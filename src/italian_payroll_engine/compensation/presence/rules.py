"""Pay daily presence allowances from counted, qualifying days."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.compensation.models import CCNLParameters
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod


def rates_of(
    parameters: CCNLParameters, period: EmploymentPeriod | None
) -> tuple[DailyPresenceAllowance, ...]:
    """Return the daily rates of the CCNL open to a worker by the hire date.

    Returns:
        Those without a cohort of hires, and those of the cohort of ``period``.
    """
    hired_on = None if period is None else period.started_on
    return tuple(r for r in parameters.daily_presence_allowances if r.open_to(hired_on))


def add_daily_presence(
    chain: MonthlyPayChain,
    rules: tuple[DailyPresenceAllowance, ...],
    as_of: date,
    roles: frozenset[str],
    work_days: int | None,
    site_days: int | None,
    ferie_days: Decimal = Decimal(0),
    *,
    eligible_days: int | None = None,
    tabellare: Decimal = Decimal(0),
    week_days: int | None = None,
    duty_days: tuple[tuple[Decimal, Decimal], ...] | None = None,
    level: str | None = None,
    qualifying_days: Mapping[str, Decimal] | None = None,
    day_fraction: Decimal = Decimal(1),
) -> MonthlyPayChain:
    """Add actual daily earnings to an already-prorated regular pay chain.

    A missing count leaves only the applicable daily earning out; the
    missing-fact issue is reported independently by the employment facts.
    A rule paid on the ferie from a date on or before ``as_of`` adds the
    ``ferie_days`` taken in the month to its days.  A rule paid as a share
    of the daily tabellare reads ``tabellare``, the full-time monthly
    tabellare of the level, and the full-time ``week_days``; its day is
    rounded to the cent before the days multiply it.

    Returns:
        The chain with each payable daily earning added once.

    Raises:
        InvalidInputError: When incompatible daily-rate brackets both apply.
    """
    earnings = []
    groups: set[str] = set()
    for rule in rules:
        if not _eligible(rule, roles, as_of, level):
            continue
        group = rule.exclusive_group
        if group is not None:
            if group in groups:
                msg = f"incompatible daily presence roles in {group}"
                raise InvalidInputError(msg, feature="presence_allowances")
            groups.add(group)
        days = {"work": work_days, "site": site_days, "eligible": eligible_days}
        paid = _paid_fraction(
            rule,
            as_of,
            days.get(rule.day_kind),
            ferie_days,
            duty_days,
            qualifying_days,
        )
        if paid is None:
            continue
        allowance = Allowance(
            code=rule.code,
            description=rule.description,
            monthly=rule.rate,
            months_per_year=12,
            tfr_relevant=rule.tfr_relevant,
            apprenticeship_pct_relevant=False,
            part_time_proportionable=False,
            provenance=rule.provenance,
        )
        day = rule.daily_amount(as_of, tabellare, week_days)
        if rule.tabellare_divisors:
            day = money(day)
        earnings.append((allowance, money(day * paid * day_fraction)))
    return replace(chain, allowances=(*chain.allowances, *earnings))


def _eligible(
    rule: DailyPresenceAllowance, roles: frozenset[str], day: date, level: str | None
) -> bool:
    """Check role, validity and eligible grade for a daily earning.

    Returns:
        Whether the allowance can be paid to this worker on this day.
    """
    return (
        rule.applies(roles)
        and rule.rate.applies_on(day)
        and (rule.eligible_levels is None or level in rule.eligible_levels)
    )


def _paid_fraction(
    rule: DailyPresenceAllowance,
    day: date,
    days: int | None,
    ferie_days: Decimal,
    duty_days: tuple[tuple[Decimal, Decimal], ...] | None,
    qualifying_days: Mapping[str, Decimal] | None = None,
) -> Decimal | None:
    """Choose ordinary attendance or the employer-certified desk-day shares.

    Returns:
        Qualifying days or their fractions, or ``None`` for unknown facts.
    """
    if rule.duty_floor is not None:
        return _duty_share(rule, duty_days)
    if rule.day_kind == "declared":
        return (qualifying_days or {}).get(rule.code)
    return _paid_days(rule, day, days, ferie_days)


def _duty_share(
    rule: DailyPresenceAllowance,
    days: tuple[tuple[Decimal, Decimal], ...] | None,
) -> Decimal | None:
    """Sum the floored fraction of each employer-certified cash-desk day.

    Returns:
        The aggregate share, or ``None`` if the employer has not stated days.
    """
    if days is None or rule.duty_floor is None:
        return None
    increase = rule.duty_increase
    return sum(
        (
            max(hours / duration, rule.duty_floor)
            * (1 if increase is None else increase.factor(hours))
            for hours, duration in days
            if hours > 0
        ),
        Decimal(0),
    )


def _paid_days(
    rule: DailyPresenceAllowance,
    as_of: date,
    days: int | None,
    ferie_days: Decimal,
) -> Decimal | None:
    """Return the days ``rule`` pays in the month.

    Returns:
        The counted days of its kind, plus the ferie when the rule pays
        them on ``as_of``; ``None`` when neither is known to be due.
    """
    ferie = (
        ferie_days if rule.ferie_from is not None and rule.ferie_from <= as_of else None
    )
    if days is None and not ferie:
        return None
    return Decimal(days or 0) + (ferie or Decimal(0))


def ferie_day_rate(
    rules: tuple[DailyPresenceAllowance, ...], as_of: date, roles: frozenset[str]
) -> Decimal:
    """Return what the daily allowances add to a day of ferie on ``as_of``.

    Assaeroporti G24 c. 4: the allowance "concorre alla determinazione della
    retribuzione dei giorni di ferie" from 1 July 2025, so a day of ferie
    paid at the end of the employment takes it too.

    Returns:
        The sum of the rates the worker's roles select that are paid on
        the ferie on ``as_of``; zero for none.
    """
    return sum(
        (
            rule.rate.value_at(as_of)
            for rule in rules
            if rule.ferie_from is not None
            and rule.ferie_from <= as_of
            and rule.applies(roles)
            and rule.rate.applies_on(as_of)
        ),
        Decimal(0),
    )
