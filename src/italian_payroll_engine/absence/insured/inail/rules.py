"""Which bands of an injury top-up the INAIL indemnity covers by itself."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.inail.earnings.rules import counted_daily

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InjuryRates, InjuryRules
    from italian_payroll_engine.absence.insured.rules import MonthPay

__all__ = ["netted_apart"]

_ZERO = Decimal(0)
_WHOLE = Decimal(1)
#: Days of the week INAIL pays: every day "fino a quando dura l'inabilità" (art. 68).
_WEEK = Decimal(7)


def netted_apart(
    rules: InjuryRules,
    rates: InjuryRates,
    pay: MonthPay,
    injury_on: date,
    last: date,
) -> tuple[InjuryRules, ...]:
    """Return the bands of ``rules`` whose top-ups are netted apart.

    A share of the pay that INAIL alone covers (:func:`_covered`) has no
    top-up.  No CCNL text settles whether the difference is by band or by
    month: by the general criterion, what INAIL pays above it is not set
    against the top-up of the full-pay days of the same month.  The month as a
    whole would give less.

    Returns:
        ``rules`` alone, or the bands INAIL does not cover and those it
        covers, each with the other ones at ``0``.
    """
    bands = rules.integration_bands
    if not bands or not rules.inail_indemnity:
        return (rules,)
    covered = _covered(rules, rates, pay, injury_on, last)
    if not any(covered):
        return (rules,)
    return tuple(
        rules.model_copy(
            update={
                "integration_bands": tuple(
                    band if held is inside else band.model_copy(update={"rate": _ZERO})
                    for band, inside in zip(bands, covered, strict=True)
                )
            }
        )
        for held in (False, True)
    )


def _covered(
    rules: InjuryRules,
    rates: InjuryRates,
    pay: MonthPay,
    injury_on: date,
    last: date,
) -> tuple[bool, ...]:
    """Return whether INAIL alone covers the share of each band.

    INAIL pays a sixth of the weekly earnings (art. 116 c. 2 D.P.R. 1124/1965)
    on each of the seven days of the week, Sundays included: at 75% it covers
    87.5% of the week, more with the twelfths of the extra months it counts
    (:func:`counted_daily`) and on a net basis, since the worker pays no INPS
    contribution on it.  Its rate is the one of the last day of the band
    the run pays.  The whole pay is never covered: past the 90th day INAIL can
    pay more than it over a week, but its days are the ones whose top-up the
    criterion of :func:`netted_apart` keeps, whatever band comes after them.

    Returns:
        One flag for each band; ``False`` for one at ``0``.
    """
    bands = rules.integration_bands
    first_rate = rates.bands[0].day_from
    flags = []
    for band, after in zip(bands, (*bands[1:], None), strict=True):
        end = last
        if after is not None:
            end = min(last, after.starts_on(injury_on) - timedelta(days=1))
        rate = rates.rate_on(max((end - injury_on).days, first_rate))
        week = rate * _WEEK / Decimal(rates.weekly_days)
        week = counted_daily(rules, week, pay.extra_months, None)
        share = pay.grossed(week, net_basis=rules.net_basis)
        flags.append(_ZERO < band.rate <= share and band.rate < _WHOLE)
    return tuple(flags)
