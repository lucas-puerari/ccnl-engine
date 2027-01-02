"""Handlers of a maternity leave and a work injury: deduction, indemnity, top-up.

The run of the monthly pay pays the days of the absence in that month and
in the employment (:mod:`.rules`): their deduction, the insurer share the
employer advances (``maternity_item``, ``work_injury_item``: outside the
INPS and TFR bases) and the employer pay (``absence_integration_item``: the
top-up and the waiting days of an injury).  An INAIL indemnity the employer
does not advance is paid by INAIL and not posted; the top-up is still
measured on it.  Every event records one decision of its capability; without
the CCNL treatment the run pays the statutory amounts only, provisional.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.base.rules import leave_base, withheld_share
from italian_payroll_engine.absence.insured.count.rules import (
    counted_from,
    first_day_notice,
    long_absence_notice,
)
from italian_payroll_engine.absence.insured.disease.rules import (
    disease_notice,
    paid_span,
)
from italian_payroll_engine.absence.insured.holiday.rules import (
    injury_holidays,
    leave_holidays,
)
from italian_payroll_engine.absence.insured.injury.comporto.rules import injury_comporto
from italian_payroll_engine.absence.insured.injury.fund.rules import (
    direct_fund_issues,
)
from italian_payroll_engine.absence.insured.injury.hourly.rules import (
    with_hourly_injury,
)
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.injury.integration.rules import (
    injury_issues,
    worker_rules,
)
from italian_payroll_engine.absence.insured.injury.payer.rules import injury_payer
from italian_payroll_engine.absence.insured.injury.refusal.rules import (
    injury_cover,
    refusal_issues,
    refused_pay,
)
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.absence.insured.issue.rules import no_quota, not_modelled
from italian_payroll_engine.absence.insured.maternity.rules import top_up_of_category
from italian_payroll_engine.absence.insured.payer.rules import (
    advance_line,
    advanced_amount,
    employer_advances,
    payer_inputs,
)
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.probation.rules import (
    insurer_issues,
    probation_issues,
)
from italian_payroll_engine.absence.insured.qualified.rules import injury_month
from italian_payroll_engine.absence.insured.ratei.handlers import with_injury_ratei
from italian_payroll_engine.absence.insured.reference.rules import (
    insurer_basis_issues,
    on_february_wage,
    on_prior_net_pay,
)
from italian_payroll_engine.absence.insured.rules import InsuredPay, maternity_pay
from italian_payroll_engine.absence.insured.shared.rules import shared_injury_rules
from italian_payroll_engine.absence.insured.term.policies import (
    term_issues,
    with_certified_streak,
)
from italian_payroll_engine.absence.insured.term.rules import with_percentages
from italian_payroll_engine.absence.part_time.week.rules import READING
from italian_payroll_engine.absence.payer.rules import day_cover
from italian_payroll_engine.absence.weekly.rules import quota_week_issues
from italian_payroll_engine.compensation.hourly.absence.handlers import post_absence
from italian_payroll_engine.compensation.hourly.absence.rules import span_days
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
)
from italian_payroll_engine.variable_pay.reflection.policies import suspension_tfr

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.extraordinary.inputs import (
        ExtraordinaryLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
        HourlyParentalLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.parental.inputs import (
        ParentalLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.permit.inputs import (
        DisabilityPermitEvent,
    )
    from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
    from italian_payroll_engine.absence.insured.rest.inputs import NursingRestEvent
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.absence.insured.violence.inputs import (
        GenderViolenceLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.weather.inputs import WeatherStopEvent

__all__ = [
    "INJURY",
    "MATERNITY",
    "_handle_maternity_leave",
    "_handle_work_injury",
]

#: Capability of a maternity leave.
MATERNITY = "maternity_leave"
#: Capability of a work injury.
INJURY = "workplace_injury"
#: INPS pays a maternity indemnity and the leave states no base.
MATERNITY_BASE_UNKNOWN = "maternity_base_pay_unknown"
_INTEGRATION = "absence_integration_item"


def _span(
    event: MaternityLeaveEvent
    | PaternityLeaveEvent
    | GenderViolenceLeaveEvent
    | MilitaryRecallEvent
    | ParentalLeaveEvent
    | HourlyParentalLeaveEvent
    | DisabilityPermitEvent
    | NursingRestEvent
    | ExtraordinaryLeaveEvent
    | WeatherStopEvent
    | WorkInjuryEvent,
    terms: InsuredTerms | None,
    feature: str,
) -> tuple[date, date]:
    """Return the days of ``event`` the run pays.

    Returns:
        The days within the employed days of the month.

    Raises:
        InvalidInputError: When the run posts no monthly pay, or the event
            does not touch the employed days of its month.
    """
    employed = None if terms is None else terms.employed
    span = None if employed is None else event.within(*employed)
    if span is None:
        name = type(event).__name__
        msg = (
            f"{name} must be passed to the run that posts the monthly pay of "
            "a month it touches, within the employment"
        )
        raise InvalidInputError(msg, field=name, feature=feature)
    return span


def _decision(
    capability: str,
    terms: InsuredTerms,
    span: tuple[date, date],
    pay: InsuredPay,
    *,
    modelled: bool,
    advanced: bool,
) -> CalculationDecision:
    equivalent = (
        capability in {MATERNITY, INJURY, "parental_leave", "extraordinary_leave"}
        and terms.pay is not None
        and any(span[0] <= day <= span[1] for day in terms.pay.quota.ordinary_days)
    )
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL if modelled else CalculationStatus.PROVISIONAL,
        reason_code="ccnl_treatment_applied" if modelled else "statutory_only",
        rule=terms.rule,
        rule_version=terms.rule_version,
        inputs={
            "first_day": span[0].isoformat(),
            "last_day": span[1].isoformat(),
            "deduction": pay.deduction,
            "indemnity": pay.indemnity,
            **payer_inputs(pay, advanced=advanced),
            "integration": pay.integration,
            "carenza": pay.carenza,
            **({"ordinary_deduction_reading": READING} if equivalent else {}),
        },
        source=terms.injury_source if capability == INJURY else terms.source,
        amount=advanced_amount(pay, advanced=advanced) + pay.integration + pay.carenza,
    )


def _handle_maternity_leave(
    event: MaternityLeaveEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the days of the maternity leave in the month of the run.

    Returns:
        The items, entries, base deltas, decision and issues of the leave.
    """
    terms = ctx.insured
    span = _span(event, terms, MATERNITY)
    if terms is None or terms.pay is None:
        return no_quota(MATERNITY)
    since = counted_from(event)
    rules, unknown = top_up_of_category(
        terms.rules,
        terms.category,
        since,
        span[0],
        long_absence=event.long_absence_after_birth,
    )
    base = leave_base(
        event.maternity_base_pay,
        terms,
        event.started_on,
        capability=MATERNITY,
        field="MaternityLeaveEvent.maternity_base_pay",
        code=MATERNITY_BASE_UNKNOWN,
    )
    holidays, asked = leave_holidays(rules, span, terms.employer, terms.category)
    pay = maternity_pay(
        *span,
        since,
        replace(terms.pay, agreed_share=terms.pay.agreed_share + terms.shift_average),
        terms.rates.maternity,
        rules,
        base.rmgg,
        holidays,
        event.variable_pay,
        event.maternity_base_pay,
        withheld_share(rules, terms, event, base.rmgg),
    )
    effect = post_lines(
        (
            ("abs", -pay.deduction, _INTEGRATION, pay.units),
            ("inps", terms.advance(pay.indemnity), "maternity_item", Decimal(pay.days)),
            ("intg", pay.integration, _INTEGRATION, Decimal(pay.days)),
        ),
        ctx,
    )
    modelled, advanced = rules is not None or terms.inps_direct, terms.inps_advanced
    effect.decisions = [
        _decision(MATERNITY, terms, span, pay, modelled=modelled, advanced=advanced)
    ]
    effect.issues = [] if modelled else [not_modelled(MATERNITY)]
    effect.issues.extend((*base.issues, *unknown, *asked, *terms.payer(MATERNITY)))
    topped_up = bool(pay.integration)
    effect.issues.extend(first_day_notice(event, rules, topped_up=topped_up))
    effect.issues.extend(long_absence_notice(event, rules, topped_up=topped_up))
    effect.cover = day_cover(pay)
    effect.insurer_ratei = pay.insurer_ratei
    days = span_days(*span, since, 0)
    post_absence(effect, terms.absence, "maternity", days, None, ctx)
    effect.tfr_delta += suspension_tfr(terms, pay.units, (day for day, _ in days))
    return effect


