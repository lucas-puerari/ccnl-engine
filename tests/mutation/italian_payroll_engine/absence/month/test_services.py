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
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.services import month_deductions
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.absence.month.models import MonthDeduction
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.decision.models import CalculationIssue

_D = Decimal
_HIRED = date(2015, 1, 1)
_COMMERCIO, _LOGISTICA = "commercio-confcommercio", "logistica-trasporto-confetra"
_METAL = "metalmeccanico-federmeccanica"
_FIPE = "pubblici-esercizi-fipe-angem"
_COMMERCIO_CCNL = load_ccnl(_COMMERCIO)
_LEVELS = {
    _COMMERCIO: "4",
    _LOGISTICA: "3S",
    _METAL: "C3",
    _FIPE: "4",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva": "4",
    "terziario-confesercenti": "IV",
    "turismo-confesercenti": "4",
    "turismo-federalberghi": "4",
    "turismo-federalberghi-alberghi-minori": "4",
}


def _month_deductions(
    events: tuple[object, ...], terms: HourlyTerms
) -> Mapping[int, MonthDeduction]:
    """Return the deductions of a month whose terms hold on every day.

    Returns:
        The deductions, by position in ``events``.
    """
    return month_deductions(events, terms, lambda _: terms)


def _run(
    ccnl_id: str,
    *events: AbsenceEvent | SicknessEpisode,
    month: int = 7,
    hired: date = _HIRED,
    ended: date | None = None,
    weekly: int | None = None,
    full_time: int = 40,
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
                employment_period=EmploymentPeriod(hired, ended),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                category=WorkerCategory.IMPIEGATO
                if ccnl_id == "terziario-confesercenti"
                else WorkerCategory.OPERAIO,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                weekly_hours=None if weekly is None else WeeklyHours(_D(weekly)),
                full_time_weekly_hours=None
                if weekly is None
                else WeeklyHours(_D(full_time)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
        )
    )
    assert isinstance(result, PeriodResult)
    return result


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


def _deducted(result: PeriodResult) -> Decimal:
    return result.unpaid_absence_deduction


def _notices(result: PeriodResult) -> list[CalculationIssue]:
    code = "absence_week_of_five_twenty_sixths"
    return [i for i in result.issues if i.code == code]


@pytest.mark.parametrize("days", [None, 23, 27])
def test_a_month_without_pay_deducts_all_of_it(days: int | None) -> None:
    """Whatever the days stated: not 23/26, nor 27/26 refused."""
    result = _run(_COMMERCIO, _off(1, 31, days, unpaid=True))

    assert _deducted(result) == _D("1843.66") == result.period_gross
    (decision,) = [d for d in result.decisions if d.capability == "absence"]
    assert decision.reason_code == "whole_month_without_pay"
    assert decision.status.value == "final"
    assert decision.amount == _D("-1843.66")
    assert dict(decision.inputs) == {"no_pay_due": "true", "month_pay": _D("1843.66")}
    assert decision.source is None
    assert not _notices(result)


def test_a_whole_month_needs_no_verified_quota() -> None:
    """Metalmeccanici have no clause on a day of absence: the month has none."""
    result = _run(_METAL, _off(1, 31, 23, unpaid=True))
    assert _deducted(result) == result.period_gross > 0
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        _run(_METAL, _off(1, 30, 22, unpaid=True))


_REFUSED = (
    "Pass AbsenceEvent.hourly_rate: the engine does not derive it here. "
    "For a month without any work or pay state no_pay_due=True and every calendar "
    "day of the employed month, also a Saturday not worked on the 1st."
)


def test_the_refusal_says_how_to_state_a_whole_month() -> None:
    """From Monday 3 August 2026, Saturday 1 is left out: refused, with the way."""
    with pytest.raises(MissingRuleError, match="absence rule is not verified") as error:
        _run(_METAL, _off(3, 31, 21, month=8, unpaid=True), month=8)
    assert error.value.remediation == _REFUSED
    result = _run(_METAL, _off(1, 31, 21, month=8, unpaid=True), month=8)
    assert _deducted(result) == result.period_gross > 0


def test_an_absence_of_another_month_is_refused_for_its_date() -> None:
    """An August absence in the July run: the date is wrong, not the quota."""
    with pytest.raises(InvalidInputError, match="2026-08-01"):
        _run(_METAL, _off(1, 31, 21, month=8, unpaid=True))


