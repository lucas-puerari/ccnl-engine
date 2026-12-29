"""Autoscuole UNASCA: the ferie taken beyond the accrual at the end.

CCNL of 28 February 2023, art. 22 c. 7 (p. 22): "il datore di lavoro avrà
diritto di trattenere in sede di liquidazione l'importo corrispondente ai
giorni di ferie goduti e non maturati".  Level 4 in 2026 before the renewal:
1,509.81 a month, over 22 a day.

Hired on 1 January 2026 and ended on 31 May with twelve days taken: 22 x 5/12
= 9.17 days accrued, 2.83 in excess, 2.83 x 1509.81 / 22 = 194.22.  The hours
of the abolished holidays, 32 x 5/12 at 1509.81 / 170, are 118.42.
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
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2026, 1, 1)


def _closing(recover: bool | None, *, days_taken: int = 12) -> PeriodResult:
    opening = fresh_tax_year(
        2026,
        leave_balances=(
            LeaveBalance(
                LeaveBucket.FERIE, 2026, Decimal(88), Decimal(12 * days_taken)
            ),
            LeaveBalance(LeaveBucket.EX_FESTIVITA, 2026, Decimal(128), Decimal(0)),
        ),
    )
    period = EmploymentPeriod(_HIRED, date(2026, 5, 31), recover_excess_ferie=recover)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                contract_type=Permanent(),
                employment_period=period,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                full_time_week_days=5,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=()),
            opening_state=opening,
        )
    )


def _leave(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.removesuffix("_2026-05-regular"): i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("recover", "ferie", "reason"),
    [
        (True, {"leave_ferie": Decimal("-194.22")}, "excess_leave_recovered"),
        (False, {}, "excess_leave_waived"),
    ],
    ids=["recovered", "waived"],
)
def test_the_ferie_taken_in_excess_at_the_end(
    recover: bool, ferie: dict[str, Decimal], reason: str
) -> None:
    """2.83 days withheld at the day of the settlement, or left to the worker."""
    result = _closing(recover)
    hours = {"leave_ex_festivita": Decimal("118.42")}
    assert _leave(result) == ferie | hours
    (decision,) = (
        d for d in result.decisions if d.capability == "termination_residual_leave"
    )
    assert (decision.status, decision.reason_code) == (CalculationStatus.FINAL, reason)
    withheld = result.period_gross - _closing(None).period_gross
    assert withheld == sum(ferie.values())


@pytest.mark.census("autoscuole-unasca")
def test_an_unstated_recovery_leaves_the_ferie_out() -> None:
    """The run names the missing choice of the employer and pays the hours."""
    result = _closing(None)
    assert _leave(result) == {"leave_ex_festivita": Decimal("118.42")}
    (issue,) = (i for i in result.issues if i.fact == "recover_excess_ferie")
    assert (issue.status, issue.blocks) == (CalculationStatus.INCOMPLETE, True)


@pytest.mark.census("autoscuole-unasca")
def test_a_recovery_above_the_pay_is_refused() -> None:
    """The run gives no net below zero: it stops and says why."""
    with pytest.raises(OutOfScopeError) as error:
        _closing(True, days_taken=80)
    assert error.value.reason == "negative_net"


def test_the_choice_is_a_bool() -> None:
    """Any other value is refused by name."""
    with pytest.raises(InvalidInputError, match="recover_excess_ferie"):
        EmploymentPeriod(_HIRED, recover_excess_ferie="yes")  # type: ignore[arg-type]
