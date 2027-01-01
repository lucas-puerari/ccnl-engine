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
