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


def _indemnity(
    event: WorkInjuryEvent,
    daily: Decimal,
    span: tuple[date, date],
    rates: InjuryRates,
    rules: InjuryRules,
) -> Decimal:
    """Return the INAIL indemnity on ``daily`` for the days INAIL pays.

    Returns:
        ``daily`` at the rate of each day past the waiting period, up to
        the end of the top-up.
    """
    paid_from = event.injury_on + timedelta(days=rates.carenza_days + 1)
    day, amount = max(span[0], paid_from), _ZERO
    while day <= span[1]:
        if tops_up(rules, event.injury_on, day):
            amount += rates.rate_on((day - event.injury_on).days) * daily
        day += timedelta(days=1)
    return money(amount)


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

    Each part is paid with the indemnity and recorded, to withhold with the
    extra months or the ferie.  Without a top-up the whole indemnity is the worker's
    (Autoscuole art. 23 D c. 6): nothing is recorded.
    """
    if rules is None or not rules.extra_months_withheld or not pay.days:
        return
    if event.inail_extra_months_pay is None:
        effect.issues.append(_unknown("inail_extra_months_pay", "the ratei", "paid"))
    if event.inail_ferie_pay is None:
        effect.issues.append(_unknown("inail_ferie_pay", "the ferie", "taken"))
    ratei, ferie = (
        _indemnity(event, daily or _ZERO, span, terms.rates.injury, rules)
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
    if pay.integration:
        effect.insurer_ratei, effect.insurer_ferie = ratei, ferie
