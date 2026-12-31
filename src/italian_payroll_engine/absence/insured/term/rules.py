"""Put the top-up of an injury in the days a fixed-term worker has it."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.probation.rules import law_alone

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.models import (
        InjuryIntegrationBand,
        InjuryRules,
    )
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.absence.insured.term.models import FixedTermInjury
    from italian_payroll_engine.agreement.models import CCNL

__all__ = ["first_day", "fixed_term_rules", "hourly_percentages", "with_percentages"]

_MONTHS = 12
_ZERO = Decimal(0)


def first_day(
    rules: InjuryRules, clause: FixedTermInjury, hired: date, injury_on: date
) -> date:
    """Return the first day of the injury the top-up can run on.

    Args:
        rules: The injury rules, with the bands of the permanent workers or its own.
        clause: The days of a fixed-term worker.
        hired: First day of the employment.
        injury_on: Day of the injury.

    Returns:
        The day of the first band, or that of the employment that gives the
        right when later.
    """
    entitled = hired + timedelta(days=clause.from_day - 1)
    return max(rules.integration_bands[0].starts_on(injury_on), entitled)


def _year_bands(
    rules: InjuryRules, clause: FixedTermInjury, start: date, injury_on: date, used: int
) -> tuple[InjuryIntegrationBand, ...]:
    """Return the bands of the days of each year, from ``start``.

    Returns:
        The first band for the days left of the year of ``start``, again for
        those of the year after, each closed by one at ``0``, up to the day
        that ends the top-up of a permanent worker.
    """
    bands = rules.integration_bands
    until = bands[-1].starts_on(injury_on)
    if start >= until:
        return (type(bands[0])(day_from=(start - injury_on).days, rate=_ZERO),)
    new_year = date(start.year + 1, 1, 1)
    whole = timedelta(days=clause.annual_max_days)
    known = used if start.year == injury_on.year else 0
    left = timedelta(days=max(clause.annual_max_days - known, 0))
    rates = {
        start: bands[0].rate,
        min(start + left, new_year, until): _ZERO,
    }
    if new_year < until:
        rates |= {new_year: bands[0].rate, min(new_year + whole, until): _ZERO}
    return tuple(
        type(bands[0])(day_from=(day - injury_on).days, rate=rate)
        for day, rate in sorted(rates.items())
    )


def fixed_term_rules(
    rules: InjuryRules, terms: InsuredTerms, injury_on: date, used: int = 0
) -> InjuryRules:
    """Return ``rules`` with the bands of a worker employed for a term.

    Args:
        rules: The injury rules of the permanent workers.
        terms: Rules and facts of the run.
        injury_on: Day of the injury.
        used: Days of its year already topped up for earlier injuries.

    Returns:
        ``rules`` unchanged for a permanent worker, an apprentice and a clause
        without :class:`FixedTermInjury`; else the first band, from its own day
        or the one the employment gives the right on, for the days of the
        clause in each year; the law alone when the hiring day is not stated.
    """
    clause = rules.fixed_term
    if clause is None or terms.permanent or terms.apprentice:
        return rules
    if terms.period is None:
        return law_alone(rules)
    start = first_day(rules, clause, terms.period.started_on, injury_on)
    bands = _year_bands(rules, clause, start, injury_on, used)
    return rules.model_copy(update={"integration_bands": bands})


def hourly_percentages(ccnl: CCNL, day: date) -> Decimal | None:
    """Return the sum of the percentages every worker paid by the hour has.

    Returns:
        ``None`` for a CCNL that pays none by the hour on ``day``.
    """
    clause = ccnl.parameters.hourly_pay
    if clause is None:
        return None
    return sum(
        (p.rate.value_at(day) for p in clause.percentages if not p.fixed_term_years),
        Decimal(0),
    )


def with_percentages(
    rules: InjuryRules | None, pay: MonthPay, percentages: Decimal | None
) -> MonthPay:
    """Return ``pay`` with the percentages on the hours in the pay INAIL counts.

    The terzo elemento stands for the extra months, the ferie and the holidays:
    it is part of the average pay of the indemnity (art. 116 D.P.R. 1124/1965),
    as the twelfths of the extra months are for a permanent worker.

    Args:
        rules: The injury rules of the worker.
        pay: The pay of the month.
        percentages: Their sum; ``None`` for a worker without them.

    Returns:
        ``pay`` with as many months beyond the twelve as ``percentages`` of a
        year; unchanged without them or a :class:`FixedTermInjury` clause.
    """
    if rules is None or rules.fixed_term is None or percentages is None:
        return pay
    return replace(pay, extra_months=percentages * _MONTHS)
