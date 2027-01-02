"""Handlers of a medical permit and of a marriage leave INPS pays in part.

The employer pays the month whole and advances the INPS share, posted as
``maternity_item``: taxed (INPS circ. 263/1997 lists "il congedo matrimoniale"
and the sickness among the "proventi conseguiti in sostituzione di redditi di
lavoro dipendente"), out of the contributions as a sum of a compulsory
insurance (art. 12 c. 4 lett. d L. 153/1969) and offset against them.  What
the share stands for is deducted from the pay, so that:

- a medical permit deducts its hours, pays the indemnity and tops it up to
  the rate of the CCNL;
- a marriage leave of a worker paid by the hour pays the hours of the CCNL on
  top of those worked, less the allowance, which INPS owes for the same title;
- another marriage leave changes only the gross pay the allowance stands for: the
  days after the seven, and every day of a worker INPS owes nothing to, stay
  in the monthly pay.  On a net basis the net pay is that of a month worked.
  The days or hours the CCNL does not owe are deducted
  (:mod:`~italian_payroll_engine.absence.insured.permit.marriage.rules`).

The allowance is paid by the run of the first day of the leave: the employer
offsets it "con i contributi dovuti per il periodo di paga considerato".
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.handlers import _INTEGRATION, _decision
from italian_payroll_engine.absence.insured.hours.rules import hours_pay
from italian_payroll_engine.absence.insured.issue.rules import not_modelled
from italian_payroll_engine.absence.insured.permit.allowance.rules import (
    hourly_marriage_pay,
    marriage_allowance,
    medical_base,
)
from italian_payroll_engine.absence.insured.permit.inputs import FEATURE
from italian_payroll_engine.absence.insured.permit.marriage.rules import (
    in_probation,
    pay_not_owed,
    probation_notice,
)
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.permit.inputs import (
        DisabilityPermitEvent,
    )
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

__all__ = [
    "MARRIAGE_CATEGORY_UNKNOWN",
    "MEDICAL_HOURS_UNDERIVED",
    "handle_marriage_leave",
    "handle_medical_permit",
]

#: Hours of a medical permit whose CCNL hourly base cannot be derived.
MEDICAL_HOURS_UNDERIVED = "medical_permit_hours_underived"
#: A marriage leave of a worker whose category is not stated.
MARRIAGE_CATEGORY_UNKNOWN = "marriage_leave_category_unknown"
_ZERO = Decimal(0)


def handle_medical_permit(
    event: DisabilityPermitEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    pay: MonthPay,
    span: tuple[date, date],
) -> EventEffect:
    """Pay the hours of L. 106/2025 in the month of the run.

    Returns:
        The items, entries, base deltas, decision and issues of the hours.

    Raises:
        InvalidInputError: When a day holds part of an hour: "è prevista
            unicamente la fruizione di ore intere" (INPS circ. 152/2025 par. 4).
    """
    if any(item.hours % 1 for item in event.hours):
        name = "DisabilityPermitEvent.hours"
        msg = f"{name}: INPS pays a medical permit in whole hours"
        raise InvalidInputError(msg, field=name, feature=FEATURE)
    owed = hours_pay(event.hours, span, ctx.hourly, FEATURE, MEDICAL_HOURS_UNDERIVED)
    if isinstance(owed, CalculationIssue):
        return EventEffect(issues=[owed])
    rates = terms.rates.medical_permit
    hours = event.hours_within(*span)
    hourly, issues = medical_base(event, terms, pay)
    indemnity = min(money(hourly * rates.indemnity_rate * hours), owed)
    rules = None if terms.rules is None else terms.rules.medical_permit
    top_up = _ZERO
    if rules is None:
        issues = (*issues, not_modelled(FEATURE))
    else:
        top_up = max(money(rules.integration_rate * owed) - indemnity, _ZERO)
        if top_up and rules.from_day is not None:
            covered = event.hours_within(max(span[0], rules.from_day), span[1])
            top_up = money(top_up * covered / hours)
    effect = post_lines(
        (
            ("abshours", -owed, _INTEGRATION, hours),
            ("inpshours", indemnity, "maternity_item", hours),
            ("intg", top_up, _INTEGRATION, hours),
        ),
        ctx,
    )
    result = InsuredPay(hours, owed, indemnity, 0, top_up)
    effect.cover = day_cover(result)
    effect.decisions = [
        _decision(
            FEATURE, terms, span, result, modelled=rules is not None, advanced=True
        )
    ]
    effect.issues = list(issues)
    return effect


def handle_marriage_leave(
    event: DisabilityPermitEvent,
    ctx: _EventHandlerCtx,
    terms: InsuredTerms,
    pay: MonthPay,
    span: tuple[date, date],
) -> EventEffect:
    """Pay the INPS allowance of a marriage leave that starts in the month.

    Returns:
        The items, entries, base deltas, decision and issues of the leave;
        no item for a worker INPS owes nothing to, for the days of a leave
        begun in an earlier month and for a CCNL without a rule.
    """
    rules = None if terms.rules is None else terms.rules.marriage_leave
    issues: list[CalculationIssue] = []
    units = allowance = replaced = top_up = _ZERO
    lost = unpaid = _ZERO
    probation = rules is not None and in_probation(rules, terms, event.days[0])
    if rules is None:
        issues.append(not_modelled(FEATURE))
    elif terms.category is None:
        issues.append(
            CalculationIssue(
                code=MARRIAGE_CATEGORY_UNKNOWN,
                message=(
                    "INPS pays seven days of the marriage leave of an operaio "
                    "and the category is not stated: the employer pays them all"
                ),
                status=CalculationStatus.INCOMPLETE,
                capability=FEATURE,
                fact="category",
            )
        )
    elif (
        event.days[0] >= span[0]
        and terms.category in terms.rates.marriage_leave.categories
        and terms.sector in terms.rates.marriage_leave.sectors
    ):
        rates = terms.rates.marriage_leave
        if rules.paid_hours is not None and terms.paid_by_the_hour:
            units, allowance, top_up = hourly_marriage_pay(
                ctx.hourly, terms, rates, rules.paid_hours, event.days[0]
            )
        else:
            units, allowance, replaced = marriage_allowance(
                pay, rates, net_basis=rules.net_basis
            )
    if rules is not None:
        lost, unpaid = pay_not_owed(rules, terms, pay, event.days, span)
        issues.extend(probation_notice(rules, terms, event.days[0]))
    if probation:
        replaced = top_up = _ZERO
    effect = post_lines(
        (
            ("unpaid", -unpaid, _INTEGRATION, lost),
            ("abs", -replaced, _INTEGRATION, units),
            ("inps", allowance, "maternity_item", units),
            ("intg", top_up, _INTEGRATION, units),
        ),
        ctx,
        hours_in_month=rules is not None and rules.hours_in_month,
    )
    if top_up:
        # The month holds no pay of the leave: both parts are the base of the TFR.
        effect.tfr_delta += allowance + top_up
    result = InsuredPay(units, replaced + unpaid, allowance, int(units), top_up)
    # Hours the clause leaves out do not make the leave an unpaid one.
    effect.cover = day_cover(result if probation else replace(result, deduction=_ZERO))
    effect.decisions = [
        _decision(
            FEATURE, terms, span, result, modelled=rules is not None, advanced=True
        )
    ]
    effect.issues = issues
    return effect
