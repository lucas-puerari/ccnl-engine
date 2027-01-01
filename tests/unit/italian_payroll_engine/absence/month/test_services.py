"""The unpaid absences of a run, deducted against the pay of the month.

Commercio 4th level, 1 January 2026: 1,843.66 a month with the increments
of a worker of 2015, 1/26 is 70.91.  July 2026 has 27 Mondays to Saturdays.
Logistica 3rd Super divides by 22: 2,124.32 a month, the 10.00 of the EDR of
2021 apart, 96.56 a day, and July has 23 Mondays to Fridays.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.month.services import (
    month_deductions,
    nothing_left,
    priced_absence,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    WorkPattern,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.compensation.allowance.models import Allowance

_D = Decimal
_COMMERCIO, _LOGISTICA = "commercio-confcommercio", "logistica-trasporto-confetra"
_COMMERCIO_CCNL = load_ccnl(_COMMERCIO)


def _month_deductions(
    events: tuple[object, ...], terms: HourlyTerms
) -> Mapping[int, MonthDeduction]:
    """Return the deductions of a month whose terms hold on every day.

    Returns:
        The deductions, by position in ``events``.
    """
    return month_deductions(events, terms, lambda _: terms)


def _off(
    first: int,
    last: int,
    days: int | None,
    *,
    month: int = 7,
    unpaid: bool | None = False,
    rate: str | None = None,
) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, month, first),
        _D(8 * (days or 1)),
        end_date=date(2026, month, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=unpaid,
        hourly_rate=None if rate is None else _D(rate),
    )


@pytest.mark.parametrize("rest", [False, True])
def test_a_whole_month_deduction_names_what_settled_it(*, rest: bool) -> None:
    """A month without pay names whether other suspensions took its first part."""
    terms = replace(
        _terms(DailyDivisorMethod.BY_26),
        deduction=MonthDeduction(
            amount=_D(1600),
            whole_month=True,
            month_pay=_D(1680),
            days_left=0,
            rest=rest,
        ),
    )
    settled, (decision,), _ = priced_absence(_off(1, 31, 27, unpaid=True), terms)
    assert settled.hourly_rate == _D(1600) / (8 * 27)
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "rest_of_month_without_pay" if rest else "whole_month_without_pay",
        _D(-1600),
    )
    assert decision.inputs == {"no_pay_due": "true", "month_pay": _D(1680)}


@pytest.mark.parametrize("amount", ["0", "70"])
def test_only_zero_remaining_room_suppresses_posting(amount: str) -> None:
    """A decided zero deduction preserves the rule and remaining-day record."""
    terms = replace(
        _terms(DailyDivisorMethod.BY_26),
        deduction=MonthDeduction(
            amount=_D(amount),
            whole_month=False,
            month_pay=_D(1680),
            days_left=1,
        ),
    )
    decision = nothing_left(_off(6, 6, 1), terms)
    if amount == "0":
        assert decision is not None
        assert (
            decision.amount,
            decision.inputs["days_left"],
            decision.inputs["month_pay"],
        ) == (
            _D(0),
            _D(1),
            _D(1680),
        )
    else:
        assert decision is None


def test_priced_absence_honors_the_caller_rate_without_a_decision() -> None:
    """The caller's rate is used directly, not the CCNL hourly rate."""
    terms = _terms(DailyDivisorMethod.BY_26)
    event = _off(6, 6, 1, rate="20")
    assert nothing_left(event, terms) is None
    settled, decisions, notices = priced_absence(event, terms)
    assert (settled.hours, settled.hourly_rate) == (_D(8), _D(20))
    assert not decisions
    assert not notices


def test_named_suspension_uses_its_signed_salary_rule() -> None:
    """Istruzione preserves half the table salary and all seniority in suspension."""
    chain = MonthlyPayChain(_D(1800), _D(100), ())
    terms = HourlyTerms(
        ccnl=load_ccnl("istruzione-ricerca-aran"),
        pay_chain=chain,
        employed=(date(2026, 3, 1), date(2026, 3, 31)),
    )
    event = AbsenceEvent(
        date(2026, 3, 10), _D(6), reason="criminal_case_suspension", ria_monthly=_D(0)
    )
    assert nothing_left(event, terms) is None
    settled, (decision,), _ = priced_absence(event, terms)
    # The lost half of 1800 is 900 monthly, 30 for a day or 5/hour here.
    assert settled.hourly_rate == _D(5)
    assert (decision.reason_code, decision.amount) == (
        "criminal_suspension_indemnity",
        _D(-30),
    )


