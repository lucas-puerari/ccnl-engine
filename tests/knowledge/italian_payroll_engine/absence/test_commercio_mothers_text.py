"""Commercio Confcommercio arts. 201 and 203, mothers and fathers (2026 text).

Art. 201 (PDF p. 215): the maternity leave counts "a tutti gli effetti
[...] compresi quelli relativi alla tredicesima e quattordicesima
mensilità, alle ferie, ai permessi di cui all'art. 161 con decorrenza dal
1° marzo 2026".  Level 4, maternity leave through April 2026: the April
twelfth of ferie (26 / 12), ROL (72 / 12) and ex festività (32 / 12), and
the 13th and 14th whole.  Art. 203 (PDF pp. 216-217): two daily rests of
an hour, paid by INPS "l'intero ammontare della retribuzione", advanced by
the employer: 10 hours in March 2026 at 1,781.68 / 168 = 106.05 (a worker
hired in 2025, no seniority increment), taken off
the pay and paid back as indemnity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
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
from italian_payroll_engine.events import (
    LeaveHours,
    MaternityLeaveEvent,
    NursingRestEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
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
_NEW = date(2025, 1, 1)  # no seniority increment yet
_MATERNITY = MaternityLeaveEvent(date(2026, 3, 16), date(2026, 5, 31))
_TWELVE = Decimal(12)
_PLACES = Decimal("1e-10")


def _year(
    events: dict[int, tuple[MaternityLeaveEvent, ...]] | None,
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
def test_the_maternity_leave_counts_for_leave_and_extra_months() -> None:
    """April on leave: every twelfth accrued, the extra months whole."""
    year = _year({3: (_MATERNITY,), 4: (_MATERNITY,), 5: (_MATERNITY,)})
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


@pytest.mark.census("commercio-confcommercio")
def test_the_daily_rests_of_art_203() -> None:
    """Ten hours of rest: off the pay and paid back in full by INPS."""
    days = (2, 3, 4, 5, 6)
    event = NursingRestEvent(
        tuple(LeaveHours(date(2026, 3, d), Decimal(2)) for d in days),
        date(2025, 10, 1),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_NEW, None),
                seniority=SeniorityFact.since(_NEW, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "nursing_rests"]

    assert (
        decision.inputs["deduction"],
        decision.inputs["indemnity"],
        decision.inputs["integration"],
    ) == (Decimal("106.05"), Decimal("106.05"), Decimal(0))
