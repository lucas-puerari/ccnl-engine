"""Apply rolling sickness bands to certified hourly appointments."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.working_time.handlers import _handle_absence
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

_ONE = Decimal(1)


def counts_appointments(terms: SicknessTerms) -> bool:
    """Check whether appointment hours are equivalent to sickness days.

    Returns:
        Whether the applicable cumulative rule converts hourly visits.
    """
    rules = terms.rules
    roll = None if rules is None else rules.ccnl.cumulation
    return roll is not None and roll.medical_visit_hours_per_day is not None


def hourly_visit_effect(
    event: MedicalVisitEvent, ctx: _EventHandlerCtx, rules: SickPayRules
) -> EventEffect:
    """Deduct the unpaid share of the hours and record the visit for later runs.

    Returns:
        The loss at the rate of the next sickness day and the dated hours.

    Raises:
        InvalidInputError: When the date is not within the employed month.
    """
    day = event.event_date
    employed = ctx.sickness.employed
    if employed is None or not employed[0] <= day <= employed[1]:
        msg = "An hourly medical visit must fall within the employed month"
        raise InvalidInputError(msg, field="MedicalVisitEvent.event_date")
    assert event.hours is not None
    history = ctx.sickness.history
    probe = SicknessEpisode(f"visit_{day.isoformat()}", day, day)
    history.check(probe, day)
    treatment = rules.cumulative(probe, history)
    assert treatment is not None
    band = treatment.day(1, day)
    share = Decimal(1) if band.beyond_comporto else _ONE - band.rate
    effect = _deduct(event, ctx, share)
    effect.sickness_episode = replace(probe, medical_visit_hours=event.hours)
    return effect


def _deduct(
    event: MedicalVisitEvent, ctx: _EventHandlerCtx, share: Decimal
) -> EventEffect:
    """Post a visit's unpaid share at the ordinary monthly hourly rate.

    Returns:
        The payroll deduction, or an empty effect for a full-pay visit.
    """
    if share == 0:
        return EventEffect()
    assert event.hours is not None
    base = ctx.hourly.base(
        event.event_date,
        "MedicalVisitEvent.hours",
        "sickness",
        HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
        excluded=(),
    )
    effect = _handle_absence(
        AbsenceEvent(
            event.event_date,
            event.hours,
            hourly_rate=base.rate * share,
            suspends_accrual=False,
            no_pay_due=False,
        ),
        ctx,
    )
    # The outer handler records the visit clause, not a caller-supplied rate.
    effect.decisions.clear()
    return effect
