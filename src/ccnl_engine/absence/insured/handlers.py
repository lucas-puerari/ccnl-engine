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

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.base.rules import leave_base
from ccnl_engine.absence.insured.count.rules import counted_from, first_day_notice
from ccnl_engine.absence.insured.holiday.rules import leave_holidays
from ccnl_engine.absence.insured.injury_hourly import with_hourly_injury
from ccnl_engine.absence.insured.injury_integration import (
    injury_issues,
    worker_rules,
)
from ccnl_engine.absence.insured.injury_pay import injury_pay
from ccnl_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    WorkInjuryEvent,
)
from ccnl_engine.absence.insured.posting.services import post_lines
from ccnl_engine.absence.insured.probation.rules import probation_issues
from ccnl_engine.absence.insured.ratei.handlers import with_injury_ratei
from ccnl_engine.absence.insured.rules import InsuredPay, maternity_pay
from ccnl_engine.calendar.holiday.loaders import load_national_holidays
from ccnl_engine.compensation.hourly.absence.handlers import post_absence
from ccnl_engine.compensation.hourly.absence.rules import span_days
from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
)
from ccnl_engine.pay_item.services import _ZERO
from ccnl_engine.sickness.holiday.rules import (
    covered_target_holidays,
)

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.extraordinary.inputs import (
        ExtraordinaryLeaveEvent,
    )
    from ccnl_engine.absence.insured.parental.hourly.inputs import (
        HourlyParentalLeaveEvent,
    )
    from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
    from ccnl_engine.absence.insured.permit.inputs import DisabilityPermitEvent
    from ccnl_engine.absence.insured.recall.inputs import MilitaryRecallEvent
    from ccnl_engine.absence.insured.rest.inputs import NursingRestEvent
    from ccnl_engine.absence.insured.services import InsuredTerms
    from ccnl_engine.absence.insured.violence.inputs import (
        GenderViolenceLeaveEvent,
    )

__all__ = [
    "INJURY",
    "MATERNITY",
    "NOT_MODELLED",
    "_handle_maternity_leave",
    "_handle_work_injury",
]

#: Capability of a maternity leave.
MATERNITY = "maternity_leave"
#: Capability of a work injury.
INJURY = "workplace_injury"
#: Issue of an absence whose CCNL treatment the bundle does not hold.
NOT_MODELLED = "insured_absence_ccnl_not_modelled"
#: Maternity paid on the pay of the run: the base of art. 23 is not computed.
MATERNITY_BASE_LIMITATION = "maternity_daily_base"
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
            "indemnity_advanced": "yes" if advanced else "no",
            "integration": pay.integration,
            "carenza": pay.carenza,
        },
        source=terms.injury_source if capability == INJURY else terms.source,
        amount=(pay.indemnity if advanced else _ZERO) + pay.integration + pay.carenza,
    )


def _not_modelled(capability: str) -> CalculationIssue:
    return CalculationIssue(
        code=NOT_MODELLED,
        message=(
            "the bundle holds no CCNL treatment of this absence: the run pays "
            "the statutory amounts only, without the CCNL top-up"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=capability,
        cause=IssueCause.RULE,
    )


def _no_quota(capability: str) -> EventEffect:
    return EventEffect(
        issues=[
            CalculationIssue(
                code="insured_absence_without_daily_quota",
                message=(
                    "the CCNL has no daily quota the days of the absence are "
                    "deducted with: nothing is posted"
                ),
                status=CalculationStatus.INCOMPLETE,
                capability=capability,
                cause=IssueCause.RULE,
            )
        ]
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
        return _no_quota(MATERNITY)
    rules = None if terms.rules is None else terms.rules.maternity
    base = leave_base(
        event.maternity_base_pay,
        terms,
        event.started_on,
        capability=MATERNITY,
        field="MaternityLeaveEvent.maternity_base_pay",
        code=MATERNITY_BASE_UNKNOWN,
        limitation=MATERNITY_BASE_LIMITATION,
    )
    holidays, asked = leave_holidays(rules, span, terms.employer, terms.category)
    pay = maternity_pay(
        *span,
        counted_from(event),
        terms.pay,
        terms.rates.maternity,
        rules,
        base.rmgg,
        holidays,
        event.variable_pay,
        event.maternity_base_pay,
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
    effect.issues = [] if modelled else [_not_modelled(MATERNITY)]
    effect.issues.extend((*base.issues, *asked, *terms.payer(MATERNITY)))
    effect.issues.extend(
        first_day_notice(event, rules, topped_up=bool(pay.integration))
    )
    effect.limitations = base.limitations
    return effect


def _handle_work_injury(event: WorkInjuryEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Pay the days of the inability after a work injury in the month of the run.

    Returns:
        The items, entries, base deltas, decision and issues of the injury.
    """
    terms = ctx.insured
    span = _span(event, terms, INJURY)
    if terms is None or terms.pay is None:
        return _no_quota(INJURY)
    clause = None if terms.rules is None else terms.rules.injury
    rules = None if clause is None else worker_rules(clause, terms, event.injury_on)
    pay = injury_pay(
        span[0],
        span[1],
        event.injury_on,
        terms.pay,
        terms.hourly_divisor,
        terms.weekly_hours,
        terms.rates.injury,
        rules,
        covered_target_holidays(
            None if rules is None else rules.holiday,
            load_national_holidays(),
            span[0].year,
            terms.employer,
        ),
    )
    pay, rules = with_hourly_injury(pay, rules, terms, event.injury_on, span)
    advanced = (
        rules is not None
        and rules.advanced
        and (terms.permanent or not rules.advanced_permanent_only)
    )
    effect = post_lines(
        (
            ("abs", -pay.deduction, _INTEGRATION, pay.units),
            ("crnz", pay.carenza, _INTEGRATION, pay.carenza_units),
            (
                "inail",
                pay.indemnity if advanced else _ZERO,
                "work_injury_item",
                Decimal(pay.days),
            ),
            ("intg", pay.integration, _INTEGRATION, Decimal(pay.days)),
        ),
        ctx,
    )
    effect.decisions = [
        _decision(INJURY, terms, span, pay, modelled=bool(rules), advanced=advanced)
    ]
    effect.issues = [] if rules is not None else [_not_modelled(INJURY)]
    effect.issues.extend(injury_issues(rules, terms, span, event.injury_on))
    effect.issues.extend(probation_issues(rules, terms, event.injury_on))
    with_injury_ratei(effect, event, span, terms, rules, pay, ctx, advanced=advanced)
    days = span_days(span[0], span[1], event.injury_on, 0)
    post_absence(effect, terms.absence, "injury", days, None, ctx)
    return effect
