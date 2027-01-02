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
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    WeeklyHours,
)
from tests.unit.italian_payroll_engine.builders import run_context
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


@pytest.mark.parametrize(
    ("competence", "youngest", "cap"),
    [
        (date(2023, 12, 1), _YOUNGEST, None),
        (date(2024, 1, 1), _YOUNGEST, Decimal(250)),
        (date(2026, 12, 1), _YOUNGEST, Decimal(250)),
        (date(2027, 1, 1), _YOUNGEST, None),
        (date(2026, 1, 1), date(2008, 1, 31), Decimal(250)),
        (date(2026, 2, 1), date(2008, 1, 31), None),
    ],
    ids=[
        "before-law",
        "first-month",
        "last-month",
        "after-law",
        "turns-18",
        "already-18",
    ],
)
def test_the_cap_covers_2024_to_2026_through_the_eighteenth_birthday_month(
    competence: date, youngest: date, cap: Decimal | None
) -> None:
    """L. 213/2023 art. 1 c. 180 includes the month the youngest turns eighteen.

    L. 213/2023 art. 1 c. 180: January 2024 to December 2026.
    """
    ctx = exemption_context(competence, mothers_exemption=MothersExemption(youngest))
    assert mother_cap(ctx) == cap


@pytest.mark.parametrize(
    ("period", "cap"),
    [
        (None, "250"),
        (EmploymentPeriod(date(2025, 1, 1)), "250"),
        (EmploymentPeriod(date(2025, 1, 1), date(2026, 1, 10)), "80.60"),
        (EmploymentPeriod(date(2026, 1, 22)), "80.60"),
    ],
    ids=["no-period", "whole-month", "left-on-the-10th", "hired-on-the-22nd"],
)
def test_a_partial_month_counts_only_employed_days(
    period: EmploymentPeriod | None, cap: str
) -> None:
    """1-10 and 22-31 January each count 10 days at 8.06, or 80.60."""
    ctx = exemption_context(
        mothers_exemption=MothersExemption(_YOUNGEST), employment_period=period
    )
    assert mother_cap(ctx) == Decimal(cap)


@pytest.mark.parametrize(
    ("contract", "domestic", "reason"),
    [
        (FixedTerm(), False, "the exemption is for permanent contracts"),
        (Permanent(), True, "domestic work takes no exemption"),
    ],
    ids=["fixed-term", "domestic"],
)
def test_a_rejection_explains_why_the_worker_is_ineligible(
    contract: Permanent | FixedTerm, domestic: bool, reason: str
) -> None:
    """The exemption rejects both non-permanent contracts and domestic work."""
    agreement = (
        ("lavoro-domestico-non-convivente", "CS")
        if domestic
        else ("commercio-confcommercio", "4")
    )
    ctx = run_context(
        *agreement,
        month=1,
        mothers_exemption=MothersExemption(_YOUNGEST),
        contract_type=contract,
        weekly_hours=WeeklyHours(Decimal(25)) if domestic else None,
        contributable_hours=ContributableHours(Decimal(108)) if domestic else None,
    )
    with pytest.raises(InvalidInputError) as caught:
        mother_cap(ctx)
    assert caught.value.feature == "contribution_exemption"
    assert str(caught.value) == f"Employment.mothers_exemption: {reason}"


def test_a_zero_ivs_share_adds_no_component() -> None:
    """Nothing to exempt: the breakdown is left as it is."""
    ivs = ContributionComponent("ivs_employee", Decimal(0), Decimal("0.1"), Decimal(0))
    breakdown = ContributionBreakdown(Decimal(0), Decimal(0), (ivs,))
    assert with_mother_exemption(Decimal(250), breakdown) is breakdown


@pytest.mark.parametrize(
    ("base", "share"),
    [(Decimal(1000), Decimal(100)), (Decimal(5), Decimal("0.50"))],
    ids=["ordinary-share", "sub-euro-share"],
)
def test_the_exemption_component_reverses_even_a_small_ivs_share(
    base: Decimal, share: Decimal
) -> None:
    """100% of positive IVS is exempted below the cap: 10% of 1,000 or 5."""
    ivs = ContributionComponent("ivs_employee", base, Decimal("0.1"), share)
    breakdown = ContributionBreakdown(share, Decimal(0), (ivs,))
    cut = with_mother_exemption(Decimal(250), breakdown)
    assert cut.employee == 0
    assert cut.components == (
        ivs,
        ContributionComponent("mothers_ivs_exemption", base, Decimal("-0.1"), -share),
    )


@pytest.mark.parametrize(
    ("relief", "amount"),
    [(Decimal(0), Decimal(0)), (Decimal(-100), Decimal(100))],
    ids=["uncut", "ivs-exempted"],
)
def test_the_decision_traces_only_the_mothers_ivs_exemption(
    relief: Decimal, amount: Decimal
) -> None:
    """ELA3 traces the positive relief amount, not the IVS or other contributions."""
    ctx = exemption_context(mothers_exemption=MothersExemption(_YOUNGEST))
    ivs = ContributionComponent(
        "ivs_employee", Decimal(1000), Decimal("0.1"), Decimal(100)
    )
    other = ContributionComponent(
        "fis_employee", Decimal(1000), Decimal("0.002"), Decimal(2)
    )
    components: tuple[ContributionComponent, ...] = (ivs, other)
    if relief:
        components += (
            ContributionComponent(
                "mothers_ivs_exemption", Decimal(1000), Decimal("-0.1"), relief
            ),
        )
    breakdown = ContributionBreakdown(Decimal(102) + relief, Decimal(0), components)

    (decision,) = mothers_decisions(ctx, breakdown)

    assert isinstance(decision.amount, Decimal)
    assert decision.amount == amount
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule == "l-213-2023-art1-c180"
    assert decision.rule_version == "2026"
    assert dict(decision.inputs) == {"cap": "250", "code": "ELA3"}
