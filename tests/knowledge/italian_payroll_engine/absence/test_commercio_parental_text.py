"""Commercio Confcommercio art. 202, the parental leave (2026 text, PDF p. 216).

"I periodi di congedo parentale sono computati nell'anzianità di servizio
e non comportano riduzione di ferie, riposi, permessi di cui all'art. 161
con decorrenza dal 1° marzo 2026 [...] tredicesima e quattordicesima
mensilità".  Level 4, a month of parental leave in April 2026: the 13th
and the 14th whole (1,818.75), the April twelfth of ferie (26 / 12) and of
the ROL and ex festività (72 / 12, 32 / 12) accrued.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.year.results import CompetenceYearResult

_HIRED = date(2005, 1, 1)
_APRIL = ParentalLeaveEvent(
    date(2026, 4, 1), date(2026, 4, 30), date(2025, 6, 1), ParentalLeaveTaken(0, 0, 0)
)
_TWELVE = Decimal(12)
_PLACES = Decimal("1e-10")


def _year(
    events: dict[int, tuple[ParentalLeaveEvent, ...]] | None,
) -> CompetenceYearResult:
    return calculate_competence_year(
        year_plan(
            2026,
            "commercio-confcommercio",
            "4",
            events=events,
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _extra_months(year: CompetenceYearResult) -> list[Decimal]:
    return [
        r.period_gross
        for r in year.period_results
        if r.run is not None and r.run.run_kind.value in {"thirteenth", "fourteenth"}
    ]


@pytest.mark.census("commercio-confcommercio")
def test_the_parental_leave_reduces_neither_extra_month_nor_leave() -> None:
    """A month of leave in April: every rateo and twelfth as if worked."""
    year = _year({4: (_APRIL,)})
    runs = {r.run.run_id: r for r in year.period_results if r.run is not None}
    march, april = runs["2026-03-regular"], runs["2026-04-regular"]
    accrued = {
        b.bucket: (b.accrued - m.accrued).quantize(_PLACES)
        for b, m in zip(april.leave_balances, march.leave_balances, strict=True)
    }

    assert accrued == {
        LeaveBucket.FERIE: (Decimal(26) / _TWELVE).quantize(_PLACES),
        LeaveBucket.ROL: (Decimal(72) / _TWELVE).quantize(_PLACES),
        LeaveBucket.EX_FESTIVITA: (Decimal(32) / _TWELVE).quantize(_PLACES),
    }
    assert _extra_months(year) == _extra_months(_year(None))