def test_a_part_time_month_is_the_pay_of_the_part_time() -> None:
    """20 hours of 40: half the pay, all of it deducted."""
    result = _run(_COMMERCIO, _off(1, 31, 23, unpaid=True), weekly=20)
    assert _deducted(result) == result.period_gross == _D("921.83")


def test_a_part_timer_keeps_the_day_worked() -> None:
    """26 of the 27 days of July off: 921.83 - 921.83 / 26 = 886.38."""
    result = _run(_COMMERCIO, _off(1, 30, 26), weekly=20)
    assert _deducted(result) == _D("886.38")


def test_events_that_together_cover_the_month_are_one() -> None:
    """1 to 10 and 11 to 31 July: 10 and 21 of 31 days of the pay.

    1,843.66 x 10 / 31 = 594.73; the second takes the rest, 1,248.93.
    """
    first, second = _off(1, 10, 8, unpaid=True), _off(11, 31, 15, unpaid=True)
    result = _run(_COMMERCIO, first, second)
    amounts = [
        i.amount for i in result.pay_items if type(i).__name__ == "AbsenceDeduction"
    ]
    assert amounts == [_D("594.73"), _D("1248.93")]


@pytest.mark.parametrize(
    ("hired", "ended", "span"),
    [(date(2026, 7, 15), None, (15, 31)), (_HIRED, date(2026, 7, 15), (1, 15))],
)
def test_the_employed_span_is_the_month(
    hired: date, ended: date | None, span: tuple[int, int]
) -> None:
    """Hired or gone on the 15th: the pay of the span, nothing is left."""
    result = _run(_COMMERCIO, _off(*span, 10, unpaid=True), hired=hired, ended=ended)
    settled = sum(
        i.amount
        for i in result.pay_items
        if i.item_id.startswith(("base_salary", "seniority", "allowance"))
    )
    assert _D(0) < _deducted(result) < _D("1843.66")
    assert _deducted(result) == settled


@pytest.mark.parametrize("unpaid", [False, None])
def test_a_month_that_may_be_paid_keeps_the_count(unpaid: bool | None) -> None:
    """A strike (false) or an unknown fact: the 23 days stated, 23/26."""
    result = _run(_COMMERCIO, _off(1, 31, 23, unpaid=unpaid))
    assert _deducted(result) == _D("1630.93")


def test_a_share_the_employer_pays_is_not_a_month_without_pay() -> None:
    """Child sickness paid at 50%: never in the rule, even if stated so."""
    ccnl = load_ccnl("metalmeccanico-confapi")
    chain = MonthlyPayChain(base=_D("2600.00"), seniority=_D(0), allowances=())
    span = (date(2027, 3, 1), date(2027, 3, 31))
    terms = HourlyTerms(ccnl=ccnl, chain=chain, pay_chain=chain, employed=span)
    event = AbsenceEvent(
        span[0], _D(8), end_date=span[1], no_pay_due=True, working_days=23
    )
    assert _month_deductions((event,), terms)[0].amount == _D("2600.00")
    with pytest.raises(MissingRuleError, match="not verified"):
        _month_deductions((replace(event, reason="child_sickness"),), terms)


@pytest.mark.parametrize(
    ("ccnl_id", "event", "expected"),
    [
        (_COMMERCIO, _off(1, 1, 1), "70.91"),
        (_COMMERCIO, _off(1, 20, 17), "1205.47"),
        (_COMMERCIO, _off(1, 30, 26), "1772.75"),
        (_COMMERCIO, _off(1, 31, 27), "1843.66"),
        (_LOGISTICA, _off(6, 10, 5), "482.80"),
        (_LOGISTICA, _off(1, 29, 21), "1931.20"),
        (_LOGISTICA, _off(1, 30, 22), "2027.76"),
        (_LOGISTICA, _off(1, 31, 23), "2124.32"),
    ],
)
def test_a_worked_day_is_paid_its_quota(
    ccnl_id: str, event: AbsenceEvent, expected: str
) -> None:
    """July at 1/22: 2,124.32 less 96.56 or 193.12.

    Commercio deducts a twenty-sixth for each day of absence (art. 214), 17/26,
    and leaves the day worked its own: 1,843.66 - 70.91.
    """
    assert _deducted(_run(ccnl_id, event)) == _D(expected)


