"""The top-up that gives an injured apprentice the net of a qualified worker.

Chimica affini PMI, apprenticeship of 26 July 2016 (p. 4): "l'azienda integrerà
la retribuzione in modo tale da raggiungere il trattamento complessivo netto
spettante ad un lavoratore non apprendista di pari qualifica, in aggiunta al
trattamento a carico dell'Istituto assicuratore (INAIL)".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.models import InjuryRules
    from italian_payroll_engine.absence.insured.rules import InsuredPay, MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms

__all__ = ["injury_month"]

_ONE = Decimal(1)
_ZERO = Decimal(0)


def _treated_until(rules: InjuryRules, injury_on: date, last: date) -> date:
    """Return the last day, up to ``last``, the employer owes a treatment.

    Returns:
        The day before the band at ``0`` that ends the top-up, else ``last``.
    """
    ends = [b.starts_on(injury_on) for b in rules.integration_bands if not b.rate]
    return min(last, *(end - timedelta(days=1) for end in ends)) if ends else last


def _missing(
    own: InsuredPay, target: InsuredPay, pay: MonthPay, qualified: MonthPay
) -> tuple[Decimal, Decimal]:
    """Return what the employer adds to the waiting days and to the others.

    The two workers pay different contributions, INAIL's indemnity pays none:
    the target is the net of the qualified worker, his indemnity included, and
    what lacks to it is grossed at the rate of the apprentice.  An apprentice
    already above it loses nothing.

    Returns:
        The gross amounts, not rounded, for the waiting and the insured days.
    """
    ratio = (_ONE - qualified.employee_rate) / (_ONE - pay.employee_rate)
    insurer = (target.indemnity - own.indemnity) / (_ONE - pay.employee_rate)
    return (
        max(target.carenza * ratio - own.carenza, _ZERO),
        max(target.integration * ratio + insurer - own.integration, _ZERO),
    )


def injury_month(
    event: WorkInjuryEvent,
    span: tuple[date, date],
    terms: InsuredTerms,
    pay: MonthPay,
    rules: InjuryRules | None,
    holidays: frozenset[date],
) -> InsuredPay:
    """Return the pay of the injury days of the month (:func:`injury_pay`).

    Args:
        event: The injury.
        span: Its days the run pays.
        terms: Rules and facts of the run.
        pay: The pay of the month.
        rules: The injury rules of the worker, ``None`` for the law alone.
        holidays: Covered national holidays of the injury.

    Returns:
        The amounts; for an apprentice measured on a qualified worker, with the
        carenza and the top-up that reach his net pay.
    """

    def paid(month: MonthPay, last: date) -> InsuredPay:
        return injury_pay(
            span[0],
            last,
            event.injury_on,
            month,
            terms.hourly_divisor,
            terms.weekly_hours,
            terms.injury_rates,
            rules,
            holidays,
            event.inail_extra_months_pay if month is pay else None,
            event=event,
        )

    own = paid(pay, span[1])
    qualified = terms.qualified
    if rules is None or qualified is None:
        return own
    last = _treated_until(rules, event.injury_on, span[1])
    waiting, insured = _missing(paid(pay, last), paid(qualified, last), pay, qualified)
    return replace(
        own,
        carenza=money(own.carenza + waiting),
        integration=money(own.integration + insured),
    )
