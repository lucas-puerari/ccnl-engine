"""The zero contributions of a disadvantaged worker of a type-B social coop.

L. 381/1991 art. 4 c. 3 (CCNL cooperative sociali 2025, allegato, PDF p.
248, sha256 3ed1d09098959f8b7fb50da86d4f6f1bf3a22023bf1d8852614899ed88919440):
"Le aliquote complessive della contribuzione [...] dovute dalle cooperative
sociali, relativamente alla retribuzione corrisposta alle persone
svantaggiate [...] sono ridotte a zero"; INPS circ. 296/1992: "che comprende
anche la quota a carico del lavoratore".  Both totals fall to zero and the
taxable income rises by the employee share no longer withheld.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.contribution.exemption.inputs import MothersExemption
from italian_payroll_engine.contribution.exemption.social.services import (
    ZERO_RELIEF,
    SocialRelief,
    social_decisions,
    social_relief,
    with_social_relief,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.decision.models import CalculationStatus
from tests.unit.italian_payroll_engine.contribution.exemption.builders import (
    exemption_context,
)


def test_the_breakdown_is_unchanged_without_the_relief() -> None:
    """The pure function leaves a breakdown alone when the run has no relief."""
    breakdown = ContributionBreakdown(
        employee=Decimal("10.00"), employer=Decimal("30.00"), components=()
    )
    assert with_social_relief(None, breakdown) is breakdown
    cut = with_social_relief(ZERO_RELIEF, breakdown)
    assert (cut.employee, cut.employer) == (Decimal(0), Decimal(0))
    assert [c.amount for c in cut.components] == [Decimal("-10.00"), Decimal("-30.00")]


@pytest.mark.parametrize(
    ("facts", "domestic", "field"),
    [
        (
            {"type_b_disadvantaged": True, "type_b_detainee": True},
            False,
            "type_b_detainee",
        ),
        ({"type_b_disadvantaged": True}, True, "type_b_disadvantaged"),
        ({"type_b_detainee": True}, True, "type_b_detainee"),
        (
            {
                "type_b_disadvantaged": True,
                "mothers_exemption": MothersExemption(date(2015, 4, 2)),
            },
            False,
            "type_b_disadvantaged",
        ),
    ],
    ids=["both-facts", "domestic", "domestic-detainee", "another-exemption"],
)
def test_a_rejection_names_the_field_and_the_feature(
    facts: dict[str, object], domestic: bool, field: str
) -> None:
    """Each rejection names the stated fact and the exemption feature."""
    ctx = exemption_context(**facts)  # type: ignore[arg-type]
    if domestic:
        ctx.contract.year_rules.inps = None  # type: ignore[misc]
    with pytest.raises(InvalidInputError, match=field) as caught:
        social_relief(ctx)
    assert caught.value.feature == "contribution_exemption"


@pytest.mark.parametrize(
    ("disadvantaged", "detainee", "share", "excluded_rate", "rule"),
    [
        (True, False, Decimal(1), Decimal(0), "l-381-1991-art4-c3"),
        (False, True, Decimal("0.95"), Decimal("0.0030"), "dm-148-2014-art8"),
    ],
    ids=["disadvantaged", "detainee"],
)
def test_the_worker_fact_selects_the_relief(
    disadvantaged: bool,
    detainee: bool,
    share: Decimal,
    excluded_rate: Decimal,
    rule: str,
) -> None:
    """The two statutory worker categories have different relief rates."""
    ctx = exemption_context(
        type_b_disadvantaged=disadvantaged, type_b_detainee=detainee
    )

    assert social_relief(ctx) == SocialRelief(share, excluded_rate, rule)


def _component(name: str, base: int, amount: int) -> ContributionComponent:
    return ContributionComponent(name, Decimal(base), Decimal("0.1"), Decimal(amount))


def test_the_excluded_rate_is_taken_on_the_full_base() -> None:
    """600.00 less 0.30% of the 2,000 non-IVS base = 594.00; 95% is 564.30."""
    breakdown = ContributionBreakdown(
        Decimal(100),
        Decimal(600),
        (
            _component("ivs_employer", 1000, 400),
            _component("non_ivs_employer", 2000, 200),
        ),
    )
    relief = SocialRelief(Decimal("0.95"), Decimal("0.0030"), "dm-148-2014-art8")

    employee, employer = with_social_relief(relief, breakdown).components[-2:]

    assert (employee.base, employee.rate, employee.amount) == (
        Decimal(100),
        Decimal("-0.95"),
        Decimal(-95),
    )
    assert (employer.base, employer.amount) == (Decimal(594), Decimal("-564.30"))
    assert employee.name == "social_coop_employee_relief"
    assert employer.name == "social_coop_employer_relief"
    assert employer.rate == Decimal("-0.95")


def test_the_excluded_contribution_is_not_cut() -> None:
    """When the only employer charge is 0.30% of 100, the eligible base is zero."""
    excluded = ContributionComponent(
        "non_ivs_employer", Decimal(100), Decimal("0.0030"), Decimal("0.30")
    )
    breakdown = ContributionBreakdown(Decimal(0), Decimal("0.30"), (excluded,))
    relief = SocialRelief(Decimal("0.95"), Decimal("0.0030"), "dm-148-2014-art8")

    cut = with_social_relief(relief, breakdown)

    assert cut.components[-1].base == 0
    assert cut.employer == Decimal("0.30")


def test_without_a_full_base_nothing_is_left_out() -> None:
    """No non-IVS component: the excluded rate has no base, 100.00 all cut."""
    breakdown = ContributionBreakdown(Decimal(0), Decimal(100), ())
    relief = SocialRelief(Decimal(1), Decimal("0.5"), "rule")
    assert with_social_relief(relief, breakdown).employer == 0


def test_an_uncut_breakdown_is_traced_as_zero() -> None:
    """Without the two components the decision reports nothing cut."""
    ctx = exemption_context(type_b_disadvantaged=True)
    breakdown = ContributionBreakdown(Decimal(0), Decimal(0), ())

    (decision,) = social_decisions(ctx, breakdown)

    assert decision.inputs == {"employee": "0", "employer": "0"}
    assert decision.amount == 0


def test_the_decision_reports_both_cuts_as_positive_savings() -> None:
    """The current fiscal rule traces 10.00 + 30.00 of contributions saved."""
    ctx = exemption_context(date(2025, 6, 1), type_b_disadvantaged=True)
    breakdown = ContributionBreakdown(
        Decimal(0),
        Decimal(0),
        (
            ContributionComponent(
                "social_coop_employee_relief",
                Decimal(10),
                Decimal(-1),
                Decimal("-10.00"),
            ),
            ContributionComponent(
                "social_coop_employer_relief",
                Decimal(30),
                Decimal(-1),
                Decimal("-30.00"),
            ),
        ),
    )

    (decision,) = social_decisions(ctx, breakdown)

    assert decision.status is CalculationStatus.FINAL
    assert decision.rule_version == "2025"
    assert decision.inputs == {"employee": "10.00", "employer": "30.00"}
    assert decision.amount == Decimal("40.00")