@pytest.mark.parametrize(
    ("ccnl_id", "seventeen", "one_worked"),
    [
        ("turismo-federalberghi", "1173.55", "1725.81"),
        ("turismo-federalberghi-alberghi-minori", "1169.16", "1719.36"),
        ("turismo-confesercenti", "1173.55", "1725.81"),
        ("terziario-confesercenti", "1205.47", "1772.75"),
        (_FIPE, "1149.98", "1691.14"),
        (
            "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
            "1123.82",
            "1652.68",
        ),
    ],
)
def test_the_clause_deducts_one_quota_for_each_day_of_absence(
    ccnl_id: str, seventeen: str, one_worked: str
) -> None:
    """17/26 of the month, and the month less 1/26 with one day worked.

    Pay of July 2026: Turismo 1,794.84 (17 x 69.032 = 1,173.55; less 69.03,
    1,725.81), small hotels 1,788.13, Confesercenti terziario 1,843.66,
    Pubblici esercizi 1,758.79, ristorazione collettiva 1,718.79.
    """
    assert _deducted(_run(ccnl_id, _off(1, 20, 17))) == _D(seventeen)
    assert _deducted(_run(ccnl_id, _off(1, 30, 26))) == _D(one_worked)


def test_a_day_partly_worked_keeps_the_quota() -> None:
    """26 days of absence and two hours of the 27th: 1,843.66 - 70.91.

    The day is worked for the rest: with it counted as absent the month paid
    nothing.  The two hours take nothing off the one quota left.
    """
    late = AbsenceEvent(date(2026, 7, 31), _D(2))
    result = _run(_COMMERCIO, _off(1, 30, 26), late)
    assert result.unpaid_absence_deduction == _D("1772.75")
    rated = replace(late, hourly_rate=_D(10))
    with pytest.raises(InvalidInputError, match="more than the pay of the run"):
        _run(_COMMERCIO, _off(1, 30, 26), rated)


def test_the_limit_is_in_the_decision() -> None:
    """The quota decision names the pay and the days left."""
    result = _run(_LOGISTICA, _off(1, 30, 22))
    (decision,) = [d for d in result.decisions if d.capability == "absence"]
    assert decision.reason_code == "ccnl_absence_quota_applied"
    assert decision.inputs["month_pay"] == _D("2124.32")
    assert decision.inputs["days_left"] == _D(1)
    assert decision.inputs["units"] == _D(22)
    assert decision.amount == _D("-2027.76")
    assert decision.source is not None
    one = _run(_LOGISTICA, _off(6, 6, 1))
    (plain,) = [d for d in one.decisions if d.capability == "absence"]
    assert "days_left" not in plain.inputs


def test_the_days_of_the_callers_absences_are_not_worked() -> None:
    """A day priced by the caller leaves no day worked: the pay is the limit.

    Logistica, 1 to 30 July on the quota and the 31st at 2 an hour: the 22
    quotas are the whole 2,124.32, and the 16.00 of the 31st exceed the
    10.00 of the EDR left.
    """
    with pytest.raises(InvalidInputError, match="needs no rate, state"):
        _run(_LOGISTICA, _off(1, 30, 22), _off(31, 31, 1, rate="2"))


def test_the_rate_of_the_caller_keeps_the_error() -> None:
    """An amount the caller states is never capped, even for a whole month."""
    with pytest.raises(InvalidInputError, match="more than the pay of the run"):
        _run(_COMMERCIO, _off(1, 31, 23, unpaid=True, rate="20"))


def test_a_day_stated_twice_exceeds_the_month() -> None:
    """A day of the month without pay deducted again: the run is refused."""
    with pytest.raises(InvalidInputError, match="more than the pay of the run"):
        _run(_COMMERCIO, _off(1, 31, 23, unpaid=True), _off(6, 6, 1))