def test_a_share_the_employer_pays_is_not_a_month_without_pay() -> None:
    """Child sickness paid at 50%: its hours, never the whole month."""
    ccnl = load_ccnl("metalmeccanico-confapi")
    chain = MonthlyPayChain(base=_D("2600.00"), seniority=_D(0), allowances=())
    span = (date(2027, 3, 1), date(2027, 3, 31))
    terms = HourlyTerms(ccnl=ccnl, chain=chain, pay_chain=chain, employed=span)
    event = AbsenceEvent(
        span[0], _D(8), end_date=span[1], no_pay_due=True, working_days=23
    )
    assert _month_deductions((event,), terms)[0].amount == _D("2600.00")
    assert not _month_deductions((replace(event, reason="child_sickness"),), terms)


def test_a_run_without_what_the_month_needs_settles_nothing() -> None:
    """No derived absence, no employed span or no pay: no deduction."""
    chain = MonthlyPayChain(base=_D(2600), seniority=_D(0), allowances=())
    ccnl = load_ccnl(_COMMERCIO)
    span = (date(2026, 7, 1), date(2026, 7, 31))
    terms = HourlyTerms(ccnl=ccnl, chain=chain, pay_chain=chain, employed=span)
    event = _off(1, 31, 27, unpaid=True)
    found = _month_deductions(("other", event), terms)

    assert {i: d.amount for i, d in found.items()} == {1: _D("2600.00")}
    assert _month_deductions(("other",), terms) == {}
    assert _month_deductions((replace(event, hourly_rate=_D(1)),), terms) == {}
    assert _month_deductions((event,), replace(terms, employed=None)) == {}
    assert _month_deductions((event,), replace(terms, pay_chain=None)) == {}
    zero = replace(chain, base=_D(0))
    assert _month_deductions((event,), replace(terms, pay_chain=zero)) == {}


@pytest.mark.parametrize(
    ("hours", "last", "deducted"),
    [("176", 30, "1600.00"), ("172", 30, "1560.00"), ("168", 29, "1520.00")],
)
def test_the_hours_worked_keep_their_quota(
    hours: str, last: int, deducted: str
) -> None:
    """1,680 / 168 = 10 an hour, July has 184 hours: 8 worked are 80.

    176 hours off would deduct 1,760, over the pay: 1,600 are.  With 172 the
    12 worked keep 120, with 168 the 16 worked keep 160.
    """
    terms = _terms(DailyDivisorMethod.BY_HOURLY)
    event = AbsenceEvent(date(2026, 7, 1), _D(hours), end_date=date(2026, 7, last))
    assert _month_deductions((event,), terms)[0].amount == _D(deducted)


def test_the_decision_of_the_hours_states_the_part_of_a_day_left() -> None:
    """172 hours of 184: 12 worked are a day and a half."""
    terms = _terms(DailyDivisorMethod.BY_HOURLY)
    event = AbsenceEvent(date(2026, 7, 1), _D(172), end_date=date(2026, 7, 30))
    assert _month_deductions((event,), terms)[0].days_left == _D("1.5")


def test_up_to_half_of_the_month_the_hours_are_all_deducted() -> None:
    """11 days of 23 are 88 hours at 10, all deducted; the twelfth adds none.

    96 hours would leave 720 for the 88 worked: past half the deduction stays
    at 880 until the hours worked keep their own quota.
    """
    terms = _terms(DailyDivisorMethod.BY_HOURLY)
    half = AbsenceEvent(date(2026, 7, 1), _D(88), end_date=date(2026, 7, 15))
    assert _month_deductions((half,), terms) == {}
    more = AbsenceEvent(date(2026, 7, 1), _D(96), end_date=date(2026, 7, 16))
    assert _month_deductions((more,), terms)[0].amount == _D("880.00")


