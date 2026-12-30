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
    day_ratio,
    hours_shares,
    month_ratio,
    taken_difference,
)
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.settlement.models import SettlementTerms
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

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


def test_default_values_pre_change_days_even_if_the_current_rate_is_higher() -> None:
    """A half-time accrual used after returning full time gets no uplift."""
    balance = replace(_balance("8", None), hours_lots=((_D(48), _D("0.5")),))
    paid = taken_difference(_taken(balance, days="5"), _terms(_BASIS), None)
    assert paid is not None
    assert paid.items[0].amount == _D(-200)
    assert paid.decision.rule == "ferie_accrual_working_time"


@pytest.mark.parametrize("year", [2025, 2026])
def test_a_clause_on_the_part_time_workers(year: int) -> None:
    """Ten days matured at a quarter: 0.5 of a half-time day, in any year.

    A worker now at full time keeps the accrual rate. Ten days matured at
    full time are worth two of a half-time worker each.
    """
    few, whole = _balance("10", "2.5", year), _balance("10", "10", year)

    assert _shares(few, ratio="0.5", clause=_PART_TIMERS) == {_FERIE: _D("0.5")}
    permit = replace(few, bucket=LeaveBucket.GIORNATE_PERMESSO)
    assert _shares(few, permit, clause=_PART_TIMERS) == {
        _FERIE: _D("0.25"),
        LeaveBucket.GIORNATE_PERMESSO: _D(1),
    }
    assert _shares(whole, ratio="0.5", clause=_PART_TIMERS) == {_FERIE: _D(2)}


def test_the_share_of_a_day_left() -> None:
    """Ten days worth 7.5: 0.75 of a full-time day, 1.5 of a half-time one."""
    assert _shares(_balance("10", "7.5")) == {_FERIE: _D("0.75")}
    assert _shares(_balance("10", "7.5"), ratio="0.5") == {_FERIE: _D("1.5")}


def test_the_share_over_two_years() -> None:
    """Ferie keeps both weights; only day permits keep the older floor."""
    old, own = _balance("5", "2.5", 2025), _balance("10", "7.5")
    permit = LeaveBucket.GIORNATE_PERMESSO
    shares = _shares(old, own, replace(old, bucket=permit), replace(own, bucket=permit))

    assert shares == {_FERIE: 1 - _D(5) / _D(15), permit: 1 - _D("2.5") / _D(15)}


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
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=date(2026, 7, 31)),
    )


_BASIS = LeaveTermination(ferie_divisor=_D(22), permits_hourly=True)


def test_a_current_rate_conflict_is_reported_even_below_a_cent() -> None:
    """The notice describes the clause even when the pay difference rounds away."""
    terms = _terms(_BASIS, "0.5")
    rules = LeaveRules(
        default_annual_days=_D(22),
        termination=_BASIS,
        ferie_current_rate_taken=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    )
    terms = replace(terms, leave=replace(terms.leave, rules=rules))
    paid = taken_difference(
        _taken(_balance("10", "10"), days="0.00001", ratio="0.5"), terms, None
    )
    assert paid is not None
    assert paid.items == ()
    assert paid.decision.amount == _D(0)
    (issue,) = paid.issues
    assert issue.code == "ferie_current_rate_less_favourable"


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
    terms = replace(_terms(_BASIS), outside_tfr=_D(220))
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


def test_only_day_permits_of_an_earlier_year_keep_the_contractual_floor() -> None:
    """Four days of 2025 accrued at half time and taken at full time."""
    old = _balance("10", "5", 2025)
    paid = taken_difference(_taken(old), _terms(_BASIS), _CLAUSE)
    assert paid is not None
    assert paid.items[0].amount == _D(-200)
    permit = LeaveBucket.GIORNATE_PERMESSO
    before = LeaveAccount((replace(old, bucket=permit),))
    after = before.taken(permit, 2026, _D(4))
    assert (
        taken_difference(((before, _D(1)), (after, _D(1))), _terms(_BASIS), _CLAUSE)
        is None
    )


def test_the_days_taken_under_a_clause_on_the_part_time_workers() -> None:
    """Four days of 2025 matured at a quarter, 2,200 a month over 22.

    At half time each day needs a deduction of 25; at full time, 75.
    """
    old, own = _balance("10", "2.5", 2025), _balance("10", "2.5")
    half = _terms(_BASIS, "0.5")

    paid = taken_difference(_taken(old, ratio="0.5"), half, _PART_TIMERS)
    assert paid is not None
    assert paid.items[0].amount == _D(-100)
    for balance in (old, own):
        paid = taken_difference(_taken(balance), _terms(_BASIS), _PART_TIMERS)
        assert paid is not None
        assert paid.items[0].amount == _D(-300)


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
