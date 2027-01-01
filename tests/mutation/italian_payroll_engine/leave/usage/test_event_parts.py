"""The working times a leave event of the run is taken at."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.leave.usage.services import (
    _event_parts,
    _leave_period,
    _taken,
)

if TYPE_CHECKING:
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.period.context.services import RunContext

_FERIE, _ROL = LeaveBucket.FERIE, LeaveBucket.ROL
_WHOLE, _HALF = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))


def _context(*, changes: bool, week: int | None, holiday: int | None) -> RunContext:
    segments = (
        MonthSegment(date(2026, 7, 1), "4", _WHOLE),
        MonthSegment(date(2026, 7, 16), "4", _HALF),
    )
    held = {2026: frozenset() if holiday is None else {date(2026, 7, holiday)}}
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                month_segments=segments if changes else (),
                weekly_hours=_HALF,
                full_time_weekly_hours=_WHOLE,
                full_time_week_days=week,
            ),
            cp=SimpleNamespace(year=2026),
            repo=SimpleNamespace(
                load_national_holidays=lambda: SimpleNamespace(in_year=held.__getitem__)
            ),
        ),
    )


@pytest.mark.parametrize(
    ("bucket", "agreed", "week", "holiday", "parts"),
    [
        (_FERIE, 6, 5, None, (("5", "1"), ("5", "0.5"))),
        (_FERIE, None, 6, None, (("5", "1"), ("5", "0.5"))),
        (_FERIE, None, None, None, (("4", "1"), ("6", "0.5"))),
        (_FERIE, 6, 5, 13, (("4", "1"), ("6", "0.5"))),
        (_ROL, 6, 5, None, (("10", "1"),)),
        (LeaveBucket.EX_FESTIVITA, 6, 5, None, (("10", "1"),)),
    ],
)
def test_the_leave_week_places_the_days_around_the_change(
    bucket: LeaveBucket,
    agreed: int | None,
    week: int | None,
    holiday: int | None,
    parts: tuple[tuple[str, str], ...],
) -> None:
    """Ten units from Friday 10 July, half time from Thursday the 16th."""
    rules = cast("LeaveRules", SimpleNamespace(ferie_week_days=agreed))
    event = LeaveTakenEvent(date(2026, 7, 10), bucket, Decimal(10))
    ctx = _context(changes=True, week=week, holiday=holiday)
    assert _event_parts(ctx, rules, event) == tuple(
        (Decimal(size), Decimal(ratio)) for size, ratio in parts
    )


def test_without_rules_the_week_is_the_full_time_one() -> None:
    """No leave clause: six days a week, five of them before the change."""
    event = LeaveTakenEvent(date(2026, 7, 10), _FERIE, Decimal(10))
    ctx = _context(changes=True, week=6, holiday=None)
    assert _event_parts(ctx, None, event) == (
        (Decimal(5), Decimal(1)),
        (Decimal(5), Decimal("0.5")),
    )


def test_a_month_of_one_working_time_is_not_split() -> None:
    """One stretch does not split leave, but its hours still apply on July 1."""
    first = date(2026, 7, 1)
    event = LeaveTakenEvent(first, _FERIE, Decimal(10))
    ctx = _context(changes=False, week=5, holiday=None)
    cast("SimpleNamespace", ctx.request).month_segments = (
        MonthSegment(first, "4", _WHOLE),
    )
    assert _event_parts(ctx, None, event) == ((Decimal(10), Decimal(1)),)


@pytest.mark.parametrize(
    ("months", "bank_bucket", "expected"),
    [
        (12, LeaveBucket.BANCA_ORE, (2026, 7)),
        (None, LeaveBucket.BANCA_ORE, (2025, None)),
        (12, _ROL, (2025, None)),
    ],
)
def test_only_a_rolling_bank_is_taken_by_month(
    months: int | None, bank_bucket: LeaveBucket, expected: tuple[int, int | None]
) -> None:
    """The rest of the leave is taken from the accrual year the CCNL names."""
    rules = cast(
        "LeaveRules",
        SimpleNamespace(
            ferie_accrual=SimpleNamespace(year_of=lambda day: day.year - 1),
            banked_overtime=SimpleNamespace(
                bucket=bank_bucket, payout_after_months=months
            ),
        ),
    )
    event = LeaveTakenEvent(date(2026, 7, 10), LeaveBucket.BANCA_ORE, Decimal(8))
    assert _leave_period(rules, event) == expected
    assert _leave_period(None, event) == (2026, None)


def test_the_difference_is_measured_part_by_part(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ten days of a six-day week: the clause sees five whole and five halves."""
    seen: list[object] = []

    def difference(
        after: tuple[tuple[LeaveAccount, Decimal], ...], *rest: object
    ) -> None:
        ferie = [(a.balances[0].taken, ratio) for a, ratio in after]
        seen.extend((ferie, *rest))

    module = "italian_payroll_engine.leave.usage.services."
    monkeypatch.setattr(module + "_settlement_terms", lambda *_: "terms")
    monkeypatch.setattr(module + "taken_difference", difference)
    rules = cast(
        "LeaveRules",
        SimpleNamespace(
            ferie_week_days=6,
            ferie_accrual=None,
            banked_overtime=None,
            period_hours="clause",
        ),
    )
    ctx = _context(changes=True, week=5, holiday=None)
    event = LeaveTakenEvent(date(2026, 7, 10), _FERIE, Decimal(10))
    cast("SimpleNamespace", ctx.request).events = (event,)
    account = LeaveAccount((LeaveBalance(_FERIE, 2026, Decimal(240), Decimal(0)),))

    after, settlement = _taken(ctx, account, LeaveTerms(rules, "test", "1"))

    assert after.balances[0].taken == Decimal(10)
    assert settlement is None
    assert seen == [[(0, 1), (5, 1), (10, Decimal("0.5"))], "terms", "clause"]
