"""The rates of the funds of the public employees."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.types import PublicPensionFund, TaxSector
from italian_payroll_engine.contribution.rate.rules import resolve_rates
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
)
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.sector.loaders import load_year_rules
from tests.unit.italian_payroll_engine.builders import make_domestic_year_rules
from tests.unit.italian_payroll_engine.contribution.builders import inps_year_rules

_INPS = load_year_rules(2026, TaxSector.PUBBLICA_AMMINISTRAZIONE, 20).inps
assert _INPS is not None


def test_a_fund_with_its_own_rates_replaces_those_of_the_tiers() -> None:
    """CPDEL: 8.85% on the worker and 23.80% on the employer, all IVS."""
    assert _INPS is not None

    rates = _INPS.for_public_fund(PublicPensionFund.CPDEL)

    assert (rates.employee_rate, rates.employee_ivs_rate) == (
        Decimal("0.0885"),
        Decimal("0.0885"),
    )
    assert (rates.employer_rate, rates.employer_ivs_rate) == (
        Decimal("0.2380"),
        Decimal("0.2380"),
    )
    own = _INPS.public_funds[PublicPensionFund.CPDEL]
    assert rates.provenance == own.provenance
    assert rates.end_of_service == own.end_of_service
    assert rates.public_naspi == _INPS.public_naspi


@pytest.mark.parametrize("fund", [None, PublicPensionFund.CPDEL])
def test_public_law_employment_takes_no_naspi(
    fund: PublicPensionFund | None,
) -> None:
    """The NASpI of the public employers is not of the staff under public law."""
    assert _INPS is not None

    rates = _INPS.for_public_fund(fund, public_law_employment=True)

    assert rates.public_naspi is None


def test_a_fund_without_rates_apart_keeps_those_of_the_tiers() -> None:
    """No fund stated: the tiers, which hold the CTPS."""
    assert _INPS is not None
    assert _INPS.for_public_fund(None) is _INPS


def test_domestic_rules_have_no_rates_to_resolve() -> None:
    """The flat contribution per hour is computed on its own path."""
    with pytest.raises(TypeError, match="domestic sectors must use the flat-hour"):
        resolve_rates(make_domestic_year_rules(), Permanent(), None)


@pytest.mark.parametrize(
    ("months", "employer"), [(0, "0.0150"), (12, "0.0300"), (24, "0.05")]
)
def test_a_first_level_apprentice_pays_at_most_5_percent(
    months: int, employer: str
) -> None:
    """D.Lgs. 150/2015 art. 32 c. 1: the reduced IVS rate, capped at 5%."""
    apprentice = Apprentice(
        months_elapsed=months,
        track="qualifica",
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
    )

    rates = resolve_rates(inps_year_rules(), apprentice, None)

    assert (rates.employer_rate, rates.employer_ivs_rate) == (
        Decimal(employer),
        Decimal(employer),
    )
    assert (rates.employee_rate, rates.employee_ivs_rate) == (
        Decimal("0.0584"),
        Decimal("0.0584"),
    )
