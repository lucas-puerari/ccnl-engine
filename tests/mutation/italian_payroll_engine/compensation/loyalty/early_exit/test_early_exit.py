"""Consorzi agrari art. 43 c. 2: part of the award on an early end.

CCNL 2024-2027 (PDF p. 40, sha256
592a52c168c4c1724cc49e7d01c1b010723c5673c5ee88ae06cf60a9074b04ea): "due
delle suddette mensilità, nel caso sia iniziato il ventunesimo anno e
all'intero importo delle tre mensilità, nel caso sia iniziato il
venticinquesimo anno", unless the end is "ai sensi dell'art. 2119".  A
worker in service since 1 June 1997 whose counted service (cc. 3-4, the
breaks left out) starts later: from 1 June 2001 24 whole years on 31 March
2026 (three months), from 1 June 2005 20 (two), from 1 June 2006 19 (none).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(1997, 6, 1)


def _end(
    cause: TerminationCause | None,
    service_from: date,
    *,
    just_cause: bool | None = None,
    started: date = _HIRED,
    month: int = 3,
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            ccnl_id="consorzi-agrari-assocap",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            employment_period=EmploymentPeriod(
                started_on=started,
                uninterrupted_service_started_on=service_from,
                ended_on=date(2026, 3, 31),
                ended_by=cause,
                just_cause=just_cause,
            ),
            run=PayrollRun(run_kind=RunKind.TERMINATION, year=2026, month=month),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _award(result: PeriodResult) -> list[tuple[str, str, Decimal | None]]:
    return [
        (str(d.inputs["whole_years"]), str(d.inputs["months"]), d.amount)
        for d in result.decisions
        if d.reason_code == "loyalty_early_exit"
    ]


def test_the_years_begun_set_the_months() -> None:
    """24 whole years: three months; 20: two, two thirds of the three."""
    ((years, months, three),) = _award(
        _end(TerminationCause.RESIGNATION, date(2001, 6, 1), just_cause=False)
    )
    assert (years, months) == ("24", "3")
    ((years, months, two),) = _award(
        _end(TerminationCause.MUTUAL_AGREEMENT, date(2005, 6, 1))
    )
    assert (years, months) == ("20", "2")
    assert three is not None
    assert two is not None
    assert two == (three * Decimal(2) / Decimal(3)).quantize(Decimal("0.01"))


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_a_just_cause_pays_nothing(cause: TerminationCause) -> None:
    """An end under art. 2119 c.c. loses the award."""
    assert _award(_end(cause, date(2001, 6, 1), just_cause=True)) == []


def test_an_unstated_cause_or_just_cause_pays_nothing() -> None:
    """Without the cause, or the just cause of a dismissal, nothing is paid."""
    assert _award(_end(None, date(2001, 6, 1))) == []
    assert _award(_end(TerminationCause.DEATH, date(2001, 6, 1)))[0][1] == "3"
    unknown = _end(TerminationCause.DISMISSAL, date(2001, 6, 1), just_cause=None)
    assert _award(unknown) == []
    assert any(i.fact == "just_cause" for i in unknown.issues)


def test_too_few_years_or_outside_the_cohort_pay_nothing() -> None:
    """19 whole years; or hired, and counted, after 22 December 1997."""
    assert _award(_end(TerminationCause.DEATH, date(2006, 6, 1))) == []
    late = _end(TerminationCause.DEATH, date(2001, 6, 1), started=date(2001, 6, 1))
    assert _award(late) == []


def test_a_run_of_another_month_pays_nothing() -> None:
    """The award is paid with the run of the month the employment ends."""
    assert _award(_end(TerminationCause.DEATH, date(2001, 6, 1), month=2)) == []
