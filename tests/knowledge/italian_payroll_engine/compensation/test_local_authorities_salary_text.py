"""Local salary and compartment allowance, from the signed tables.

2022-2024 Arts. 56 and 60, PDF pp. 80, 83, table B/C p. 85: divide the
annual tabellare by 12, with a separate thirteenth. Starting January
2026, B col. 2 incorporates the two shares of C; only C col. 4 is paid
separately. 2025-2027 Art. 35 and table B, pp. 48, 55: the January
2026 and 2027 amounts already include the incorporation. Art. 36-bis
and table C, pp. 49, 56: the residual allowance rises in July 2027.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    EmploymentSector,
    IndividualElement,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.allowance.models import Allowance

pytestmark = pytest.mark.census("funzioni-locali-aran")

_AGREEMENT = "funzioni-locali-aran"
_LEVELS = ("OPERATORI", "OPERATORI_ESPERTI", "ISTRUTTORI", "FUNZIONARI_EQ")


def _compartment(contract: CCNL, level: str) -> Allowance:
    """Return the compartment allowance, the one owed without a role.

    Returns:
        The only allowance of the level every worker holds.
    """
    (allowance,) = (
        a for a in contract.level_by_code(level).fixed_allowances if not a.role_gated
    )
    return allowance


def test_2024_classification_monthly_tables() -> None:
    """Work January 2024 gross salary from table B col. 1, before tax."""
    annual = ("19645.43", "20452.55", "22986.59", "24941.67")
    contract = load_ccnl(_AGREEMENT)
    for code, printed in zip(_LEVELS, annual, strict=True):
        expected = (Decimal(printed) / 12).quantize(Decimal("0.01"), ROUND_HALF_UP)
        assert (
            contract.level_by_code(code).base_salary.value_at(date(2024, 1, 1))
            == expected
        )


def test_three_annual_salary_tranches() -> None:
    """Table B lists each annual replacement, not a series of additions."""
    contract = load_ccnl(_AGREEMENT)
    for calendar_year, annual in (
        (2025, ("20108.99", "20935.19", "23528.99", "25530.15")),
        (2026, ("20690.51", "21559.19", "24235.55", "26304.27")),
        (2027, ("21060.47", "21945.59", "24670.31", "26776.35")),
    ):
        for code, printed in zip(_LEVELS, annual, strict=True):
            expected = (Decimal(printed) / 12).quantize(Decimal("0.01"), ROUND_HALF_UP)
            actual = contract.level_by_code(code).base_salary.value_at(
                date(calendar_year, 1, 1)
            )
            assert actual == expected


def test_compartment_incorporation_moves_pay_from_allowance_to_salary() -> None:
    """January 2026: 23,138.75/12 + 91.40 = 2,019.63, plus 32.06 only."""
    allowance = _compartment(load_ccnl(_AGREEMENT), "ISTRUTTORI")
    assert allowance.monthly.value_at(date(2025, 12, 31)) == Decimal("45.80")
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        month=1,
        run=PayrollRun.regular(2026, 1),
    )
    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("2019.63")
    ]
    assert [
        i.amount for i in result.pay_items if i.kind == "fixed_allowance_earning"
    ] == [Decimal("32.06")]


def test_residual_compartment_allowance_and_july_2027_increase() -> None:
    """Art. 36-bis, p. 49 and Table C, p. 56: the general July 2027 rates.

    For Istruttori, 32.06 + 13.77 = 45.83. An Art. 43 employer pending the
    allocation decree is still at 32.06; this test prices the general case,
    not the employer-specific prerequisite, which the engine cannot check.
    """
    contract = load_ccnl(_AGREEMENT)
    table = (
        ("22.68", "32.42"),
        ("27.52", "39.34"),
        ("32.06", "45.83"),
        ("36.33", "51.94"),
    )
    for code, (before, after) in zip(_LEVELS, table, strict=True):
        allowance = _compartment(contract, code)
        assert allowance.months_per_year == 12
        assert allowance.monthly.value_at(date(2026, 1, 1)) == Decimal(before)
        assert allowance.monthly.value_at(date(2027, 6, 30)) == Decimal(before)
        assert allowance.monthly.value_at(date(2027, 7, 1)) == Decimal(after)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 7),
            payment_date=date(2027, 7, 27),
            employment=Employment(
                ccnl_id=_AGREEMENT,
                level_code="ISTRUTTORI",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2020, 1, 1)),
            ),
            employer=EmployerProfile(Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert [
        i.amount for i in result.pay_items if i.kind == "fixed_allowance_earning"
    ] == [Decimal("45.83")]


def test_fixed_pay_is_proportional_to_part_time() -> None:
    """Art. 55(10), PDF p. 79: 18/36 of 2,019.63 and 32.06 gives 1,009.82 and 16.03."""
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("1009.82")
    ]
    assert [
        i.amount for i in result.pay_items if i.kind == "fixed_allowance_earning"
    ] == [Decimal("16.03")]


def test_promotion_uses_the_new_area_from_its_effective_date() -> None:
    """Art. 13(3), p. 22: 21,559.19/12 before March; 24,235.55/12 after."""
    employment = replace(
        commercio_l4(),
        ccnl_id=_AGREEMENT,
        level_code="OPERATORI_ESPERTI",
        sector=EmploymentSector.PUBLIC,
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    plan = year(employment, changes=(EmploymentChange(date(2026, 3, 1), "ISTRUTTORI"),))
    result = PayrollEngine.bundled().calculate_competence_year(plan)
    actual = {
        period.run.run_id: [
            item.amount
            for item in period.pay_items
            if item.kind == "base_salary_earning"
        ]
        for period in result.period_results
        if period.run is not None
    }
    assert actual["2026-02-regular"] == [Decimal("1796.60")]
    assert actual["2026-03-regular"] == [Decimal("2019.63")]


def test_promoted_worker_keeps_the_certified_residual_over_a_renewal() -> None:
    """Art. 13(3), p. 22: 2,200 - 2,019.63 = 180.37; not reduced by renewal."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 3),
            payment_date=date(2027, 3, 27),
            employment=Employment(
                ccnl_id=_AGREEMENT,
                level_code="ISTRUTTORI",
                employment_period=EmploymentPeriod(date(2020, 1, 1)),
                contract_type=Permanent(),
                individual_elements=(
                    IndividualElement("promotion_residual", Decimal("180.37")),
                ),
            ),
            employer=EmployerProfile(Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert amounts(result, "allowance_promotion_residual") == [Decimal("180.37")]
    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("2055.86")
    ]


def test_reconstituted_employment_uses_the_retained_area_without_old_ria() -> None:
    """Art. 26(3), p. 38: omit old 60 RIA and 40 personal pay; 2,051.69 remains."""
    before = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        individual_elements=(
            IndividualElement("ria", Decimal(60)),
            IndividualElement("retained_personal", Decimal(40)),
        ),
    )
    after = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="ISTRUTTORI",
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
    )
    assert gross_before_public_tfr(before) == Decimal("2151.69")
    assert gross_before_public_tfr(after) == Decimal("2051.69")
