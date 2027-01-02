"""Selection of the insured rules for a real employment request."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)


@pytest.mark.parametrize("fixed", [False, True])
def test_fixed_term_farm_worker_selects_the_conventional_wage_injury_rule(
    *, fixed: bool
) -> None:
    """Cooperative Agricoltura art. 63 has a separate 80% floor for fixed terms."""
    req = replace(
        _req(3, slug="cooperative-consorzi-agricoli", level="4"),
        roles=frozenset({"operaio_agricolo"}),
        contract_type=FixedTerm(renewals=0) if fixed else Permanent(),
    )
    terms = insured_terms(build_context(req, bundled_repository(), bundled_policies()))
    rules = present(present(terms.rules).injury)
    assert rules.conventional_wage is fixed
    if fixed:
        (band,) = rules.integration_bands
        assert (band.day_from, band.rate) == (4, Decimal(".80"))
        # Art. 60: 5.45% holidays and 8.33% each for ferie and two extra months.
        assert terms.percentages == Decimal("0.3044")


def test_insured_pay_includes_the_fixed_travel_allowance_share() -> None:
    """Commercio sales protocol art. 11: half of EUR 200 a month is EUR 100."""
    req = replace(
        _req(
            3,
            slug="commercio-confcommercio",
            level="OV1",
            category=WorkerCategory.IMPIEGATO,
        ),
        agreed_diaria_average=Decimal(200),
    )

    terms = insured_terms(build_context(req, bundled_repository(), bundled_policies()))

    assert present(terms.pay).agreed_share == Decimal(100)


def test_apprentice_injury_carries_the_qualified_pay_basis() -> None:
    """Chimica PMI compares training pay with the qualified level D (EUR 2,267)."""
    req = replace(
        _req(9, slug="chimica-affini-pmi-unionchimica", level="D"),
        contract_type=Apprentice(
            5, "professionalizzante_C_H", training_ends_on=date(2029, 3, 31)
        ),
        employment_period=EmploymentPeriod(date(2026, 4, 1)),
    )

    terms = insured_terms(build_context(req, bundled_repository(), bundled_policies()))

    assert terms.apprentice is True
    assert present(terms.qualified).chain.base == Decimal("2267.00")


def test_public_administration_carries_its_maternity_pay_clause() -> None:
    """Funzioni Centrali pays public employees their full wage in maternity leave."""
    req = _req(
        3,
        slug="funzioni-centrali-aran",
        level="ASSISTENTI",
        category=WorkerCategory.IMPIEGATO,
    )

    terms = insured_terms(build_context(req, bundled_repository(), bundled_policies()))

    clause = present(terms.public).clause(PublicLeave.MATERNITY)
    assert present(clause).share == Decimal(1)


@pytest.mark.parametrize(
    ("contract", "direct"),
    [
        (FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL), True),
        (FixedTerm(renewals=0), None),
        (Permanent(), False),
    ],
    ids=["seasonal", "not-stated", "permanent"],
)
def test_tourism_agreement_leaves_seasonal_indemnities_to_inps(
    contract: FixedTerm | Permanent, direct: bool | None
) -> None:
    """The known clause leaves payment to INPS only for seasonal fixed terms."""
    req = replace(
        _req(3, slug="turismo-federalberghi", level="4"), contract_type=contract
    )

    terms = insured_terms(build_context(req, bundled_repository(), bundled_policies()))

    assert terms.seasonal_direct is direct


@pytest.mark.parametrize(
    ("contract", "advanced"),
    [
        (FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL), 0),
        (Permanent(), 80),
    ],
    ids=["inps", "employer"],
)
def test_only_the_employer_paid_indemnity_is_advanced(
    contract: FixedTerm | Permanent, advanced: int
) -> None:
    """A direct INPS payment leaves none of the EUR 80 for the employer to advance."""
    req = replace(
        _req(3, slug="turismo-federalberghi", level="4"), contract_type=contract
    )
    terms = insured_terms(build_context(req, bundled_repository(), bundled_policies()))

    assert terms.advance(Decimal(80)) == Decimal(advanced)


def test_insured_terms_retain_the_minimum_in_force_on_first_february() -> None:
    """Turismo level 4 was EUR 1,660.69 on 1 February, before the May increase."""
    req = _req(11, slug="turismo-federalberghi", level="4")

    terms = insured_terms(build_context(req, bundled_repository(), bundled_policies()))

    assert terms.february_pay == Decimal("1660.69")