def test_beside_a_sickness_the_absence_takes_the_rest() -> None:
    """Sick 1 to 10 July, on strike from the 11th: 9 quotas and what is left.

    9/26 are 638.18 and 18/26 would be 1,276.38, over the month: the absence
    deducts 1,843.66 - 638.18.
    """
    sick = SicknessEpisode("s", date(2026, 7, 1), date(2026, 7, 10))
    result = _run(_COMMERCIO, sick, _off(11, 31, 18))
    assert _deducted(result) == _D("1843.66")
    (absence,) = [d for d in result.decisions if d.capability == "absence"]
    assert absence.amount == _D("-1205.48")
    assert absence.reason_code == "ccnl_absence_quota_applied"
    assert absence.inputs["month_pay"] == _D("1843.66")
    assert absence.inputs["days_left"] == _D(0)
    assert _deducted(_run(_COMMERCIO, _off(11, 31, 18))) == _D("1276.38")


@pytest.mark.parametrize(
    ("ccnl_id", "event", "whole"),
    [
        (_COMMERCIO, _off(2, 28, 24, month=2, unpaid=True), True),
        (_COMMERCIO, _off(3, 28, 23, month=2, unpaid=True), False),
        (_COMMERCIO, _off(1, 30, 26, month=5, unpaid=True), True),
        (_COMMERCIO, _off(2, 31, 25, month=5, unpaid=True), False),
        (_COMMERCIO, _off(3, 31, 25, month=8, unpaid=True), False),
        (_COMMERCIO, _off(1, 31, 26, month=8, unpaid=True), True),
        (_LOGISTICA, _off(3, 31, 21, month=8, unpaid=True), True),
        (_LOGISTICA, _off(4, 31, 20, month=8, unpaid=True), False),
        (_METAL, _off(2, 28, 24, month=2, unpaid=True), True),
    ],
)
def test_a_month_is_whole_when_every_payable_day_is_covered(
    ccnl_id: str, event: AbsenceEvent, whole: bool
) -> None:
    """2026: 1 February and 31 May are Sundays, 1 August is a Saturday.

    A Sunday left out changes nothing; the Saturday does at 1/26 and not at
    1/22; Friday 1 May, a holiday before the absence begins, is payable.
    Logistica pays the quota of 96.56 of the holiday on Saturday 15 August
    (art. 60) by itself: the month has pay and keeps the 10.00 of the EDR.
    """
    result = _run(ccnl_id, event, month=event.event_date.month)
    (decision,) = [d for d in result.decisions if d.capability == "absence"]
    assert (decision.reason_code == "whole_month_without_pay") is whole
    kept = _D("106.56") if ccnl_id == _LOGISTICA else _D(0)
    assert (result.period_gross - _deducted(result) == kept) is whole


def test_a_week_of_five_twenty_sixths_has_one_notice() -> None:
    """Two weeks of five days: 10/26 are 709.10, 12/26 with the Saturdays 850.92.

    1,843.66 x 10 / 26 = 709.10; x 12 / 26 = 850.92.
    """
    result = _run(_COMMERCIO, _off(6, 10, 5), _off(13, 19, 5))

    assert _deducted(result) == _D("709.10")
    (notice,) = _notices(result)
    assert not notice.blocks
    assert notice.status.value == "provisional"
    assert notice.capability == "absence"
    assert notice.message == (
        "the CCNL deducts a day of absence at 1/26 of the month, which counts "
        "the days from Monday to Saturday, and the absences from 2026-07-06 "
        "hold 10 working days: they deduct 709.10, 12 days with the Saturdays "
        "would deduct 850.92, 141.82 more; the days stated are right when the "
        "Saturday was worked or paid, otherwise end the absence on the Saturday "
        "(AbsenceEvent.end_date) and count it in AbsenceEvent.working_days; a "
        "payroll that withholds the hours states their rate in "
        "AbsenceEvent.hourly_rate"
    )


def test_a_week_filled_by_its_hours_has_the_same_notice() -> None:
    """Forty hours from Monday to Friday are its five days, 354.55."""
    week = AbsenceEvent(date(2026, 7, 6), _D(40), end_date=date(2026, 7, 10))

    result = _run(_COMMERCIO, week)

    assert _deducted(result) == _D("354.55")
    (notice,) = _notices(result)
    assert "from 2026-07-06 hold 5 working days: they deduct 354.55, 6 days " in (
        notice.message
    )


