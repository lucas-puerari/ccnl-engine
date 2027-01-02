"""The parts of the INAIL indemnity for the extra months and the ferie.

The INAIL base of a worker paid by the month holds the 13th ("Tredicesima
mensilità") and the "Altre mensilità aggiuntive", each as a percentage or an
amount the employer enters in the claim (INAIL, Manuale utente "Dati
retributivi per il calcolo dell'indennità giornaliera", lavoratore a tempo
pieno, version 2.0, p. 16 fig. 16).  The ratei
are a twelfth of the daily pay for each extra month of the CCNL, unless
``WorkInjuryEvent.inail_extra_months_pay`` states the amount of the claim; the
"Ferie (comprensive di festività e riposi compensativi)" are the employer's
figure, ``inail_ferie_pay``, never derived.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.inail.earnings.rules import (
    daily_ratei,
    monthly_daily,
)
from italian_payroll_engine.absence.insured.injury.integration.rules import tops_up
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.models import InjuryRates, InjuryRules
    from italian_payroll_engine.absence.insured.rules import InsuredPay, MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = ["with_injury_ratei"]

_ZERO = Decimal(0)


def _paid_days(
    injury_on: date, span: tuple[date, date], rates: InjuryRates, rules: InjuryRules
) -> tuple[date, ...]:
    """Return the days INAIL pays in ``span``, up to the end of the top-up.

    Returns:
        The days past the waiting period.
    """
    first = max(span[0], injury_on + timedelta(days=rates.carenza_days + 1))
    days = (first + timedelta(days=n) for n in range((span[1] - first).days + 1))
    return tuple(day for day in days if tops_up(rules, injury_on, day))


def _above_treatment(
    injury_on: date, days: Iterable[date], rates: InjuryRates, rules: InjuryRules
) -> tuple[date, ...]:
    """Return the days INAIL pays at a higher rate than the CCNL.

    Returns:
        The days of the bands below the INAIL rate of the day; none in the
        others, a Sunday that holds no pay included.
    """
    kept = []
    for day in days:
        band = [b for b in rules.integration_bands if b.starts_on(injury_on) <= day]
        if band and band[-1].rate < rates.rate_on((day - injury_on).days):
            kept.append(day)
    return tuple(kept)


def _notice(event: WorkInjuryEvent, *, withheld: bool) -> list[CalculationIssue]:
    """Return the notice of the ferie in the INAIL base when not stated.

    Returns:
        At most one: the ratei of the extra months are derived.
    """
    if event.inail_ferie_pay is not None:
        return []
    effect = (
        "withholds the part of the INAIL indemnity for the ferie when they are taken"
        if withheld
        else "leaves the worker the part of the INAIL indemnity for the ferie on the "
        "days it is above the treatment"
    )
    return [
        CalculationIssue(
            code="missing_fact",
            message=(
                f"The CCNL {effect}, and the run does not know it: the indemnity "
                "holds none. State WorkInjuryEvent.inail_ferie_pay, the daily pay "
                "of the ferie in the INAIL base."
            ),
            status=CalculationStatus.PROVISIONAL,
            fact="inail_ferie_pay",
            capability="workplace_injury",
            blocks=False,
        )
    ]


def _indemnity(
    injury_on: date, daily: Decimal | None, days: Iterable[date], rates: InjuryRates
) -> Decimal:
    """Return the INAIL indemnity on ``daily`` for ``days``.

    Returns:
        ``daily`` at the rate of each day; zero when it is not stated.
    """
    if daily is None:
        return _ZERO
    return money(
        sum((rates.rate_on((day - injury_on).days) * daily for day in days), _ZERO)
    )


def _ratei_pay(event: WorkInjuryEvent, terms: InsuredTerms, pay: MonthPay) -> Decimal:
    """Return the daily pay of the extra months in the INAIL base.

    Returns:
        The amount the event states, else the derived one.
    """
    daily = monthly_daily(
        pay, terms.hourly_divisor, terms.weekly_hours, terms.injury_rates
    )
    return daily_ratei(daily, pay.extra_months, event.inail_extra_months_pay)


def with_injury_ratei(
    effect: EventEffect,
    event: WorkInjuryEvent,
    span: tuple[date, date],
    terms: InsuredTerms,
    rules: InjuryRules | None,
    pay: InsuredPay,
    ctx: _EventHandlerCtx,
    *,
    advanced: bool,
) -> None:
    """Add the ratei and the ferie in the INAIL indemnity to ``effect``.

    Each part is paid with the indemnity.  That of the days in the bands with a
    top-up is recorded, to withhold with the extra months or the ferie.  In the
    other bands the whole indemnity is the worker's (Autoscuole art. 23 D c. 6):
    the half-pay days of a month are not withheld for its full-pay ones.

    A CCNL whose employer keeps those parts at once (``whole_indemnity_kept``)
    pays them only on the days INAIL is above the treatment, and records none;
    INAIL pays them itself when the employer does not advance the indemnity.  An
    injury INAIL refuses has none.
    """
    if rules is None or terms.pay is None or not pay.days:
        return
    if event.inail_recognized is False:
        return
    if not (rules.extra_months_withheld or rules.whole_indemnity_kept):
        return
    rates = terms.injury_rates
    paid = _paid_days(event.injury_on, span, rates, rules)
    if rules.whole_indemnity_kept:
        paid = _above_treatment(event.injury_on, paid, rates, rules)
        if not (paid and advanced):
            return
    withheld = rules.extra_months_withheld
    effect.issues.extend(_notice(event, withheld=withheld))
    kept = [day for day in paid if withheld and day in pay.topped_up]
    (ratei, kept_ratei), (ferie, kept_ferie) = (
        [_indemnity(event.injury_on, daily, days, rates) for days in (paid, kept)]
        for daily in (_ratei_pay(event, terms, terms.pay), event.inail_ferie_pay)
    )
    if advanced:
        units, kind = Decimal(pay.days), "work_injury_item"
        lines = (
            ("inail_ratei", ratei, kind, units),
            ("inail_ferie", ferie, kind, units),
        )
        posted = post_lines(lines, ctx)
        effect.items.extend(posted.items)
        effect.intents.extend(posted.intents)
        effect.irpef_delta += posted.irpef_delta
    effect.insurer_ratei, effect.insurer_ferie = kept_ratei, kept_ferie
