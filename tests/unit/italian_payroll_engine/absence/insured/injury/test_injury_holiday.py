"""The holiday target on a work injury nets amounts already paid that day.

The pay has no extra month, so the INAIL daily pay is 3,000 / 200 x 40 / 6 = 100;
the twelfths of the extra months are in ``inail/earnings/test_rules.py``.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.integration.rules import (
    part_integration,
)
from italian_payroll_engine.absence.insured.injury.services import injury_pay
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.rules import InsuredPay, MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.sickness.holiday.rules import covered_target_holidays
from italian_payroll_engine.sickness.term.rules import DailyQuota

_PAY = MonthPay(
    chain=MonthlyPayChain(base=Decimal(3000), seniority=Decimal(0), allowances=()),
    quota=DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
    extra_months=0,
    employee_rate=Decimal("0.0919"),
)


def _paid(
    name: str,
    first: date,
    last: date,
    injury_on: date,
    employer: EmployerProfile | None = None,
) -> InsuredPay:
    contract = load_ccnl(name)
    assert contract.work_rules is not None
    assert contract.work_rules.insured_absence is not None
    insured = contract.work_rules.insured_absence
    legacy = employer is not None and employer.legacy_section_applicable
    rules = (insured.legacy_section_injury if legacy else None) or insured.injury
    assert rules is not None
    rules = rules.for_worker(apprentice=False)
    holidays = covered_target_holidays(
        rules.holiday, load_national_holidays(), first.year, employer
    )
    return injury_pay(
        first,
        last,
        injury_on,
        _PAY,
        Decimal(200),
        Decimal(40),
        load_insured_absence_rates().injury,
        rules,
        holidays,
    )


def test_patron_day_in_work_injury_needs_a_stated_employer_day() -> None:
    """March 19: INAIL pays 60 of daily 100, the net top-up 100 - 60 / 0.9081.

    That is 33.93; the stated patron brings the day to the gross 100, 40.
    """
    first = last = date(2026, 3, 19)
    injury_on = date(2026, 3, 15)
    name = "metalmeccanico-federmeccanica"
    absent = _paid(name, first, last, injury_on)
    stated = _paid(
        name,
        first,
        last,
        injury_on,
        EmployerProfile(headcount=Headcount(50), patron_saint_day="03-19"),
    )
    assert (absent.indemnity, absent.integration) == (Decimal(60), Decimal("33.93"))
    assert (stated.indemnity, stated.integration) == (Decimal(60), Decimal(40))


@pytest.mark.parametrize(
    "name",
    ["esercizi-cinematografici-anec"],
)
def test_holiday_only_clause_nets_waiting_pay_and_inail(name: str) -> None:
    """Jan 1 waiting pays 60; Jan 6 INAIL pays 60.

    Injured Dec 29: Jan 1 adds 40; Jan 6 INAIL pays
    60% of (3000/200*40/6) = 60, extra 40. Total extra 80.00, on top
    of the INAIL share of Jan 2-7 (6*60=360) and waiting pay of 60.
    """
    paid = _paid(name, date(2026, 1, 1), date(2026, 1, 7), date(2025, 12, 29))
    assert (paid.carenza, paid.indemnity, paid.integration) == (
        Decimal("60.00"),
        Decimal("360.00"),
        Decimal("80.00"),
    )


@pytest.mark.census("studi-professionali-confprofessioni")
def test_studi_ordinary_integration_is_netted_on_each_holiday() -> None:
    """The employer integration is 155.00 after holiday extras.

    Jan 6: INAIL 60 plus CCNL 75% target minus 60 = 15, so
    the holiday adds 25; Jan 1 waiting pay 60 adds 40: extra 65.
    The six indemnified days cost 600, ordinary target 450 minus 360
    INAIL = 90; total employer integration 155.00.
    """
    paid = _paid(
        "studi-professionali-confprofessioni",
        date(2026, 1, 1),
        date(2026, 1, 7),
        date(2025, 12, 29),
    )
    assert (paid.indemnity, paid.integration) == (Decimal(360), Decimal(155))


def test_metal_only_letter_b_and_reduced_days() -> None:
    """Only letter b qualifies and the days INAIL pays get an extra.

    Jan 1 waiting pay already reaches 100 so adds zero; Jan 2-7 the net
    top-up is 600 - 360 / 0.9081 = 203.57 and Jan 6 (letter b) reaches the
    gross 100, 60 / 0.9081 - 60 = 6.07 more. April 25 (letter a) never
    qualifies.
    """
    paid = _paid(
        "metalmeccanico-federmeccanica",
        date(2026, 1, 1),
        date(2026, 1, 7),
        date(2025, 12, 29),
    )
    assert paid.integration == Decimal("209.64")
    rules = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    target = rules.insured_absence.injury
    assert target is not None
    days = covered_target_holidays(target.holiday, load_national_holidays(), 2026)
    assert date(2026, 1, 6) in days
    assert date(2026, 4, 25) not in days


@pytest.mark.census("commercio-confcommercio")
def test_confcommercio_march_injury_patron_requires_employer_date() -> None:
    """March 19: INAIL pays 60 of daily 100, ordinary CCNL pays 23.93.

    With the stated patron day art. 191 raises total to gross 100,
    adding 16.07 to employer integration; without it total is 83.93.
    """
    first, last = date(2026, 3, 19), date(2026, 3, 19)
    injury_on = date(2026, 3, 15)
    absent = _paid("commercio-confcommercio", first, last, injury_on)
    stated = _paid(
        "commercio-confcommercio",
        first,
        last,
        injury_on,
        EmployerProfile(headcount=Headcount(50), patron_saint_day="03-19"),
    )
    assert (absent.indemnity, absent.integration) == (Decimal(60), Decimal("23.93"))
    assert (stated.indemnity, stated.integration) == (Decimal(60), Decimal(40))


def test_confapi_january_injury_month_tops_up_epiphany() -> None:
    """Jan 1-7: Jan 1 waiting pays 100 (art. 54) and INAIL 6*60=360.

    Daily global pay is 3000/30=100.  Epiphany is topped up to the gross 100
    (art. 32), 40, and the other five days to the net, as Jan 7 alone.
    """
    injured, last = date(2025, 12, 29), date(2026, 1, 7)
    paid = _paid("metalmeccanico-confapi", date(2026, 1, 1), last, injured)
    plain = _paid("metalmeccanico-confapi", last, last, injured).integration

    assert (paid.carenza, paid.indemnity) == (Decimal(100), Decimal(360))
    assert 0 < plain < 40
    assert abs(paid.integration - 5 * plain - 40) < Decimal("0.05")


def test_confapi_stated_patron_injury_top_up() -> None:
    """March 19, 2026: 60 INAIL + 40 employer = 100, the gross of the day.

    Without a stated patron day the same day is topped up to the net alone.
    """
    day = date(2026, 3, 19)
    absent = _paid("metalmeccanico-confapi", day, day, date(2026, 3, 15))
    stated = _paid(
        "metalmeccanico-confapi",
        day,
        day,
        date(2026, 3, 15),
        EmployerProfile(headcount=Headcount(50), patron_saint_day="03-19"),
    )
    assert absent.indemnity == stated.indemnity == Decimal(60)
    assert 0 < absent.integration < stated.integration == Decimal(40)


def test_confapi_april_injury_month_excludes_liberation_day() -> None:
    """Apr 24-26, 2028: INAIL pays 3*60=180 of 3*100 daily pay.

    April 25 (letter a) is not a covered holiday: the three days are topped
    up to the net alike, and none to the gross.
    """
    first, last, injured = date(2028, 4, 24), date(2028, 4, 26), date(2028, 4, 20)
    paid = _paid("metalmeccanico-confapi", first, last, injured)
    plain = _paid("metalmeccanico-confapi", last, last, injured).integration

    assert (paid.carenza, paid.indemnity) == (Decimal(0), Decimal(180))
    assert abs(paid.integration - 3 * plain) < Decimal("0.05")
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    days = covered_target_holidays(injury.holiday, load_national_holidays(), 2028)
    assert date(2028, 4, 25) not in days
    assert date(2028, 1, 6) in days
    assert date(2028, 10, 4) in days  # letter b) point 6 from the 2026 renewal


@pytest.mark.parametrize(
    "name", ["logistica-trasporto-confetra", "logistica-trasporto-confetra-viaggiante"]
)
def test_confetra_legacy_injury_holiday_reaches_daily_pay(name: str) -> None:
    """Jan 6, 2026: INAIL 60; the CCNL tops it up to the daily 100.

    Section one, art. 63 B 5 bis with A 12, for staff and travelling staff
    alike: 100% of the gross daily pay in the first three months, 40 on top
    of INAIL, the holiday adding nothing.  Section two (art. 77) tops the
    travelling staff up to the net pay, 33.93, and the covered holiday adds
    only 6.07, reaching 100, not 133.93.
    """
    day = date(2026, 1, 6)
    ineligible = _paid(
        name,
        day,
        day,
        date(2026, 1, 2),
        EmployerProfile(headcount=Headcount(50), legacy_section_applicable=False),
    )
    eligible = _paid(
        name,
        day,
        day,
        date(2026, 1, 2),
        EmployerProfile(headcount=Headcount(50), legacy_section_applicable=True),
    )
    assert (ineligible.indemnity, ineligible.integration) == (Decimal(60), Decimal(40))
    assert (eligible.indemnity, eligible.integration) == (Decimal(60), Decimal(40))


@pytest.mark.census("commercio-confcommercio")
def test_confcommercio_injury_holiday_reaches_gross_quota() -> None:
    """Jan 6: 100 gross = 60 INAIL + 40 employer; 4 October covered by law."""
    paid = _paid(
        "commercio-confcommercio",
        date(2026, 1, 6),
        date(2026, 1, 6),
        date(2026, 1, 2),
    )
    assert (paid.indemnity, paid.integration) == (Decimal(60), Decimal(40))
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    assert date(2027, 10, 4) in covered_target_holidays(
        injury.holiday, load_national_holidays(), 2027
    )


def test_banded_integration_is_netted_on_the_holiday() -> None:
    """Jan 6 INAIL pays 60; the band pays 30 to reach 90% of 100.

    The holiday adds only 10, so total employer integration is 40.
    """
    contract = load_ccnl("studi-professionali-confprofessioni")
    assert contract.work_rules is not None
    assert contract.work_rules.insured_absence is not None
    clause = contract.work_rules.insured_absence.injury
    assert clause is not None
    rules = clause.model_copy(
        update={
            "integration_rate": None,
            "integration_bands": (
                InjuryIntegrationBand(day_from=4, rate=Decimal("0.9")),
            ),
        }
    )
    paid = injury_pay(
        date(2026, 1, 6),
        date(2026, 1, 6),
        date(2026, 1, 2),
        _PAY,
        Decimal(200),
        Decimal(40),
        load_insured_absence_rates().injury,
        rules,
        frozenset({date(2026, 1, 6)}),
    )
    assert paid.integration == Decimal(40)


def test_sunday_and_excluded_code_are_not_topped_up() -> None:
    """No extra is due on Sundays or excluded holiday codes.

    Nov 1, 2026 is Sunday under CED; 2 June, letter a) of art. 9, is left out
    of the Federmeccanica clause: neither increases the ordinary integration
    due on those days.
    """
    for slug, first, last, injury_on in [
        ("ced-assoced", date(2026, 11, 1), date(2026, 11, 2), date(2026, 10, 28)),
        (
            "metalmeccanico-federmeccanica",
            date(2026, 6, 2),
            date(2026, 6, 3),
            date(2026, 5, 28),
        ),
    ]:
        paid = _paid(slug, first, last, injury_on)
        rules = load_ccnl(slug).work_rules
        assert rules is not None
        assert rules.insured_absence is not None
        injury = rules.insured_absence.injury
        assert injury is not None
        without_holiday = injury.for_worker(apprentice=False).model_copy(
            update={"holiday": None}
        )
        baseline = injury_pay(
            first,
            last,
            injury_on,
            _PAY,
            Decimal(200),
            Decimal(40),
            load_insured_absence_rates().injury,
            without_holiday,
        )
        assert paid.integration == baseline.integration


def test_no_clause_keeps_statutory_injury_unchanged() -> None:
    """Without a holiday clause there is no extra.

    On Jan 6 INAIL pays 60 of the daily 100; without a clause,
    the employer pays zero additional integration.
    """
    paid = injury_pay(
        date(2026, 1, 6),
        date(2026, 1, 6),
        date(2026, 1, 2),
        _PAY,
        Decimal(200),
        Decimal(40),
        load_insured_absence_rates().injury,
        None,
        frozenset({date(2026, 1, 6)}),
    )
    assert (paid.indemnity, paid.integration) == (Decimal(60), Decimal(0))


@pytest.mark.parametrize(
    ("name", "target", "integration"),
    [
        ("ced-assoced", Decimal(1), Decimal("822.13")),
        ("terziario-confesercenti", Decimal("0.90"), Decimal("672.13")),
        ("impianti-sportivi-sport", Decimal("0.90"), Decimal("672.13")),
    ],
)
def test_ordinary_injury_month_crosses_waiting_and_integration_bands(
    name: str, target: Decimal, integration: Decimal
) -> None:
    """January injury: 2-4 waiting = 3*60 = 180; INAIL 5-31 = 27*60 = 1620.

    With the BY_30 pay quota (January 31 is excluded), the employer target
    is 26*100=2600 for CED (art. 147 read as 100%), or 16*90+10*100=2440
    for the other contracts. The net-basis INAIL
    offset is 1620 / .9081 = 1783.94; the January 6 holiday adds
    100-(60+100-60/.9081)=6.07 for CED, or
    100-(60+90-60/.9081)=16.07 otherwise. January 1 is paid in full.
    Before ordinary integration, the paid replacement was 180+1620+40
    (the holiday only); after it is 180+1620+integration.
    """
    clause = load_ccnl(name).work_rules
    assert clause is not None
    assert clause.insured_absence is not None
    injury = clause.insured_absence.injury
    assert injury is not None
    assert injury.integration_bands[0].day_from == 4
    assert injury.integration_bands[0].rate == target
    if name != "ced-assoced":
        assert [(b.day_from, b.rate) for b in injury.integration_bands[:2]] == [
            (4, Decimal("0.90")),
            (20, Decimal(1)),
        ]
    paid = _paid(name, date(2026, 1, 1), date(2026, 1, 31), date(2026, 1, 1))
    assert (paid.deduction, paid.carenza, paid.indemnity, paid.integration) == (
        Decimal("2900.00"),
        Decimal("180.00"),
        Decimal("1620.00"),
        integration,
    )
    assert paid.carenza_units == 3


def test_the_agreed_share_enters_the_owed_pay_alone() -> None:
    """3,000 and 300 a month over 30: a day is 100 deducted and 110 owed."""
    pay = replace(_PAY, agreed_share=Decimal(300))
    first, last = date(2026, 3, 9), date(2026, 3, 10)

    assert pay.deducted(first, last) == (Decimal(2), Decimal("200.00"))
    assert pay.owed(first, last) == Decimal(220)
    assert pay.owed(last, first) == Decimal(0)
    assert _PAY.owed(first, last) == Decimal(200)
    assert pay.monthly == Decimal(3000)


@pytest.mark.parametrize("bands", [False, True], ids=["rate", "bands"])
def test_the_agreed_share_of_an_injury(*, bands: bool) -> None:
    """9 March, 10 to 16: 3 waiting days in full, 4 days topped up in full.

    The day owed is 110: 330.00 of waiting pay; 440 less the INAIL 60% of 100
    for 4 days, 240: 200.00.  The deduction stays 7 x 100.
    """
    contract = load_ccnl("metalmeccanico-federmeccanica")
    assert contract.work_rules is not None
    assert contract.work_rules.insured_absence is not None
    rules = contract.work_rules.insured_absence.injury
    assert rules is not None
    band = InjuryIntegrationBand(day_from=4, rate=Decimal(1))
    rules = rules.for_worker(apprentice=False).model_copy(
        update={
            "carenza_rate": Decimal(1),
            "integration_rate": None if bands else Decimal(1),
            "integration_bands": (band,) if bands else (),
            "net_basis": False,
            "holiday": None,
        }
    )
    paid = injury_pay(
        date(2026, 3, 9),
        date(2026, 3, 16),
        date(2026, 3, 9),
        replace(_PAY, agreed_share=Decimal(300)),
        Decimal(200),
        Decimal(40),
        load_insured_absence_rates().injury,
        rules,
    )

    assert (paid.deduction, paid.indemnity) == (Decimal(700), Decimal(240))
    assert (paid.carenza, paid.integration) == (Decimal(330), Decimal(200))


def test_federmeccanica_covers_the_fourth_of_october() -> None:
    """Monday 4 October 2027, item 6 of letter b) (PDF p. 123).

    INAIL pays 60 of the daily 100 and the employer 40: the net top-up 33.93
    and 6.07 of the holiday.
    """
    day = date(2027, 10, 4)
    paid = _paid("metalmeccanico-federmeccanica", day, day, date(2027, 9, 28))

    assert (paid.indemnity, paid.integration) == (Decimal(60), Decimal(40))


def _whole_day_rules(*, net_basis: bool = False, bands: bool = False) -> InjuryRules:
    contract = load_ccnl("pubblici-esercizi-fipe-angem")
    assert contract.work_rules is not None
    assert contract.work_rules.insured_absence is not None
    rules = contract.work_rules.insured_absence.injury
    assert rules is not None
    band = InjuryIntegrationBand(day_from=4, rate=Decimal(1))
    end = InjuryIntegrationBand(day_from=7, rate=Decimal(0))
    return rules.for_worker(apprentice=False).model_copy(
        update={
            "net_basis": net_basis,
            "integration_rate": None if bands else Decimal(1),
            "integration_bands": (band, end) if bands else (),
        }
    )


@pytest.mark.parametrize(
    ("first", "last", "injury_on", "rules", "holidays", "integration"),
    [
        # Sunday 6 to Tuesday 8 December 2026, holiday the 8th: 7 December is
        # 100 against 120 of INAIL, nothing; the 8th is 100 - 60 = 40.
        ((12, 6), (12, 8), (12, 2), {}, {(12, 8)}, "40.00"),
        # The same days with no holiday: 200 - 180.
        ((12, 6), (12, 8), (12, 2), {}, set(), "20.00"),
        # No Sunday: 3 x (100 - 60), the holiday apart or not.
        ((12, 7), (12, 9), (12, 3), {}, {(12, 8)}, "120.00"),
        ((12, 7), (12, 9), (12, 3), {}, set(), "120.00"),
        # The holiday first: Saturday 5 is 40, 7 December against two shares 0.
        ((12, 5), (12, 7), (12, 1), {}, {(12, 5)}, "40.00"),
        # Two holidays, the two days after the Sunday, 40 each.
        ((12, 6), (12, 8), (12, 2), {}, {(12, 7), (12, 8)}, "80.00"),
        # A holiday outside the span is not counted.
        ((12, 6), (12, 7), (12, 2), {}, {(12, 5), (12, 8)}, "0.00"),
        # Net pay: 60 / 0.9081 = 66.07, 33.93 net and 6.07 of the gross day.
        ((12, 6), (12, 8), (12, 2), {"net_basis": True}, {(12, 8)}, "40.00"),
        # The top-up ends on the 6th day: the 8th is the holiday clause alone.
        ((12, 6), (12, 8), (12, 2), {"bands": True}, {(12, 8)}, "40.00"),
    ],
    ids=[
        "sunday",
        "no-holiday",
        "weekdays",
        "weekdays-no-holiday",
        "first",
        "two",
        "outside",
        "net",
        "ended",
    ],
)
def test_the_inail_pay_of_a_sunday_is_not_set_against_a_holiday(
    first: tuple[int, int],
    last: tuple[int, int],
    injury_on: tuple[int, int],
    rules: dict[str, bool],
    holidays: set[tuple[int, int]],
    integration: str,
) -> None:
    """2,600 a month over 26, Monday to Saturday: 100 a day.

    INAIL pays 2,600 / 26 x 6 / 6 x 60% = 60 on every calendar day.
    """
    pay = replace(
        _PAY,
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
    )
    rates = load_insured_absence_rates().injury
    paid = injury_pay(
        date(2026, *first),
        date(2026, *last),
        date(2026, *injury_on),
        pay,
        Decimal(26),
        Decimal(rates.weekly_days),
        rates,
        _whole_day_rules(**rules),
        frozenset(date(2026, *d) for d in holidays),
    )
    assert paid.integration == Decimal(integration)


@pytest.mark.parametrize(
    ("last", "holidays", "days"),
    [
        # 7 December is below the 120 of INAIL: the holiday alone.
        (8, {8}, {8}),
        # The 7th to the 9th less the holiday: 200 against 180.
        (9, {8}, {6, 7, 8, 9}),
        (8, set(), {6, 7, 8}),
        (7, set(), set()),
    ],
    ids=["holiday-alone", "both", "no-holiday", "none"],
)
def test_the_days_topped_up_hold_a_holiday_only_when_it_is(
    last: int, holidays: set[int], days: set[int]
) -> None:
    """The INAIL ratei of the other days are not the employer's to withhold."""
    share = Decimal(60)
    pay = replace(
        _PAY,
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
    )
    span = date(2026, 12, 6), date(2026, 12, last)
    _, reached = part_integration(
        _whole_day_rules(),
        pay,
        date(2026, 12, 2),
        span,
        pay.owed(*span),
        {date(2026, 12, d): share for d in range(6, last + 1)},
        frozenset(date(2026, 12, d) for d in holidays),
    )
    assert reached == {date(2026, 12, d) for d in days}


def test_a_daily_reference_wage_is_the_comparator_of_each_paid_day() -> None:
    """100 a day from the 4th of the injury: 40 over the 60 of INAIL, not over 120."""
    rules = _whole_day_rules(bands=True).model_copy(
        update={"reference_daily_wage": Decimal(100)}
    )
    sixth, seventh = date(2026, 12, 6), date(2026, 12, 7)
    shares = {sixth: Decimal(60), seventh: Decimal(120)}

    found = part_integration(
        rules,
        _PAY,
        date(2026, 12, 2),
        (sixth, seventh),
        Decimal(0),
        shares,
        frozenset(),
    )

    assert found == (Decimal("40.00"), frozenset({sixth}))
