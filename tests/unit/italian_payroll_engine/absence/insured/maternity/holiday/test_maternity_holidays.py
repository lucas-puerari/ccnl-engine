"""National holidays inside a compulsory maternity leave."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    holiday_quota,
    holiday_top_up,
)
from italian_payroll_engine.absence.insured.models import MaternityHoliday
from italian_payroll_engine.absence.insured.paternity.rules import paternity_pay
from italian_payroll_engine.absence.insured.rules import (
    InsuredPay,
    MonthPay,
    maternity_pay,
)
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.term.rules import DailyQuota


def _pay(ccnl_id: str, year: int = 2026, withheld: Decimal = Decimal(0)) -> InsuredPay:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    maternity = rules.insured_absence.maternity
    assert maternity is not None
    first, last = date(year, 5, 1), date(year, 5, 31)
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    return maternity_pay(
        first,
        last,
        first,
        pay,
        load_insured_absence_rates().maternity,
        maternity,
        Decimal(100),
        load_national_holidays().between(first, last),
        withheld=withheld,
    )


@pytest.mark.parametrize(
    ("ccnl_id", "extra"),
    [
        ("studi-professionali-confprofessioni", "232.90"),
        ("ced-assoced", "20.00"),
        ("istituzioni-servizi-socio-assistenziali-anaste", "523.23"),
    ],
)
def test_may_day_reaches_daily_pay(ccnl_id: str, extra: str) -> None:
    """May: daily 3000/30 = 100, minus INPS 80 = 20 extra.

    Studi art. 113 first tops 2480 up to 90% of the month, 2700: 220, 7.10 a
    day; the holiday takes the rest, 100 - 80 - 7.10 = 12.90.  ANASTE art. 46
    c. 15 tops up to the month, 520, 16.77 a day: 3.23 more.
    """
    result = _pay(ccnl_id)
    assert result.indemnity == Decimal(2480)
    assert result.integration == Decimal(extra)


def test_maternity_holiday_does_not_offset_withheld_inps() -> None:
    """May Day: 100 - 72 - 768/31 = 3.23, on top of the 768.00."""
    result = _pay(
        "istituzioni-servizi-socio-assistenziali-anaste", withheld=Decimal("0.10")
    )
    assert result.indemnity == Decimal("2480.00")
    assert result.insurer_ratei == Decimal("248.00")
    assert result.integration == Decimal("771.23")


def test_a_sunday_may_day_is_topped_up_once() -> None:
    """1 May 2022 was Sunday: CED tops it up once, 100 - 80 = 20."""
    assert _pay("ced-assoced", 2022).integration == Decimal(20)


def test_existing_integration_is_credited_before_holiday_top_up() -> None:
    """520 monthly top-up: 100 - 80 - 520/31 = 3.23 extra."""
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    maternity = rules.insured_absence.maternity
    assert maternity is not None
    source = load_ccnl("ced-assoced").work_rules
    assert source is not None
    assert source.insured_absence is not None
    assert source.insured_absence.maternity is not None
    holiday = source.insured_absence.maternity.holiday
    assert isinstance(holiday, MaternityHoliday)
    first, last = date(2026, 5, 1), date(2026, 5, 31)
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    result = maternity_pay(
        first,
        last,
        first,
        pay,
        load_insured_absence_rates().maternity,
        maternity.model_copy(update={"holiday": holiday}),
        Decimal(100),
        load_national_holidays().between(first, last),
    )
    assert result.integration == Decimal("523.23")


def _paternity_holiday_pay(daily: int, *, on_holiday: bool = True) -> InsuredPay:
    """Price the first May holiday and the following Monday.

    Returns:
        The pay of both leave days, or Monday alone when the holiday is not taken.
    """
    rules = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    maternity = rules.insured_absence.maternity
    assert maternity is not None
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
    )
    may_day = date(2026, 5, 1)
    monday = date(2026, 5, 4)
    return paternity_pay(
        (may_day, monday) if on_holiday else (monday,),
        pay,
        load_insured_absence_rates().paternity,
        Decimal(daily),
        maternity.paternity_holiday,
        load_national_holidays().between(may_day, monday),
    )


@pytest.mark.census("studi-professionali-confprofessioni")
def test_studi_paternity_holiday_offsets_the_full_inps_share() -> None:
    """1 May: €115.38 minus €100 gives €15.38."""
    result = _paternity_holiday_pay(100)
    assert result.indemnity == Decimal(200)
    assert result.integration == Decimal("15.38")


def test_paternity_holiday_top_up_floors_at_zero() -> None:
    """€120 INPS on a €115.38 holiday leaves no top-up."""
    result = _paternity_holiday_pay(120)
    assert result.indemnity == Decimal(240)
    assert result.integration == Decimal(0)


def test_no_paternity_top_up_outside_the_leave_days() -> None:
    """1 May not taken as leave: 100 INPS on 4 May, no holiday increment."""
    result = _paternity_holiday_pay(100, on_holiday=False)
    assert result.indemnity == Decimal(100)
    assert isinstance(result.integration, Decimal)
    assert result.integration == Decimal(0)


def _closed_list_holiday() -> MaternityHoliday:
    rules = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    assert rules.insured_absence.maternity is not None
    holiday = rules.insured_absence.maternity.holiday
    assert holiday is not None
    return holiday


def test_the_holidays_of_the_clause_leave_out_the_excluded_codes() -> None:
    """2 June 2027 is a Wednesday: in the calendar, not in a closed list.

    Federmeccanica tops up "le festività di cui ai punti b) e c)", which do
    not list it (06-02, letter a, excluded).
    """
    closed = _closed_list_holiday()
    every = closed.model_copy(update={"excluded_days": ()})
    june = (date(2027, 6, 1), date(2027, 6, 30))
    assert every.holidays(*june) == frozenset({date(2027, 6, 2)})
    assert closed.holidays(*june) == frozenset()


def test_leap_day_is_covered_without_the_local_holiday() -> None:
    """The unavailable February 29 in 2027 does not hide the one in 2028."""
    target = _closed_list_holiday().model_copy(
        update={
            "added_days": ("02-29",),
            "includes_patron_saint": False,
            "categories": (),
        }
    )
    assert target.covers(None) is True
    holidays = target.holidays(date(2027, 2, 28), date(2028, 2, 29), "03-19")
    assert date(2028, 2, 29) in holidays
    assert date(2027, 3, 19) not in holidays


@pytest.mark.parametrize(("covered", "hours_pay"), [(2, 50), (0, 60)])
def test_top_up_adds_both_boundaries_and_stops_allocating_integration(
    covered: int, hours_pay: int
) -> None:
    """EUR 100 less EUR 70 and, on March 2 only, EUR 10 ordinary integration."""
    first, middle, last = (date(2026, 3, day) for day in (1, 2, 3))
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
    )
    assert holiday_top_up(
        Decimal(1),
        frozenset({first, middle, last}),
        first,
        last,
        pay,
        Decimal(70),
        Decimal(20 if covered else 0),
        covered,
        middle,
    ) == Decimal(hours_pay)


def _october(ccnl_id: str) -> InsuredPay:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    maternity = rules.insured_absence.maternity
    assert maternity is not None
    first, last = date(2026, 10, 1), date(2026, 10, 31)
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
    )
    return maternity_pay(
        first,
        last,
        first,
        pay,
        load_insured_absence_rates().maternity,
        maternity,
        Decimal(100),
        load_national_holidays().between(first, last),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "extra"),
    [
        ("studi-professionali-confprofessioni", "248.28"),
        ("ced-assoced", "35.38"),
        ("istituzioni-servizi-socio-assistenziali-anaste", "520.00"),
    ],
)
def test_a_sunday_holiday_is_topped_up_only_where_the_clause_says_so(
    ccnl_id: str, extra: str
) -> None:
    """4 October 2026, a holiday by law, falls on a Sunday.

    Studi art. 110 c. 8 tops up "le festività", Sundays too: one daily quota
    3000/26 = 115.38, less the INPS 80 and the 7.10 of the 220 of art. 113
    = 28.28, 248.28 in all.  CED art. 157 covers "le festività" of the leave as
    well: 115.38 - 80 = 35.38.  A clause without Sundays: nothing
    beside the 520 of the month.
    """
    assert _october(ccnl_id).integration == Decimal(extra)


@pytest.mark.parametrize(
    ("day", "rest", "quota"),
    [
        (date(2026, 4, 6), 6, "115.38"),
        (date(2026, 4, 6), 0, "115.38"),
        (date(2026, 4, 5), 0, "115.38"),
        (date(2026, 5, 2), 6, "0.00"),
        (date(2026, 5, 2), 5, "115.38"),
    ],
    ids=["easter-monday", "rest-on-it", "sunday", "free-saturday", "rest-saturday"],
)
def test_the_quota_of_a_holiday_on_the_day_of_rest(
    day: date, rest: int, quota: str
) -> None:
    """3000 / 26 on a day without a quota of its own; by 22 on Saturday none."""
    saturday = day.weekday() == 5
    method = DailyDivisorMethod.BY_22 if saturday else DailyDivisorMethod.BY_26
    school = load_ccnl("istruzione-ricerca-aran")
    allowance = next(a for level in school.levels for a in level.fixed_allowances)
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(140), ((allowance, Decimal(260)),)),
        DailyQuota(method, Decimal(26), rest_day=rest),
        0,
        Decimal(0),
    )
    assert money(holiday_quota(pay, day)) == Decimal(quota)
