"""Ferie preserves accrual lots and the applicable current-pay floor."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
    year,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_D = Decimal
_FERIE = LeaveBucket.FERIE
_JULY = date(2026, 7, 1)
_TAKEN = LeaveTakenEvent(date(2026, 7, 6), _FERIE, _D(10))
_FACTS = replace(RESIDENT_ALGHERO, events=(_TAKEN,))
_HALF = WeeklyHours(_D(20))


def _amount(result: PeriodResult, prefix: str) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith(prefix)), _D(0)
    )


def test_july_conversion_and_cashout_in_a_year_plan() -> None:
    """Six months accrue 13 full-time days; July adds 26/12 at half time."""
    ended = EmploymentPeriod(HIRED, date(2026, 7, 31), TerminationCause.RESIGNATION)
    results = ENGINE.calculate_competence_year(
        year(
            commercio_l4(ended),
            periods={7: _FACTS},
            changes=(EmploymentChange(_JULY, weekly_hours=_HALF),),
        )
    ).period_results
    # July full-time pay is 1,783.75; add five days of that rate.
    assert sum(_amount(r, "leave_hours") for r in results) == _D("343.03")
    # The remaining three full-time days plus 26/12 half-time days.
    assert sum(_amount(r, "leave_ferie") for r in results) == _D("280.14")


@pytest.mark.parametrize(
    ("week", "supplement"),
    [((4, 4, 4, 4, 4, 0, 0), "343.03"), ((8, 8, 8, 0, 0, 0, 0), "274.42")],
    ids=["horizontal", "vertical"],
)
@pytest.mark.parametrize("changed", [False, True])
def test_imported_ten_days_at_part_time(
    week: tuple[int, ...], supplement: str, *, changed: bool
) -> None:
    """Value ten days without recounting them; add five or four full-time days."""
    pattern = WorkPattern(weekday_hours=tuple(map(_D, week)))
    employee = replace(
        commercio_l4(), weekly_hours=WeeklyHours(_D(sum(week))), work_pattern=pattern
    )
    state = fresh_tax_year(2026)
    balance = LeaveBalance(
        _FERIE, 2026, _D(120), _D(0), hours_lots=((_D(120), _D(1)),) if changed else ()
    )
    request = replace(
        period(employee, 7, facts=_FACTS),
        opening_state=replace(
            state, accrual=replace(state.accrual, leave=LeaveAccount((balance,)))
        ),
    )
    result = ENGINE.calculate_period(request)
    assert _amount(result, "leave_hours") == (_D(supplement) if changed else 0)
    assert result.closing_state.accrual.leave.balance(_FERIE, 2026).taken == 10
    assert any(i.code == "leave_hours_unstated" for i in result.issues) is not changed


def test_reverse_change_at_exit_without_an_explicit_pay_clause() -> None:
    """ABI speaks of leave taken during part time, not leave paid at exit."""
    ended = EmploymentPeriod(HIRED, date(2026, 7, 31), TerminationCause.RESIGNATION)
    employee = replace(
        commercio_l4(ended),
        ccnl_id="bancari-abi",
        level_code="3A1",
        weekly_hours=WeeklyHours(_D("18.5")),
        full_time_weekly_hours=WeeklyHours(_D(37)),
    )
    results = ENGINE.calculate_competence_year(
        year(
            employee,
            changes=(EmploymentChange(_JULY, weekly_hours=WeeklyHours(_D(37))),),
        )
    ).period_results
    # Seven full-value twelfths at 2,742.34 x 13/360 per day.
    assert sum(_amount(r, "leave_ferie") for r in results) == _D("1155.34")


@pytest.mark.parametrize(
    ("agreement", "before", "after", "hours", "amount"),
    [
        ("bancari-abi", "3A4", "3A1", 37, "1276.14"),
        ("metalmeccanico-federmeccanica", "B1", "C3", 40, "1234.34"),
        ("commercio-confcommercio", "3", "4", 40, "1096.74"),
    ],
)
def test_lower_level_during_exit_month(
    agreement: str, before: str, after: str, hours: int, amount: str
) -> None:
    """The July pay floor survives known full-time lots."""
    ended = EmploymentPeriod(HIRED, date(2026, 7, 31), TerminationCause.RESIGNATION)
    employee = replace(
        commercio_l4(ended),
        ccnl_id=agreement,
        level_code=before,
        weekly_hours=WeeklyHours(_D(hours)),
        full_time_weekly_hours=WeeklyHours(_D(hours)),
    )
    results = ENGINE.calculate_competence_year(
        year(employee, changes=(EmploymentChange(date(2026, 7, 16), level_code=after),))
    ).period_results
    assert sum(_amount(r, "leave_ferie") for r in results) == _D(amount)


def test_commissions_are_not_an_hours_supplement() -> None:
    """Ten full-time days at half time add 5 x 1,719.11 / 26 only."""
    results = ENGINE.calculate_competence_year(
        year(
            replace(commercio_l4(), level_code="OV1"),
            periods={
                7: replace(
                    _FACTS, commission=CommissionFacts(twelve_month_average=_D(500))
                )
            },
            changes=(EmploymentChange(_JULY, weekly_hours=_HALF),),
        )
    ).period_results
    assert sum(_amount(r, "leave_hours") for r in results) == _D("330.60")


@pytest.mark.parametrize(("day", "supplement"), [(10, "171.51"), (13, "240.12")])
def test_ten_days_cross_a_change_of_hours(day: int, supplement: str) -> None:
    """Five or seven days add half of 1,783.75 / 26; Saturday counts."""
    taken = replace(_TAKEN, event_date=date(2026, 7, day))
    results = ENGINE.calculate_competence_year(
        year(
            commercio_l4(),
            periods={7: replace(_FACTS, events=(taken,))},
            changes=(EmploymentChange(date(2026, 7, 16), weekly_hours=_HALF),),
        )
    ).period_results
    assert sum(_amount(r, "leave_hours") for r in results) == _D(supplement)
    july = next(r for r in results if r.period_id.month == 7)
    assert july.closing_state.accrual.leave.balance(_FERIE, 2026).taken == 10


@pytest.mark.parametrize("hours", [20, 40])
def test_constant_hours_need_one_lot_and_no_new_decision_input(hours: int) -> None:
    """Keep one ratio for a future change but do not report a neutral share."""
    ended = EmploymentPeriod(HIRED, date(2026, 7, 31), TerminationCause.RESIGNATION)
    employee = replace(commercio_l4(ended), weekly_hours=WeeklyHours(_D(hours)))
    results = ENGINE.calculate_competence_year(year(employee)).period_results
    june = next(
        r for r in results if r.period_id.month == 6 and _amount(r, "base_salary")
    )
    balance = june.closing_state.accrual.leave.balance(_FERIE, 2026)
    assert balance.hours_lots == ((_D(156), _D(hours) / 40),)
    assert not any(
        "ferie_hours_share" in d.inputs for r in results for d in r.decisions
    )
