"""Put the top-up of an injury in the days a fixed-term worker has it."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.probation.rules import law_alone

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.injury_models import InjuryRules
    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.absence.insured.services import InsuredTerms
    from ccnl_engine.agreement.models import CCNL

__all__ = ["fixed_term_rules", "hourly_percentages", "with_percentages"]

_MONTHS = 12


def fixed_term_rules(
    rules: InjuryRules, terms: InsuredTerms, injury_on: date
) -> InjuryRules:
    """Return ``rules`` with the bands of a worker employed for a term.

    The limit of the year is held on each injury: the days topped up in an
    earlier one of the same year are not known to the run.

    Returns:
        ``rules`` unchanged for a permanent worker, an apprentice and a clause
        without :class:`FixedTermInjury`; else the first band, from its own day
        or the one the employment gives the right on, for the days of the
        clause; the law alone when the hiring day is not stated.
    """
    clause = rules.fixed_term
    if clause is None or terms.permanent or terms.apprentice:
        return rules
    if terms.period is None:
        return law_alone(rules)
    entitled = terms.period.started_on + timedelta(days=clause.from_day - 1)
    first = rules.integration_bands[0]
    start = max(first.starts_on(injury_on), entitled)
    day = (start - injury_on).days
    bands = (
        first.model_copy(update={"day_from": day, "month_from": None}),
        type(first)(day_from=day + clause.annual_max_days, rate=Decimal(0)),
    )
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
