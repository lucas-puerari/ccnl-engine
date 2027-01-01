"""Direct eligibility, accrual and sub-sector edges for lump sums."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.una_tantum.models import UnaTantumInstallment
from italian_payroll_engine.compensation.una_tantum.rules import (
    _eligible,
    _served,
    owed_months,
    subsector_missing,
)
from italian_payroll_engine.compensation.una_tantum.services import _status
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from tests.mutation.italian_payroll_engine.compensation.una_tantum.test_rules import (
    _una,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


@pytest.mark.parametrize(
    ("hired", "eligible"), [(date(2024, 12, 31), True), (date(2025, 1, 1), False)]
)
def test_eligibility_ends_at_the_covered_period(hired: date, eligible: bool) -> None:
    """The last day of December is covered; a January hire is too late."""
    assert _eligible(_una(), EmploymentPeriod(hired)) is eligible


@pytest.mark.parametrize(
    ("start", "end", "expected"), [(1, 1, [(2024, 1)]), (16, 31, [])]
)
def test_first_and_only_month_counts_on_the_first_day(
    start: int, end: int, expected: list[tuple[int, int]]
) -> None:
    """One January day counts for an early hire, but none for a late hire."""
    assert (
        _served(_una(hired_by_day=15), date(2024, 1, start), date(2024, 1, end))
        == expected
    )


@pytest.mark.parametrize(("end", "expected"), [(14, []), (15, [(2024, 1)])])
def test_hire_cutoff_does_not_create_overlap_when_service_ends_early(
    end: int, expected: list[tuple[int, int]]
) -> None:
    """Ending January 14 earns no month of a period starting January 15."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=EmploymentPeriod(date(2023, 12, 1), date(2024, 1, end))
        ),
    )
    una = _una(covers_from=date(2024, 1, 15), hired_by_day=15)

    assert owed_months(request, una) == expected


@pytest.mark.parametrize(("sector", "missing"), [(None, True), ("sample", False)])
def test_subsector_table_reads_the_employers_declaration(
    sector: str | None, missing: bool
) -> None:
    """A qualifying worker needs a sector to select the €12 table."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=EmploymentPeriod(date(2024, 1, 1)),
            employer=SimpleNamespace(subsector=sector),
        ),
    )
    installment = UnaTantumInstallment(
        paid_in=date(2025, 3, 1), subsector_amounts={"sample": {"A": Decimal(12)}}
    )

    assert subsector_missing(request, (_una(installments=(installment,)),)) is missing


def test_a_sub_sector_not_stated_leaves_the_lump_sum_incomplete() -> None:
    """The amount of the table depends on it."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=EmploymentPeriod(date(2024, 1, 1)),
            employer=SimpleNamespace(subsector=None),
        ),
    )
    installment = UnaTantumInstallment(
        paid_in=date(2025, 3, 1), subsector_amounts={"sample": {"A": Decimal(12)}}
    )

    assert _status(request, (_una(installments=(installment,)),)) == (
        CalculationStatus.INCOMPLETE,
        "una_tantum_subsector_missing",
    )
