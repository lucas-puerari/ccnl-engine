"""The permits of a worker on the extended flexibility, Turismo art. 114 c. 5.

Federalberghi copy of the 2010 text (sha256 efa7c43d517c), PDF pp. 117-118:
with the periods extended to twelve and twenty-four weeks, "per i lavoratori
cui si applichi tale sistema il monte ore annuo di permessi di cui
all'articolo 111 è elevato a 116 ore".  The clause stands whatever becomes of
art. 114 bis: c. 12 of the renewal of 18 January 2014 repealed c. 8 alone.

Level 4, hired 1 January 2026:

- in June the pool is 116 x 6 / 12 = 58 hours, 104 x 6 / 12 = 52 without the
  programme;
- ended 31 October: 116 x 10 / 12 = 96.6667 hours at 1695.69 / 172, 953.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_HIRED = date(2026, 1, 1)
_ROLE = frozenset({"flessibilita_estesa"})


def _month(
    month: int,
    roles: frozenset[str] | None,
    ccnl_id: str = "turismo-federalberghi",
    ended: date | None = None,
) -> PeriodResult:
    cause = TerminationCause.MUTUAL_AGREEMENT if ended else None
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended, cause),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return next(
        r
        for r in year.period_results
        if r.run is not None and r.run.run_id == f"2026-{month:02d}-regular"
    )


def _pool(result: PeriodResult) -> tuple[Decimal, bool]:
    (rol,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.ROL]
    return rol.accrued, rol.exact


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    "ccnl_id", ["turismo-federalberghi", "turismo-federalberghi-alberghi-minori"]
)
def test_the_pool_of_a_worker_on_the_programme(ccnl_id: str) -> None:
    """58 hours after June, in the minor hotels too."""
    assert _pool(_month(6, _ROLE, ccnl_id)) == (Decimal(58), True)


@pytest.mark.parametrize(
    "roles", [None, frozenset(), frozenset({"qualifica_notturna"})]
)
def test_any_other_worker_keeps_the_ordinary_pool(roles: frozenset[str] | None) -> None:
    """52 hours, and unstated roles do not make the balance inexact."""
    assert _pool(_month(6, roles)) == (Decimal(52), True)


@pytest.mark.census("turismo-federalberghi")
def test_the_hours_left_are_paid_at_the_end() -> None:
    """96.6667 hours at the hourly pay of art. 151."""
    result = _month(10, _ROLE, ended=date(2026, 10, 31))
    (paid,) = [
        i.amount
        for i in result.pay_items
        if i.kind == "leave_settlement_item" and i.item_id.startswith("leave_rol")
    ]
    assert paid == Decimal("953.00")
