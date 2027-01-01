"""INPS CIGO is selected by employer activity, not by INPS sector."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.cigo.activity.rules import (
    cigo_activity,
    with_activity_cigo,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.sector.loaders import load_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.sector.models import YearRules


def test_apprentices_and_headcount_use_activity_cigo_only_in_non_ivs_share() -> None:
    """At 51 staff stone adds 1.30 points to industry apprentices; office stays 2%.

    The artisan office worker adds the 2% CIGO and the 0.60% CIGS above 15.
    """
    industry = load_year_rules(2026, TaxSector.INDUSTRIA, 51)
    stone = with_activity_cigo(
        industry, TaxSector.INDUSTRIA, EmployerActivity.STONE_WORKING, 51
    )
    assert industry.apprentice is not None
    assert stone.apprentice is not None
    assert industry.inps is not None
    assert stone.inps is not None
    assert (
        stone.apprentice.employer_rate_after - industry.apprentice.employer_rate_after
        == Decimal("0.013")
    )
    assert (
        stone.apprentice.employer_ivs_rate_after
        == industry.apprentice.employer_ivs_rate_after
    )
    assert (
        stone.inps.employer_rate_by_category[WorkerCategory.IMPIEGATO]
        == industry.inps.employer_rate_by_category[WorkerCategory.IMPIEGATO]
    )
    artisan = load_year_rules(2026, TaxSector.ARTIGIANATO, 51)
    built = with_activity_cigo(
        artisan, TaxSector.ARTIGIANATO, EmployerActivity.CONSTRUCTION, 51
    )
    assert artisan.inps is not None
    assert built.inps is not None
    assert built.inps.employer_rate_by_category[
        WorkerCategory.IMPIEGATO
    ] - artisan.inps.employer_rate_by_category[WorkerCategory.IMPIEGATO] == Decimal(
        "0.026"
    )


def test_unsupported_sector_or_activity_does_not_change_rates() -> None:
    """No CIGO adjustment for another activity or non-industrial INPS sector."""
    industry = load_year_rules(2026, TaxSector.INDUSTRIA, 10)
    domestic = load_year_rules(2026, TaxSector.LAVORO_DOMESTICO, 1)
    assert (
        with_activity_cigo(industry, TaxSector.INDUSTRIA, EmployerActivity.OTHER, 10)
        is industry
    )
    assert (
        with_activity_cigo(
            domestic, TaxSector.LAVORO_DOMESTICO, EmployerActivity.STONE_WORKING, 1
        )
        is domestic
    )
    assert (
        with_activity_cigo(
            industry, TaxSector.EDILIZIA, EmployerActivity.STONE_WORKING, 10
        )
        is industry
    )
    without_apprentices = industry.model_copy(update={"apprentice": None})
    adjusted = with_activity_cigo(
        without_apprentices, TaxSector.INDUSTRIA, EmployerActivity.STONE_WORKING, 10
    )
    assert adjusted.apprentice is None
    assert adjusted.inps is not None
    assert industry.inps is not None
    assert adjusted.inps.employer_rate - industry.inps.employer_rate == Decimal("0.016")


@pytest.mark.parametrize(
    ("slug", "stated", "expected"),
    [
        ("edilizia-artigianato-cna", None, EmployerActivity.CONSTRUCTION),
        ("edilizia-artigianato-cna", EmployerActivity.OTHER, None),
        ("lapidei-industria", None, None),
        (
            "lapidei-industria",
            EmployerActivity.STONE_WORKING,
            EmployerActivity.STONE_WORKING,
        ),
        ("metalmeccanico-artigianato", EmployerActivity.CONSTRUCTION, None),
    ],
    ids=["default", "stated-wins", "no-default", "stated", "not-concerned"],
)
def test_the_activity_that_puts_a_firm_under_the_cigo(
    slug: str, stated: EmployerActivity | None, expected: EmployerActivity | None
) -> None:
    """What is stated wins over the default; it must be one of the CCNL."""
    assert cigo_activity(load_ccnl(slug), stated) is expected


@pytest.mark.parametrize(
    ("headcount", "employer", "employee"),
    [(15, Decimal("0.047"), Decimal(0)), (16, Decimal("0.053"), Decimal("0.003"))],
    ids=["fifteen", "sixteen"],
)
def test_artisan_construction_owes_the_cigs_above_fifteen(
    headcount: int, employer: Decimal, employee: Decimal
) -> None:
    """Art. 20 c. 3-bis and 23 c. 1-bis: 0.90%, 0.30% on the worker, past 15."""
    artisan = load_year_rules(2026, TaxSector.ARTIGIANATO, headcount)
    built = with_activity_cigo(
        artisan, TaxSector.ARTIGIANATO, EmployerActivity.CONSTRUCTION, headcount
    )
    assert artisan.inps is not None
    assert built.inps is not None
    assert built.inps.employer_rate - artisan.inps.employer_rate == employer
    assert built.inps.employee_rate - artisan.inps.employee_rate == employee
    assert (
        built.inps.wage_integration_employee_rate
        - artisan.inps.wage_integration_employee_rate
        == employee
    )


def _without_category_rates(sector: TaxSector, headcount: int) -> YearRules:
    """Load the sector rules with no rate per category.

    Returns:
        The 2026 rules, every category on the general employer rate.
    """
    rules = load_year_rules(2026, sector, headcount)
    assert rules.inps is not None
    inps = rules.inps.model_copy(update={"employer_rate_by_category": {}})
    return rules.model_copy(update={"inps": inps})


def test_an_artisan_builder_above_fifteen_adds_the_cigo_and_the_cigs() -> None:
    """No CIGO in the artigianato tables: 4.70% operai, 1.70% office, 0.60% CIGS."""
    rules = _without_category_rates(TaxSector.ARTIGIANATO, 20)

    result = with_activity_cigo(
        rules, TaxSector.ARTIGIANATO, EmployerActivity.CONSTRUCTION, 20
    )

    assert rules.inps is not None
    assert result.inps is not None
    assert rules.apprentice is not None
    assert result.apprentice is not None
    before, after = rules.inps, result.inps
    operaio = Decimal("0.047") + Decimal("0.006")
    assert after.employer_rate == before.employer_rate + operaio
    assert after.employer_rate_by_category[WorkerCategory.IMPIEGATO] == (
        before.employer_rate + Decimal("0.017") + Decimal("0.006")
    )
    assert after.wage_integration_employer_rate == (
        before.wage_integration_employer_rate + operaio
    )
    for name in (
        "employer_rate_months_0_11",
        "employer_rate_months_12_23",
        "employer_rate_after",
    ):
        assert getattr(result.apprentice, name) == (
            getattr(rules.apprentice, name) + Decimal("0.047")
        )


def test_fifty_employees_still_take_the_lower_industrial_rate() -> None:
    """1.70% through 50: the builder adds 4.70% less the 1.70% in the table."""
    rules = load_year_rules(2026, TaxSector.INDUSTRIA, 50)

    result = with_activity_cigo(
        rules, TaxSector.INDUSTRIA, EmployerActivity.CONSTRUCTION, 50
    )

    assert rules.inps is not None
    assert result.inps is not None
    assert result.inps.employer_rate == rules.inps.employer_rate + Decimal("0.030")
