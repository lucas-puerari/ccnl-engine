"""Ferie keeps the value of the working time at accrual, not a blended rate."""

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
_FULL = WeeklyHours(_D(40))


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
    assert not any(i.code == "leave_hours_unstated" for i in result.issues)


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
    # Six half-time twelfths plus one full-time twelfth, at 2,742.34 x 13/360.
    assert sum(_amount(r, "leave_ferie") for r in results) == _D("660.19")


@pytest.mark.parametrize(("accrued_ratio", "delta"), [("1", "495.14"), ("0.25", "0")])
def test_abi_current_rate_applies_only_if_favourable(
    accrued_ratio: str, delta: str
) -> None:
    """Half-time current pay wins over quarter-time, but not full-time accrual."""
    employee = replace(
        commercio_l4(),
        ccnl_id="bancari-abi",
        level_code="3A1",
        weekly_hours=WeeklyHours(_D("18.5")),
        full_time_weekly_hours=WeeklyHours(_D(37)),
    )
    state = fresh_tax_year(2026)
    balance = LeaveBalance(
        _FERIE, 2026, _D(120), _D(0), hours_lots=((_D(120), _D(accrued_ratio)),)
    )
    request = replace(
        period(employee, 7, facts=_FACTS),
        opening_state=replace(
            state, accrual=replace(state.accrual, leave=LeaveAccount((balance,)))
        ),
    )
    result = ENGINE.calculate_period(request)
    assert _amount(result, "leave_hours") == _D(delta)
    notices = [
        i for i in result.issues if i.code == "ferie_current_rate_less_favourable"
    ]
    if accrued_ratio == "1":
        (notice,) = notices
        assert not notice.blocks
        assert notice.source is not None
        assert notice.source.page == "57"
    else:
        assert notices == []
