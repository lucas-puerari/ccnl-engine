"""The quattordicesima of FIPE after a month of parental leave.

Renewal of 5 June 2024 (scan, sha256
b133dcca1351c72309389e53eeea21cb9b0459c82736423749206d6f11235c43), art. 184
c. 6: maternity and paternity count for the quattordicesima from the signing,
"A far data dal 1° dicembre 2027 i periodi di congedo parentale"; art. 183
c. 4 counts the parental leave for the tredicesima.  Before 1 December 2027
a parental leave is an absence without pay for the quattordicesima.

Level 4, hired 1 January 2024, June 2026: the quattordicesima is the pay in
force on 30 June, 1,692.69 (pubblici esercizi; ristorazione collettiva
1,652.69, its June table from September 2025).  A March of parental leave
takes a rateo: 1,692.69 * 11 / 12 = 1,551.63 and 1,652.69 * 11 / 12 =
1,514.97; maternity keeps it whole, and the tredicesima keeps every leave.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.unit.italian_payroll_engine.builders import year_plan

_HIRED = date(2024, 1, 1)
_TAKEN = ParentalLeaveTaken(0, 0, 0)


def _march(year: int, kind: str) -> tuple[WorkEvent, ...]:
    first, last = date(year, 3, 1), date(year, 3, 31)
    if kind == "parental":
        return (ParentalLeaveEvent(first, last, date(year - 1, 6, 1), _TAKEN),)
    if kind == "maternity":
        return (MaternityLeaveEvent(first, last),)
    return ()


def _extra_months(ccnl_id: str, kind: str, year: int = 2026) -> dict[str, Decimal]:
    events = _march(year, kind)
    result = calculate_competence_year(
        year_plan(
            year,
            ccnl_id,
            "4",
            events={3: events} if events else None,
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return {
        r.run.run_kind.value: r.period_gross
        for r in result.period_results
        if r.run is not None and r.run.run_kind.value in {"thirteenth", "fourteenth"}
    }


@pytest.mark.parametrize(
    ("ccnl_id", "full", "reduced"),
    [
        ("pubblici-esercizi-fipe-angem", "1692.69", "1551.63"),
        ("pubblici-esercizi-fipe-angem-ristorazione-collettiva", "1652.69", "1514.97"),
    ],
)
def test_a_month_of_parental_leave_before_december_2027(
    ccnl_id: str, full: str, reduced: str
) -> None:
    """Parental leave: 11/12 of the 14th; maternity and the 13th stay whole."""
    none = _extra_months(ccnl_id, "none")
    parental = _extra_months(ccnl_id, "parental")
    maternity = _extra_months(ccnl_id, "maternity")

    assert none["fourteenth"] == Decimal(full)
    assert parental["fourteenth"] == Decimal(reduced)
    assert maternity["fourteenth"] == Decimal(full)
    assert parental["thirteenth"] == none["thirteenth"]
