"""Who may take the exemption, in which months, and what a run posts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
)
from italian_payroll_engine.contribution.exemption.services import (
    EXCLUSION_UNKNOWN,
    EXEMPTION_COMPONENT,
    OTHER_RUN,
    ExemptionRun,
    exempted,
    exemption_decisions,
    exemption_run,
    with_exemption,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WeeklyHours
from italian_payroll_engine.period.step.services import run_amounts, run_events
from italian_payroll_engine.run.types import RunKind
from tests.unit.italian_payroll_engine.builders import run_context
from tests.unit.italian_payroll_engine.contribution.exemption.builders import (
    exemption_context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _PeriodAmounts
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2026, 1, 1)
#: Commercio 4: 537.22 on 1,784, of which 0.83333% (14.87) is never cut.
_BREAKDOWN = ContributionBreakdown(
    Decimal("163.95"),
    Decimal("537.22"),
    (
        ContributionComponent(
            "non_ivs_employer",
            Decimal(1784),
            Decimal("0.0630"),
            Decimal("112.39"),
        ),
    ),
)


def _exemption(
    measure: ExemptionMeasure = ExemptionMeasure.YOUNG,
    start: date = _HIRED,
    share: str = "1",
) -> ContributionExemption:
    return ContributionExemption(measure, start, Decimal(share))


@pytest.mark.parametrize(
    ("inps", "category", "exemption", "reason"),
    [
        (
            None,
            None,
            _exemption(),
            "the exemptions are for private employers, not domestic work",
        ),
        (
            SimpleNamespace(public_funds=object()),
            None,
            _exemption(),
            "the exemptions are for private employers, not domestic work",
        ),
        (
            SimpleNamespace(public_funds=None),
            WorkerCategory.DIRIGENTE,
            _exemption(ExemptionMeasure.ZES),
            "the zes exemption excludes the dirigenti",
        ),
        (
            SimpleNamespace(public_funds=None),
            None,
            _exemption(start=date(2026, 5, 1)),
            "the young exemption takes hires until 2026-04-30",
        ),
    ],
)
def test_an_excluded_worker_or_hire_is_refused(
    inps: object,
    category: WorkerCategory | None,
    exemption: ContributionExemption,
    reason: str,
) -> None:
    """Domestic and public work, dirigenti and late hires."""
    ctx: Any = exemption_context(date(2026, 5, 1), contribution_exemption=exemption)
    ctx.contract.year_rules.inps = inps
    ctx.worker_category = category

    with pytest.raises(InvalidInputError) as error:
        exemption_run(ctx)

    assert str(error.value) == f"Employment.contribution_exemption: {reason}"


def test_a_dirigente_may_take_the_women_exemption() -> None:
    """The measure for women admits every category."""
    ctx: Any = exemption_context(
        contribution_exemption=_exemption(ExemptionMeasure.WOMEN)
    )
    ctx.worker_category = WorkerCategory.DIRIGENTE

    run = exemption_run(ctx)

    assert run is not None
    assert run.code == "ED25"


def test_no_exemption_stated_gives_none() -> None:
    """A worker without a measure has no run of it."""
    assert exemption_run(exemption_context()) is None


@pytest.mark.parametrize(
    ("competence", "period", "covered"),
    [
        # Hired on 1 January 2026 for 24 months: December 2027 is the last.
        (date(2027, 12, 1), None, True),
        (date(2028, 1, 1), None, False),
        (date(2025, 12, 1), None, False),
        (date(2026, 3, 1), EmploymentPeriod(_HIRED, date(2026, 2, 28)), False),
        (date(2026, 3, 1), EmploymentPeriod(_HIRED, date(2026, 3, 1)), True),
    ],
)
def test_the_exemption_covers_its_months_within_the_employment(
    competence: date, period: EmploymentPeriod | None, covered: bool
) -> None:
    """24 months from the hire, and none after the employment ended."""
    ctx = exemption_context(
        competence,
        contribution_exemption=_exemption(),
        employment_period=period,
    )

    run = exemption_run(ctx)

    assert (run is not None) is covered
    if run is not None and period is None:
        # The final December includes the 31st, so it takes the full cap.
        assert run.cap == Decimal("500.00")


@pytest.mark.parametrize(
    ("competence", "covered"),
    [(date(2026, 12, 1), True), (date(2027, 1, 1), False)],
    ids=["twelfth-month", "thirteenth-month"],
)
def test_the_fixed_term_mothers_exemption_lasts_twelve_months(
    competence: date, covered: bool
) -> None:
    """L. 199/2025 art. 1 c. 212: 12 months from a fixed-term hire."""
    ctx = exemption_context(
        competence,
        contract_type=FixedTerm(planned_months=18),
        contribution_exemption=_exemption(ExemptionMeasure.MOTHERS),
        employment_period=EmploymentPeriod(_HIRED),
    )

    assert (exemption_run(ctx) is not None) is covered


@pytest.mark.parametrize("category", [None, WorkerCategory.OPERAIO])
def test_a_rate_table_without_the_excluded_part_exempts_nothing(
    category: WorkerCategory | None,
) -> None:
    """The run says so, and its employer contributions stay whole."""
    run = ExemptionRun(ExemptionMeasure.YOUNG, Decimal(1), Decimal(500), "EG35")

    cut, issues = with_exemption(run, None, category, _BREAKDOWN)

    assert cut is _BREAKDOWN
    (issue,) = issues
    assert issue.code == EXCLUSION_UNKNOWN
    assert issue.capability == "contribution_exemption"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.RULE
    assert issue.message == (
        "contribution_exemption: the rate table does not say which part of the "
        "rate of the worker's category the exemption excludes; none is applied"
    )


def _commercio(**fields: Any) -> RunContext:  # noqa: ANN401
    return run_context("commercio-confcommercio", "4", **fields)


def test_the_monthly_cap_is_proportional_to_part_time_hours() -> None:
    """The full monthly 500.00 cap at 20 of 40 weekly hours is 250.00."""
    ctx = _commercio(
        contribution_exemption=_exemption(),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    run = exemption_run(ctx)

    assert run is not None
    assert run.cap == Decimal("250.00")


@pytest.fixture(scope="module")
def amounts() -> _PeriodAmounts:
    """Give the amounts of a run without exemption and without issues.

    Returns:
        The amounts, their employer total that of the breakdown.
    """
    ctx = _commercio()
    run = run_amounts(ctx, run_events(ctx).totals)
    return replace(run.amounts, issues=(), inps_employer=_BREAKDOWN.employer)


@pytest.mark.parametrize(
    ("share", "exempt", "left"),
    [
        # 70% of 522.35 is 365.645.
        ("0.7", "365.65", "171.57"),
        # All of 522.35, cut to the cap of the month.
        ("1", "500.00", "37.22"),
    ],
)
def test_the_run_pays_its_employer_contributions_less_the_exemption(
    amounts: _PeriodAmounts, share: str, exempt: str, left: str
) -> None:
    """537.22 less 14.87 is eligible; the measure takes its share up to 500."""
    ctx = _commercio(contribution_exemption=_exemption(share=share))

    after, breakdown = exempted(ctx, amounts, _BREAKDOWN)

    assert breakdown.components[-1] == ContributionComponent(
        EXEMPTION_COMPONENT,
        Decimal("522.35"),
        -Decimal(share),
        -Decimal(exempt),
    )
    assert after.inps_employer == breakdown.employer == Decimal(left)
    assert after.issues == ()


def test_the_run_uses_the_excluded_rate_for_its_worker_category(
    amounts: _PeriodAmounts,
) -> None:
    """At 1% excluded, 70% of (537.22 - 17.84) is 363.57, leaving 173.65."""
    ctx = _commercio(
        category=WorkerCategory.IMPIEGATO,
        contribution_exemption=_exemption(share="0.7"),
    )
    rules = ctx.contract.year_rules
    assert rules.inps is not None
    exclusion = rules.inps.relief_excluded
    assert exclusion is not None
    rates = rules.inps.model_copy(
        update={
            "relief_excluded": exclusion.model_copy(
                update={"rate_by_category": {WorkerCategory.IMPIEGATO: Decimal("0.01")}}
            )
        }
    )
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, year_rules=rules.model_copy(update={"inps": rates})
        ),
    )

    after, breakdown = exempted(ctx, amounts, _BREAKDOWN)

    assert after.inps_employer == breakdown.employer == Decimal("173.65")


def test_a_run_without_exemption_is_left_as_it_is(amounts: _PeriodAmounts) -> None:
    """The same objects come back and nothing is traced."""
    after, breakdown = exempted(_commercio(), amounts, _BREAKDOWN)

    assert after is amounts
    assert breakdown is _BREAKDOWN
    assert exemption_decisions(_commercio(), _BREAKDOWN) == ()


def test_a_separate_run_keeps_its_contributions_and_says_why(
    amounts: _PeriodAmounts,
) -> None:
    """The cap belongs to the regular run of the month."""
    ctx: Any = exemption_context(
        run_kind=RunKind.THIRTEENTH, contribution_exemption=_exemption()
    )
    ctx.contract.year_rules.inps.relief_excluded = None

    after, breakdown = exempted(ctx, amounts, _BREAKDOWN)

    assert breakdown is _BREAKDOWN
    assert after.inps_employer == Decimal("537.22")
    assert [i.code for i in after.issues] == [OTHER_RUN]
