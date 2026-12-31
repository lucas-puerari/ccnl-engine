"""Direct checks of the hourly weather-stop base and full-time schedule."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.weather.services import weather_terms
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.mutation.italian_payroll_engine.compensation.allowance.hourly import (
    test_hourly as hourly_cases,
)
from tests.mutation.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal


@pytest.fixture
def context() -> RunContext:
    """Use an hourly run with weather-stop rules.

    Returns:
        The March run context of the hourly construction worker.
    """
    request = replace(
        _req(3, slug="edilizia-ance", level="3"),
        ordinary_hours_worked=ContributableHours(_D(120)),
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize("missing", ["work", "insured", "weather", "spec", "hourly"])
def test_weather_requires_hourly_pay_and_a_clause(
    context: RunContext, missing: str
) -> None:
    """Absent rules or a non-hourly run cannot produce terms."""
    ccnl = context.contract.ccnl
    work = ccnl.work_rules
    assert work is not None
    assert work.insured_absence is not None
    insured = (
        work.insured_absence.model_copy(update={"weather_stop": None})
        if missing == "weather"
        else work.insured_absence
    )
    work = work.model_copy(
        update={"insured_absence": None if missing == "insured" else insured}
    )
    params = (
        ccnl.parameters.model_copy(update={"hourly_pay": None})
        if missing == "spec"
        else ccnl.parameters
    )
    ccnl = ccnl.model_copy(
        update={"work_rules": None if missing == "work" else work, "parameters": params}
    )
    ctx = replace(
        context,
        contract=replace(context.contract, ccnl=ccnl),
        proration=replace(context.proration, hourly=None)
        if missing == "hourly"
        else context.proration,
    )
    assert weather_terms(ctx) is None


@pytest.mark.parametrize(
    (
        "with_level",
        "with_role",
        "fixed",
        "weekly",
        "week_days",
        "gross",
        "tfr",
        "hours",
    ),
    [
        (True, True, False, None, None, 15, 12, 38),
        (False, False, False, None, None, 13, 12, 40),
        (True, False, True, 36, 6, 16, 15, 36),
    ],
)
def test_week_precedence_and_eligible_hour_pay(
    context: RunContext,
    *,
    with_level: bool,
    with_role: bool,
    fixed: bool,
    weekly: int | None,
    week_days: int | None,
    gross: int,
    tfr: int,
    hours: int,
) -> None:
    """10 base + 1 seniority + 1 outside TFR, then 1, 2 or 3 for each due share."""
    ccnl = context.contract.ccnl
    spec = ccnl.parameters.hourly_pay
    assert spec is not None
    template = spec.percentages[0]
    percentages = (
        template.model_copy(
            update={"rate": hourly_cases._series(".1"), "tfr_relevant": True}
        ),
        template.model_copy(
            update={
                "rate": hourly_cases._series(".2"),
                "role": "qualified",
                "tfr_relevant": False,
            }
        ),
        template.model_copy(
            update={
                "rate": hourly_cases._series(".3"),
                "fixed_term_years": 2,
                "tfr_relevant": True,
            }
        ),
    )
    spec = spec.model_copy(
        update={
            "percentages": percentages,
            "weekly_hours_by_level": {"3": _D(38)} if with_level else {},
        }
    )
    params = ccnl.parameters.model_copy(update={"hourly_pay": spec})
    outside = Allowance(
        code="outside",
        description="Outside TFR",
        monthly=hourly_cases._series("173"),
        tfr_relevant=False,
    )
    full = MonthlyPayChain(_D(1730), _D(173), ((outside, _D(173)),))
    request = replace(
        context.request,
        roles=frozenset({"qualified"}) if with_role else frozenset(),
        contract_type=FixedTerm(qualifying_years=2)
        if fixed
        else context.request.contract_type,
        full_time_weekly_hours=None if weekly is None else WeeklyHours(_D(weekly)),
        full_time_week_days=week_days,
    )
    result = weather_terms(
        replace(
            context,
            full_time_chain=full,
            request=request,
            contract=replace(
                context.contract, ccnl=ccnl.model_copy(update={"parameters": params})
            ),
        )
    )
    assert result is not None
    assert (result.hour, result.tfr_hour, result.weekly_hours) == (
        _D(gross),
        _D(tfr),
        _D(hours),
    )
    assert (result.week_days, result.day) == (week_days or 5, date(2026, 3, 1))
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.insured_absence is not None
    assert result.rules is ccnl.work_rules.insured_absence.weather_stop
