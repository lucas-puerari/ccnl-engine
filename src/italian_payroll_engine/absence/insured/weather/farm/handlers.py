"""Handler of the days of CISOA of a farm worker.

Three lines may be due:
- the pay of the days, off the month of a worker paid by the month;
- the CISOA the employer advances (``maternity_item``: taxed, out of the INPS base
  and offset against the contributions), not in the months INPS pays it itself;
- the share of the daily wage the CCNL adds (``absence_integration_item``:
  ordinary pay of the employer).

The TFR takes the pay the worker would have had (art. 2120 c. 3 c.c.): that of the
month stays whole, and a worker paid by the hour adds the wage of the days.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.weather.farm.rules import (
    contractual_wage,
    day_share,
    days_possible_before,
    farm_pay,
    paid_by_inps,
)
from italian_payroll_engine.absence.insured.weather.inputs import FEATURE
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.absence.insured.weather.farm.models import (
        FarmGuarantee,
        FarmStopRules,
    )
    from italian_payroll_engine.absence.insured.weather.farm.rules import FarmPay
    from italian_payroll_engine.absence.insured.weather.inputs import WeatherStopEvent
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

__all__ = ["DAYS_UNKNOWN", "PAY_BEFORE_UNKNOWN", "REQUIREMENT", "farm_stop"]

#: The days of CISOA of the year are not stated and could pass the limit.
DAYS_UNKNOWN = "farm_stop_days_unknown"
#: The pay of the month before is not stated and the wages have moved since.
PAY_BEFORE_UNKNOWN = "farm_stop_pay_before_unknown"
#: INPS checks later that the worker reaches the days of work of the year.
REQUIREMENT = "farm_stop_requirement"

_FIELD = "WeatherStopEvent.days"
_WEEK_DAYS = 6
_SUNDAY = 6
_ZERO = Decimal(0)
_ONE = Decimal(1)


def _part_time(insured: InsuredTerms) -> Decimal:
    """Return the share of the full time of the worker.

    Returns:
        One when the hours are not stated.
    """
    return _ONE if insured.part_time is None else insured.part_time


def _refuse_pending(event: WeatherStopEvent) -> None:
    """Refuse the hours of a clause a farm does not have.

    Raises:
        InvalidInputError: When the event states ``pending_hours``.
    """
    if event.pending_hours:
        name = "WeatherStopEvent.pending_hours"
        msg = f"{name}: only for a building site, the CISOA is advanced whole"
        raise InvalidInputError(msg, field=name, feature=FEATURE)


def _days(event: WeatherStopEvent, insured: InsuredTerms, *, direct: bool) -> Decimal:
    """Return the days of ``event``, a half one as a half.

    Returns:
        The sum of their shares.

    Raises:
        InvalidInputError: When a day is a Sunday or a holiday, which the
            employer pays, or is not stopped long enough: half of it where
            INPS pays, else all of it.
    """
    week = insured.weekly_hours * _part_time(insured)
    hours = week / (insured.week_days or _WEEK_DAYS)
    total = _ZERO
    for stop in event.days:
        if stop.day.weekday() == _SUNDAY:
            msg = f"{_FIELD}: no CISOA is due on a Sunday ({stop.day})"
            raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
        if load_national_holidays().between(stop.day, stop.day):
            msg = f"{_FIELD}: no CISOA is due on a paid holiday ({stop.day})"
            raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
        share = day_share(stop.hours, hours)
        if not share or (share < 1 and not direct):
            least = "half a day" if direct else "a whole day"
            msg = (
                f"{_FIELD}: the CISOA is due for {least} of {hours:.2f} hours "
                f"({stop.day})"
            )
            raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
        total += share
    return total


def _limit(
    event: WeatherStopEvent, insured: InsuredTerms, guarantee: FarmGuarantee
) -> list[CalculationIssue]:
    """Check the days of the year.

    Returns:
        The issue of a limit that could be passed with the earlier days of
        the year not stated; empty otherwise.

    Raises:
        InvalidInputError: When the days pass those of a year.
    """
    limit, days = guarantee.days_a_year, len(event.days)
    before = event.days_in_year
    if before is not None:
        if before + days > limit:
            msg = f"{_FIELD}: the CISOA lasts {limit} days a year and {before} are used"
            raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
        return []
    hired = None if insured.period is None else insured.period.started_on
    if days_possible_before(event.event_date, hired) + days <= limit:
        return []
    return [
        CalculationIssue(
            code=DAYS_UNKNOWN,
            message=(
                f"the CISOA lasts {limit} days a year and the days already used are "
                "not stated: they count as none; set WeatherStopEvent.days_in_year"
            ),
            status=CalculationStatus.INCOMPLETE,
            capability=FEATURE,
            fact="days_in_year",
        )
    ]


def _requirement(event: WeatherStopEvent) -> CalculationIssue:
    ceiling = (
        "; past six months in a row a ceiling applies, which the run does not read"
        if event.other_cause
        else ""
    )
    return CalculationIssue(
        code=REQUIREMENT,
        message=(
            "INPS pays the CISOA subject to more than 180 days of work a year at the "
            "same firm (L. 457/1972 art. 8 c. 3) and takes it back otherwise"
            f"{ceiling}"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=FEATURE,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _moved() -> CalculationIssue:
    return CalculationIssue(
        code=PAY_BEFORE_UNKNOWN,
        message=(
            "INPS measures the CISOA on the pay of the month before, when the minimo "
            "was another: the pay of this month is used; set "
            "WeatherStopEvent.daily_pay_before"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=FEATURE,
        cause=IssueCause.FACT,
        fact="daily_pay_before",
    )


def _decision(
    insured: InsuredTerms, rules: FarmStopRules, pay: FarmPay, *, direct: bool
) -> CalculationDecision:
    return CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="paid_by_inps" if direct else "ccnl_treatment_applied",
        rule=f"{insured.rule}.farm_stop",
        rule_version=insured.rule_version,
        inputs={
            "days": pay.days,
            "deduction": pay.deduction,
            "advance": pay.advance,
            "contractual_wage": pay.contractual,
            "top_up": pay.top_up,
        },
        source=rules.provenance.location,
        amount=pay.advance + pay.top_up,
    )


def farm_stop(
    event: WeatherStopEvent,
    insured: InsuredTerms,
    rules: FarmStopRules,
    ctx: _EventHandlerCtx,
) -> EventEffect:
    """Pay the days of CISOA of the month of the run.

    Returns:
        The lines, the TFR of the days, the decision and the issues.

    Raises:
        InvalidInputError: When a fixed-term worker has no CISOA on the days,
            the event states hours of a building site, or a day or their
            number is not one the law pays.
    """
    _refuse_pending(event)
    rates = insured.rates.wage_guarantee
    direct = paid_by_inps(event, rates.farm)
    if not (direct or insured.permanent or insured.apprentice):
        msg = (
            f"{_FIELD}: a fixed-term worker has the CISOA only for the weather stops "
            f"from {rates.farm.direct_from} to the eve of {rates.farm.direct_until}: "
            "leave the hours out of those worked"
        )
        raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)
    days = _days(event, insured, direct=direct)
    issues = (
        [] if direct else [*_limit(event, insured, rates.farm), _requirement(event)]
    )
    chain = insured.hourly_chain
    wage = _ZERO if chain is None else contractual_wage(chain) * _part_time(insured)
    monthly = None if insured.paid_by_the_hour else insured.pay
    before = event.daily_pay_before
    pay = farm_pay(days, monthly, wage, rules, rates, before)
    if direct:
        pay = replace(pay, advance=_ZERO)
    elif before is None and insured.minimum_moved:
        issues.append(_moved())
    effect = post_lines(
        (
            ("days", -pay.deduction, "absence_integration_item", pay.days),
            ("inps", pay.advance, "maternity_item", pay.days),
            ("top_up", pay.top_up, "absence_integration_item", pay.days),
        ),
        ctx,
    )
    effect.tfr_delta = pay.contractual if monthly is None else _ZERO
    effect.cover = DayCover.INSURER
    effect.decisions = [_decision(insured, rules, pay, direct=direct)]
    effect.issues = issues
    return effect