def test_an_absence_at_the_rate_of_the_caller_holds_its_days_too() -> None:
    """21 days of 8 hours, and the 30th at the rate of the caller: one day left."""
    terms = _terms(DailyDivisorMethod.BY_HOURLY)
    event = AbsenceEvent(date(2026, 7, 1), _D(168), end_date=date(2026, 7, 29))
    rated = AbsenceEvent(date(2026, 7, 30), _D(8), hourly_rate=_D(10))
    assert _month_deductions((event, rated), terms)[0].amount == _D("1600.00")


def _part_time(
    method: DailyDivisorMethod,
    hours: tuple[int, ...] | None,
    *,
    vertical: bool = False,
) -> HourlyTerms:
    half = MonthlyPayChain(base=_D("840.00"), seniority=_D(0), allowances=())
    week = None if hours is None else tuple(_D(h) for h in hours)
    return replace(
        _terms(method, part_time=True),
        pay_chain=half,
        month_chain=half,
        day_share=_D("0.5"),
        pattern=None if week is None else WorkPattern(weekday_hours=week),
        vertical=vertical,
    )


@pytest.mark.parametrize(
    ("hours", "left", "expected"),
    [
        (None, 1, "800.00"),
        ((4, 4, 4, 4, 4, 0, 0), 1, "800.00"),
        ((8, 0, 8, 0, 4, 0, 0), 1, "800.00"),
        ((0, 0, 8, 8, 4, 0, 0), 3, "720.00"),
        ((6, 6, 6, 0, 0, 2, 0), 0, "840.00"),
    ],
)
def test_a_part_timer_keeps_the_hours_worked(
    hours: tuple[int, ...] | None, left: int, expected: str
) -> None:
    """88 hours at 1,680 / 168 are 880, above the pay of 840.

    July has 23 weekdays, 92 hours at four a day: 40 of the four worked are
    paid.  On Mondays, Wednesdays and half Fridays it has 4 x 8 + 5 x 8 +
    5 x 4 = 92; on Wednesdays, Thursdays and half Fridays 100, twelve worked.
    With 6 hours from Monday to Wednesday and 2 on Saturday it has 24 + 24 +
    30 + 8 = 86, fewer than those absent: nothing is left.
    """
    terms = _part_time(DailyDivisorMethod.BY_HOURLY, hours)
    event = AbsenceEvent(date(2026, 7, 1), _D(88), end_date=date(2026, 7, 30))

    (found,) = _month_deductions((event,), terms).values()

    assert (found.amount, found.days_left) == (_D(expected), left)
    assert (found.notice is not None) is (hours is None)


@pytest.mark.parametrize(
    ("days", "hours", "expected"),
    [
        (1, None, "807.69"),
        (None, None, "807.69"),
        (None, (4, 4, 4, 4, 4, 0, 0), "807.69"),
        (None, (8, 0, 8, 0, 4, 0, 0), "800.00"),
        (None, (0, 0, 10, 10, 0, 0, 0), "840.00"),
    ],
)
def test_the_day_a_part_timer_worked_beside_hours_of_absence(
    days: int | None, hours: tuple[int, ...] | None, expected: str
) -> None:
    """88 hours at 1,680 / 168 are 880, more than the 840 of half the hours.

    The 31st, a Friday, is worked: 840 - 840 / 26 = 807.69 on the days of the
    full-time week, 840 - 4 x 10 on a vertical one with four hours on it, the
    whole pay on one that does not work it.
    """
    vertical = hours is not None and 0 in hours[:5]
    terms = _part_time(DailyDivisorMethod.BY_26, hours, vertical=vertical)
    first = AbsenceEvent(date(2026, 7, 1), _D(4), working_days=days)
    event = AbsenceEvent(date(2026, 7, 2), _D(84), end_date=date(2026, 7, 30))

    found = _month_deductions((first, event), terms)

    assert sum(present(d.amount) for d in found.values()) == _D(expected)
    noticed = [i for i, d in found.items() if d.notice is not None]
    assert noticed == ([0] if days is None and hours is None else [])


