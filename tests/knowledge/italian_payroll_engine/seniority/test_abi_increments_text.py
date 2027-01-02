"""Signed ABI arts. 94 and 103 (pp. 227, 249), annex 2 (p. 296)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    SeniorityPromotion,
    WeeklyHours,
)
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


@pytest.mark.parametrize(("level", "prior"), [("QD3", "QD2"), ("QD4", "QD3")])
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
    assert all(
        any(
            i.fact == "earned" and "SeniorityFact.earned" in i.message and i.blocks
            for i in r.issues
        )
        for r in (before, after)
    )


@pytest.mark.parametrize("count", [None, 0, 3], ids=["missing", "zero", "three"])
def test_nomination_requires_the_converted_award_even_if_zero(
    count: int | None,
) -> None:
    """Art. 107(2)(b): the latter case adds three times 109.61 to 4396.88."""
    fact = replace(
        new_hire(2000),
        months=315,
        as_of=date(2026, 4, 1),
        promotion=SeniorityPromotion(date(2026, 2, 1), "QD2"),
        earned=None
        if count is None
        else EarnedIncrements(count, Decimal("109.61") * count),
    )
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="QD3",
        month=4,
        employment_period=EmploymentPeriod(date(2000, 1, 1)),
        seniority=fact,
    )
    issues = [i for i in result.issues if i.fact == "earned"]
    assert all("SeniorityFact.earned" in i.message for i in issues)
    assert bool(issues) is (count is None)
    assert all(i.blocks and i.code == "missing_fact" for i in issues)
    assert result.period_gross == Decimal("4725.71" if count == 3 else "4396.88")
