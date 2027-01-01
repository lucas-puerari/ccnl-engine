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
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, InvalidInputError
from italian_payroll_engine.contribution.exemption.inputs import MothersExemption
from italian_payroll_engine.contribution.exemption.social.services import (
    SOCIAL_EMPLOYEE,
    SOCIAL_EMPLOYER,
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
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.mutation.italian_payroll_engine.contribution.exemption.builders import (
    exemption_context,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_SLUG = "cooperative-sociali"


def _run(
    relief: bool | None,
    *,
    slug: str = _SLUG,
    level: str = "B",
    mothers: MothersExemption | None = None,
) -> PeriodResult:
    employment = Employment(
        ccnl_id=slug,
        level_code=level,
        seniority=new_hire(),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        contract_type=Permanent(),
        type_b_disadvantaged=relief,
        mothers_exemption=mothers,
    )
    return regular_period(employment=employment, current_year=employment_only())


def _cut(result: PeriodResult, name: str) -> Decimal:
    return -sum(
        (c.amount for c in result.contribution_breakdown.components if c.name == name),
        Decimal(0),
    )


@pytest.mark.census("cooperative-sociali")
def test_both_shares_fall_to_zero() -> None:
    """The run withholds and owes no INPS; the taxable income rises by it."""
    plain = _run(None)
    result = _run(True)
    employee = plain.contribution_breakdown.employee
    employer = plain.contribution_breakdown.employer
    assert employee > 0
    assert employer > 0
    assert result.contribution_breakdown.employee == 0
    assert result.contribution_breakdown.employer == 0
    assert _cut(result, SOCIAL_EMPLOYEE) == employee
    assert _cut(result, SOCIAL_EMPLOYER) == employer
    assert result.period_gross == plain.period_gross
    recovered = Decimal("7.56")  # 0.50% of 1,511 no longer taken from the TFR
    assert result.period_employer_cost == (
        plain.period_employer_cost - employer + recovered
    )
    (decision,) = [
        d for d in result.decisions if d.reason_code == "social_coop_relief_applied"
    ]
    assert decision.rule == "l-381-1991-art4-c3"
    assert decision.amount == employee + employer
    assert decision.inputs == {"employee": str(employee), "employer": str(employer)}


def test_a_false_or_unknown_fact_changes_nothing() -> None:
    """``False`` and ``None`` both leave the contributions whole."""
    plain = _run(None)
    stated = _run(False)
    assert stated.contribution_breakdown == plain.contribution_breakdown
    assert not [d for d in stated.decisions if d.reason_code.startswith("social")]


def test_another_exemption_is_rejected() -> None:
    """No source adds the relief to the mothers' exemption."""
    with pytest.raises(InvalidInputError, match="another exemption"):
        _run(True, mothers=MothersExemption(date(2015, 4, 2)))


def test_domestic_work_is_rejected() -> None:
    """Domestic work has no social-cooperative relief."""
    with pytest.raises(InvalidInputError, match="social cooperatives"):
        _run(True, slug="lavoro-domestico-non-convivente", level="B")


def test_the_breakdown_is_unchanged_without_the_relief() -> None:
    """The pure function leaves a breakdown alone when the run has no relief."""
    breakdown = ContributionBreakdown(
        employee=Decimal("10.00"), employer=Decimal("30.00"), components=()
    )
    assert with_social_relief(None, breakdown) is breakdown
    cut = with_social_relief(ZERO_RELIEF, breakdown)
    assert (cut.employee, cut.employer) == (Decimal(0), Decimal(0))
    assert [c.amount for c in cut.components] == [Decimal("-10.00"), Decimal("-30.00")]


def test_no_additional_ivs_is_taken_from_the_tfr() -> None:
    """The 0.50% of L. 297/1982 is in the zeroed IVS: nothing to recover."""
    (plain,) = [d for d in _run(None).decisions if d.capability == "tfr"]
    (relief,) = [d for d in _run(True).decisions if d.capability == "tfr"]
    assert plain.inputs["additional_ivs_deduction"] == Decimal("7.56")
    assert relief.inputs["additional_ivs_deduction"] == 0
    assert plain.amount is not None
    assert relief.amount == plain.amount + Decimal("7.56")


def _detainee(disadvantaged: bool | None = None) -> PeriodResult:
    employment = Employment(
        ccnl_id=_SLUG,
        level_code="B",
        seniority=new_hire(),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        contract_type=Permanent(),
        type_b_disadvantaged=disadvantaged,
        type_b_detainee=True,
    )
    return regular_period(employment=employment, current_year=employment_only())


@pytest.mark.census("cooperative-sociali")
def test_a_detainee_takes_95_percent_less_the_l_845_rate() -> None:
    """D.M. 148/2014 art. 8, INPS circ. 27/2019: 95%, the 0.30% left out.

    Base 1,511: employee 147.42 * 0.95 = 140.05, 7.37 left; employer
    455.02 less 1,511 * 0.30% = 4.53 is 450.49, * 0.95 = 427.97, 27.05
    left.  No 0.50% from the TFR: the cost falls by 427.97 - 7.56.
    """
    plain = _run(None)
    result = _detainee()
    assert (
        result.contribution_breakdown.employee,
        result.contribution_breakdown.employer,
    ) == (Decimal("7.37"), Decimal("27.05"))
    assert (_cut(result, SOCIAL_EMPLOYEE), _cut(result, SOCIAL_EMPLOYER)) == (
        Decimal("140.05"),
        Decimal("427.97"),
    )
    assert result.period_employer_cost == (
        plain.period_employer_cost - Decimal("427.97") + Decimal("7.56")
    )
    (decision,) = [
        d for d in result.decisions if d.reason_code == "social_coop_relief_applied"
    ]
    assert decision.rule == "dm-148-2014-art8"


def test_a_detainee_is_not_also_disadvantaged() -> None:
    """C. 3 zeroes all 'con l'eccezione delle persone di cui al comma 3-bis'."""
    with pytest.raises(InvalidInputError, match=r"excludes the persons of c\. 3-bis"):
        _detainee(disadvantaged=True)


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
