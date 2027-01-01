"""The pay chain of the run, kept by an event paid at the terms of its day."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import ContributableHours, Permanent, WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize(
    ("day", "deduction", "tfr"),
    [(2, "40.52", "94.86"), (23, "45.92", "94.46")],
    ids=["level-BS", "level-CS"],
)
def test_a_day_off_in_a_month_of_two_levels_leaves_its_board(
    day: int, deduction: str, tfr: str
) -> None:
    """Live-in domestic worker, level BS to 15 March 2026 and CS from the 16th.

    The month pays 1053.39 x 12/26 + 1193.84 x 14/26 = 1129.02, and board
    and lodging are worth 199.80.  The day off is a 26th of the pay of its
    level, and its 26th of the board, 7.68, leaves the TFR base with it (art.
    19 c. 6): (1129.02 + 199.80 - 40.52 - 7.68) / 13.5 = 94.86, or with 45.92
    at level CS, 94.46.
    """
    week = WeeklyHours(Decimal(54))
    away = AbsenceEvent(
        date(2026, 3, day),
        Decimal(9),
        end_date=date(2026, 3, day),
        no_pay_due=True,
        suspends_accrual=False,
        working_days=1,
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(1)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            run=PayrollRun(RunKind.REGULAR, 3, 2026),
            ccnl_id="lavoro-domestico-convivente",
            level_code="CS",
            opening_state=PeriodState.zero(),
            events=(away,),
            roles=frozenset(),
            contract_type=Permanent(),
            weekly_hours=week,
            full_time_weekly_hours=week,
            contributable_hours=ContributableHours(Decimal(234)),
            month_segments=(
                MonthSegment(date(2026, 3, 1), "BS", week),
                MonthSegment(date(2026, 3, 16), "CS", week),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    amounts = {i.kind: i.amount for i in result.pay_items}

    assert amounts["absence_deduction"] == Decimal(deduction)
    assert amounts["tfr_accrual_item"] == Decimal(tfr)
