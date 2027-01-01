"""Who takes the cut of the building contributions, and what the run says."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.contribution.building.services import (
    BUILDING_COMPONENT,
    BUILDING_RATE_UNKNOWN,
    BUILDING_REDUCTION_UNKNOWN,
    building_decisions,
    building_reduced,
)
from italian_payroll_engine.contribution.exemption.services import (
    EXEMPTION_COMPONENT,
)
from italian_payroll_engine.contribution.exemption.social.services import (
    SOCIAL_EMPLOYER,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.step.services import run_amounts, run_events
from italian_payroll_engine.regime.models import EmployerActivity
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _PeriodAmounts
    from italian_payroll_engine.period.context.services import RunContext


def _component(name: str, rate: str, amount: str) -> ContributionComponent:
    return ContributionComponent(
        name, Decimal("1870.00"), Decimal(rate), Decimal(amount)
    )


#: 10.47% of 1,870 is 195.79; less 0.30% (5.61) 190.18, and 11.50% of it 21.87.
_BREAKDOWN = ContributionBreakdown(
    employee=Decimal("177.46"),
    employer=Decimal("641.04"),
    components=(
        _component("ivs_employer", "0.2381", "445.25"),
        _component("non_ivs_employer", "0.1047", "195.79"),
    ),
)


def _ctx(
    ccnl: str = "edilizia-ance",
    level: str = "1",
    *,
    stated: bool | None = True,
    activity: EmployerActivity | None = None,
    **fields: Any,  # noqa: ANN401
) -> RunContext:
    employer = EmployerProfile(
        headcount=Headcount(20), building_reduction=stated, activity=activity
    )
    fields.setdefault("category", WorkerCategory.OPERAIO)
    return run_context(ccnl, level, month=5, employer=employer, **fields)


@pytest.fixture(scope="module")
def amounts() -> _PeriodAmounts:
    """Give the amounts of a run, with no issue and the employer total above.

    Returns:
        The amounts.
    """
    ctx = _ctx(stated=False)
    run = run_amounts(ctx, run_events(ctx).totals)
    return replace(run.amounts, issues=(), inps_employer=_BREAKDOWN.employer)


def _cut(ctx: RunContext, amounts: _PeriodAmounts) -> None:
    after, breakdown = building_reduced(ctx, amounts, _BREAKDOWN)

    assert breakdown.components[-1].name == BUILDING_COMPONENT
    assert breakdown.employer == Decimal("619.17")
    assert after.inps_employer == Decimal("619.17")
    assert after.issues == ()


@pytest.mark.parametrize(
    ("ccnl", "activity"),
    [
        ("edilizia-ance", None),
        ("edilizia-artigianato-cna", EmployerActivity.CONSTRUCTION),
    ],
)
def test_the_admitted_firm_pays_less_for_its_operaio(
    amounts: _PeriodAmounts, ccnl: str, activity: EmployerActivity | None
) -> None:
    """641.04 - 21.87 = 619.17, industry and craft construction."""
    _cut(_ctx(ccnl, activity=activity), amounts)


@pytest.mark.parametrize(
    "facts",
    [
        {"stated": False},
        {
            "weekly_hours": WeeklyHours(Decimal(20)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
        },
    ],
)
def test_the_cut_is_of_the_full_time_operaio_of_an_admitted_firm(
    amounts: _PeriodAmounts, facts: dict[str, Any]
) -> None:
    """Else the contributions and the issues are as they were."""
    after = building_reduced(_ctx(**facts), amounts, _BREAKDOWN)

    assert after == (amounts, _BREAKDOWN)


def test_an_impiegato_takes_no_cut(amounts: _PeriodAmounts) -> None:
    """The cut is of the operai."""
    ctx = replace(_ctx(), worker_category=WorkerCategory.IMPIEGATO)

    assert building_reduced(ctx, amounts, _BREAKDOWN) == (amounts, _BREAKDOWN)


def test_an_apprentice_takes_no_cut(amounts: _PeriodAmounts) -> None:
    """The rates of an apprentice are already reduced by law."""
    ctx = _ctx()
    apprentice = Apprentice(months_elapsed=3, track="professionalizzante")
    ctx = replace(ctx, request=replace(ctx.request, contract_type=apprentice))

    assert building_reduced(ctx, amounts, _BREAKDOWN) == (amounts, _BREAKDOWN)


@pytest.mark.parametrize("relief", [EXEMPTION_COMPONENT, SOCIAL_EMPLOYER])
def test_another_relief_admits_no_cut(amounts: _PeriodAmounts, relief: str) -> None:
    """The exemptions cannot be added to another reduction."""
    breakdown = replace(
        _BREAKDOWN,
        components=(*_BREAKDOWN.components, _component(relief, "-0.01", "-18.70")),
    )

    assert building_reduced(_ctx(), amounts, breakdown) == (amounts, breakdown)


def test_a_firm_that_does_not_say_is_noticed(amounts: _PeriodAmounts) -> None:
    """The cost shown takes no cut."""
    after, breakdown = building_reduced(_ctx(stated=None), amounts, _BREAKDOWN)

    assert breakdown == _BREAKDOWN
    assert after.inps_employer == Decimal("641.04")
    (issue,) = after.issues
    assert issue == BUILDING_REDUCTION_UNKNOWN
    assert issue.code == "building_reduction_unknown"
    assert issue.fact == "building_reduction"
    assert issue.blocks is False


def test_a_year_without_its_decree_is_noticed(amounts: _PeriodAmounts) -> None:
    """The rate of the year is not in the rules."""
    ctx = _ctx()
    rules = ctx.contract.year_rules
    assert rules.inps is not None
    inps = rules.inps.model_copy(update={"building_reduction": None})
    year_rules = rules.model_copy(update={"inps": inps})
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=year_rules))

    after, breakdown = building_reduced(ctx, amounts, _BREAKDOWN)

    assert breakdown == _BREAKDOWN
    assert after.issues == (BUILDING_RATE_UNKNOWN,)


@pytest.mark.parametrize(
    ("ccnl", "level", "activity"),
    [
        ("metalmeccanico-federmeccanica", "C3", None),
        ("metalmeccanico-artigianato", "4", None),
        ("edilizia-artigianato-cna", "1", EmployerActivity.STONE_WORKING),
    ],
)
def test_a_firm_that_is_not_a_building_one_cannot_state_the_cut(
    amounts: _PeriodAmounts,
    ccnl: str,
    level: str,
    activity: EmployerActivity | None,
) -> None:
    """Without the statement its contributions stay as they are."""
    refused = _ctx(ccnl, level, activity=activity)
    silent = _ctx(ccnl, level, stated=None, activity=activity)

    with pytest.raises(InvalidInputError, match="is for building firms") as error:
        building_reduced(refused, amounts, _BREAKDOWN)
    assert error.value.feature == "inps_employer"
    assert building_reduced(silent, amounts, _BREAKDOWN) == (amounts, _BREAKDOWN)


def test_the_cut_is_traced_with_its_base_and_share() -> None:
    """190.18 at 11.50%: 21.87."""
    ctx = _ctx()
    breakdown = replace(
        _BREAKDOWN,
        components=(
            ContributionComponent(
                BUILDING_COMPONENT,
                Decimal("190.18"),
                Decimal("-0.1150"),
                Decimal("-21.87"),
            ),
        ),
    )

    (decision,) = building_decisions(ctx, breakdown)

    assert decision.capability == "inps_employer"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "building_reduction_applied"
    assert decision.rule == "dl-244-1995-art29-c2"
    assert decision.rule_version == "2026"
    assert decision.inputs == {"base": "190.18", "share": "0.1150"}
    assert decision.amount == Decimal("21.87")
    assert building_decisions(ctx, _BREAKDOWN) == ()
