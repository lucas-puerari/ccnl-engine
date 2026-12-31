"""National holidays inside a compulsory maternity leave."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.maternity.holiday.rules import holiday_quota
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


def _pay(ccnl_id: str, year: int = 2026) -> InsuredPay:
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


@pytest.mark.census("studi-professionali-confprofessioni")
@pytest.mark.parametrize(
    ("daily", "indemnity", "top_up"), [(100, 200, "15.38"), (120, 240, "0")]
)
def test_studi_paternity_holiday_offsets_the_full_inps_share(
    daily: int, indemnity: int, top_up: str
) -> None:
    """1 May: €115.38 minus €100 gives €15.38; €120 leaves no top-up."""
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
    result = paternity_pay(
        (may_day, monday),
        pay,
        load_insured_absence_rates().paternity,
        Decimal(daily),
        maternity.paternity_holiday,
        load_national_holidays().between(may_day, monday),
    )
    assert result.indemnity == Decimal(indemnity)
    assert result.integration == Decimal(top_up)


def test_no_paternity_top_up_outside_the_leave_days() -> None:
    """1 May not taken as leave: 100 INPS on 4 May, no holiday increment."""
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
    result = paternity_pay(
        (date(2026, 5, 4),),
        pay,
        load_insured_absence_rates().paternity,
        Decimal(100),
        maternity.paternity_holiday,
        load_national_holidays().between(date(2026, 5, 1), date(2026, 5, 4)),
    )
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
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(method, Decimal(26), rest_day=rest),
        0,
        Decimal(0),
    )
    assert money(holiday_quota(pay, day)) == Decimal(quota)
