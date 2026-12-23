"""The parts of the INAIL indemnity for the extra months and the ferie.

The INAIL base of a worker paid by the month holds the 13th ("Tredicesima
mensilità") and the "Altre mensilità aggiuntive", each as a percentage or an
amount the employer enters in the claim (INAIL, Manuale utente "Dati
retributivi per il calcolo dell'indennità giornaliera", lavoratore a tempo
pieno, version 2.0, p. 16 fig. 16).  They are the employer's figures, never
derived: ``WorkInjuryEvent.inail_extra_months_pay``, and ``inail_ferie_pay``
for the "Ferie (comprensive di festività e riposi compensativi)".
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.injury_integration import tops_up
from ccnl_engine.absence.insured.posting.services import post_lines
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.absence.insured.inputs import WorkInjuryEvent
    from ccnl_engine.absence.insured.models import InjuryRates, InjuryRules
    from ccnl_engine.absence.insured.rules import InsuredPay
    from ccnl_engine.absence.insured.services import InsuredTerms
    from ccnl_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = ["with_injury_ratei"]

_ZERO = Decimal(0)


def _unknown(name: str, part: str, when: str) -> CalculationIssue:
    """Return the notice of a part of the INAIL base not stated.

    Returns:
        The missing-fact notice of ``WorkInjuryEvent.<name>``.
    """
    return CalculationIssue(
        code="missing_fact",
        message=(
            f"The CCNL withholds the part of the INAIL indemnity for {part} when "
            f"they are {when}, and the run does not know it: the indemnity is of "
            "the monthly pay alone and nothing will be withheld. State "
            f"WorkInjuryEvent.{name}, their daily pay in the INAIL base."
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=name,
        capability="workplace_injury",
        blocks=False,
    )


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
    """
    if rules is None or not rules.extra_months_withheld or not pay.days:
        return
    if event.inail_extra_months_pay is None:
        effect.issues.append(_unknown("inail_extra_months_pay", "the ratei", "paid"))
    if event.inail_ferie_pay is None:
        effect.issues.append(_unknown("inail_ferie_pay", "the ferie", "taken"))
    rates = terms.rates.injury
    paid = _paid_days(event.injury_on, span, rates, rules)
    kept = [day for day in paid if day in pay.topped_up]
    (ratei, kept_ratei), (ferie, kept_ferie) = (
        [_indemnity(event.injury_on, daily, days, rates) for days in (paid, kept)]
        for daily in (event.inail_extra_months_pay, event.inail_ferie_pay)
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
