"""The exemption of the IVS share of a working mother of three or more.

INPS circ. 27/2024: 100% of the worker's IVS up to 250 EUR a month, "8,06
euro (€ 250/31) per ogni giorno di fruizione" when the employment starts
or ends in the month, not cut for part time.  A commercio 4 worker pays
9.19% IVS on 1,784: 163.95, all exempted; her taxable income rises by it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.contribution.exemption.inputs import MothersExemption
from italian_payroll_engine.contribution.exemption.mothers.services import (
    mother_cap,
    mothers_decisions,
    with_mother_exemption,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
)
from tests.unit.italian_payroll_engine.contribution.exemption.builders import (
    exemption_context,
)

_YOUNGEST = date(2015, 4, 2)


def test_the_cap_binds_and_nothing_without_ivs() -> None:
    """300.00 of IVS: 250.00 exempted; no IVS component: unchanged."""
    ivs = ContributionComponent(
        "ivs_employee", Decimal(3000), Decimal("0.1"), Decimal(300)
    )
    breakdown = ContributionBreakdown(Decimal(300), Decimal(0), (ivs,))
    cut = with_mother_exemption(Decimal(250), breakdown)
    assert cut.employee == 50
    empty = ContributionBreakdown(Decimal(0), Decimal(0), ())
    assert with_mother_exemption(Decimal(250), empty) is empty
    assert with_mother_exemption(None, breakdown) is breakdown


def test_the_birth_day_must_be_a_date() -> None:
    """A string is rejected."""
    with pytest.raises(InvalidInputError, match="youngest_child_born_on"):
        MothersExemption("2015-04-02")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("competence", "cap"),
    [
        (date(2023, 12, 1), None),
        (date(2024, 1, 1), Decimal(250)),
        (date(2026, 12, 1), Decimal(250)),
        (date(2027, 1, 1), None),
    ],
)
def test_the_pay_periods_of_2024_to_2026(competence: date, cap: Decimal | None) -> None:
    """L. 213/2023 art. 1 c. 180: January 2024 to December 2026."""
    exemption = MothersExemption(date(2020, 1, 1))
    ctx = exemption_context(competence, mothers_exemption=exemption)
    assert mother_cap(ctx) == cap


@pytest.mark.parametrize(
    ("period", "cap"),
    [
        (None, "250"),
        (EmploymentPeriod(date(2025, 1, 1)), "250"),
        (EmploymentPeriod(date(2025, 1, 1), date(2026, 1, 10)), "80.60"),
    ],
    ids=["no-period", "whole-month", "left-on-the-10th"],
)
def test_an_employment_that_ends_takes_its_days(
    period: EmploymentPeriod | None, cap: str
) -> None:
    """8.06 a day of employment: 10 days are 80.60."""
    ctx = exemption_context(
        mothers_exemption=MothersExemption(_YOUNGEST), employment_period=period
    )
    assert mother_cap(ctx) == Decimal(cap)


@pytest.mark.parametrize(
    ("contract", "domestic"),
    [(FixedTerm(), False), (Permanent(), True)],
    ids=["fixed-term", "domestic"],
)
def test_a_rejection_names_the_feature(
    contract: Permanent | FixedTerm, domestic: bool
) -> None:
    """Both rejections are about the contribution exemption."""
    ctx = exemption_context(
        mothers_exemption=MothersExemption(_YOUNGEST), contract_type=contract
    )
    if domestic:
        ctx.contract.year_rules.inps = None  # type: ignore[misc]
    with pytest.raises(InvalidInputError) as caught:
        mother_cap(ctx)
    assert caught.value.feature == "contribution_exemption"


def test_a_zero_ivs_share_adds_no_component() -> None:
    """Nothing to exempt: the breakdown is left as it is."""
    ivs = ContributionComponent("ivs_employee", Decimal(0), Decimal("0.1"), Decimal(0))
    breakdown = ContributionBreakdown(Decimal(0), Decimal(0), (ivs,))
    assert with_mother_exemption(Decimal(250), breakdown) is breakdown


def test_the_exemption_component_reverses_the_ivs_rate() -> None:
    """The component is the IVS on the same base at the opposite rate."""
    ivs = ContributionComponent(
        "ivs_employee", Decimal(1000), Decimal("0.1"), Decimal(100)
    )
    breakdown = ContributionBreakdown(Decimal(100), Decimal(0), (ivs,))
    component = with_mother_exemption(Decimal(250), breakdown).components[-1]
    assert (component.base, component.rate, component.amount) == (
        Decimal(1000),
        Decimal("-0.1"),
        Decimal(-100),
    )


def test_the_decision_of_an_uncut_breakdown_is_a_decimal_zero() -> None:
    """The amount stays a money value and the version is the tax year."""
    ctx = exemption_context(mothers_exemption=MothersExemption(_YOUNGEST))
    breakdown = ContributionBreakdown(Decimal(0), Decimal(0), ())

    (decision,) = mothers_decisions(ctx, breakdown)

    assert isinstance(decision.amount, Decimal)
    assert decision.amount == 0
    assert decision.rule_version == "2026"
