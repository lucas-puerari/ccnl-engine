"""The CCNL overtime model carries the rules and facts of a run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind, ShiftWorkEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.working_time.overtime.models import (
    CCNLOvertimeBands,
    _week_left,
)
from tests.unit.italian_payroll_engine.working_time.category.builders import context


def test_of_keeps_the_contract_rules_and_employer_size() -> None:
    """The metal agreement supplies the quota and supplementary rule."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    bands = CCNLOvertimeBands.of(ccnl, 2026, headcount=12)
    assert bands.headcount == 12
    assert bands.exempt_quota is not None
    assert bands.exempt_quota.quota_hours == 40
    assert bands.supplementary_excess is not None
    assert bands.supplementary_excess.share == Decimal("0.5")


def test_of_keeps_the_annual_limit() -> None:
    """The ANCE agreement limits annual overtime to 250 hours."""
    bands = CCNLOvertimeBands.of(load_ccnl("edilizia-ance"), 2026)
    assert bands.annual_limits is not None
    assert bands.annual_limits.overtime_hours == Decimal(250)


def test_of_keeps_bank_options() -> None:
    """The model carries each independently stated bank option."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    supplements = rules.time_supplements.model_copy(
        update={
            "overtime_bank_fixed_premium": Decimal("0.2"),
            "overtime_flex_hours": Decimal(10),
            "overtime_cash_after_hours": Decimal(20),
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "work_rules": rules.model_copy(update={"time_supplements": supplements})
        }
    )
    bands = CCNLOvertimeBands.of(ccnl, 2026)
    assert bands.bank_fixed_premium == Decimal("0.2")
    assert bands.flex_hours == Decimal(10)
    assert bands.cash_after_hours == Decimal(20)


@pytest.mark.parametrize(
    ("weekly", "full", "left"),
    [(20, 40, 20), (40, 40, None), (None, 40, None), (20, None, None)],
)
def test_week_left_is_the_difference_for_part_time(
    weekly: int | None, full: int | None, left: int | None
) -> None:
    """Only a week shorter than full time leaves supplementary hours."""
    request = context("autoscuole-unasca", "2").request
    request = replace(
        request,
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=None if full is None else WeeklyHours(Decimal(full)),
    )
    assert _week_left(request) == (None if left is None else Decimal(left))


def test_placing_retains_shift_and_supplementary_week() -> None:
    """The day's shift and the part-time weekly gap accompany overtime."""
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(1))
    shift = ShiftWorkEvent(date(2026, 3, 10), supplement_amount=Decimal(2))
    bands = CCNLOvertimeBands().placing(
        (overtime, shift), Weekday.SATURDAY, Decimal(15)
    )
    assert bands.day.overtime == (overtime,)
    assert bands.day.shifts == (shift,)
    assert bands.day.rest_day == Weekday.SATURDAY
    assert bands.day.supplementary_week == Decimal(15)


def test_of_run_carries_request_facts() -> None:
    """A three-day part-time pattern is vertical against a six-day week."""
    event = OvertimeEvent(date(2026, 3, 10), Decimal(1))
    ctx = context(
        "autoscuole-unasca", "2", event, roles=frozenset({"istruttore_guida"})
    )
    request = replace(
        ctx.request,
        weekly_hours=WeeklyHours(Decimal(24)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        full_time_week_days=6,
        work_pattern=WorkPattern(tuple(Decimal(x) for x in (8, 8, 8, 0, 0, 0, 0))),
        weekly_rest_day=Weekday.SATURDAY,
    )
    bands = CCNLOvertimeBands.of_run(replace(ctx, request=request))
    assert bands.headcount == 10
    assert bands.patterned is True
    assert bands.day.overtime == (event,)
    assert bands.day.rest_day == Weekday.SATURDAY
    assert bands.day.supplementary_week == Decimal(16)
    assert any(b.role == "istruttore_guida" for b in bands.bands)


def test_of_run_compares_pattern_against_stated_full_week() -> None:
    """Five days are vertical when full time is six days."""
    ctx = context("autoscuole-unasca", "2")
    request = replace(
        ctx.request,
        full_time_week_days=6,
        work_pattern=WorkPattern(tuple(Decimal(x) for x in (4, 4, 4, 4, 4, 0, 0))),
    )
    assert CCNLOvertimeBands.of_run(replace(ctx, request=request)).patterned is True


def test_of_run_uses_competence_year_without_a_ruleset() -> None:
    """A contract without a ruleset uses the competence year as version."""
    ctx = context("autoscuole-unasca", "2")
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    bands = CCNLOvertimeBands.of_run(
        replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    )
    assert bands.version == "2026"


def test_missing_role_error_identifies_feature_and_contract() -> None:
    """A missing role is a structured overtime error scoped to the CCNL."""
    event = OvertimeEvent(date(2026, 3, 10), Decimal(1), kind=OvertimeKind.NIGHT)
    bands = CCNLOvertimeBands.of_run(
        context("autoscuole-unasca", "2", event, roles=None)
    )
    with pytest.raises(MissingRequiredFactError) as caught:
        bands.require_roles(event)
    assert caught.value.feature == "overtime"
    assert caught.value.ruleset == "autoscuole-unasca"
