"""The terms a run pays the hours of a weather stop with."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.weather.rules import hour_pay
from ccnl_engine.compensation.hourly.base import percentage_due

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.weather.models import WeatherStopRules
    from ccnl_engine.period.context.services import RunContext

__all__ = ["WeatherTerms", "weather_terms"]

#: Full-time week, and its days, when neither the worker nor the CCNL sets them.
_WEEK = Decimal(40)
_WEEK_DAYS = 5


@dataclass(frozen=True)
class WeatherTerms:
    """What the hours of a weather stop of the worker are worth.

    Attributes:
        rules: The clauses of the CCNL.
        hour: Pay of an hour of work, with the percentages on it.
        tfr_hour: The part of it in the TFR base.
        weekly_hours: Full-time weekly hours.
        week_days: Working days of the week.
        day: Competence day.
    """

    rules: WeatherStopRules
    hour: Decimal
    tfr_hour: Decimal
    weekly_hours: Decimal
    week_days: int
    day: date


def weather_terms(ctx: RunContext) -> WeatherTerms | None:
    """Return the terms of the run for a weather stop.

    Returns:
        The terms of a worker paid by the hour whose CCNL has the clauses;
        ``None`` otherwise.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    work, spec = ccnl.work_rules, ccnl.parameters.hourly_pay
    insured = None if work is None else work.insured_absence
    rules = None if insured is None else insured.weather_stop
    if rules is None or spec is None or ctx.proration.hourly is None:
        return None
    day = ctx.contract.tctx.competence
    due = tuple(
        p
        for p in spec.percentages
        if percentage_due(p, request.contract_type, day, request.roles)
    )
    chain = ctx.full_time_chain
    divisor = ccnl.parameters.hourly_divisor.value_at(day)
    stated = request.full_time_weekly_hours
    by_level = spec.weekly_hours_by_level.get(request.level_code, _WEEK)
    return WeatherTerms(
        rules=rules,
        hour=hour_pay(chain, due, divisor, day),
        tfr_hour=hour_pay(chain, due, divisor, day, in_tfr=True),
        weekly_hours=by_level if stated is None else stated.value,
        week_days=request.full_time_week_days or _WEEK_DAYS,
        day=day,
    )
