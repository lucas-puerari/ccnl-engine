"""The contribution exemption of a run, through the public facade.

A commercio 4 worker hired on 1 January 2026, terziario above fifteen
employees: employer contributions 537.22 on a base of 1,784, of which
0.83333% (14.87) is the continuing training and the FIS no exemption cuts
(INPS circ. 82/2026 p. 5).  The young measure exempts the other 522.35 up
to 500.00 (DL 60/2024 art. 22), 70% of it without a net headcount growth.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
    MothersExemption,
)
from italian_payroll_engine.contribution.exemption.mothers.services import (
    MOTHERS_COMPONENT,
)
from italian_payroll_engine.contribution.exemption.services import (
    EXEMPTION_COMPONENT,
    OTHER_RUN,
    ExemptionRun,
    exemption_decisions,
    exemption_run,
    with_exemption,
)
from italian_payroll_engine.contribution.exemption.social.services import (
    SOCIAL_EMPLOYEE,
    SOCIAL_EMPLOYER,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.fund.solidarity.services import (
    EMPLOYER_COMPONENT as SOLIDARITY_EMPLOYER,
)
from italian_payroll_engine.fund.solidarity.services import (
    FIXED_COMPONENT as SOLIDARITY_FIXED,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
)
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.sector.loaders import load_year_rules
from tests.unit.italian_payroll_engine.builders import run_context
from tests.unit.italian_payroll_engine.contribution.exemption.builders import (
    exemption_context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.rate.models import InpsRates

_HIRED = date(2026, 1, 1)


_BREAKDOWN = ContributionBreakdown(Decimal(100), Decimal(300), ())
_RUN = ExemptionRun(
    measure=ContributionExemption(ExemptionMeasure.YOUNG, _HIRED).measure,
    share=Decimal(1),
    cap=Decimal(500),
    code="EG35",
)


def test_a_separate_run_takes_none() -> None:
    """A tredicesima run leaves the cap to the regular run of the month."""
    cut, issues = with_exemption(replace(_RUN, monthly=False), None, None, _BREAKDOWN)
    assert cut is _BREAKDOWN
    assert [i.code for i in issues] == [OTHER_RUN]
    assert [i.capability for i in issues] == ["contribution_exemption"]


def test_nothing_to_cut() -> None:
    """No exemption, or no employer contribution: unchanged, no issue."""
    assert with_exemption(None, None, None, _BREAKDOWN) == (_BREAKDOWN, ())
    empty = ContributionBreakdown(Decimal(0), Decimal(0), ())
    assert with_exemption(_RUN, None, None, empty) == (empty, ())


def test_all_excluded_leaves_nothing_to_exempt() -> None:
    """A base whose whole contribution is excluded exempts nothing."""
    inps = load_year_rules(2026, TaxSector.TERZIARIO, 20).inps
    assert inps is not None
    breakdown = ContributionBreakdown(
        Decimal(0),
        Decimal("8.33"),
        (
            ContributionComponent(
                "non_ivs_employer", Decimal(1000), Decimal(1), Decimal("8.33")
            ),
        ),
    )
    assert with_exemption(_RUN, inps, None, breakdown) == (breakdown, ())


def _young(start: date = _HIRED) -> ContributionExemption:
    return ContributionExemption(ExemptionMeasure.YOUNG, start)


@pytest.mark.parametrize(
    ("period", "start", "cap"),
    [
        (None, _HIRED, "500.00"),
        (EmploymentPeriod(date(2026, 1, 11)), _HIRED, "338.52"),
        (EmploymentPeriod(_HIRED, date(2026, 1, 10)), _HIRED, "161.20"),
        (EmploymentPeriod(date(2025, 1, 1)), date(2026, 1, 31), "16.12"),
        (EmploymentPeriod(_HIRED, date(2026, 2, 10)), _HIRED, "500.00"),
    ],
    ids=[
        "no-period",
        "hired-on-the-11th",
        "left-on-the-10th",
        "last-day",
        "leaves-next-month",
    ],
)
def test_the_cap_follows_the_days_covered(
    period: EmploymentPeriod | None, start: date, cap: str
) -> None:
    """500 / 31 = 16.12 a day: 21 days 338.52, 10 days 161.20, one day 16.12."""
    ctx = exemption_context(
        contribution_exemption=_young(start), employment_period=period
    )

    run = exemption_run(ctx)

    assert run is not None
    assert run.cap == Decimal(cap)


def test_a_hire_on_the_last_day_of_the_measure_is_taken() -> None:
    """DL 60/2024 art. 22: hires "until" 30 April 2026, that day included."""
    ctx = exemption_context(
        date(2026, 4, 1), contribution_exemption=_young(date(2026, 4, 30))
    )
    assert exemption_run(ctx) is not None


@pytest.mark.parametrize(
    ("run_kind", "monthly"),
    [(RunKind.TERMINATION, True), (RunKind.THIRTEENTH, False)],
)
def test_only_the_month_s_run_carries_the_cap(run_kind: RunKind, monthly: bool) -> None:
    """The cap is that of the denuncia: a tredicesima run takes none."""
    ctx = exemption_context(run_kind=run_kind, contribution_exemption=_young())
    run = exemption_run(ctx)
    assert run is not None
    assert run.monthly is monthly


def test_a_rejection_names_the_feature() -> None:
    """The error of an excluded worker is about the exemption."""
    ctx = exemption_context(
        contribution_exemption=_young(), contract_type=Apprentice(0, "livelli_2_5")
    )
    with pytest.raises(InvalidInputError) as caught:
        exemption_run(ctx)
    assert caught.value.feature == "contribution_exemption"


def _terziario() -> InpsRates:
    inps = load_year_rules(2026, TaxSector.TERZIARIO, 20).inps
    assert inps is not None
    return inps


def test_without_the_non_ivs_component_the_whole_rate_is_eligible() -> None:
    """No base to cut the excluded 0.83333% from: 100.00 all exempted."""
    breakdown = ContributionBreakdown(Decimal(0), Decimal(100), ())

    cut, _ = with_exemption(_RUN, _terziario(), None, breakdown)

    assert cut.employer == 0


def test_the_solidarity_fund_is_not_exempted() -> None:
    """300.00 less the fund's 20.00 and 5.00: 275.00 exempted, 25.00 left."""
    funds = tuple(
        ContributionComponent(name, Decimal(1000), Decimal(0), Decimal(amount))
        for name, amount in ((SOLIDARITY_EMPLOYER, 20), (SOLIDARITY_FIXED, 5))
    )
    breakdown = ContributionBreakdown(Decimal(0), Decimal(300), funds)

    cut, _ = with_exemption(_RUN, _terziario(), None, breakdown)

    assert cut.employer == Decimal(25)