def test_the_notice_on_the_hours_comes_without_a_limit() -> None:
    """44 hours, 440 of 840: the days are all paid, and the pattern is asked."""
    terms = _part_time(DailyDivisorMethod.BY_HOURLY, None)
    event = AbsenceEvent(date(2026, 7, 1), _D(44), end_date=date(2026, 7, 15))

    (found,) = _month_deductions((event,), terms).values()

    assert (found.amount, found.days_left) == (None, 12)
    assert present(found.notice).code == "part_time_day_hours_taken_as_even"


def _allowance(code: str, *, in_kind: bool = False) -> Allowance:
    data = _COMMERCIO_CCNL.levels[0].fixed_allowances[0]
    return data.model_copy(
        update={"code": code, "in_kind": in_kind, "in_global_pay": in_kind}
    )


def test_an_allowance_outside_the_quota_pays_no_worked_day() -> None:
    """2,600 on the quota and 260 outside it: 26 of 27 days leave 100 + 260.

    The quota is 100: the limit is 2,500, not the 2,760 of the whole pay,
    which would leave the day worked nothing but the allowance.
    """
    terms = _with_allowance("OUT", excluded=("OUT",))
    event = _off(1, 30, 26)
    found = _month_deductions((event,), terms)[0]
    assert (found.amount, found.month_pay) == (_D("2500.00"), _D("2600.00"))
    whole = _off(1, 31, 27, unpaid=True)
    assert _month_deductions((whole,), terms)[0].amount == _D("2860.00")


def test_a_benefit_in_kind_in_the_quota_cuts_no_ordinary_absence() -> None:
    """2,600 in cash and 260 of board: the quota is 110, 13 days are 1,430.

    July leaves 14 payable days: the limit of the cash alone, 2,600 - 13 x
    110, would be 1,170.
    """
    terms = _with_allowance("BOARD", in_kind=True)
    assert _month_deductions((_off(1, 15, 13),), terms) == {}


def test_a_month_by_its_own_weekdays_never_exceeds_them() -> None:
    """by_month_hours in July: 22 of 23 weekdays leave the twenty-third."""
    terms = _terms(DailyDivisorMethod.BY_MONTH_HOURS)
    event = _off(1, 30, 22)
    assert _month_deductions((event,), terms) == {}
    over = _month_deductions((event, _off(30, 30, 1)), terms)
    assert sum((d.amount or _D(0) for d in over.values()), _D(0)) == _D("1606.96")
    assert {d.days_left for d in over.values()} == {1}


def _with_allowance(
    code: str, *, in_kind: bool = False, excluded: tuple[str, ...] = ()
) -> HourlyTerms:
    terms = _terms(DailyDivisorMethod.BY_26)
    ccnl = terms.ccnl
    assert ccnl is not None
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    supplements = ccnl.work_rules.time_supplements.model_copy(
        update={"hourly_base_excluded": excluded}
    )
    work = ccnl.work_rules.model_copy(update={"time_supplements": supplements})
    chain = MonthlyPayChain(
        base=_D("2600.00"),
        seniority=_D(0),
        allowances=((_allowance(code, in_kind=in_kind), _D("260.00")),),
    )
    return replace(
        terms,
        ccnl=ccnl.model_copy(update={"work_rules": work}),
        chain=chain,
        pay_chain=chain,
    )


def _terms(method: DailyDivisorMethod, *, part_time: bool = False) -> HourlyTerms:
    ccnl = _COMMERCIO_CCNL
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    rules = ccnl.work_rules.absence_rules.model_copy(
        update={
            "daily_divisor_method": method,
            "quota_per_absent_day": False,
            "daily_hours": _D(8),
        }
    )
    work = ccnl.work_rules.model_copy(update={"absence_rules": rules})
    chain = MonthlyPayChain(base=_D("1680.00"), seniority=_D(0), allowances=())
    return HourlyTerms(
        ccnl=ccnl.model_copy(update={"work_rules": work}),
        chain=chain,
        pay_chain=chain,
        month_chain=chain,
        part_time=part_time,
        employed=(date(2026, 7, 1), date(2026, 7, 31)),
    )
