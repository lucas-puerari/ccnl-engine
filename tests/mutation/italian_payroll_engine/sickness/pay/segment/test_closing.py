"""Direct checks of deduction reconciliation and statutory calendar rounding."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.insurer.rules import (
    CalendarAdvance,
    _calendar_days,
    rounding_of,
)
from italian_payroll_engine.sickness.pay.month.rules import segment_adjustments
from italian_payroll_engine.sickness.pay.segment.rules import _segment_pay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules

_D = Decimal


@pytest.mark.parametrize(
    ("bases", "room", "adjustments"),
    [
        ((20, 40), None, (0, 0)),
        ((), 60, ()),
        ((20, 40, 0), 75, (0, 15, 0)),
        ((0, 0), 10, (0, 10)),
        ((40, 20, 0), 30, (-10, -20, 0)),
    ],
)
def test_only_the_closing_part_gets_the_room_difference(
    bases: tuple[int, ...], room: int | None, adjustments: tuple[int, ...]
) -> None:
    """Place the shortfall on the last quota and take excess off the tail first."""
    pay = (
        None
        if room is None
        else MonthPay(
            MonthlyPayChain(_D(2600), _D(0), ()),
            DailyQuota(DailyDivisorMethod.BY_26, _D(26)),
            0,
            _D(0),
            room=_D(room),
            takes_rest=True,
        )
    )
    assert segment_adjustments(tuple(map(_D, bases)), pay) == tuple(
        map(_D, adjustments)
    )


def test_calendar_rounding_only_carries_across_an_adjacent_matching_advance() -> None:
    """Round 106.656 + 639.936 to 746.59, not 106.66 + 639.94."""
    advance = CalendarAdvance()
    key = ("s", _D("53.328"))
    saturday = date(2026, 11, 14)
    sunday = date(2026, 11, 15)
    monday = date(2026, 11, 16)
    thursday = date(2026, 11, 19)
    assert (
        advance.rounding(key, (saturday, sunday), _D("106.656"), calendar_only=True)
        == 0
    )
    assert advance.rounding(
        key, (monday, monday), _D("53.328"), calendar_only=False
    ) == -_D("0.01")
    assert (
        advance.rounding(key, (monday, monday), _D("53.328"), calendar_only=False) == 0
    )
    assert (
        advance.rounding(
            ("other", key[1]), (sunday, sunday), _D("53.328"), calendar_only=True
        )
        == 0
    )
    assert (
        advance.rounding(key, (monday, monday), _D("53.328"), calendar_only=True) == 0
    )
    assert (
        advance.rounding(key, (thursday, thursday), _D("53.328"), calendar_only=False)
        == 0
    )


@pytest.mark.parametrize(
    ("kind", "direct", "base", "enabled", "carries"),
    [
        (SickDayKind.INDEMNIFIED, False, 80, True, True),
        (SickDayKind.INDEMNIFIED, True, 80, True, False),
        (SickDayKind.INDEMNIFIED, False, None, True, False),
        (SickDayKind.INDEMNIFIED, False, 80, False, False),
        (SickDayKind.CARENZA, False, 80, True, False),
        (SickDayKind.FIXED_TERM_LIMIT, False, 80, True, False),
    ],
)
def test_only_advances_on_a_stated_daily_base_carry_rounding(
    kind: SickDayKind, direct: bool, base: int | None, enabled: bool, carries: bool
) -> None:
    """The two calendar days have a statutory value of 106.656 before rounding."""
    span = (date(2026, 11, 14), date(2026, 11, 15))
    segment = SickDaySegment(*span, 21, kind, _D("0.6666"), _D(1), inps_direct=direct)
    terms = SicknessTerms()
    advance = CalendarAdvance()
    assert _calendar_days(segment, terms) == 2
    assert (
        rounding_of(
            advance if enabled else None,
            "s",
            segment,
            None if base is None else _D(base),
            terms,
            _D(0),
        )
        == 0
    )
    assert advance.raw == (_D("106.656") if carries else 0)


def test_the_closing_part_tops_up_what_it_deducts() -> None:
    """EUR 100 less 10 is due; INPS pays 50 and a cent carried: the rest is 39.99."""
    day = date(2026, 11, 16)
    segment = SickDaySegment(day, day, 4, SickDayKind.INDEMNIFIED, _D("0.5"), _D(1))
    rules = cast(
        "SickPayRules",
        SimpleNamespace(
            ccnl=SimpleNamespace(
                net_basis=False,
                holiday=None,
                day_bands=(),
                employer_share=None,
                rate_of_integration=False,
            ),
            holidays=frozenset(),
            indemnity_additions=None,
        ),
    )
    paid = _segment_pay(
        segment,
        _D(100),
        (rules, SicknessTerms()),
        excluded=False,
        adjustment=-_D(10),
        rounding=_D("0.01"),
    )
    assert paid == (_D("50.01"), _D("39.99"), _D(0))
