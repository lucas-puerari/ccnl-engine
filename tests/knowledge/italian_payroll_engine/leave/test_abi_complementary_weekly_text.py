"""Signed ABI Art. 3(2), coordinated PDF pp. 11-12, CNEL 221747."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.serializers import (
    period_state_from_json,
    period_state_to_json,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    AbsenceEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SickLeaveEvent,
    WageSupportEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.leave.accrual.rules import worked_weeks
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.inputs import PeriodState

pytestmark = pytest.mark.census("bancari-abi")

_WEEK = (Decimal(1),) * 5 + (Decimal(0),) * 2
_ROLE = frozenset({"complementary_reassigned"})


def _credit(month: int, roles: frozenset[str] | None = _ROLE) -> Decimal:
    """Return the accrued ROL twelfths in an ordinary 2026 run.

    Returns:
        The credited twelfths.
    """
    result = commercio_run(
        month=month, ccnl_id="bancari-abi", level_code="3A1", roles=roles
    )
    return next(
        b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.ROL
    )


def test_weekly_credit() -> None:
    """Four weeks add 10h, EUR 133.82 at 3A1 (2742.34 / 204.92 * 10).

    Five weeks add 12.5h, EUR 167.28. The separate annual 7.4h
    accrues 7.4/12 hours in either month; a weekly credit is 12 twelfths.
    """
    rule = load_ccnl("bancari-abi").work_rules
    assert rule is not None
    assert rule.leave_rules is not None
    weekly = rule.leave_rules.permits[0].worked_week_hours
    assert weekly is not None
    assert weekly.hours == Decimal("2.5")
    assert weekly.role == "complementary_reassigned"
    assert _credit(4) == Decimal("127.4")
    assert _credit(5) == Decimal("157.4")
    assert _credit(4, frozenset()) == Decimal("7.4")
    assert _credit(4, None) == Decimal("7.4")


@pytest.mark.parametrize(
    ("hours", "twelfths"),
    [("157.49", "127.4"), ("157.50", "37.4")],
    ids=["partial", "full"],
)
def test_wage_support_identifies_only_a_full_month_of_unworked_days(
    hours: str, twelfths: str
) -> None:
    """April: 21 x 7.5 scheduled hours. Full support leaves March 30-31 worked.

    Those days credit one week, so 7.4 + 2.5 x 12 = 37.4 twelfths.
    A partial monthly claim locates no days: all four weeks remain (127.4).
    """
    result = commercio_run(
        WageSupportEvent(
            date(2026, 4, 1),
            Decimal(hours),
            Decimal("157.50"),
            Decimal("2742.34"),
            Decimal("13.38"),
            Decimal(0),
        ),
        month=4,
        ccnl_id="bancari-abi",
        level_code="3A1",
        roles=_ROLE,
    )
    assert next(
        b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.ROL
    ) == Decimal(twelfths)


def test_week_end_absence_and_exit() -> None:
    """A whole week removes 2.5h (EUR 33.46); one day retains it.

    An exit on 10 April closes two weeks, not four: 5h, EUR 66.91.
    """
    period = EmploymentPeriod(date(2020, 1, 1))
    week = frozenset(date(2026, 4, d) for d in range(6, 12))
    assert worked_weeks(2026, 4, period, frozenset(), _WEEK) == 4
    assert worked_weeks(2026, 4, period, week, _WEEK) == 3
    assert worked_weeks(2026, 4, period, week - {date(2026, 4, 6)}, _WEEK) == 4
    exit_period = EmploymentPeriod(date(2020, 1, 1), date(2026, 4, 10))
    assert worked_weeks(2026, 4, exit_period, frozenset(), _WEEK) == 2
    assert worked_weeks(2026, 4, exit_period, week, _WEEK) == 1
    late_hire = EmploymentPeriod(date(2026, 4, 30))
    assert worked_weeks(2026, 4, late_hire, frozenset(), _WEEK) == 0


def test_whole_week_absence_in_the_run() -> None:
    """Six whole absent days cost 2.5h, one worked day restores EUR 33.46."""

    def credit(start: int) -> Decimal:
        """Return the ROL accrual from a whole-day unpaid absence.

        Returns:
            The credited twelfths.
        """
        result = commercio_run(
            AbsenceEvent(
                date(2026, 4, start),
                Decimal(8 * (12 - start)),
                end_date=date(2026, 4, 11),
                suspends_accrual=False,
                no_pay_due=True,
                working_days=12 - start,
            ),
            month=4,
            ccnl_id="bancari-abi",
            level_code="3A1",
            roles=_ROLE,
        )
        return next(
            b.accrued_twelfths
            for b in result.closing_state.accrual.leave.balances
            if b.bucket is LeaveBucket.ROL
        )

    assert credit(6) == Decimal("97.4")
    assert credit(7) == Decimal("97.4")  # The 6th is Easter Monday, not a worked day.
    assert credit(8) == Decimal("127.4")


_APRIL = date(2026, 4, 1), date(2026, 4, 30)
_EXISTING_EMPLOYMENT = EmploymentPeriod(date(2020, 1, 1))


def _rol(
    *events: WorkEvent,
    month: int = 4,
    level: str = "3A1",
    employment_period: EmploymentPeriod = _EXISTING_EMPLOYMENT,
    opening: PeriodState | None = None,
    weekly_hours: WeeklyHours | None = None,
    full_time_weekly_hours: WeeklyHours | None = None,
) -> Decimal:
    """Read the month's ROL balance.

    Returns:
        ROL twelfths in the closing balance, or zero without a bucket.
    """
    result = commercio_run(
        *events,
        month=month,
        ccnl_id="bancari-abi",
        level_code=level,
        roles=_ROLE,
        employment_period=employment_period,
        opening=opening,
        weekly_hours=weekly_hours,
        full_time_weekly_hours=full_time_weekly_hours,
    )
    return next(
        (
            b.accrued_twelfths
            for b in result.closing_state.accrual.leave.balances
            if b.bucket is LeaveBucket.ROL
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    "event",
    [
        SickLeaveEvent(_APRIL[0], Decimal(0), sick_days=30),
        MaternityLeaveEvent(*_APRIL),
        WorkInjuryEvent(*_APRIL),
        ParentalLeaveEvent(*_APRIL, date(2025, 10, 1), ParentalLeaveTaken(0, 0, 0)),
        LeaveTakenEvent(_APRIL[0], LeaveBucket.FERIE, Decimal(20)),
    ],
    ids=["sickness", "maternity", "injury", "parental", "ferie"],
)
def test_no_weekly_credit_without_work_in_april(event: WorkEvent) -> None:
    """Four unworked weeks lose 10h (EUR 133.82); 30-31 March matter too."""
    march = commercio_run(
        LeaveTakenEvent(date(2026, 3, 30), LeaveBucket.FERIE, Decimal(2)),
        month=3,
        ccnl_id="bancari-abi",
        level_code="3A1",
        roles=_ROLE,
    )
    assert _rol() == Decimal("127.4")
    assert _rol(event) == Decimal("37.4")  # Only 30-31 March work is presumed.
    assert _rol(event, opening=march.closing_state) - Decimal("157.4") == Decimal("7.4")


def test_full_day_permits_remove_one_april_week() -> None:
    """37h covers the five April 13-17 days; with 7.4h left, Friday counts."""
    monday = date(2026, 4, 13)
    hours = WeeklyHours(Decimal(37))
    assert _rol(LeaveTakenEvent(monday, LeaveBucket.ROL, Decimal(37))) == Decimal(
        "97.4"
    )
    assert _rol(
        LeaveTakenEvent(monday, LeaveBucket.ROL, Decimal("29.6")),
        full_time_weekly_hours=hours,
    ) == Decimal("127.4")


def test_ferie_crossing_month_end_removes_the_week_once() -> None:
    """March 30 through April 3: March has 5 weeks, April 3, not 4."""
    march = commercio_run(
        LeaveTakenEvent(date(2026, 3, 30), LeaveBucket.FERIE, Decimal(5)),
        month=3,
        ccnl_id="bancari-abi",
        level_code="3A1",
        roles=_ROLE,
    )
    assert _rol(month=3) == Decimal("157.4")
    assert _rol() == Decimal("127.4")
    carried = period_state_from_json(
        period_state_to_json(march.closing_state, envelope={})
    )
    assert _rol(opening=carried.state) == Decimal("157.4") + Decimal("97.4")


def test_exit_closes_the_final_partial_week_once() -> None:
    """April 30 exit adds a fifth week, i.e. 12.5h rather than 10h."""
    employment = EmploymentPeriod(date(2020, 1, 1), _APRIL[1])
    assert _rol() == Decimal("127.4")
    assert _rol(employment_period=employment) == Decimal("157.4")


def test_half_time_weekly_credit_and_quadro_exclusion() -> None:
    """At half time April accrues 3.7 + 4 x 1.25 x 12; art. 96(2) excludes quadri."""
    assert _rol() == Decimal("127.4")
    assert _rol(
        weekly_hours=WeeklyHours(Decimal("18.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
    ) == Decimal("63.7")
    assert _rol(level="QD2") == 0