def _cut_breakdown() -> ContributionBreakdown:
    """Build a breakdown carrying 40.00 of exemption among other components.

    Returns:
        The breakdown.
    """
    return ContributionBreakdown(
        Decimal(0),
        Decimal(60),
        (
            ContributionComponent(
                "ivs_employer", Decimal(1000), Decimal("0.1"), Decimal(100)
            ),
            ContributionComponent(
                EXEMPTION_COMPONENT, Decimal(40), Decimal(-1), Decimal(-40)
            ),
        ),
    )


@pytest.mark.parametrize(
    ("breakdown", "amount"),
    [(_cut_breakdown(), Decimal(40)), (_BREAKDOWN, Decimal(0))],
    ids=["posted", "no-posting"],
)
def test_the_decision_reports_the_amount_exempted(
    breakdown: ContributionBreakdown, amount: Decimal
) -> None:
    """Trace the amount posted, or zero, and the admitted measure's terms."""
    ctx = exemption_context(contribution_exemption=_young())

    (decision,) = exemption_decisions(ctx, breakdown)

    assert decision.amount == amount
    assert decision.rule_version == "2026"
    assert decision.status is CalculationStatus.FINAL
    # DL 60/2024 art. 22 and INPS circ. 90/2025: full share, standard cap and code.
    assert decision.inputs == {
        "measure": "young",
        "share": "1",
        "cap": "500.00",
        "code": "EG35",
    }


def test_the_mothers_decision_follows_the_exemption() -> None:
    """A mother with an admitted hire has both decisions."""
    ctx = exemption_context(
        contribution_exemption=_young(),
        mothers_exemption=MothersExemption(date(2015, 4, 2)),
    )

    decisions = exemption_decisions(ctx, _cut_breakdown())

    assert [d.reason_code for d in decisions] == [
        "contribution_exemption_applied",
        "mothers_ivs_exemption_applied",
    ]


@pytest.mark.parametrize(
    ("agreement", "level", "facts", "postings", "employer", "reason", "amount"),
    [
        (
            "commercio-confcommercio",
            "4",
            {"mothers_exemption": MothersExemption(date(2015, 4, 2))},
            ((MOTHERS_COMPONENT, -90),),
            200,
            "mothers_ivs_exemption_applied",
            90,
        ),
        (
            "cooperative-sociali",
            "B",
            {"type_b_disadvantaged": True},
            ((SOCIAL_EMPLOYEE, -90), (SOCIAL_EMPLOYER, -200)),
            0,
            "social_coop_relief_applied",
            290,
        ),
    ],
    ids=["mothers-ivs", "type-b-cooperative"],
)
def test_other_exemptions_trace_their_postings_without_an_admitted_hire_measure(
    agreement: str,
    level: str,
    facts: dict[str, object],
    postings: tuple[tuple[str, int], ...],
    employer: int,
    reason: str,
    amount: int,
) -> None:
    """Trace 90 of employee IVS or both cooperative shares (90 + 200)."""
    ctx = run_context(agreement, level, month=1, **facts)
    breakdown = ContributionBreakdown(
        Decimal(0),
        Decimal(employer),
        tuple(
            ContributionComponent(name, Decimal(-posted), Decimal(-1), Decimal(posted))
            for name, posted in postings
        ),
    )

    (decision,) = exemption_decisions(ctx, breakdown)

    assert decision.reason_code == reason
    assert decision.amount == Decimal(amount)
