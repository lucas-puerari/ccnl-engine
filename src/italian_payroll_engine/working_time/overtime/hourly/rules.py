"""Derive the ordinary overtime hour and restate its distinct percentage base."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.event.standard.handlers import _standard_event_gross
from italian_payroll_engine.variable_pay.piecework.rules import piecework_in_premiums
from italian_payroll_engine.working_time.hourly.components.rules import (
    holds_hour_only,
    on_shift,
)
from italian_payroll_engine.working_time.hourly.policies import BASE_PATH

#: Reason of the decision of an overtime hourly rate derived from the CCNL.
HOURLY_RATE_DERIVED = "ccnl_hourly_rate_derived"

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.event.facade import OvertimeEvent
    from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.models import OvertimeBand
    from italian_payroll_engine.working_time.overtime.policies import OvertimeRate
    from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod


def _restated(
    multiplier: Decimal,
    day: date,
    hourly: HourlyTerms,
    excluded: tuple[str, ...] | None,
    rateo_excluded: tuple[str, ...],
) -> Decimal:
    """Return ``multiplier`` restated on the rate of the hour.

    Commercio art. 149 pays the hour at the retribuzione di fatto (the
    individual elements included) and the maggiorazione on the normale
    retribuzione (without them): ``hours x rate x restated`` is the hour
    plus the maggiorazione on its own base.

    Returns:
        :func:`_on_premium_base` of ``normale / fatto``, unrounded.
    """
    field = "OvertimeEvent.hourly_rate"
    hour = hourly.base(
        day,
        field,
        "overtime",
        excluded=excluded,
        rateo_excluded=rateo_excluded,
        overtime=True,
    )
    normale = hourly.base(day, field, "overtime", excluded=excluded, supplement=True)
    return _on_premium_base(multiplier, normale.rate / hour.rate)


def _premium_apart(
    base: HourlyBase, day: date, hourly: HourlyTerms, band: OvertimeBand | None
) -> bool:
    """Return whether the maggiorazione is measured on another rate than the hour.

    Returns:
        ``True`` with elements the CCNL counts in the hour only, or for a
        pieceworker, whose minimum profit is in the maggiorazione; ``False`` when
        ``band`` puts the maggiorazione on the pay of the hour.
    """
    if band is not None and band.premium_on_actual_pay:
        return False
    if piecework_in_premiums(hourly, day):
        return True
    return holds_hour_only(hourly.supplements, base)


def _by_commission(hourly: HourlyTerms, band: OvertimeBand | None) -> bool:
    """Return whether the hour and its maggiorazione hold the commissions.

    Commercio art. 152: the hour is paid at the retribuzione di fatto of art.
    212, which holds the commissions, and for a worker paid by them so is the
    maggiorazione, "tenendo conto, per il calcolo delle provvigioni, della
    media dell'ultimo semestre solare"; art. 96 says the same of the
    supplementary hours.  The quadri, whose hour is not paid, keep the normale
    retribuzione (art. 149).

    Returns:
        ``True`` for a worker with an average, on a band that pays the hour.
    """
    return bool(hourly.commission) and (band is None or band.hour_paid)


def _base_options(
    band: OvertimeBand | None,
) -> tuple[HourlyBaseMethod | None, tuple[str, ...] | None, tuple[str, ...]]:
    """Select the band's distinct base and rateo exclusions.

    Returns:
        The hourly base method, ordinary exclusions and rateo-only exclusions.
    """
    if band is None:
        return None, None, ()
    return band.hour_base, band.base_excluded, band.rateo_base_excluded


def hourly_paid(
    event: OvertimeEvent, rate: OvertimeRate, hourly: HourlyTerms
) -> tuple[OvertimeEvent, list[CalculationDecision]]:
    """Price the hour and its premium on separate bases when the band says so.

    Returns:
        The paid event and any decision for a derived ordinary hourly rate.
    """
    paid = rate.paid(event)
    decisions: list[CalculationDecision] = []
    if paid.hourly_rate is None:
        band = rate.derived_band
        method, excluded, rateo_excluded = _base_options(band)
        base = hourly.base(
            event.event_date,
            "OvertimeEvent.hourly_rate",
            "overtime",
            method,
            excluded=excluded,
            rateo_excluded=rateo_excluded,
            overtime=True,
        )
        in_shift = event.in_periodic_shift is True
        base = on_shift(base, hourly.supplements, in_shift=in_shift)
        by_commission = _by_commission(hourly, band)
        if by_commission:
            base = base.plus("commission_average", hourly.commission)
        paid = replace(paid, hourly_rate=base.rate)
        inputs = {"hours": event.hours, **base.inputs()}
        multiplier = paid.multiplier
        premium_method = None if band is None or by_commission else band.premium_base
        if multiplier and premium_method is not None:
            premium = hourly.base(
                event.event_date,
                "OvertimeEvent.hourly_rate",
                "overtime",
                premium_method,
                supplement=True,
            )
            restated = _on_premium_base(multiplier, premium.rate / base.rate)
            paid = replace(paid, multiplier=restated)
            inputs["multiplier_on_hour"] = restated
            inputs["premium_monthly_base"] = premium.monthly
        elif (
            multiplier
            and not by_commission
            and _premium_apart(base, event.event_date, hourly, band)
        ):
            restated = _restated(
                multiplier, event.event_date, hourly, excluded, rateo_excluded
            )
            paid = replace(paid, multiplier=restated)
            inputs["multiplier_on_hour"] = restated
        decisions.append(
            CalculationDecision(
                capability="overtime",
                status=CalculationStatus.FINAL,
                reason_code=HOURLY_RATE_DERIVED,
                rule=hourly.rule_of(BASE_PATH),
                rule_version=hourly.version,
                inputs=inputs,
                source=hourly.base_source,
                amount=_standard_event_gross(paid),
            )
        )
    return _premium_of_stated_hour(event, paid, rate, hourly), decisions


def _premium_of_stated_hour(
    event: OvertimeEvent, paid: OvertimeEvent, rate: OvertimeRate, hourly: HourlyTerms
) -> OvertimeEvent:
    """Restate the premium of a band with its own base on the caller's rate.

    Returns:
        ``paid`` itself without a stated rate or a band with its own base.
    """
    band = rate.derived_band
    if event.hourly_rate is None or band is None or band.premium_base is None:
        return paid
    premium = hourly.base(
        event.event_date,
        "OvertimeEvent.hourly_rate",
        "overtime",
        band.premium_base,
        supplement=True,
    )
    restated = _on_premium_base(rate.multiplier, premium.rate / event.hourly_rate)
    return replace(paid, multiplier=restated)


def _on_premium_base(multiplier: Decimal, ratio: Decimal) -> Decimal:
    """Restate ``multiplier`` on the hour when its premium has its own base.

    A multiplier of at least 1 pays the hour and a premium: only the premium
    moves to the premium base.  Below 1 the band pays the premium alone
    (Unionmeccanica-Confapi art. 23: 15% of the minimi conglobati for an
    hour of a flexible week; Commercio art. 149: 30% to a quadro on a
    Sunday), so all of it moves.

    Returns:
        The multiplier on the hourly rate of the run.
    """
    if multiplier < 1:
        return multiplier * ratio
    return 1 + (multiplier - 1) * ratio
