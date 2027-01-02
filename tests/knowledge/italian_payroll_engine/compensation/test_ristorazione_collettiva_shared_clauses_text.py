"""Ristorazione collettiva: the general clauses on Sunday, extras and meals.

CCNL of 8 February 2018, on the page images:

- art. 130 (PDF p. 101): the workers who rest on another day have "una
  indennità in cifra fissa pari al dieci per cento della quota oraria della paga
  base e della contingenza per ciascuna ora di lavoro ordinario effettivamente
  prestato di domenica";
- art. 164 c. 3 (p. 119), table of the accordo integrativo of 26 June 2024
  (p. 7): the extra staff by the hour, all-inclusive, at least four hours a
  service.  The table has no apart one for the companies of art. 1 par. II, so
  its June tranches are theirs too (declared reading);
- art. 151 (p. 114): "I pubblici esercizi e le aziende della ristorazione in
  generale provvederanno alla somministrazione di pasti giornalieri", at the
  price of allegato C (p. 201): 0.85 and four rises of 0.20, 1.65 from 2021.

Level 4, August 2026: ten hours, 1,652.69 / 172 x 10% x 10 = 9.61.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import BoardTakenEvent, HolidayWorkEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Weekday,
)
from italian_payroll_engine.working_time.inputs import HolidayWorkKind
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, amount, run
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")


def test_an_ordinary_sunday_hour_takes_ten_percent() -> None:
    """Ten hours on Sunday 2 August 2026, the rest on Wednesday: 9.61."""
    sunday = HolidayWorkEvent(
        event_date=date(2026, 8, 2), hours=Decimal(10), kind=HolidayWorkKind.SUNDAY
    )
    result = run(8, ccnl=CATERING, events=(sunday,), weekly_rest_day=Weekday.WEDNESDAY)
    assert amount(result, "_evt0") == Decimal("9.61")


@pytest.mark.parametrize(
    ("day", "rates"),
    [
        (date(2024, 6, 1), "15.60 14.84 14.21 14.04 13.13"),
        (date(2026, 5, 31), "16.17 15.39 14.74 14.55 13.62"),
        (date(2026, 6, 1), "16.74 15.93 15.26 15.07 14.10"),
        (date(2027, 6, 1), "17.17 16.34 15.65 15.45 14.46"),
        (date(2027, 12, 1), "17.75 16.89 16.17 15.97 14.94"),
    ],
    ids=["june-2024", "june-2025", "june-2026", "june-2027", "december-2027"],
)
def test_the_hourly_rates_of_the_extra_staff(day: date, rates: str) -> None:
    """The printed table of p. 7, levels 4, 5, 6s, 6 and 7."""
    hourly = load_ccnl(CATERING).parameters.hourly_pay
    assert hourly is not None
    assert hourly.subsector_rise is None
    assert {(r.role, r.level): r.rate.value_at(day) for r in hourly.rates} == {
        ("extra", level): Decimal(rate)
        for level, rate in zip(("4", "5", "6s", "6", "7"), rates.split(), strict=True)
    }


def test_an_extra_is_paid_by_the_service() -> None:
    """June 2026, level 4: services of 2 and 5 hours, (4 + 5) x 16.74 = 150.66."""
    services = (Decimal(2), Decimal(5))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=CATERING,
                level_code="4",
                contract_type=FixedTerm(renewals=0),
                employment_period=EmploymentPeriod(date(2026, 6, 1)),
                seniority=new_hire(2026),
                pension_fund=NoPensionFund(),
                roles=frozenset({"extra"}),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(7), services=services)
            ),
        )
    )
    assert result.period_gross == Decimal("150.66")
    assert result.leave_balances == ()


def test_the_meals_taken_come_off_the_net() -> None:
    """Two meals on each of 22 days: 44 x 1.65 = 72.60; the gross is the same."""
    plain = run(8, ccnl=CATERING)
    fed = run(8, ccnl=CATERING, events=(BoardTakenEvent(date(2026, 8, 10), meals=44),))
    assert plain.period_net - fed.period_net == Decimal("72.60")
    assert plain.period_gross == fed.period_gross


def test_the_price_of_a_meal_follows_allegato_c() -> None:
    """0.85 plus 0.20 on each 1 January from 2018 to 2021."""
    work = load_ccnl(CATERING).work_rules
    assert work is not None
    assert work.board_prices is not None
    meal = work.board_prices.meal
    assert meal is not None
    assert [meal.value_at(date(year, 1, 1)) for year in range(2018, 2022)] == [
        Decimal(price) for price in ("1.05", "1.25", "1.45", "1.65")
    ]


def test_the_fourth_of_november_on_the_rest_day() -> None:
    """Art. 133 c. 4: one day of pay, no premium, on the weekly rest.

    Wednesday 4 November 2026, level 4: 1,692.69 / 26 = 65.10.
    """
    result = run(11, ccnl=CATERING, weekly_rest_day=Weekday.WEDNESDAY)
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday_")
    ] == [Decimal("65.10")]
