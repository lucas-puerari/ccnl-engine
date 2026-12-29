"""Temporary teaching assignment to a better-paid school post."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    WeeklyHours,
)
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_higher_post_pays_its_own_tabellare() -> None:
    """Art. 10 c. 10 p. 19; 2026 A2: 25267.04/12 - 23343.12/12 = 160.33.

    The caller selects the assigned post's level for the assignment period,
    and returns to the original post's level when that assignment ends.
    """

    def salary(result: PeriodResult) -> Decimal:
        return sum(
            (p.amount for p in result.pay_items if p.item_id.startswith("base_salary")),
            Decimal(0),
        )

    primary = commercio_run(
        ccnl_id="istruzione-ricerca-aran",
        level_code="DOCENTE_INFANZIA_PRIMARIA",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    secondary = commercio_run(
        ccnl_id="istruzione-ricerca-aran",
        level_code="DOCENTE_SECONDARIA",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert salary(primary) == Decimal("1945.26")
    assert salary(secondary) == Decimal("2105.59")
    assert salary(secondary) - salary(primary) == Decimal("160.33")

    half_post = commercio_run(
        ccnl_id="istruzione-ricerca-aran",
        level_code="DOCENTE_SECONDARIA",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        weekly_hours=WeeklyHours(Decimal(9)),
        full_time_weekly_hours=WeeklyHours(Decimal(18)),
    )
    assert salary(half_post) == Decimal("1052.80")

    # For a partial assignment on top of the original full-time post, the
    # caller states the additional assigned-hours share separately.
    partial = commercio_run(
        ccnl_id="istruzione-ricerca-aran",
        level_code="DOCENTE_INFANZIA_PRIMARIA",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        individual_elements=(
            IndividualElement(
                code="higher_post_partial",
                monthly=Decimal("80.17"),  # (2105.59 - 1945.26) * 9/18
            ),
        ),
    )
    supplement = sum(
        (p.amount for p in partial.pay_items if "higher_post_partial" in p.item_id),
        Decimal(0),
    )
    assert salary(partial) + supplement == Decimal("2025.43")
