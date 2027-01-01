"""The quattordicesima of Turismo and FIPE after a month of parental leave.

Art. 161 cc. 4-6 as replaced by the ipotesi of 5 July 2024 (PDF p. 46, sha256
a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b): the ratei
of the "periodi di assenza dal lavoro non retribuiti" are deducted (c. 5),
maternity and paternity count from 1 July 2024 and the parental leave only
"A decorrere dal 1° dicembre 2027" (c. 6).  Maintainer decision of
2026-12-07: a parental leave before that day is an unpaid absence for the
quattordicesima.  The tredicesima keeps it (art. 160 c. 4, no start date).

Level 4, hired 1 January 2024, scatto of 33.05 every 36 months (first on
1 January 2027).  The quattordicesima is the pay in force on 30 June:
- turismo-federalberghi: 1,695.69 in 2026; 1,730.69 + 33.05 in 2027;
- alberghi minori: 1,688.98 in 2026; 1,723.98 + 33.05 in 2027.
March of the window spent in parental leave has no day worked, so it
accrues no twenty-sixth: 11/12 of each component, each rounded:
- 1,695.69 * 11 / 12 = 1,554.38;
- 1,730.69 * 11 / 12 = 1,586.47 and 33.05 * 11 / 12 = 30.30, total 1,616.77;
- 1,688.98 * 11 / 12 = 1,548.23;
- 1,723.98 * 11 / 12 = 1,580.32 and 30.30, total 1,610.62.

FIPE, renewal of 5 June 2024 (PDF p. 17 and 21, sha256 b133dcca1351...):
art. 184 c. 6 counts the parental leave for the quattordicesima only "A far
data dal 1° dicembre 2027"; art. 183 c. 4 and art. 201 c. 8 count it for
the tredicesima from the signature.  Level 4, 1,692.69 in 2026 and 1,722.69
for the quattordicesima of 2027 (the pay on 30 June):
- 1,692.69 * 11 / 12 = 1,551.63;
- 1,722.69 * 11 / 12 = 1,579.13.
Ristorazione collettiva, level 4, 1,652.69 in 2026 (its June table from
September 2025): 1,652.69 * 11 / 12 = 1,514.97.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.events import (
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.unit.italian_payroll_engine.builders import year_plan

_HIRED = date(2024, 1, 1)
_TAKEN = ParentalLeaveTaken(0, 0, 0)
_FEDERALBERGHI = "turismo-federalberghi"
_MINORI = "turismo-federalberghi-alberghi-minori"
_FIPE = "pubblici-esercizi-fipe-angem"
_COLLETTIVA = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"


def _march(year: int, kind: str) -> tuple[WorkEvent, ...]:
    first, last = date(year, 3, 1), date(year, 3, 31)
    if kind == "parental":
        return (ParentalLeaveEvent(first, last, date(year - 1, 6, 1), _TAKEN),)
    if kind == "maternity":
        return (MaternityLeaveEvent(first, last),)
    return ()


def _extra_months(ccnl_id: str, year: int, kind: str) -> dict[str, Decimal]:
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
    ("ccnl_id", "year", "full", "reduced"),
    [
        (_FEDERALBERGHI, 2026, "1695.69", "1554.38"),
        (_FEDERALBERGHI, 2027, "1763.74", "1616.77"),
        (_MINORI, 2026, "1688.98", "1548.23"),
        (_MINORI, 2027, "1757.03", "1610.62"),
        (_FIPE, 2026, "1692.69", "1551.63"),
        (_FIPE, 2027, "1722.69", "1579.13"),
        (_COLLETTIVA, 2026, "1652.69", "1514.97"),
    ],
)
def test_a_month_of_parental_leave_takes_a_twelfth_of_the_fourteenth(
    ccnl_id: str, year: int, full: str, reduced: str
) -> None:
    """Parental leave: 11/12 of the 14th; maternity and the 13th stay whole."""
    none = _extra_months(ccnl_id, year, "none")
    parental = _extra_months(ccnl_id, year, "parental")
    maternity = _extra_months(ccnl_id, year, "maternity")

    assert none["fourteenth"] == Decimal(full)
    assert parental["fourteenth"] == Decimal(reduced)
    assert maternity["fourteenth"] == Decimal(full)
    assert parental["thirteenth"] == maternity["thirteenth"] == none["thirteenth"]


def test_a_commercio_parental_leave_keeps_the_fourteenth() -> None:
    """A CCNL without the clause accrues the 14th during the parental leave."""
    year = 2026
    parental = calculate_competence_year(
        year_plan(
            year,
            "commercio-confcommercio",
            "4",
            events={3: _march(year, "parental")},
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    fourteenth = next(
        r.period_gross
        for r in parental.period_results
        if r.run is not None and r.run.run_kind.value == "fourteenth"
    )

    assert fourteenth == _commercio_full(year)


def _commercio_full(year: int) -> Decimal:
    result = calculate_competence_year(
        year_plan(
            year,
            "commercio-confcommercio",
            "4",
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return next(
        r.period_gross
        for r in result.period_results
        if r.run is not None and r.run.run_kind.value == "fourteenth"
    )


def _leaver_ratei(events: tuple[WorkEvent, ...]) -> dict[int, Decimal]:
    """Return the ratei of a worker hired on 1 January 2026 leaving on 31 March.

    Returns:
        The quantity of each extra month the March run liquidates.
    """
    employment = Employment(
        ccnl_id=_FEDERALBERGHI,
        level_code="4",
        seniority=new_hire(),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31)),
        contract_type=Permanent(),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=employment,
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(events=events),
        )
    )
    return {
        item.month_number: item.quantity
        for item in result.pay_items
        if item.kind == "extra_month_earning"
    }


def test_the_termination_ratei_leave_out_the_month_of_parental_leave() -> None:
    """January and February accrue the 14th, March of leave does not.

    The 13th keeps the three months: art. 160 c. 4 counts the leave.
    """
    assert _leaver_ratei(_march(2026, "parental")) == {
        13: Decimal(3) / 12,
        14: Decimal(2) / 12,
    }
    assert _leaver_ratei(()) == {13: Decimal(3) / 12, 14: Decimal(3) / 12}
