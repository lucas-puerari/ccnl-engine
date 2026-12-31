"""Handler of a recall to arms: deduction and the indemnity the employer advances.

The run deducts the recall days of its month at the CCNL daily quota as the
pay the employer owes no more (``absence_integration_item``, negative): out
of the INPS base, but kept in the TFR base, which takes "l'equivalente
della normale retribuzione" (Commercio art. 182; art. 2120 c. 2 c.c.).  The
ferie and the extra months stop for the days (art. 182 counts the period
for the seniority steps and the notice alone).

The indemnity of L. 653/1940 art. 1 is the Cassa INPS's (art. 3).  INPS pays
the categories the CCNL rule names directly, and the payslip carries none;
to the others the employer advances it, posted as ``maternity_item``
(taxed, out of the INPS base as a sum "a carico di gestioni assistenziali e
previdenziali obbligatorie per legge", art. 12 c. 4 lett. d L. 153/1969,
and out of the TFR base) and offset against the contributions.  It is the
pay of the days, with the monthly share of the extra months the INPS adds
("nonché 1/12 della tredicesima mensilità e delle eventuali mensilità
aggiuntive"), at the whole for the first two months and, after them, for
the part above the military treatment ("la differenza tra la retribuzione
civile e il trattamento militare").
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.handlers import _decision, _span
from italian_payroll_engine.absence.insured.issue.rules import no_quota
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.recall.inputs import FEATURE
from italian_payroll_engine.absence.insured.recall.rules import paid_directly
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.window.rules import months_after
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

__all__ = [
    "MILITARY_PAY_UNKNOWN",
    "RECALL_CATEGORY_UNKNOWN",
    "RECALL_NOT_MODELLED",
    "_handle_military_recall",
]

#: Past the first months the recall states no military treatment.
MILITARY_PAY_UNKNOWN = "military_pay_unknown"
#: The worker's category, which says who pays the indemnity, is not stated.
RECALL_CATEGORY_UNKNOWN = "military_recall_category_unknown"
#: The CCNL sets no treatment of the recall: nothing is posted.
RECALL_NOT_MODELLED = "military_recall_not_modelled"
_INTEGRATION = "absence_integration_item"
_ZERO = Decimal(0)
_MONTHS = 12
_DAY = timedelta(days=1)


def _issue(code: str, message: str, fact: str | None = None) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        message=message,
        status=CalculationStatus.INCOMPLETE,
        capability=FEATURE,
        fact=fact,
        cause=IssueCause.FACT if fact else IssueCause.RULE,
    )


def _indemnity(
    event: MilitaryRecallEvent,
    span: tuple[date, date],
    pay: MonthPay,
    full_months: int,
) -> tuple[Decimal, list[CalculationIssue]]:
    """Return the indemnity of the recall days of ``span`` and its issues.

    Returns:
        The pay of the days within the months at the whole pay, and the part
        above the military treatment of the days after them, both with the
        share of the extra months, rounded once; an issue naming
        ``military_pay`` when days after them have no stated treatment.
    """
    share = Decimal(_MONTHS + pay.extra_months) / _MONTHS
    months = full_months - event.full_pay_months_used
    whole_until = months_after(event.started_on, months) - _DAY
    first, last = span
    whole = pay.deducted(first, min(last, whole_until))[1]
    # The rest of the deduction, so that the two parts never exceed the month.
    rest = pay.deducted(first, last)[1] - whole
    issues: list[CalculationIssue] = []
    above = _ZERO
    if rest:
        monthly = pay.monthly * share
        if event.military_pay is None:
            issues.append(
                _issue(
                    MILITARY_PAY_UNKNOWN,
                    "past the months at the whole pay the indemnity is the pay "
                    "above the military treatment (MilitaryRecallEvent."
                    "military_pay), which the recall does not state: those "
                    "days are not paid",
                    "military_pay",
                )
            )
        elif monthly > event.military_pay:
            above = rest * (monthly - event.military_pay) / monthly
    return money((whole + above) * share), issues


def _handle_military_recall(
    event: MilitaryRecallEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Deduct the recall days of the run and pay back the advanced indemnity.

    The engine pays the Sunday national holiday quota separately even during a
    full month of compulsory recall (L. 260/1949 art. 5 and L. 90/1954 art. 2(c)).

    Returns:
        The items, entries, base deltas, decision and issues of the recall.
    """
    span = _span(event, ctx.insured, FEATURE)
    terms = present(ctx.insured)
    if terms.pay is None:
        return no_quota(FEATURE)
    rules = None if terms.rules is None else terms.rules.military_recall
    if rules is None:
        return EventEffect(
            issues=[
                _issue(
                    RECALL_NOT_MODELLED,
                    "the bundle holds no treatment of the recall to arms for "
                    "the CCNL (its effect on the accruals and the TFR base): "
                    "nothing is posted",
                )
            ]
        )
    category = terms.category
    issues: list[CalculationIssue] = []
    if category is None:
        issues.append(
            _issue(
                RECALL_CATEGORY_UNKNOWN,
                "INPS pays the indemnity directly to some categories and the "
                "employer advances it to the others: the worker's category "
                "is not stated, so the run advances it",
                "category",
            )
        )
    direct = category is not None and paid_directly(category, rules.inps_pays_directly)
    units, deduction = terms.pay.taken(*span)
    indemnity = _ZERO
    if not direct:
        indemnity, more = _indemnity(
            event, span, terms.pay, terms.rates.military_recall.full_pay_months
        )
        issues.extend(more)
    days = (span[1] - span[0]).days + 1
    pay = InsuredPay(units, deduction, indemnity, days)
    effect = post_lines(
        (
            ("abs", -deduction, _INTEGRATION, units),
            ("inps", indemnity, "maternity_item", Decimal(days)),
        ),
        ctx,
    )
    effect.decisions = [
        _decision(FEATURE, terms, span, pay, modelled=True, advanced=not direct)
    ]
    effect.cover = day_cover(pay)
    effect.issues = issues
    return effect
