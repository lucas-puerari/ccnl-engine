"""INPS CIGO is selected by employer activity, not by INPS sector."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.cigo.activity.rules import (
    cigo_activity,
    with_activity_cigo,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import ContributableHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sector.loaders import load_year_rules
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.sector.models import YearRules


def _run(
    slug: str,
    level: str,
    activity: EmployerActivity | None,
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> PeriodResult:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10), activity=activity),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=slug,
        level_code=level,
        seniority=new_hire(),
        opening_state=PeriodState.zero(),
        category=category,
        ordinary_hours_worked=ContributableHours(Decimal(173)),
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


@pytest.mark.parametrize(
    ("slug", "level", "activity", "before", "after", "base", "delta", "fund"),
    [
        (
            "lapidei-industria",
            "F",
            EmployerActivity.STONE_WORKING,
            Decimal("520.03"),
            Decimal("547.15"),
            Decimal("1695.00"),
            Decimal("0.016"),
            (Decimal(0), Decimal(0)),
        ),
        (
            "materiali-costruzione-lapidei-confapi",
            "8",
            EmployerActivity.STONE_WORKING,
            Decimal("500.39"),
            Decimal("526.49"),
            Decimal("1631.00"),
            Decimal("0.016"),
            (Decimal(0), Decimal(0)),
        ),
        (
            "legno-lapidei-artigianato-confartigianato",
            "B",
            EmployerActivity.STONE_WORKING,
            Decimal("520.49"),
            Decimal("574.67"),
            Decimal("1901.00"),
            Decimal("0.033"),
            (Decimal("8.55"), Decimal("2.85")),
        ),
        (
            "edilizia-artigianato-cna",
            "1",
            EmployerActivity.CONSTRUCTION,
            Decimal("547.87"),
            Decimal("632.92"),
            Decimal("2001.00"),
            Decimal("0.047"),
            (Decimal("9.00"), Decimal("3.00")),
        ),
    ],
)
def test_operai_activity_contributions(
    slug: str,
    level: str,
    activity: EmployerActivity,
    before: Decimal,
    after: Decimal,
    base: Decimal,
    delta: Decimal,
    fund: tuple[Decimal, Decimal],
) -> None:
    """Hand-computed CIGO: 1695 x 1.60% = 27.12; 2001 x 4.70% = 94.05.

    The other bases: 1631 x 1.60% = 26.10 and 1901 x 3.30% = 62.73.  The
    edile operaio of 173 hours: 1097.30 + 512.58 + 10.33 + 4.95% and 18.5% of
    1609.88 (79.69 and 297.83) = 1997.73; 15% of the 62.39 due to the Cassa
    Edile, 9.36, and the 6.04 withheld out: 2001.05.  Sector-only employer
    totals are 520.03, 500.39, 511.94, 547.87. Wood B holds both operai
    and impiegati; wood AS is quadro only.  The craft firm out of the CIGO
    adds the FSBA, 8.55 and 2.85 on 1901; the CIGO replaces it
    (D.Lgs. 148/2015 art. 10 c. 1 lett.
    m and o, art. 26-27). The building comparison leaves 9.00 employer and
    3.00 worker FSBA on 2001. The activity totals are 547.15, 526.49,
    511.94 + 62.73 = 574.67, and 476.44 + 2001 x 7.82% (156.48) = 632.92, the rates
    rounded by component (a cent off the difference).
    """
    generic = _run(slug, level, EmployerActivity.OTHER)
    selected = _run(slug, level, activity)
    assert generic.contribution_breakdown.employer == before
    assert selected.contribution_breakdown.employer == after
    assert (
        selected.contribution_breakdown.employee
        == generic.contribution_breakdown.employee - fund[1]
    )
    expected = (base * delta).quantize(Decimal("0.01")) - fund[0]
    assert abs(after - before - expected) <= Decimal("0.01")
    assert selected.contribution_breakdown.components[0].base == base


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
def test_artisan_separate_workshop_owes_no_cigo(category: WorkerCategory) -> None:
    """On EUR 1901, covered operai add 1901 x 3.30% = EUR 62.73.

    The separate workshop pays 511.94 and the FSBA, 8.55: EUR 520.49.
    Office workers also stay at their sector-only rate, without 1.70% CIGO.
    """
    slug = "legno-lapidei-artigianato-confartigianato"
    workshop = _run(
        slug, "B", EmployerActivity.STONE_WORKING_SEPARATE_WORKSHOP, category
    )
    sector = _run(slug, "B", EmployerActivity.OTHER, category)
    covered = _run(slug, "B", EmployerActivity.STONE_WORKING, category)
    assert (
        workshop.contribution_breakdown.employer
        == sector.contribution_breakdown.employer
    )
    assert (
        workshop.contribution_breakdown.employee
        == sector.contribution_breakdown.employee
    )
    assert (
        covered.contribution_breakdown.employer
        > workshop.contribution_breakdown.employer
    )
    assert all(i.code != "cigo_activity_unknown" for i in workshop.issues)
    if category is WorkerCategory.OPERAIO:
        assert workshop.contribution_breakdown.employer == Decimal("520.49")
        assert covered.contribution_breakdown.employer == Decimal("574.67")


def test_office_rate_is_smaller_than_construction_operaio_rate() -> None:
    """On 2764 taxable euros the office CIGO is 1.70%, not 4.70%.

    The CIGO replaces the FSBA: 695.43 - 12.44 (0.45%) + 46.99 (1.70%), the
    contributions rounded by component: 658.11 + 2764 x 2.60% = 729.97; the
    worker leaves the 0.15% of the FSBA, 4.15.
    """
    generic = _run(
        "edilizia-artigianato-cna",
        "7",
        EmployerActivity.OTHER,
        WorkerCategory.IMPIEGATO,
    )
    selected = _run(
        "edilizia-artigianato-cna",
        "7",
        EmployerActivity.CONSTRUCTION,
        WorkerCategory.IMPIEGATO,
    )
    assert generic.contribution_breakdown.employer == Decimal("695.43")
    assert selected.contribution_breakdown.employer == Decimal("729.97")
    assert selected.contribution_breakdown.components[2].rate == Decimal("0.0260")
    assert selected.contribution_breakdown.employee == (
        generic.contribution_breakdown.employee - Decimal("4.15")
    )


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


def _unknown(result: PeriodResult) -> CalculationIssue:
    (found,) = (i for i in result.issues if i.code == "cigo_activity_unknown")
    return found


def test_missing_activity_only_when_cigo_clause_can_apply() -> None:
    """An unknown activity blocks the covered employer, not unrelated artisans."""
    covered = _unknown(_run("legno-lapidei-artigianato-confartigianato", "B", None))
    unrelated = _run("metalmeccanico-artigianato", "5", None)
    assert covered.fact == "activity"
    assert covered.capability == "inps_employer"
    assert covered.status is CalculationStatus.PROVISIONAL
    assert covered.blocks
    assert covered.message == (
        "the employer may owe an activity-dependent CIGO contribution; the sector "
        "rate shown does not include that difference: state EmployerProfile.activity"
    )
    assert all(i.code != "cigo_activity_unknown" for i in unrelated.issues)
    assert all(
        i.code != "cigo_activity_unknown"
        for i in _run("edilizia-artigianato-cna", "1", EmployerActivity.OTHER).issues
    )


def test_the_firm_of_a_building_ccnl_is_a_building_firm() -> None:
    """With no activity stated: the CIGO, no FSBA and a notice that stops nothing."""
    slug = "edilizia-artigianato-cna"
    unstated = _run(slug, "1", None)
    stated = _run(slug, "1", EmployerActivity.CONSTRUCTION)
    notice = _unknown(unstated)

    assert unstated.contribution_breakdown == stated.contribution_breakdown
    assert unstated.contribution_breakdown.employer == Decimal("632.92")
    assert not notice.blocks
    assert notice.message == (
        "the employer states no activity and is charged the CIGO of construction, "
        "that of the firms of the CCNL; state EmployerProfile.activity when it "
        "carries out another one"
    )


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


def test_artisan_under_the_cigo_pays_no_fsba() -> None:
    """The FSBA is charged on the other activities only."""
    other = _run("edilizia-artigianato-cna", "1", EmployerActivity.OTHER)
    built = _run("edilizia-artigianato-cna", "1", EmployerActivity.CONSTRUCTION)
    names = {c.name for c in built.contribution_breakdown.components}
    assert "solidarity_fund_employer" in {
        c.name for c in other.contribution_breakdown.components
    }
    assert "solidarity_fund_employer" not in names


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
