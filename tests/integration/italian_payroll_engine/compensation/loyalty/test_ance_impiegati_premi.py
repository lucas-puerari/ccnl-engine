"""Edilizia ANCE impiegati: the premio di fedeltà and the 4 November.

Level 5: minimo 1,676.02, contingenza 523.35, EDR 10.33, 2,209.70.
Art. 65: hired 15 April 2000, dismissed 14 October 2026 not for
disciplinary reasons, six whole months including the last day: 2,209.70 x
6 / 12 = 1,104.85.  Art. 43: 1/25 of the monthly pay for 4 November with the
November pay: 88.39 if in service on the fourth, zero if hired later.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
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


def _run(month: int, period: EmploymentPeriod, kind: RunKind) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(20), provincial_pay_element=False
            ),
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            ccnl_id="edilizia-ance-impiegati",
            level_code="5",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            employment_period=period,
            run=PayrollRun(run_kind=kind, year=2026, month=month),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


@pytest.mark.parametrize(
    ("disciplinary", "awards"),
    [(False, [Decimal("1104.85")]), (True, [])],
    ids=["dismissal", "disciplinary"],
)
def test_a_dismissal_pays_the_twelfths_of_the_premio(
    disciplinary: bool, awards: list[Decimal]
) -> None:
    """Six twelfths of 2,209.70; nothing on a disciplinary dismissal."""
    period = EmploymentPeriod(
        started_on=date(2000, 4, 15),
        ended_on=date(2026, 10, 14),
        ended_by=TerminationCause.DISMISSAL,
        disciplinary_dismissal=disciplinary,
    )
    result = _run(10, period, RunKind.TERMINATION)

    assert [
        i.amount for i in result.pay_items if i.kind == "loyalty_premium_earning"
    ] == awards


def test_the_fourth_of_november_is_paid_with_november() -> None:
    """Hired on the fourth: 1/25 of 2,209.70; hired on the tenth: nothing."""
    result = _run(11, EmploymentPeriod(date(2026, 11, 4), None), RunKind.REGULAR)
    (decision,) = [d for d in result.decisions if d.capability == "sunday_holiday"]

    assert decision.reason_code == "ex_november_fourth"
    assert decision.amount == Decimal("88.39")
    assert decision.inputs["hourly_divisor"] == Decimal(25)

    late = _run(11, EmploymentPeriod(date(2026, 11, 10), None), RunKind.REGULAR)
    assert not any(d.capability == "sunday_holiday" for d in late.decisions)