def _handle_work_injury(event: WorkInjuryEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Pay the days of the inability after a work injury in the month of the run.

    Returns:
        The items, entries, base deltas, decision and issues of the injury.
    """
    terms = ctx.insured
    span = _span(event, terms, INJURY)
    if terms is None or terms.pay is None:
        return no_quota(INJURY)
    clause = None if terms.rules is None else terms.rules.injury
    used = event.top_up_days_in_year or 0
    on = event.injury_on
    rules = None if clause is None else worker_rules(clause, terms, on, used)
    rules, recorded, comporto_issues = injury_comporto(
        rules, event, span, ctx.sickness, terms.injury_rates.carenza_days
    )
    rules, payer_issues = injury_payer(rules, terms.employer)
    rules, asked_streak = with_certified_streak(rules, terms, event)
    asked_days = (*asked_streak, *term_issues(rules, terms, event, span[1]))
    rules, asked_wage = on_february_wage(rules, terms, event, span[1].year)
    rules = shared_injury_rules(
        rules, ctx.sickness, on, span, terms.injury_rates.carenza_days
    )
    holidays, asked = injury_holidays(
        rules,
        span,
        event.injury_on + timedelta(days=terms.injury_rates.carenza_days),
        terms.employer,
        terms.category,
        terms.sunday_holidays,
    )
    held = replace(terms.pay, agreed_share=terms.pay.agreed_share + terms.shift_average)
    held = with_percentages(rules, held, terms.percentages)
    rules, historical_issues = on_prior_net_pay(rules, held, event)
    pay = injury_month(event, span, terms, held, rules, holidays)
    paid = paid_span(rules, event, span)
    left_open = disease_notice(rules, event, span[1])
    pay, rules = with_hourly_injury(pay, rules, terms, event, paid)
    pay = refused_pay(pay, rules, event)
    advanced = employer_advances(rules, terms, event.injury_on)
    effect = post_lines(
        (
            ("abs", -pay.deduction, _INTEGRATION, pay.units),
            ("crnz", pay.carenza, _INTEGRATION, pay.carenza_units),
            advance_line(rules, event.injury_on, span[1], pay, advanced=advanced),
            ("intg", pay.integration, _INTEGRATION, Decimal(pay.days)),
        ),
        ctx,
    )
    effect.decisions = [
        _decision(INJURY, terms, span, pay, modelled=bool(rules), advanced=advanced)
    ]
    effect.cover = injury_cover(pay, event)
    effect.issues = [] if rules is not None else [not_modelled(INJURY)]
    effect.issues.extend(injury_issues(rules, terms, span, event.injury_on))
    fund = None if rules is None else rules.direct_fund_offset
    effect.issues.extend(direct_fund_issues(fund, event, span[1], pay.days))
    effect.issues.extend((
        *asked,
        *probation_issues(rules, terms, event.injury_on),
        *left_open,
        *insurer_issues(clause, rules, pay.indemnity),
        *asked_days,
        *asked_wage,
        *historical_issues,
        *insurer_basis_issues(rules, event, pay.indemnity),
        *comporto_issues,
        *payer_issues,
        *refusal_issues(event),
    ))
    effect.issues.extend(quota_week_issues(held.quota, INJURY))
    effect.sickness_episode = recorded
    with_injury_ratei(effect, event, span, terms, rules, pay, ctx, advanced=advanced)
    days = span_days(span[0], span[1], event.injury_on, 0)
    kept = tuple(item for item in days if item[0] <= paid[1])
    post_absence(effect, terms.absence, "injury", kept, None, ctx)
    effect.tfr_delta += suspension_tfr(terms, pay.units, (day for day, _ in days))
    return effect
