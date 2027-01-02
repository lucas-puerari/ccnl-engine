"""Accessory pay of the first days of illness: cut, exceptions and return."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.sickness.day.rules import (
    SickDayKind,
    _accessory_exempt,
    _same_accessory_window,
)
from italian_payroll_engine.sickness.owed.rules import is_accessory
from italian_payroll_engine.sickness.pay.segment.rules import (
    _restored_accessory,
    _short_accessory,
    _without_accessory,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import DailyQuota

type Amounts = tuple[Decimal, Decimal, Decimal]

_PAID = (Decimal(100), Decimal(50), Decimal(20))
_MONDAY = date(2026, 3, 2)


def _episode(**facts: object) -> SicknessEpisode:
    """Return an illness from Monday 2 to Sunday 8 March 2026.

    Returns:
        A stub with the given facts in place of the usual ones.
    """
    base: dict[str, object] = {
        "started_on": _MONDAY,
        "ended_on": date(2026, 3, 8),
        "service_cause": None,
        "serious_illness": None,
        "excluded_comporto_days": None,
        "hospital_stays": None,
        "convalescence": None,
    }
    return cast("SicknessEpisode", SimpleNamespace(**{**base, **facts}))


def _segment(**facts: object) -> SickDaySegment:
    """Return five indemnified days paid whole, from the first of the illness.

    Returns:
        A stub with the given facts in place of the usual ones.
    """
    base: dict[str, object] = {
        "kind": SickDayKind.INDEMNIFIED,
        "first": _MONDAY,
        "last": date(2026, 3, 6),
        "first_index": 1,
        "ccnl_rate": None,
        "worker_rate": Decimal(1),
    }
    return cast("SickDaySegment", SimpleNamespace(**{**base, **facts}))


def _rules(**facts: object) -> SickPayRules:
    """Return rules that cut the accessory pay of the first ten days.

    Returns:
        A stub with the given facts in place of the usual ones.
    """
    base: dict[str, object] = {
        "limit": 10,
        "excluded": (),
        "workdays": None,
        "share": "1",
        "service": False,
        "convalescence": False,
        "owed": True,
    }
    asked = {**base, **facts}
    owed = SimpleNamespace(
        excluded=asked["excluded"],
        short_illness_accessory_workdays=asked["workdays"],
        short_illness_accessory_codes=("FIX",),
    )
    ccnl = SimpleNamespace(
        first_days_without_accessory_pay=asked["limit"],
        service_cause_full_pay=asked["service"],
        hospital_convalescence_preserves_accessory=asked["convalescence"],
        individual_accessory_pay_codes=asked.get("individual_codes", ()),
        owed=owed if asked["owed"] else None,
    )
    rules = SimpleNamespace(pay_share=Decimal(str(asked["share"])), ccnl=ccnl)
    return cast("SickPayRules", rules)


def _allowance(code: str, *, accessory: bool, individual: bool = False) -> Allowance:
    """Stub the allowance properties read by the accessory check.

    Returns:
        The allowance with its code and classification flags.
    """
    return cast(
        "Allowance",
        SimpleNamespace(code=code, accessory_pay=accessory, individual=individual),
    )


@pytest.mark.parametrize(
    ("flag", "individual", "codes", "expected"),
    [
        (True, False, (), True),
        (False, False, ("pay",), False),
        (False, True, (), False),
        (False, True, ("pay",), True),
    ],
)
def test_only_identified_items_are_accessory(
    flag: bool, individual: bool, codes: tuple[str, ...], expected: bool
) -> None:
    """Identify a documented monthly element; an unknown one stays paid."""
    allowance = _allowance("pay", accessory=flag, individual=individual)
    assert is_accessory(allowance, _rules(individual_codes=codes).ccnl) is expected


#: FIX and EXTRA are accessory pay, BASE is not: 60, 90 and 300 a month.
_CHAIN = cast(
    "MonthlyPayChain",
    SimpleNamespace(
        allowances=(
            (_allowance("FIX", accessory=True), Decimal(60)),
            (_allowance("BASE", accessory=False), Decimal(300)),
            (_allowance("EXTRA", accessory=True), Decimal(90)),
        )
    ),
)
_QUOTA = cast("DailyQuota", SimpleNamespace(divisor=Decimal(30)))
_UNIT = Decimal(5)


def _cut(
    segment: SickDaySegment,
    episode: SicknessEpisode,
    rules: SickPayRules,
    paid: Amounts = _PAID,
) -> tuple[Decimal | int, ...]:
    return _without_accessory(paid, segment, episode, rules, _QUOTA, _CHAIN, _UNIT)


@pytest.mark.parametrize(
    ("segment", "rules", "expected"),
    [
        # (60 + 90) x 5 / 30 = 25: 20 from the waiting days, 5 from the rest.
        ({}, {}, ("100", "45", "0")),
        ({"first_index": 10}, {}, ("100", "45", "0")),
        ({"first_index": 11}, {}, ("100", "50", "20")),
        ({"kind": SickDayKind.CARENZA}, {}, ("100", "45", "0")),
        ({"kind": SickDayKind.BEYOND_COMPORTO}, {}, ("100", "50", "20")),
        # Half pay halves the cut: 12.50, all from the waiting days.
        ({"ccnl_rate": Decimal("0.5")}, {}, ("100", "50", "7.50")),
        ({"worker_rate": Decimal("0.5")}, {}, ("100", "50", "7.50")),
        # What the pay already leaves out is not cut again: 90 x 5 / 30 = 15.
        ({}, {"excluded": ("FIX",)}, ("100", "50", "5")),
        # A rate lowered by the share of the month owed is taken back to the whole.
        ({"ccnl_rate": Decimal("0.5")}, {"share": "0.5"}, ("100", "45", "0")),
        ({}, {"share": "0"}, ("100", "45", "0")),
        ({}, {"owed": False}, ("100", "45", "0")),
        ({}, {"limit": None}, ("100", "50", "20")),
    ],
)
def test_first_days_cut(
    segment: Mapping[str, object],
    rules: Mapping[str, object],
    expected: tuple[str, ...],
) -> None:
    """The cut takes the accessory pay of the first ten days, no more."""
    result = _cut(_segment(**segment), _episode(), _rules(**rules))
    assert result == tuple(Decimal(x) for x in expected)


def test_cut_stops_at_what_is_paid() -> None:
    """The cut never takes more than top-up and waiting days hold."""
    paid = (Decimal(100), Decimal(3), Decimal(4))
    assert _cut(_segment(), _episode(), _rules(), paid) == (Decimal(100), 0, 0)


@pytest.mark.parametrize(
    ("facts", "service", "protected"),
    [
        ({"serious_illness": True}, False, True),
        ({"excluded_comporto_days": (_MONDAY,)}, False, True),
        ({"excluded_comporto_days": (date(2026, 3, 9),)}, False, False),
        ({"hospital_stays": ((_MONDAY, _MONDAY),)}, False, True),
        ({"hospital_stays": ((date(2026, 3, 3), date(2026, 3, 9)),)}, False, False),
        ({"hospital_stays": ((date(2026, 2, 1), date(2026, 3, 1)),)}, False, False),
        ({"service_cause": True}, True, True),
        ({"service_cause": True}, False, False),
        ({"service_cause": False}, True, False),
        ({"service_cause": True, "serious_illness": True}, False, True),
        ({"service_cause": True, "excluded_comporto_days": (_MONDAY,)}, False, True),
        (
            {"service_cause": True, "hospital_stays": ((_MONDAY, _MONDAY),)},
            False,
            True,
        ),
    ],
)
def test_protected_days_keep_the_accessory(
    facts: Mapping[str, object], service: bool, protected: bool
) -> None:
    """A protected day gets back what its pay left out: 60 x 5 / 30 = 10."""
    rules = _rules(excluded=("FIX", "BASE"), service=service)
    expected = (100, 60, 20) if protected else (100, 50, 5)
    assert _cut(_segment(), _episode(**facts), rules) == expected


def test_protected_waiting_days_and_unpaid_days() -> None:
    """The waiting days get their own accessory back, an unpaid day nothing."""
    rules = _rules(excluded=("FIX",))
    ill = _episode(serious_illness=True)
    assert _cut(_segment(kind=SickDayKind.CARENZA), ill, rules) == (100, 50, 30)
    assert _cut(_segment(kind=SickDayKind.BEYOND_COMPORTO), ill, rules) == _PAID
    assert _cut(_segment(), ill, _rules(owed=False)) == _PAID


@pytest.mark.parametrize(
    ("segment", "rules", "expected"),
    [
        # Five working days, fewer than six: FIX comes back, 60 x 5 / 30 = 10.
        ({"first_index": 11}, {"workdays": 6}, (100, 60, 20)),
        ({"first_index": 11}, {"workdays": 5}, (100, 50, 20)),
        ({"first_index": 1}, {"workdays": 6, "limit": None}, (100, 60, 20)),
        (
            {"first_index": 11, "kind": SickDayKind.CARENZA},
            {"workdays": 6},
            (100, 50, 30),
        ),
        (
            {"first_index": 11, "kind": SickDayKind.BEYOND_COMPORTO},
            {"workdays": 6},
            (100, 50, 20),
        ),
        (
            {"first_index": 11, "ccnl_rate": Decimal("0.5")},
            {"workdays": 6},
            (100, 55, 20),
        ),
        (
            {"first_index": 11, "worker_rate": Decimal("0.5")},
            {"workdays": 6},
            (100, 55, 20),
        ),
        # Pay measured on half the month: the share is taken back to the whole.
        ({"first_index": 11}, {"workdays": 6, "share": "0.5"}, (100, 70, 20)),
        ({"first_index": 11}, {"workdays": 6, "share": "0"}, (100, 60, 20)),
    ],
)
def test_short_illness_gets_the_fixed_accessory_back(
    segment: Mapping[str, object],
    rules: Mapping[str, object],
    expected: tuple[int, int, int],
) -> None:
    """After the first days a short illness keeps the fixed accessory pay."""
    assert _cut(_segment(**segment), _episode(), _rules(**rules)) == expected


@pytest.mark.parametrize(
    ("start", "end", "limit", "amount"),
    [(8, 9, 1, 0), (5, 6, 2, 0), (6, 8, 2, 10)],
)
def test_short_accessory_counts_the_weekdays_inclusive_of_both_ends(
    start: int, end: int, limit: int, amount: int
) -> None:
    """Sunday-Monday has one weekday, Thursday-Friday two, Friday-Sunday one."""
    episode = _episode(started_on=date(2026, 3, start), ended_on=date(2026, 3, end))
    assert _short_accessory(
        _segment(first_index=11), episode, _rules(workdays=limit), _QUOTA, _CHAIN, _UNIT
    ) == Decimal(amount)


def test_protected_individual_allowance_restores_only_the_named_accessory() -> None:
    """The excluded €60 named individual allowance puts €10 back into top-up."""
    chain = cast(
        "MonthlyPayChain",
        SimpleNamespace(
            allowances=(
                (_allowance("FIX", accessory=False, individual=True), Decimal(60)),
                (_allowance("OTHER", accessory=False, individual=True), Decimal(300)),
            )
        ),
    )
    rules = _rules(excluded=("FIX", "OTHER"), individual_codes=("FIX",))
    assert _restored_accessory(
        _PAID, _segment(), _episode(serious_illness=True), rules, _QUOTA, chain, _UNIT
    ) == (Decimal(100), Decimal(60), Decimal(20))


def test_unprotected_individual_allowance_is_cut_when_named() -> None:
    """The named €60 allowance cuts €10 from waiting pay, not the top-up."""
    chain = cast(
        "MonthlyPayChain",
        SimpleNamespace(
            allowances=(
                (_allowance("FIX", accessory=False, individual=True), Decimal(60)),
            )
        ),
    )
    assert _without_accessory(
        _PAID,
        _segment(),
        _episode(),
        _rules(individual_codes=("FIX",)),
        _QUOTA,
        chain,
        _UNIT,
    ) == (Decimal(100), Decimal(50), Decimal(10))


def test_tenth_day_is_still_cut_in_a_short_illness() -> None:
    """The fixed accessory comes back only from the eleventh day."""
    rules = _rules(workdays=6)
    assert _cut(_segment(first_index=10), _episode(), rules) == (100, 45, 0)


@pytest.mark.parametrize(
    ("facts", "exempt"),
    [
        ({}, False),
        ({"service_cause": True}, True),
        ({"service_cause": False, "serious_illness": False}, False),
        ({"serious_illness": True}, True),
        ({"excluded_comporto_days": (date(2026, 3, 4),)}, True),
        ({"hospital_stays": ((date(2026, 3, 4), date(2026, 3, 5)),)}, True),
        ({"hospital_stays": ((date(2026, 3, 1), date(2026, 3, 4)),)}, True),
        ({"hospital_stays": ((date(2026, 3, 5), date(2026, 3, 6)),)}, False),
        ({"hospital_stays": ((date(2026, 3, 1), date(2026, 3, 3)),)}, False),
    ],
)
def test_exempt_day(facts: Mapping[str, object], exempt: bool) -> None:
    """Service cause, serious illness, therapy and hospital keep the pay."""
    assert (
        _accessory_exempt(
            _episode(**facts), date(2026, 3, 4), _rules(service=True).ccnl
        )
        is exempt
    )


@pytest.mark.parametrize(
    ("day", "enabled", "exempt"),
    [
        (2, True, False),
        (3, True, True),
        (4, True, True),
        (5, True, False),
        (3, False, False),
    ],
)
def test_convalescence_exemption(day: int, enabled: bool, exempt: bool) -> None:
    """Only a covered and certified date preserves the accessory share (EUR 5/day)."""
    episode = _episode(convalescence=((date(2026, 3, 3), date(2026, 3, 4)),))
    ccnl = _rules(convalescence=enabled).ccnl
    assert _accessory_exempt(episode, date(2026, 3, day), ccnl) is exempt
    segment = _segment(first=date(2026, 3, day))
    expected = _PAID if exempt else (100, 45, 0)
    assert _cut(segment, episode, _rules(convalescence=enabled)) == expected


@pytest.mark.parametrize(
    ("first_index", "index", "limit", "same"),
    [
        (1, 10, 10, True),
        (1, 11, 10, False),
        (10, 11, 10, False),
        (11, 12, 10, True),
        (1, 11, None, True),
    ],
)
def test_days_split_after_the_limit(
    first_index: int, index: int, limit: int | None, same: bool
) -> None:
    """The tenth and the eleventh day are never paid together."""
    segment = _segment(first_index=first_index)
    day = date(2026, 3, 9)
    assert (
        _same_accessory_window(
            _episode(), segment, day, index, _rules(limit=limit).ccnl
        )
        is same
    )


def test_days_split_at_the_hospital() -> None:
    """The first day in hospital starts a new group of days."""
    stay = _episode(hospital_stays=((date(2026, 3, 7), date(2026, 3, 8)),))
    day = date(2026, 3, 7)
    ccnl = _rules().ccnl
    assert _same_accessory_window(stay, _segment(), day, 6, ccnl) is False
    inside = _segment(last=day)
    assert _same_accessory_window(stay, inside, date(2026, 3, 8), 7, ccnl) is True
