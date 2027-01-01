"""Least employer sum of a health fund, and the months it is not asked for.

FNAPE (accord of 31 January 2018, point 4): the least sum is the employer rate
times the floor base, rounded to the euro, and is owed on a month of a worker
hired by the 15th and ended on or after the 15th, whose absences do not reach
20 hours.  The absences are the hours of the worker's own week (52 / 12 weeks
a month, on the days employed) that the run does not pay.

Worked figures of these tests: rate 1.25% on a base of EUR 200 gives EUR 2.50,
rounded half up to EUR 3; the share due is EUR 1.00.  A part-timer of 12 hours
a week has 52 hours due in a full month of 31 days (12 x 52 / 12).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.fund.health.floor.rules import floored_share
from italian_payroll_engine.inputs import EmploymentPeriod

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

_SHARE = Decimal("1.00")


def _fund(*, floor: bool = True, rate: bool = True) -> ContractualFund:
    """Build a fund with a 1.25% employer rate, a EUR 200 base, the 15th and 20 hours.

    Returns:
        The fund, with the floor and the employer rate left out when asked.
    """
    floor_model = SimpleNamespace(
        base=Decimal(200), started_after=15, ended_before=15, absence_hours=Decimal(20)
    )
    employer = SimpleNamespace(
        rate=SimpleNamespace(value_at=lambda _day: Decimal("0.0125"))
    )
    return cast(
        "ContractualFund",
        SimpleNamespace(
            floor=floor_model if floor else None,
            employer=employer if rate else None,
        ),
    )


def _ctx(
    *,
    hours: Decimal | None = Decimal(52),
    holiday: Decimal | None = None,
    weekly: Decimal | None = Decimal(12),
    period: EmploymentPeriod | None = None,
) -> RunContext:
    """Build the context of a March 2026 run (31 days) with the given hours.

    Returns:
        The run context with the hours, holiday hours, week and hire given.
    """
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                tctx=SimpleNamespace(competence=date(2026, 3, 31))
            ),
            proration=SimpleNamespace(
                hourly=SimpleNamespace(hours=hours, holiday_hours=holiday)
            ),
            request=SimpleNamespace(
                period_id=SimpleNamespace(year=2026, month=3),
                employment_period=period,
                weekly_hours=None if weekly is None else SimpleNamespace(value=weekly),
            ),
        ),
    )


def test_the_least_sum_replaces_a_lower_share_rounded_half_up() -> None:
    """Full month, 52 hours paid: least sum 2.50 rounds to EUR 3, above EUR 1.00."""
    assert floored_share(_ctx(), _fund(), _SHARE) == Decimal(3)


def test_a_share_above_the_least_sum_is_kept() -> None:
    """A share of EUR 5.00 is higher than the least sum of EUR 3: kept."""
    assert floored_share(_ctx(), _fund(), Decimal("5.00")) == Decimal("5.00")


def test_without_a_floor_or_an_employer_rate_the_share_is_kept() -> None:
    """No least sum to apply without a floor or without an employer rate."""
    assert floored_share(_ctx(), _fund(floor=False), _SHARE) == _SHARE
    assert floored_share(_ctx(), _fund(rate=False), _SHARE) == _SHARE


def test_unknown_hours_are_exempt() -> None:
    """Hours not known: the month is exempt and the share is kept."""
    assert floored_share(_ctx(hours=None), _fund(), _SHARE) == _SHARE


def test_a_hire_after_the_15th_is_exempt() -> None:
    """Hired on 16 March: after the 15th, exempt, EUR 1.00 kept."""
    period = EmploymentPeriod(started_on=date(2026, 3, 16))
    assert floored_share(_ctx(period=period), _fund(), _SHARE) == _SHARE


def test_a_hire_on_the_15th_is_not_exempt() -> None:
    """Hired on 15 March: not after the 15th, the least sum of EUR 3 applies."""
    period = EmploymentPeriod(started_on=date(2026, 3, 15))
    assert floored_share(_ctx(period=period), _fund(), _SHARE) == Decimal(3)


def test_a_termination_before_the_15th_is_exempt_on_its_own() -> None:
    """Ended on 14 March, whatever the hire: exempt, EUR 1.00 kept."""
    period = EmploymentPeriod(started_on=date(2025, 1, 1), ended_on=date(2026, 3, 14))
    assert floored_share(_ctx(period=period), _fund(), _SHARE) == _SHARE


def test_a_termination_on_the_15th_is_not_exempt() -> None:
    """Ended on 15 March: not before the 15th, the least sum of EUR 3 applies."""
    period = EmploymentPeriod(started_on=date(2025, 1, 1), ended_on=date(2026, 3, 15))
    assert floored_share(_ctx(period=period), _fund(), _SHARE) == Decimal(3)


def test_absences_reaching_20_hours_are_exempt() -> None:
    """Due 52 hours, 32 paid: 20 hours of absence reach the limit, exempt."""
    assert floored_share(_ctx(hours=Decimal(32)), _fund(), _SHARE) == _SHARE


def test_absences_under_20_hours_are_not_exempt() -> None:
    """Due 52 hours, 33 paid: 19 hours of absence are under the limit, EUR 3 applies."""
    assert floored_share(_ctx(hours=Decimal(33)), _fund(), _SHARE) == Decimal(3)


def test_holiday_hours_count_as_paid_hours() -> None:
    """Due 52, 25 worked and 8 holiday: absence 19 under 20, EUR 3 applies."""
    ctx = _ctx(hours=Decimal(25), holiday=Decimal(8))
    assert floored_share(ctx, _fund(), _SHARE) == Decimal(3)


def test_no_holiday_hours_is_the_same_as_zero() -> None:
    """Zero holiday hours, as when none is stated: due 52, 52 paid, EUR 3."""
    ctx = _ctx(hours=Decimal(52), holiday=Decimal(0))
    assert floored_share(ctx, _fund(), _SHARE) == Decimal(3)


def test_a_full_time_worker_is_due_160_hours_of_pay() -> None:
    """Full time, 40 hours a week: 173.33 due; 150 paid is exempt, 160 is not."""
    exempt = _ctx(hours=Decimal(150), weekly=None)
    owed = _ctx(hours=Decimal(160), weekly=None)
    assert floored_share(exempt, _fund(), _SHARE) == _SHARE
    assert floored_share(owed, _fund(), _SHARE) == Decimal(3)
