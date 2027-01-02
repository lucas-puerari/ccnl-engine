"""Hourly holiday amounts and rejection of duplicate absence deductions."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.proration.hourly.rules import (
    paid_holiday_hours,
    reject_deducted_absences,
    service_hours,
)
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req


@pytest.mark.parametrize(("weekly", "expected"), [(36, 7), (40, 8), (None, 8)])
def test_two_half_time_holidays_use_the_full_time_week_rule(
    weekly: int | None, expected: int
) -> None:
    """Two holidays times one half take the seven or eight full-time hours."""
    hourly = load_ccnl("edilizia-ance").parameters.hourly_pay
    assert hourly is not None
    assert hourly.holiday_provenance is not None
    spec = hourly.model_copy(
        update={
            "holiday_hours": Decimal(8),
            "holiday_hours_by_level": {},
            "holiday_hours_by_week": {Decimal(36): Decimal(7)},
        }
    )
    request = replace(
        _req(4),
        paid_holiday_days=PaidHolidayDays(2),
        full_time_weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
    )
    assert paid_holiday_hours(request, spec, Decimal(".5"), "ccnl/example") == (
        Decimal(expected),
        (("ccnl/example:hourly_pay.holiday_hours", hourly.holiday_provenance),),
    )


@pytest.mark.parametrize(
    ("hours", "services", "expected"),
    [
        (0, (), 0),
        (3, (), None),
        (3, (3,), 4),
        (4, (4,), 4),
        (5, (5,), 5),
        (6, (3, 3), 8),
    ],
)
def test_fipe_four_hour_minimum_is_per_stated_service(
    hours: int, services: tuple[int, ...], expected: int | None
) -> None:
    """Art. 164(c)(3): positive totals alone cannot identify how many minima apply."""
    slug = "pubblici-esercizi-fipe-angem"
    spec = load_ccnl(slug).parameters.hourly_pay
    assert spec is not None
    request = replace(
        _req(4),
        ccnl_id=slug,
        level_code="4",
        roles=frozenset({"extra"}),
        ordinary_hours_worked=ContributableHours(
            Decimal(hours), tuple(Decimal(h) for h in services)
        ),
    )

    found, rules = service_hours(request, spec, f"ccnl/{slug}")

    assert found == (None if expected is None else Decimal(expected))
    assert rules == (
        (
            f"ccnl/{slug}:hourly_pay.minimum_service_hours",
            spec.minimum_service_provenance,
        ),
    )


def test_an_already_deducted_absence_reports_its_event_index() -> None:
    """An absence after a bonus cannot reduce already-net worked hours again."""
    day = date(2026, 4, 1)
    request = _req(4, BonusEvent(day, Decimal(25)), AbsenceEvent(day, Decimal(2)))
    with pytest.raises(InvalidInputError) as caught:
        reject_deducted_absences(request, "ordinary_hours_worked")
    assert (caught.value.field, caught.value.feature) == (
        "PeriodFacts.events[1]",
        "base_salary",
    )
