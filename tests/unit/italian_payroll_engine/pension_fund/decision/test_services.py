"""Pension terms selected and adjusted for the facts of a run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.pension_fund.decision.services import pension_terms
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_byblos_uses_the_erc_holder_rate() -> None:
    """Byblos sets 1.4% for a worker with a positive ERC, not the ordinary 1.9%."""
    ctx = run_context(
        "grafica-editoria-aieg",
        "C1",
        erc_amount=Decimal("412.50"),
        pension_fund=PensionFundEnrolment("BYBLOS", Decimal("0.01"), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.employer_rate == Decimal("0.014")


def test_fonte_uses_the_apprentice_rate() -> None:
    """Fon.Te. sets a 1.05% employer rate for apprentices in commerce in 2026."""
    ctx = run_context(
        "commercio-confcommercio",
        "4",
        contract_type=Apprentice(2, track="livelli_2_5"),
        pension_fund=PensionFundEnrolment("FONTE", Decimal("0.0055"), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.employer_rate == Decimal("0.0105")


def test_previambiente_uses_the_historical_base_of_the_requested_level() -> None:
    """Multiservizi ANIP freezes the level 2 fund base at EUR 893.30."""
    ctx = run_context(
        "multiservizi-anip",
        "2",
        pension_fund=PensionFundEnrolment("PREVIAMBIENTE", Decimal("0.01"), False),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.fixed_level_base == Decimal("893.30")


def test_priamo_adds_epa_and_superminimo_to_the_contractual_minimum() -> None:
    """Logistica art. 50: for level 3, EUR 1916.84 + 30 EPA + 50 superminimo."""
    ctx = run_context(
        "logistica-trasporto-confetra",
        "3",
        individual_elements=(IndividualElement("superminimo", Decimal(50)),),
        pension_fund=PensionFundEnrolment("PRIAMO", Decimal("0.01"), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.minimum_base == Decimal("1996.84")


@pytest.fixture
def paid_month_context() -> RunContext:
    """Build a regular month with a declared Previambiente conventional base.

    Returns:
        The run context before event pay is applied.
    """
    return run_context(
        "igiene-ambientale-utilitalia",
        "Q",
        pension_fund=PensionFundEnrolment(
            "PREVIAMBIENTE",
            Decimal("0.013"),
            True,
            conventional_base=Decimal("2077.84"),
        ),
    )


def test_the_conventional_base_is_scaled_by_the_paid_share(
    paid_month_context: RunContext,
) -> None:
    """Previambiente art. 65 c. 8: half pay takes half the EUR 2077.84 base."""
    terms = pension_terms(paid_month_context, -paid_month_context.regular_gross / 2)

    assert terms is not None
    assert terms.paid_share == Decimal("0.5")
    assert terms.conventional_base == Decimal("1038.92")


def test_the_fixed_amount_is_scaled_by_the_paid_share_and_rounded(
    paid_month_context: RunContext,
) -> None:
    """Previambiente art. 65 c. 8: EUR 22 / 16 = 1.375, rounded to 1.38."""
    terms = pension_terms(
        paid_month_context, -paid_month_context.regular_gross * Decimal(15) / 16
    )

    assert terms is not None
    assert terms.enrolled_monthly == Decimal("1.38")


@pytest.mark.parametrize(
    ("employee_rate", "expected"),
    [
        pytest.param("0.0135", "21.09", id="fixed-plus-converted"),
        pytest.param("0", "9.59", id="tfr-only-keeps-converted"),
    ],
)
def test_fopen_prorates_the_fixed_amount_due_for_the_membership(
    employee_rate: str, expected: str
) -> None:
    """Elettrici arts. 15, 39, 46: half of EUR 23 + 19.18, or half of 19.18 alone."""
    hired = date(2025, 2, 1)
    ctx = run_context(
        "elettrico-elettricita-futura",
        "BS",
        weekly_hours=WeeklyHours(Decimal(19)),
        full_time_weekly_hours=WeeklyHours(Decimal(38)),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=PensionFundEnrolment("FOPEN", Decimal(employee_rate), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.enrolled_monthly == Decimal(expected)
