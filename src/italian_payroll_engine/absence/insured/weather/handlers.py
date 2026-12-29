"""Handler of a weather stop: the advance of INPS and the pay of the employer.

The hours are not worked, so a worker paid by the hour is not paid them and
nothing is deducted.  Two lines may be due, never one for both:

- the wage guarantee the employer advances (``maternity_item``: taxed, out of
  the INPS base as a sum of a compulsory insurance, art. 12 c. 4 lett. d L.
  153/1969, and offset against the contributions), net of the share INPS takes;
- the rest of the pay for the hours on the site on a day of a long stop
  (``absence_integration_item``: ordinary pay of the employer).

The TFR takes the pay of all the hours, "l'equivalente della retribuzione a cui
il lavoratore avrebbe avuto diritto in caso di normale svolgimento del
rapporto di lavoro" (art. 2120 c. 3 c.c.).
"""

from __future__ import annotations

import calendar
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.handlers import _INTEGRATION, _span
from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.weather.farm.handlers import farm_stop
from italian_payroll_engine.absence.insured.weather.inputs import FEATURE
from italian_payroll_engine.absence.insured.weather.rules import month_hours, stop_pay
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.weather.inputs import WeatherStopEvent
    from italian_payroll_engine.absence.insured.weather.rules import StopPay
    from italian_payroll_engine.absence.insured.weather.services import WeatherTerms
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

__all__ = [
    "MAXIMUM_UNPUBLISHED",
    "NOT_MODELLED",
    "ON_SITE_UNKNOWN",
    "_handle_weather_stop",
]

#: The CCNL data hold no clause on the stops, or the worker is not paid by the hour.
NOT_MODELLED = "weather_stop_not_modelled"
#: INPS has not published the monthly maximum of the year, or the data lack it.
MAXIMUM_UNPUBLISHED = "weather_stop_maximum_unknown"
#: A day of a long stop does not state the hours on the site.
ON_SITE_UNKNOWN = "weather_stop_on_site_unknown"


def _nothing(code: str, message: str) -> EventEffect:
    return EventEffect(
        issues=[
            CalculationIssue(
                code=code,
                message=message,
                status=CalculationStatus.INCOMPLETE,
                capability=FEATURE,
                cause=IssueCause.RULE,
            )
        ]
    )


def _on_site_issue(days: tuple[date, ...]) -> CalculationIssue:
    return CalculationIssue(
        code=ON_SITE_UNKNOWN,
        message=(
            "the employer owes the rest of the pay for the hours on the site on "
            f"the {len(days)} day(s) of a long stop from {days[0]}, which do not "
            "state them (WeatherStopDay.on_site, zero for a worker sent home): "
            "the amounts shown leave it out"
        ),
        status=CalculationStatus.INCOMPLETE,
        capability=FEATURE,
        fact="on_site",
    )


def _check(event: WeatherStopEvent, terms: WeatherTerms, workable: Decimal) -> None:
    """Refuse the stops the clause or the month does not hold.

    Raises:
        InvalidInputError: When a day is of a stop too short to be counted,
            the hours are more than those of the month, or the event states
            what only the CISOA of a farm reads.
    """
    stated = {
        "other_cause": event.other_cause,
        "days_in_year": event.days_in_year is not None,
        "daily_pay_before": event.daily_pay_before is not None,
    }
    farm = next((name for name, given in stated.items() if given), None)
    if farm is not None:
        name = f"WeatherStopEvent.{farm}"
        msg = f"{name}: only for the CISOA of a farm worker, not for a building site"
        raise InvalidInputError(msg, field=name, feature=FEATURE)
    field = "WeatherStopEvent.days"
    short = [x.day for x in event.days if x.hours <= terms.rules.uncounted_hours]
    if short:
        msg = (
            f"{field}: a stop of at most {terms.rules.uncounted_hours} hours in the "
            f"day is not counted ({short[0]}): leave its time in the hours worked"
        )
        raise InvalidInputError(msg, field=field, feature=FEATURE)
    if event.hours > workable:
        msg = f"{field}: {event.hours} hours of stop, the month holds {workable}"
        raise InvalidInputError(msg, field=field, feature=FEATURE)


def _decision(
    event: WeatherStopEvent,
    ctx_rule: tuple[str, str],
    terms: WeatherTerms,
    pay: StopPay,
    integration: Decimal,
) -> CalculationDecision:
    return CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="ccnl_treatment_applied",
        rule=f"{ctx_rule[0]}.weather_stop",
        rule_version=ctx_rule[1],
        inputs={
            "hours": pay.hours,
            "pending_hours": event.pending_hours,
            "advanced_hours": pay.advanced_hours,
            "hour_pay": money(terms.hour),
            "hour_integration": money(integration),
            "advance": pay.advance,
            "on_site_hours": pay.site_hours,
            "employer_difference": pay.difference,
        },
        source=terms.rules.provenance.location,
        amount=pay.advance + pay.difference,
    )


def _handle_weather_stop(event: WeatherStopEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Pay the stops of the month of the run, those of a farm apart.

    Returns:
        The two lines, the TFR of the hours, the decision and the issues;
        no line without the clauses or the monthly maximum of the year.
    """
    insured = ctx.insured
    _span(event, insured, FEATURE)
    rules = None if insured is None else insured.rules
    if insured is not None and rules is not None and rules.farm_stop is not None:
        return farm_stop(event, insured, rules.farm_stop, ctx)
    terms = None if insured is None else insured.weather
    if insured is None or insured.employed is None or terms is None:
        return _nothing(
            NOT_MODELLED,
            "the data hold no clause on the weather stops of this worker: "
            "nothing is posted",
        )
    first, last = insured.employed
    length = calendar.monthrange(last.year, last.month)[1]
    whole = first.day == 1 and last.day == length
    workable = month_hours(terms.day, terms.weekly_hours, terms.week_days, whole=whole)
    _check(event, terms, workable)
    rates = insured.rates.wage_guarantee
    maximum = rates.weather_maximum.period_at(terms.day)
    if maximum is None or maximum.value is None:
        return _nothing(
            MAXIMUM_UNPUBLISHED,
            f"the data hold no monthly maximum of the wage guarantee on {terms.day}, "
            "which INPS publishes in January: nothing is posted",
        )
    integration = min(terms.hour * rates.rate, maximum.value / workable)
    pay = stop_pay(event, terms.rules, terms.hour, integration, rates.worker_share)
    effect = post_lines(
        (
            ("inps", pay.advance, "maternity_item", pay.advanced_hours),
            ("site", pay.difference, _INTEGRATION, pay.site_hours),
        ),
        ctx,
    )
    effect.tfr_delta += money(terms.tfr_hour * pay.hours)
    # INPS pays a benefit in the month: it has no minimum base (circ. 6/2026 par. 1).
    effect.cover = DayCover.INSURER
    effect.decisions = [
        _decision(event, (insured.rule, insured.rule_version), terms, pay, integration)
    ]
    effect.issues = [_on_site_issue(pay.unstated)] if pay.unstated else []
    return effect
