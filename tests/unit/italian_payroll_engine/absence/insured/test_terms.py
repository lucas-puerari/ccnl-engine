"""The terms of the insured absences: clause sources, hourly chain and hours.

Edilizia ANCE has a maternity clause (Art. 81, p. 107) and an injury clause
(Art. 27, pp. 52-53); Edilizia artigianato only the injury one (Art. 28,
p. 57); ANASTE only maternity; Acconciatura none.  A worker paid by the hour
carries the full-time chain and the weekly hours stated.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.services import (
    InsuredTerms,
    _normal_week,
    insured_terms,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import ContributableHours, NoPensionFund, WeeklyHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.period.context.services import RunContext


def _terms(
    ccnl: str,
    level: str,
    *,
    category: WorkerCategory | None = None,
    hours: Decimal | None = None,
    weekly: Decimal | None = None,
    full: Decimal | None = None,
    period: EmploymentPeriod | None = None,
) -> InsuredTerms:
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl,
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(10)),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=3, year=2026),
        category=category,
        ordinary_hours_worked=None if hours is None else ContributableHours(hours),
        weekly_hours=None if weekly is None else WeeklyHours(weekly),
        full_time_weekly_hours=None if full is None else WeeklyHours(full),
        employment_period=period,
    )
    return insured_terms(
        build_context(request, bundled_repository(), bundled_policies())
    )


def _page(terms: InsuredTerms) -> tuple[str | None, str | None]:
    return (
        None if terms.source is None else terms.source.page,
        None if terms.injury_source is None else terms.injury_source.page,
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "pages"),
    [
        ("edilizia-ance", "1", ("70", "52-53")),
        ("impianti-sportivi-sport", "IV", ("84-85", "84-85")),
        ("laterizi-industria-f021", "A", ("10", "25, 49-50")),
        ("concia-unic", "D2", ("76-77", "76-77")),
        ("attivita-minerarie-assorisorse", "4", ("42", "42")),
        ("sistemazioni-idraulico-forestali-operai", "O4", ("93", "93")),
        ("alimentaristi-cooperative-e016", "6", (None, None)),
    ],
    ids=[
        "both",
        "injury_only",
        "laterizi_both",
        "concia_injury",
        "mining",
        "forestry",
        "none",
    ],
)
def test_each_capability_cites_its_own_clause(
    ccnl: str, level: str, pages: tuple[str | None, str | None]
) -> None:
    """The source is the maternity clause, else the injury one; the injury its own."""
    assert _page(_terms(ccnl, level)) == pages


def test_an_operaio_paid_by_the_hour_carries_the_chain_and_his_hours() -> None:
    """Level 3 operaio, 120 hours, a contracted week of 20 hours.

    The full-time chain: minimo 1,426.72 with the contingenza 517.85 and the
    EDR 10.33 among its allowances.
    """
    terms = _terms(
        "edilizia-artigianato-cna",
        "3",
        category=WorkerCategory.OPERAIO,
        hours=Decimal(120),
        weekly=Decimal(20),
    )

    assert terms.paid_by_the_hour is True
    assert terms.absence is not None
    assert terms.contract_hours == Decimal(20)
    assert terms.hourly_chain is not None
    assert terms.hourly_chain.base == Decimal("1426.72")
    assert {a.code: v for a, v in terms.hourly_chain.allowances} == {
        "CONTINGENZA": Decimal("517.85"),
        "EDR": Decimal("10.33"),
    }


def test_a_monthly_worker_states_no_hours() -> None:
    """An impiegato of level 7: paid by the month, no contracted hours stated."""
    terms = _terms("edilizia-artigianato-cna", "7", category=WorkerCategory.IMPIEGATO)

    assert terms.paid_by_the_hour is False
    assert terms.absence is None
    assert terms.contract_hours is None


@pytest.mark.parametrize(
    ("ccnl", "first", "advanced", "allowances"),
    [
        ("edilizia-artigianato-cna", 1, False, ("CONTINGENZA", "its")),
        ("edilizia-cooperative-ancpl", 4, True, ("CONTINGENZA", "its")),
        ("edilizia-ance", 1, False, ("CONTINGENZA", "its")),
        ("edilizia-pmi-confapi-aniem", 1, False, ("CONTINGENZA", "its")),
    ],
    ids=["cna", "ancpl", "ance", "aniem"],
)
def test_the_injury_clauses_of_the_edilizia_operai(
    ccnl: str, first: int, advanced: bool, allowances: tuple[str, ...]
) -> None:
    """0.2538 from day 1 (day 4 in ANCPL) to day 90, 0.0574 from day 91, over 7.

    The cooperative advances the INAIL indemnity; ANCE takes the provincial
    ITS paid by the hour into the base, the others the ITS the employer states
    as the element 'its'.
    """
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    spec = injury.hourly_integration
    assert spec is not None

    assert injury.advanced is advanced
    assert spec.base_allowances == allowances
    assert (spec.standard_weekly_hours, spec.week_days) == (Decimal(40), 7)
    assert [(b.day_from, b.day_until, b.coefficient) for b in spec.bands] == [
        (first, 91, Decimal("0.2538")),
        (91, None, Decimal("0.0574")),
    ]


@pytest.mark.parametrize(
    ("ccnl", "level", "by_category"),
    [
        ("tessile-moda-artigianato-confartigianato", "3", True),
        ("turismo-federalberghi", "4", False),
    ],
)
def test_the_injury_by_category_follows_the_rules_of_the_ccnl(
    ccnl: str, level: str, by_category: bool
) -> None:
    """Only a CCNL with injury rules by category asks for the category."""
    assert _terms(ccnl, level).injury_by_category is by_category


def test_the_employment_and_its_part_time_reach_the_terms() -> None:
    """A week of 20 hours over 40, hired on 1 March 2024: half time."""
    period = EmploymentPeriod(date(2024, 3, 1))
    terms = _terms(
        "turismo-federalberghi",
        "4",
        weekly=Decimal(20),
        full=Decimal(40),
        period=period,
    )

    assert terms.part_time == Decimal("0.5")
    assert terms.period == period


def test_the_payer_notice_names_the_contract_when_the_clause_is_known() -> None:
    """Turismo leaves the payment to INPS: only the contract is missing."""
    terms = replace(_terms("turismo-federalberghi", "4"), seasonal_direct=None)

    (notice,) = terms.payer("maternity_leave")
    (unread,) = replace(terms, rules=None).payer("maternity_leave")

    assert notice.fact == "peak_period"
    assert unread.fact is None


@pytest.mark.parametrize(
    ("ccnl", "level", "full", "week"),
    [
        ("calzaturiero-assocalzaturifici", "3", None, 39),
        ("calzaturiero-assocalzaturifici", "3", Decimal(36), 36),
        ("elettrico-elettricita-futura", "BS", None, 38),
        ("elettrico-elettricita-futura", "BS", Decimal(40), 40),
        ("sanita-privata-aiop-aris", "B", None, 36),
        ("sanita-privata-aiop-aris", "E", None, 38),
        ("rsa-aiop", "C", None, 40),
        ("energia-petrolio-confindustria", "4-1", None, 40),
    ],
    ids=[
        "ccnl",
        "stated",
        "normal-week",
        "normal-week-stated",
        "level-without-a-week",
        "level-week",
        "before-the-week",
        "ccnl-without-a-week",
    ],
)
def test_the_week_is_the_stated_one_else_the_ccnl_s(
    ccnl: str, level: str, full: Decimal | None, week: int
) -> None:
    """The week of the divisor, else the normal week; 40 hours without one."""
    assert _terms(ccnl, level, full=full).weekly_hours == week


def test_a_ccnl_without_work_rules_has_a_week_of_40_hours() -> None:
    """Neither the rules nor their supplements state one."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(request=SimpleNamespace(full_time_weekly_hours=None)),
    )
    bare = cast("CCNLWorkRules", SimpleNamespace(time_supplements=None))

    assert _normal_week(ctx, None) == _normal_week(ctx, bare) == Decimal(40)
