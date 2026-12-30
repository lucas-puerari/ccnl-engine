"""The absences of a month beside a sickness or a leave INPS pays.

Commercio 4th level, 2026: 1,843.66 a month, 1/26 is 70.91.  July has 27
Mondays to Saturdays, 13 of them from the 1st to the 15th and 14 from the
16th; February has 24, 12 in each half.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.room.models import StretchQuota
from italian_payroll_engine.absence.month.room.services import (
    insured_in_room,
    last_suspension,
    month_room,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import (
    AbsenceEvent,
    ExtraordinaryLeaveEvent,
    LeaveHours,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRates
    from italian_payroll_engine.events import WorkEvent

_D = Decimal
_HIRED = date(2015, 1, 1)
_LEVELS = {
    "commercio-confcommercio": "4",
    "logistica-trasporto-confetra": "3S",
    "aziende-termali-federterme": "4",
}


def _day(day: int, month: int) -> date:
    return date(2026, month, day)


def _parental(first: int, last: int, month: int = 7) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        _day(first, month),
        _day(last, month),
        date(2020, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
    )


def _off(
    first: int, last: int, days: int, month: int = 7, *, unpaid: bool = True
) -> AbsenceEvent:
    return AbsenceEvent(
        _day(first, month),
        _D(8 * days),
        end_date=_day(last, month),
        working_days=days,
        suspends_accrual=True,
        no_pay_due=unpaid,
    )


def _sick(first: int, last: int, month: int = 7) -> SicknessEpisode:
    return SicknessEpisode("s", _day(first, month), _day(last, month))


def test_a_single_sickness_can_close_the_month() -> None:
    """The last suspension can take all the pay, not just 24/26 in February."""
    sickness = _sick(1, 28, month=2)
    day = frozenset({_day(1, 2)})
    assert last_suspension((), (), ()) is None
    assert last_suspension((sickness,), (day,), ()) == 0
    assert last_suspension((_parental(1, 28, month=2),), (day,), ()) == 0
    injury = WorkInjuryEvent(_day(1, 2), _day(28, 2))
    assert last_suspension((injury,), (day,), ()) is None


def _run(
    *events: WorkEvent, ccnl_id: str = "commercio-confcommercio", month: int = 7
) -> PeriodResult:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            facts=PeriodFacts(events=events),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=_LEVELS[ccnl_id],
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                category=WorkerCategory.OPERAIO,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
        )
    )
    assert isinstance(result, PeriodResult)
    return result


def _deductions(result: PeriodResult) -> list[str]:
    """Return the deductions in the order they are posted.

    Returns:
        Their amounts, positive.
    """
    kinds = {"absence_deduction", "absence_item"}
    return [str(abs(i.amount)) for i in result.pay_items if i.kind in kinds]


def _insured(pay: MonthPay | None) -> InsuredTerms:
    return InsuredTerms(
        employed=None,
        pay=pay,
        rates=cast("InsuredAbsenceRates", None),
        rules=None,
        hourly_divisor=_D(168),
        weekly_hours=_D(40),
        permanent=True,
        rule="",
        rule_version="",
    )


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    return _D(str(decision.inputs["base"]))


@pytest.mark.parametrize(
    ("events", "month", "deducted", "tfr"),
    [
        ((_parental(1, 15), _parental(16, 31)), 7, ["921.83", "921.83"], "0"),
        ((_parental(1, 15), _off(16, 31, 14)), 7, ["921.83", "921.83"], "0"),
        ((_sick(1, 15), _off(16, 31, 14)), 7, ["921.83", "921.83"], "921.83"),
        ((_sick(1, 15), _parental(16, 31)), 7, ["921.83", "921.83"], "921.83"),
        ((_parental(1, 15), _off(16, 30, 13)), 7, ["921.83", "850.92"], "70.91"),
        ((_sick(1, 15), _off(16, 30, 13)), 7, ["921.83", "850.92"], "992.74"),
        ((_parental(1, 15), _parental(16, 30)), 7, ["921.83", "850.92"], "70.91"),
        ((_parental(1, 14, 2), _off(15, 28, 12, 2)), 2, ["850.93", "992.73"], "0"),
        ((_parental(1, 14, 2), _parental(15, 28, 2)), 2, ["850.93", "992.73"], "0"),
        ((_sick(1, 14, 2), _off(15, 28, 12, 2)), 2, ["850.93", "992.73"], "850.93"),
    ],
    ids=[
        "two_parental",
        "parental_then_unpaid",
        "sick_then_unpaid",
        "sick_then_parental",
        "parental_unpaid_one_worked",
        "sick_unpaid_one_worked",
        "two_parental_one_worked",
        "february_parental_then_unpaid",
        "february_two_parental",
        "february_sick_then_unpaid",
    ],
)
def test_two_absences_never_deduct_more_than_the_month(
    events: tuple[WorkEvent, ...], month: int, deducted: list[str], tfr: str
) -> None:
    """13/26 are 921.83; the second leave takes the rest.

    1,843.66 - 921.83 = 921.83, not 14/26 = 992.74.  With the 31st worked one
    quota is left: 1,843.66 - 70.91 - 921.83 = 850.92.  In February
    12/26 are 850.93 (the components rounded one by one) and the rest 992.73,
    no day being paid.
    The sick days alone stay in the TFR base (art. 2120 c. 3 c.c.).
    """
    for order in (events, events[::-1]):
        result = _run(*order, month=month)
        assert _deductions(result) == deducted
        assert _tfr_base(result) == _D(tfr)
        assert "sickness_with_unpaid_absence" not in {i.code for i in result.issues}
        assert "sickness_month_quota_mismatch" not in {i.code for i in result.issues}


@pytest.mark.parametrize("second", [_off(16, 30, 11), _parental(16, 30)])
def test_without_a_clause_the_day_worked_keeps_its_quota(second: WorkEvent) -> None:
    """Logistica by 22, 2,124.32, the 31st of July worked: 96.56 are left.

    11/22 are 1,062.17 by component; 2,124.32 - 96.56 - 1,062.17 = 965.59.
    """
    result = _run(_parental(1, 15), second, ccnl_id="logistica-trasporto-confetra")
    assert _deductions(result) == ["1062.17", "965.59"]


def test_two_unpaid_leaves_share_the_month() -> None:
    """15 and 16 of 31 days: 892.09 and 951.57, nothing left to pay."""
    result = _run(_off(1, 15, 13), _off(16, 31, 14))
    assert _deductions(result) == ["892.09", "951.57"]
    assert result.period_net == 0


@pytest.mark.parametrize(
    ("event", "month", "deducted"),
    [
        (_parental(1, 20), 7, "1205.48"),
        (_parental(1, 29), 7, "1772.75"),
        (_parental(1, 30), 7, "1772.75"),
        (_parental(1, 31), 7, "1843.66"),
        (ExtraordinaryLeaveEvent(_day(1, 7), _day(30, 7), _D(1800)), 7, "1772.75"),
        (_parental(2, 28, 2), 2, "1843.66"),
        (_parental(3, 28, 2), 2, "1630.93"),
    ],
)
def test_one_leave_deducts_a_quota_for_each_day(
    event: WorkEvent, month: int, deducted: str
) -> None:
    """17/26 are 1,205.48 by component; 25 or 26 days leave one quota, 70.91.

    2 to 28 February leaves out a Sunday alone: the whole month.  From the
    3rd, 23/26: 1,630.93.
    """
    assert _deductions(_run(event, month=month)) == [deducted]


@pytest.mark.parametrize(
    ("last", "deducted"), [(20, "1255.28"), (30, "2027.76"), (31, "2124.32")]
)
def test_one_leave_without_a_clause_leaves_the_days_worked(
    last: int, deducted: str
) -> None:
    """Logistica, 23 weekdays by 22: 2,124.32 less 9 or 1 quotas of 96.56."""
    result = _run(_parental(1, last), ccnl_id="logistica-trasporto-confetra")
    assert _deductions(result) == [deducted]


def test_an_absence_with_nothing_left_is_recorded_at_zero() -> None:
    """Sick 1 to 30 July, 26/26 of the pay, absent on the 31st: no deduction."""
    result = _run(_sick(1, 30), _off(31, 31, 1))
    assert _deductions(result) == ["1843.66"]
    (decision,) = [d for d in result.decisions if d.capability == "absence"]
    assert decision.amount == 0
    assert decision.reason_code == "rest_of_month_without_pay"
    assert decision.inputs == {"no_pay_due": "true", "month_pay": _D("1843.66")}


@pytest.mark.parametrize(
    ("ccnl_id", "days", "deducted"),
    [
        ("commercio-confcommercio", 14, ["850.93", "921.82"]),
        ("logistica-trasporto-confetra", 12, ["965.60", "1062.16"]),
    ],
)
def test_the_day_of_an_injury_is_paid(
    ccnl_id: str, days: int, deducted: list[str]
) -> None:
    """Injured on 1 July and absent from the 16th: that day keeps its quota.

    Commercio: 12 days from the 2nd to the 15th deduct 850.93; of the rest
    70.91 stay.  Logistica by 22: 10 days, 965.60, and 96.56 stay.
    """
    injury = WorkInjuryEvent(_day(1, 7), _day(15, 7))
    result = _run(injury, _off(16, 31, days), ccnl_id=ccnl_id)
    assert _deductions(result) == deducted


def test_an_absence_within_its_quota_keeps_it() -> None:
    """Parental 1 to 4 July, 4/26 by component, and one day off: its own 70.91."""
    result = _run(_parental(1, 4), _off(6, 6, 1))
    assert _deductions(result) == ["283.65", "70.91"]
    (decision,) = [d for d in result.decisions if d.capability == "absence"]
    assert "days_left" not in decision.inputs


@pytest.mark.parametrize("first", [_parental(1, 15), _sick(1, 15)])
def test_an_allowance_no_quota_counts_stays(first: WorkEvent) -> None:
    """Logistica 3rd Super: 2,124.32 by 22, the 10.00 of the EDR of 2021 apart.

    11/22 are 1,062.17, component by component, and the rest 1,062.15.
    """
    result = _run(first, _off(16, 31, 12), ccnl_id="logistica-trasporto-confetra")
    assert _deductions(result) == ["1062.17", "1062.15"]
    assert result.period_gross - result.unpaid_absence_deduction >= _D("10.00")


def test_the_elements_out_of_the_tfr_never_leave_it_twice() -> None:
    """Termali: the EDR is in the quota and not in the TFR base, which ends at 0."""
    result = _run(
        _parental(1, 15), _off(16, 31, 14), ccnl_id="aziende-termali-federterme"
    )
    assert _deductions(result) == ["850.14", "824.34"]
    assert _tfr_base(result) == 0


def test_a_strike_leaves_the_pay_of_february_and_an_issue() -> None:
    """Sick 1 to 14 February, on strike from the 15th: 24/26, nobody works.

    A strike deducts its days alone: 1,843.66 - 850.93 - 850.92 = 141.81 are left.
    """
    result = _run(_sick(1, 14, 2), _off(15, 28, 12, 2, unpaid=False), month=2)
    assert _deductions(result) == ["850.93", "850.92"]
    assert "sickness_month_quota_mismatch" in {i.code for i in result.issues}


def test_two_sicknesses_past_the_comporto_are_one_month() -> None:
    """Sick from 1 January, a relapse from 15 July: 12 and 14 days, 26 of 27."""
    first = SicknessEpisode("s", date(2026, 1, 1), _day(14, 7))
    again = SicknessEpisode("r", _day(15, 7), _day(31, 7), relapse_of="s")
    result = _run(first, again)
    assert _deductions(result) == ["850.93", "992.73"]
    assert result.period_net == 0


def test_a_strike_with_nothing_left_cites_its_quota() -> None:
    """Sick 1 to 30 July, on strike on the 31st: the quota, at zero."""
    result = _run(_sick(1, 30), _off(31, 31, 1, unpaid=False))
    (decision,) = [d for d in result.decisions if d.capability == "absence"]
    assert decision.amount == 0
    assert decision.reason_code == "ccnl_absence_quota_applied"
    assert decision.inputs["days_left"] == 0


def test_a_rated_absence_keeps_the_rate_beside_a_leave() -> None:
    """Parental 1 to 15 July, 8 hours at 10.00 on the 16th: 80.00 as stated."""
    rated = AbsenceEvent(_day(16, 7), _D(8), _D(10))
    result = _run(_parental(1, 15), rated)
    assert _deductions(result) == ["921.83", "80.00"]


def test_the_hours_of_rest_are_of_the_day_paid() -> None:
    """Two hours of nursing rest on the 31st, parental leave until the 30th.

    Logistica: the 2/168 of the rest, 25.29, are taken from the 96.56 of the
    day worked: the leave still deducts 2,027.76.
    """
    rest = NursingRestEvent((LeaveHours(_day(31, 7), _D(2)),), date(2026, 1, 15))
    result = _run(_parental(1, 30), rest, ccnl_id="logistica-trasporto-confetra")
    assert _deductions(result) == ["25.29", "2027.76"]


@pytest.mark.parametrize(
    ("events", "hours", "deducted", "issue"),
    [
        ((_parental(1, 15), _parental(16, 31)), 0, ["526.70", "526.69"], False),
        ((_parental(1, 15), _off(16, 31, 14)), 0, ["526.70", "526.69"], False),
        ((_parental(1, 30),), 8, ["1018.28"], False),
        ((_sick(1, 15), _off(16, 31, 14)), 0, ["526.70", "526.69"], True),
    ],
)
def test_a_live_in_domestic_worker(
    events: tuple[WorkEvent, ...], hours: int, deducted: list[str], issue: bool
) -> None:
    """Level BS, 1,053.39 a month: a leave at 1/30, 35.11, an absence at 1/26.

    The board and lodging, 199.80, leaves the TFR base with the cash: nothing
    is left of it but one day, (1,253.19 - 1,018.28 - 193.14) / 13.5 = 3.09, and
    the sick days, 626.49 / 13.5 = 46.41 (526.69 and 99.90 off).  A sickness and
    an absence with two divisors keep the issue.
    """
    result = domestic_month(
        "lavoro-domestico-convivente",
        "BS",
        7,
        *events,
        period=EmploymentPeriod(date(2025, 1, 1)),
        paid_hours=_D(hours),
    )
    assert _deductions(result) == deducted
    tfr = "46.41" if issue else "3.09" if hours else "0.00"
    (accrual,) = [i.amount for i in result.pay_items if i.kind == "tfr_accrual_item"]
    assert accrual == _D(tfr)
    codes = {i.code for i in result.issues}
    assert ("sickness_with_unpaid_absence" in codes) is issue


def test_no_room_without_a_monthly_pay_and_a_quota() -> None:
    """No insured terms, no quota, hours paid, no month or no pay."""
    chain = MonthlyPayChain(_D(2600), _D(0), ())
    quota = DailyQuota(DailyDivisorMethod.BY_26, _D(26))
    insured = _insured(MonthPay(chain, quota, 0, _D(0)))
    terms = HourlyTerms(pay_chain=chain, employed=(_day(1, 7), _day(31, 7)))
    leave = (_parental(1, 15),)
    room = month_room(leave, terms, insured)
    assert room is not None
    assert (room.limit, room.days_left, room.covered) == (_D(1300), 14, False)
    assert month_room(leave, terms, None) is None
    assert insured_in_room(insured, None, 0) is insured
    assert insured_in_room(None, room, 0) is None
    without = _insured(None)
    assert insured_in_room(without, room, 0) is without
    assert month_room(leave, terms, _insured(None)) is None
    hourly = replace(insured, paid_by_the_hour=True)
    assert month_room(leave, terms, hourly) is None
    assert month_room(leave, replace(terms, employed=None), insured) is None
    assert month_room(leave, replace(terms, pay_chain=None), insured) is None


@pytest.mark.parametrize(
    ("hours", "off", "limit"),
    [
        (None, None, "2479.77"),
        (None, "4", "2539.88"),
        ((), None, "2479.77"),
        ((), "2", "2539.88"),
        ((), "4", "2600.00"),
        ((3, 3, 3, 3, 8, 0, 0), None, "2359.54"),
        ((3, 3, 3, 3, 8, 0, 0), "6", "2539.88"),
        ((5, 5, 5, 5, 0, 0, 0), None, "2600.00"),
    ],
)
def test_a_month_by_the_hour_pays_the_hours_worked(
    hours: tuple[int, ...] | None, off: str | None, limit: str
) -> None:
    """2,600 / 173 x 8 = 120.23 for the one weekday left, half with 4 hours off.

    The same for the four hours of a part-timer paid 2,600 for half of them,
    30.06 each: 2,359.54 with eight on Friday the 31st, 2,600 with none.
    """
    chain = MonthlyPayChain(_D(2600), _D(0), ())
    quota = DailyQuota(DailyDivisorMethod.BY_HOURLY, _D(173), _D(8))
    insured = _insured(MonthPay(chain, quota, 0, _D(0)))
    span = (_day(1, 7), _day(31, 7))
    week = tuple(_D(h) for h in hours or ())
    terms = HourlyTerms(
        pay_chain=chain,
        employed=span,
        part_time=hours is not None,
        day_share=_D(1) if hours is None else _D("0.5"),
        pattern=WorkPattern(weekday_hours=week) if week else None,
    )
    late = () if off is None else (AbsenceEvent(_day(31, 7), _D(off)),)
    room = month_room((_parental(1, 30), *late), terms, insured)
    assert room is not None
    assert room.limit == _D(limit)
    assert not room.covered


def test_a_leave_deducts_its_quota_within_the_room_of_the_month() -> None:
    """2,600 by 26: 1-15 July is 13 days, 1,300; less room leaves less.

    Without a room the leave deducts its quota; the one that takes the rest
    of the month deducts all of the room.
    """
    chain = MonthlyPayChain(_D(2600), _D(0), ())
    pay = MonthPay(chain, DailyQuota(DailyDivisorMethod.BY_26, _D(26)), 0, _D(0))
    span = (_day(1, 7), _day(15, 7))
    assert pay.taken(*span) == (_D(13), _D(1300))
    assert replace(pay, room=_D(1400)).taken(*span) == (_D(13), _D(1300))
    assert replace(pay, room=_D(900)).taken(*span) == (_D(13), _D(900))
    rest = replace(pay, room=_D(1400), takes_rest=True)
    assert rest.taken(*span) == (_D(13), _D(1400))
    assert pay.bounded(_D(1300)) == _D(1300)
    assert replace(pay, room=_D(900)).bounded(_D(1300)) == _D(900)
    assert rest.bounded(_D(1300)) == _D(1400)


def test_a_leave_of_half_a_changed_month_keeps_its_quotas() -> None:
    """A day is worth 50 to 15 July and 100 from the 16th, in a pay of 1,950.

    The leave holds 13 of the 27 days, all at 100: 1,300, though the days left
    (13 at 50 and one at 100) would allow 1,200.
    """
    chain = MonthlyPayChain(_D(1950), _D(0), ())
    quota = DailyQuota(DailyDivisorMethod.BY_26, _D(26))
    room = month_room(
        (_parental(17, 31),),
        HourlyTerms(pay_chain=chain, employed=(_day(1, 7), _day(31, 7))),
        _insured(MonthPay(chain, quota, 0, _D(0))),
        (StretchQuota(_day(1, 7), _D(50)), StretchQuota(_day(16, 7), _D(100))),
    )
    assert room is not None
    assert (room.limit, room.days_left) == (_D(1300), 14)