def test_a_week_short_of_its_hours_has_no_notice() -> None:
    """Thirty hours are 1,843.66 x 30 / 168 = 329.23 and no whole day."""
    week = AbsenceEvent(date(2026, 7, 6), _D(30), end_date=date(2026, 7, 10))

    result = _run(_COMMERCIO, week)

    assert _deducted(result) == _D("329.23")
    assert not _notices(result)


def test_the_week_of_a_real_payslip() -> None:
    """FIPE 4, hired on 20 July 2026: a week of 40 hours, a payroll's 393.65.

    1,692.69 of paga base and contingenza: 11 Mondays to Saturdays of 26 are
    716.14, 5 are 325.52 and 6 are 390.62, 65.10 more.  The observed payslip
    withheld the hours, 40 at 1/172: 393.65 without its provincial element.
    """
    hired = date(2026, 7, 20)
    five = _run(_FIPE, _off(20, 24, 5), hired=hired)
    assert five.period_gross == _D("716.14")
    assert _deducted(five) == _D("325.52")
    (notice,) = _notices(five)
    assert "325.52, 6 days with the Saturdays would deduct 390.62, 65.10 more" in (
        notice.message
    )
    six = _run(_FIPE, _off(20, 25, 6), hired=hired)
    assert (_deducted(six), _notices(six)) == (_D("390.62"), [])
    hours = _run(_FIPE, _off(20, 24, 5, rate="9.84122"), hired=hired)
    assert (_deducted(hours), _notices(hours)) == (_D("393.65"), [])


def test_no_notice_without_a_week_of_five_at_a_twenty_sixth() -> None:
    """Six days stated, a single day, and a CCNL that divides by 22."""
    assert not _notices(_run(_COMMERCIO, _off(6, 11, 6)))
    assert not _notices(_run(_COMMERCIO, _off(6, 6, 1)))
    assert not _notices(_run(_LOGISTICA, _off(6, 10, 5)))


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


@pytest.mark.parametrize(
    ("hours", "deducted"), [(120, "1517.37"), (168, "2124.32"), (200, "2124.32")]
)
def test_hours_at_the_hourly_quota_have_the_pay_as_a_limit(
    hours: int, deducted: str
) -> None:
    """Logistica, 2,124.32 / 168 an hour: 1,517.37 for 120, the pay for 200."""
    event = replace(_off(1, 31, None), hours=_D(hours))
    assert _deducted(_run(_LOGISTICA, event)) == _D(deducted)


def test_hours_come_on_top_of_the_limit_of_the_days() -> None:
    """15 days leave 8 of 23: 2,124.32 - 8 x 96.56 = 1,351.84; 30 h 379.34."""
    hours = replace(_off(22, 31, None), hours=_D(30))
    assert _deducted(_run(_LOGISTICA, _off(1, 21, 15), hours)) == _D("1731.18")


def test_the_clause_of_one_quota_a_day_holds_for_the_hours() -> None:
    """Commercio: 168 hours without a whole day leave one 26th, 70.91."""
    event = replace(_off(1, 31, None), hours=_D(168))
    assert _deducted(_run(_COMMERCIO, event)) == _D("1772.75")


@pytest.mark.parametrize("unpaid", [False, None])
@pytest.mark.parametrize("hours", [168, 176])
def test_hours_leave_a_day_no_absence_touches_its_quota(
    hours: int, unpaid: bool | None
) -> None:
    """1 to 30 July, 176 hours are more than 168: the 31st keeps 96.56."""
    event = replace(_off(1, 30, None, unpaid=unpaid), hours=_D(hours))
    assert _deducted(_run(_LOGISTICA, event)) == _D("2027.76")


@pytest.mark.parametrize(("hours", "deducted"), [(120, "1517.37"), (168, "2124.32")])
def test_hours_stated_on_one_date_have_the_pay_as_a_limit(
    hours: int, deducted: str
) -> None:
    """The total of the month on its first day: 1/168 for each hour."""
    event = AbsenceEvent(date(2026, 7, 1), _D(hours))
    assert _deducted(_run(_LOGISTICA, event)) == _D(deducted)


def test_hours_of_days_without_pay_leave_the_day_worked_its_quota() -> None:
    """1 to 30 July without any pay, 176 hours: the 31st keeps 96.56."""
    event = replace(_off(1, 30, None, unpaid=True), hours=_D(176))
    assert _deducted(_run(_LOGISTICA, event)) == _D("2027.76")
