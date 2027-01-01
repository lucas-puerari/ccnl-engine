"""The difference of the days of leave matured at other hours."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.hours.models import PeriodHours
from italian_payroll_engine.leave.hours.services import (
    _cashout_gap,
    day_ratio,
    hours_shares,
    month_ratio,
    taken_difference,
    taken_parts,
)
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.settlement.models import SettlementTerms
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_FERIE = LeaveBucket.FERIE
_D = Decimal


def _hours(value: int | None) -> WeeklyHours | None:
    return None if value is None else WeeklyHours(_D(value))


def _request(
    weekly: int | None, full: int | None, *segments: MonthSegment
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            weekly_hours=_hours(weekly),
            full_time_weekly_hours=_hours(full),
            month_segments=segments,
            period_id=CompetencePeriod(year=2026, month=7),
        ),
    )


_CHANGE = (
    MonthSegment(date(2026, 7, 1), "3", _hours(40)),
    MonthSegment(date(2026, 7, 16), "3", _hours(20)),
)


@pytest.mark.parametrize(
    ("weekly", "full", "ratio"),
    [(20, 40, "0.5"), (40, 40, "1"), (50, 40, "1"), (None, 40, "1"), (20, None, "1")],
)
def test_the_ratio_of_a_month_at_the_same_hours(
    weekly: int | None, full: int | None, ratio: str
) -> None:
    """Never above one, and one when the hours are not stated."""
    request = _request(weekly, full)

    assert month_ratio(request) == _D(ratio)
    assert day_ratio(request, date(2026, 7, 1)) == _D(ratio)


def test_the_ratio_of_a_month_whose_hours_change() -> None:
    """From 16 July half time: 15 whole days and 16 halves over 31."""
    request = _request(20, 40, *_CHANGE)

    assert day_ratio(request, date(2026, 7, 15)) == 1
    assert day_ratio(request, date(2026, 7, 16)) == _D("0.5")
    assert month_ratio(request) == _D(23) / _D(31)


@pytest.mark.parametrize(
    ("day", "week", "vacation_holiday", "bucket", "parts"),
    [
        (10, 5, False, _FERIE, (("4", "1"), ("6", "0.5"))),
        (10, 6, False, _FERIE, (("5", "1"), ("5", "0.5"))),
        (10, 6, True, _FERIE, (("4", "1"), ("6", "0.5"))),
        (1, 5, False, _FERIE, (("10", "1"),)),
        (16, 5, False, _FERIE, (("10", "0.5"),)),
        (10, 5, False, LeaveBucket.ROL, (("10", "1"),)),
    ],
)
def test_taken_parts_respects_the_leave_week(
    day: int,
    week: int,
    *,
    vacation_holiday: bool,
    bucket: LeaveBucket,
    parts: tuple[tuple[str, str], ...],
) -> None:
    """Split the same ten units, with Saturday and holidays as configured."""
    request = _request(20, 40, *_CHANGE)
    event = LeaveTakenEvent(date(2026, 7, day), bucket, _D(10))
    holidays = frozenset({date(2026, 7, 13)}) if vacation_holiday else frozenset()
    assert taken_parts(request, event, week_days=week, holidays=holidays) == tuple(
        (_D(size), _D(rate)) for size, rate in parts
    )


def test_taken_parts_does_not_add_empty_stretches() -> None:
    """Starting on Sunday adds no days before the Monday hours change."""
    request = _request(
        20, 40, _CHANGE[0], replace(_CHANGE[1], starts_on=date(2026, 7, 13))
    )
    event = LeaveTakenEvent(date(2026, 7, 12), _FERIE, _D("1.5"))
    assert taken_parts(request, event, week_days=6, holidays=frozenset()) == (
        (_D("1.5"), _D("0.5")),
    )


def _balance(
    accrued: str, held: str | None, year: int = 2026, *, taken: str = "0"
) -> LeaveBalance:
    return LeaveBalance(
        _FERIE,
        year,
        _D(accrued) * 12,
        _D(taken) * 12,
        hours_twelfths=None if held is None else _D(held) * 12,
    )


_CLAUSE = PeriodHours()
_PART_TIMERS = PeriodHours(part_time_only=True)


def _shares(
    *balances: LeaveBalance, ratio: str = "1", clause: PeriodHours | None = _CLAUSE
) -> dict[LeaveBucket, Decimal]:
    return hours_shares(LeaveAccount(balances), 2026, _D(ratio), clause)


def test_only_ferie_has_an_accrual_rate_without_a_clause() -> None:
    """Any day permit still needs a clause before repricing."""
    ferie = _balance("10", "7.5")
    permits = replace(ferie, bucket=LeaveBucket.GIORNATE_PERMESSO)
    assert _shares(ferie, permits, ratio="0.5", clause=None) == {_FERIE: _D("1.5")}
    assert (
        taken_difference(((LeaveAccount((permits,)), _D(1)),) * 2, _terms(_BASIS), None)
        is None
    )


def test_cashout_combines_known_and_unknown_portions() -> None:
    """Two full days add two half days; three unknown use the legacy fallback."""
    balance = replace(_balance("5", None), hours_lots=((_D(24), _D(1)),))
    assert hours_shares(
        LeaveAccount((balance,)), 2026, _D("0.5"), None, unknown_ferie_share=_D("1.2")
    ) == {_FERIE: _D("1.52")}


def test_cashout_multiplies_the_hours_and_pay_shares() -> None:
    """Two full days double at 1.1 of closing pay; three unknown use 1.2."""
    portions = ((_D(24), _D(1)), (_D(36), None))
    assert _cashout_gap(
        portions, _D("0.5"), floored=True, unknown=_D("1.2"), known=_D("1.1")
    ) == _D(36)  # Eight instead of five closing-rate days.


def test_default_floor_applies_to_each_lot() -> None:
    """Two quarter-time and two full-time days at half time gain one full day."""
    balance = replace(
        _balance("4", None), hours_lots=((_D(24), _D("0.25")), (_D(24), _D(1)))
    )
    assert _shares(balance, ratio="0.5", clause=None) == {_FERIE: _D("1.5")}
    paid = taken_difference(_taken(balance, ratio="0.5"), _terms(_BASIS, "0.5"), None)
    assert paid is not None
    assert paid.items[0].amount == _D(100)
    assert paid.decision.rule == "ferie_accrual_working_time"
    assert taken_difference(_taken(balance), _terms(_BASIS), None) is None


@pytest.mark.parametrize("year", [2025, 2026])
def test_a_clause_on_the_part_time_workers(year: int) -> None:
    """Ten days matured at a quarter: 0.5 of a half-time day, in any year.

    A worker now at full time keeps the current rate. Ten days matured at
    full time are worth two of a half-time worker each.
    """
    few, whole = _balance("10", "2.5", year), _balance("10", "10", year)

    assert _shares(few, ratio="0.5", clause=_PART_TIMERS) == {_FERIE: _D("0.5")}
    permit = replace(few, bucket=LeaveBucket.GIORNATE_PERMESSO)
    assert _shares(few, permit, clause=_PART_TIMERS) == {
        LeaveBucket.GIORNATE_PERMESSO: _D(1)
    }
    assert _shares(whole, ratio="0.5", clause=_PART_TIMERS) == {_FERIE: _D(2)}


def test_the_share_of_a_day_left() -> None:
    """Ten days worth 7.5: 0.75 of a full-time day, 1.5 of a half-time one."""
    assert _shares(_balance("10", "7.5")) == {_FERIE: _D("0.75")}
    assert _shares(_balance("10", "7.5"), ratio="0.5") == {_FERIE: _D("1.5")}


def test_the_share_over_two_years() -> None:
    """Five older days are worth five; ten of this year are worth 7.5."""
    old, own = _balance("5", "2.5", 2025), _balance("10", "7.5")
    permit = LeaveBucket.GIORNATE_PERMESSO
    shares = _shares(old, own, replace(old, bucket=permit), replace(own, bucket=permit))

    assert shares == dict.fromkeys((_FERIE, permit), 1 - _D("2.5") / _D(15))


def test_no_share_without_days_or_hours() -> None:
    """A balance empty, overdrawn, settled or without its hours."""
    settled = replace(_balance("10", "5"), settled=True)

    assert _shares(_balance("10", None)) == {}
    assert _shares(_balance("0", "0")) == {}
    assert _shares(_balance("10", "0", taken="12")) == {}
    assert _shares(settled) == {}


def test_a_balance_without_hours_beside_one_that_keeps_them() -> None:
    """Five days of 2025 at the pay in force, ten of 2026 worth 7.5.

    At full time 12.5 days over 15, at half time 5 + 15 = 20 over 15.
    """
    balances = (_balance("5", None, 2025), _balance("10", "7.5"))

    assert _shares(*balances) == {_FERIE: 1 - _D("2.5") / _D(15)}
    assert _shares(*balances, ratio="0.5") == {_FERIE: 1 + _D(5) / _D(15)}


def _terms(basis: LeaveTermination | None, ratio: str | None = None) -> SettlementTerms:
    rules = LeaveRules(default_annual_days=_D(22), termination=basis)
    return SettlementTerms(
        leave=LeaveTerms(rules, "ccnl/x", "7"),
        monthly_pay=_D(2200) if ratio is None else _D(2200) * _D(ratio),
        hourly_divisor=None,
        part_time_ratio=None if ratio is None else _D(ratio),
        competence_period=CompetencePeriod(year=2026, month=7),
        payment_date=date(2026, 7, 31),
        tag="run-x",
        full_time_hours_pay=_D(2200),
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=date(2026, 7, 31)),
    )


_BASIS = LeaveTermination(ferie_divisor=_D(22), permits_hourly=True)


def test_ferie_uses_the_payment_year_for_calendar_year_clauses() -> None:
    """A delayed payment floors ferie, without changing the permit scope."""
    ferie = _balance("10", "5")
    permit = LeaveBucket.GIORNATE_PERMESSO
    account = LeaveAccount((ferie, replace(ferie, bucket=permit)))
    terms = replace(_terms(_BASIS), payment_date=date(2027, 1, 1))
    assert hours_shares(account, 2026, _D(1), _CLAUSE, payment_year=2027) == {
        permit: _D("0.5")
    }
    after = account.taken(_FERIE, 2026, _D(4)).taken(permit, 2026, _D(4))
    paid = taken_difference(((account, _D(1)), (after, _D(1))), terms, _CLAUSE)
    assert paid is not None
    assert paid.items[0].amount == _D(-200)


def _taken(
    *balances: LeaveBalance, days: str = "4", ratio: str = "1"
) -> tuple[tuple[LeaveAccount, Decimal], ...]:
    account = LeaveAccount(balances)
    return ((account, _D(1)), (account.taken(_FERIE, 2026, _D(days)), _D(ratio)))


def test_the_item_of_the_days_taken() -> None:
    """Four half-time days worth three full ones: one more, 2,200 / 22."""
    paid = taken_difference(
        _taken(_balance("10", "7.5"), ratio="0.5"), _terms(_BASIS, "0.5"), _CLAUSE
    )

    assert paid is not None
    (item,), (entry,) = paid.items, paid.entries
    assert (item.item_id, item.amount) == ("leave_hours_run-x", _D(100))
    assert item.kind == "fixed_allowance_earning"
    assert item.quantity == _D(1)
    assert item.source == "leave taken, at the hours of the months it matured in"
    assert item.competence_period == CompetencePeriod(year=2026, month=7)
    assert item.payment_date == date(2026, 7, 31)
    assert (entry.amount, entry.account) == (_D(100), AccountKind.CASH_EARNINGS)
    assert {paid.inps_base, paid.tfr_base, paid.irpef_base} == {_D(100)}
    assert paid.account.balances[0].taken == 4


def test_the_day_on_an_element_out_of_the_tfr() -> None:
    """220.00 of the 2,200.00 are out of it: 10.00 of the 100.00 of the day."""
    terms = replace(_terms(_BASIS), full_time_hours_outside_tfr=_D(220))
    paid = taken_difference(_taken(_balance("10", "7.5")), terms, _CLAUSE)

    assert paid is not None
    assert (paid.inps_base, paid.irpef_base) == (_D(-100), _D(-100))
    assert paid.tfr_base == _D(-90)


def test_the_decision_of_the_days_taken() -> None:
    """It gives the rule, the full-time days and the pay they are worth."""
    paid = taken_difference(_taken(_balance("10", "7.5")), _terms(_BASIS), _CLAUSE)

    assert paid is not None
    decision = paid.decision
    assert (decision.capability, decision.amount) == ("leave", _D(-100))
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "hours_of_the_period"
    assert decision.rule == "ccnl/x:work_rules.leave_rules.period_hours"
    assert decision.rule_version == "7"
    assert decision.inputs == {
        "full_time_days": _D(-1),
        "full_time_monthly_pay": _D(2200),
    }
    assert decision.source is None


def test_each_event_counts_at_its_own_hours() -> None:
    """Two days at full time lose half a day, two at half time gain it back."""
    account = LeaveAccount((_balance("10", "7.5"),))
    first = account.taken(_FERIE, 2026, _D(2))
    second = first.taken(_FERIE, 2026, _D(2))
    whole = ((account, _D(1)), (first, _D(1)))

    lost = taken_difference(whole, _terms(_BASIS), _CLAUSE)
    even = taken_difference((*whole, (second, _D("0.5"))), _terms(_BASIS), _CLAUSE)
    assert lost is not None
    assert lost.items[0].amount == _D(-50)
    assert even is None


def test_days_of_an_earlier_year_keep_the_floor() -> None:
    """Four days of 2025 accrued at half time and taken at full time."""
    old = _balance("10", "5", 2025)
    assert taken_difference(_taken(old), _terms(_BASIS), _CLAUSE) is None
    permit = LeaveBucket.GIORNATE_PERMESSO
    before = LeaveAccount((replace(old, bucket=permit),))
    after = before.taken(permit, 2026, _D(4))
    assert (
        taken_difference(((before, _D(1)), (after, _D(1))), _terms(_BASIS), _CLAUSE)
        is None
    )


def test_the_days_taken_under_a_clause_on_the_part_time_workers() -> None:
    """Four days of 2025 matured at a quarter, 2,200 a month over 22.

    At half time each day needs a deduction of 25; at full time, none.
    """
    old, own = _balance("10", "2.5", 2025), _balance("10", "2.5")
    half = _terms(_BASIS, "0.5")

    paid = taken_difference(_taken(old, ratio="0.5"), half, _PART_TIMERS)
    assert paid is not None
    assert paid.items[0].amount == _D(-100)
    for balance in (old, own):
        assert taken_difference(_taken(balance), _terms(_BASIS), _PART_TIMERS) is None


def test_days_in_advance_take_the_pay_in_force() -> None:
    """Two days left worth one and two in advance: only the first lose."""
    paid = taken_difference(_taken(_balance("2", "1")), _terms(_BASIS), _CLAUSE)

    assert paid is not None
    assert paid.items[0].amount == _D(-100)


def test_nothing_to_pay() -> None:
    """No event, no hours kept, or a CCNL that gives no daily pay."""
    whole = _balance("10", "7.5")

    assert taken_difference(_taken(whole)[:1], _terms(_BASIS), _CLAUSE) is None
    assert (
        taken_difference(_taken(_balance("10", None)), _terms(_BASIS), _CLAUSE) is None
    )
    assert taken_difference(_taken(whole), _terms(None), _CLAUSE) is None
    assert (
        taken_difference(
            _taken(whole), _terms(LeaveTermination(permits_hourly=True)), _CLAUSE
        )
        is None
    )
