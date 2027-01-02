"""Signed ABI arts. 94 and 103 (pp. 227, 249), annex 2 (p. 296)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    Employment,
    PayrollEngine,
    PayrollRun,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.census("bancari-abi")


def test_the_annex_amounts_include_the_restructuring_element() -> None:
    """Annex 2: 41.55 + 7.99 = 49.54; 95.31 + 14.30 = 109.61."""
    increments = load_ccnl("bancari-abi").parameters.seniority_increments
    assert increments.amount_by_level["3A1"].value_at(date(2026, 3, 1)) == Decimal(
        "49.54"
    )
    assert increments.amount_by_level["QD3"].value_at(date(2026, 3, 1)) == Decimal(
        "109.61"
    )
    assert increments.amount_by_level["1e2A"].value_at(date(2026, 3, 1)) == Decimal(
        "34.66"
    )  # 29.07 + 5.59


def test_an_area_worker_gets_the_first_increment_after_four_years() -> None:
    """Art. 103: 3A1 March 2022 hire earns EUR 49.54 in March 2026."""
    before = _run("3A1", PayrollRun.regular(2026, 3), hired=date(2022, 4, 1))
    after = _run("3A1", PayrollRun.regular(2026, 3), hired=date(2022, 3, 1))
    assert before.period_gross == Decimal("2742.34")
    assert after.period_gross - before.period_gross == Decimal("49.54")


@pytest.mark.parametrize(
    ("month", "gross"), [(2, "2715.28"), (3, "2791.88"), (4, "2791.88")]
)
def test_a_mid_month_hire_is_paid_from_the_maturation_month(
    month: int, gross: str
) -> None:
    """The March minimum of 2742.34 takes the 49.54 step from 1 March."""
    result = _run("3A1", PayrollRun.regular(2026, month), hired=date(2022, 3, 15))
    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(("last_day", "step"), [(14, "0.00"), (15, "24.77")])
def test_the_step_must_mature_by_the_last_day_of_employment(
    last_day: int, step: str
) -> None:
    """Art. 103 starts the 49.54 step; 15/30 paid days yield 24.77."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2022, 3, 15), date(2026, 3, last_day)),
    )
    decision = next(d for d in result.decisions if d.capability == "seniority")
    assert decision.amount == Decimal(step)
    assert decision.inputs["months_at_run"] == str(47 if last_day == 14 else 48)


@pytest.mark.parametrize(
    ("award_day", "count", "gross"),
    [(1, 1, "4506.49"), (14, 0, "4396.88"), (15, 1, "4506.49")],
)
def test_a_march_nomination_award_states_what_is_in_march_pay(
    award_day: int, count: int, gross: str
) -> None:
    """March already includes the 109.61 step; a stated zero overrides it."""
    fact = SeniorityFact(
        314,
        date(2026, 3, award_day),
        SenioritySource.EMPLOYER_RECORDS,
        promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"),
        earned=EarnedIncrements(count, count * Decimal("109.61")),
    )
    result = commercio_run(ccnl_id="bancari-abi", level_code="QD3", seniority=fact)
    assert result.period_gross == Decimal(gross)  # 4396.88 + count * 109.61


def test_a_former_apprentices_award_already_includes_the_credit() -> None:
    """36 + half of 36 = 54 credited months; one 49.54 step, not two."""
    fact = SeniorityFact(
        36,
        date(2026, 1, 1),
        SenioritySource.PAYSLIP,
        apprenticeship_months=36,
        earned=EarnedIncrements(1, Decimal("49.54")),
    )
    result = commercio_run(ccnl_id="bancari-abi", level_code="3A1", seniority=fact)
    assert amounts(result, "seniority") == [Decimal("49.54")]
    assert result.period_gross == Decimal("2791.88")  # 2742.34 + 49.54


def test_the_frozen_clock_reaches_its_fifth_step_in_short_february() -> None:
    """July 2008 to February 2026: 211 - 19 = 192 = 48 + 4 * 36 months."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=2,
        employment_period=EmploymentPeriod(date(2008, 7, 31)),
    )
    assert amounts(result, "seniority") == [Decimal("247.70")]  # 5 * 49.54
    assert result.period_gross == Decimal("2962.98")  # 2715.28 + 247.70


def test_the_year_plan_and_tfr_use_the_march_step() -> None:
    """TFR: 201.13 - 13.58 in February, 206.81 - 13.96 in March."""
    hired = date(2022, 3, 15)
    plan = CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="bancari-abi",
            level_code="3A1",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact(
                0, hired, SenioritySource.EMPLOYER_RECORDS, apprenticeship_months=0
            ),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
    )
    runs = {
        r.run: r
        for r in PayrollEngine.bundled().calculate_competence_year(plan).period_results
    }
    feb, mar = (runs[PayrollRun.regular(2026, m)] for m in (2, 3))
    assert (feb.period_gross, mar.period_gross) == (
        Decimal("2715.28"),
        Decimal("2791.88"),
    )
    assert [
        sum(e.amount for e in r.ledger_entries if e.account is AccountKind.TFR_ACCRUAL)
        for r in (feb, mar)
    ] == [Decimal("187.55"), Decimal("192.85")]
    assert runs[PayrollRun.thirteenth(2026, 12)].period_gross == Decimal("2791.88")


def test_the_1994_area_cohort_gets_twelve_not_eight() -> None:
    """Art. 103 c. 2: 1986 hire at 3A1: 12 * 49.54 = EUR 594.48."""
    old = _run("3A1", PayrollRun.regular(2026, 3), hired=date(1986, 1, 1))
    new = _run("3A1", PayrollRun.regular(2026, 3), hired=date(1995, 1, 1))
    assert old.period_gross == Decimal("3336.82")
    assert new.period_gross == Decimal("3138.66")  # 2742.34 + 8 * 49.54


def test_the_third_quadro_has_seven_increments_at_most() -> None:
    """Art. 94 c. 2: 2000 hire QD3 pays 7 * 109.61 = EUR 767.27."""
    result = _run("QD3", PayrollRun.regular(2026, 3), hired=date(2000, 1, 1))
    assert result.period_gross == Decimal("5164.15")  # 4396.88 + 767.27


def test_part_time_service_counts_in_full_but_the_increment_is_prorated() -> None:
    """Part-time 18.5/37, four years: half of EUR 49.54 is EUR 24.77."""
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        hired=date(2022, 3, 1),
        weekly_hours=WeeklyHours(Decimal("18.5")),
    )
    assert result.period_gross == Decimal("1395.94")  # 2742.34/2 + 49.54/2


@pytest.mark.parametrize(("level", "prior"), [("QD3", "QD2"), ("QD4", "QD2")])
def test_nomination_restarts_the_first_four_years(level: str, prior: str) -> None:
    """Art. 94 p. 227: after 47 months zero; after 48 months EUR 109.61."""
    fact = replace(
        new_hire(2000), promotion=SeniorityPromotion(date(2022, 3, 15), prior)
    )
    before, after = (
        commercio_run(
            ccnl_id="bancari-abi",
            level_code=level,
            month=month,
            employment_period=EmploymentPeriod(date(2000, 1, 1), None),
            seniority=fact,
        )
        for month in (2, 3)
    )
    assert amounts(before, "seniority") == []
    assert amounts(after, "seniority") == [Decimal("109.61")]
    assert all(not any(i.fact == "earned" for i in r.issues) for r in (before, after))
