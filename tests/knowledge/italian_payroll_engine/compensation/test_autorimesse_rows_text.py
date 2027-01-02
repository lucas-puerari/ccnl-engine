"""Autorimesse e autonoleggio: divisors, quadri, ticket, notice and travel.

Text of 2022-2024, retained or renewed in 2025:

- art. 40: the hour is the monthly pay over 191 (night custodians), 182
  (drivers) or 173.  Level B2, November 2026: 1,770.48 + 522.46 + 10.33 +
  3.52 = 2,306.79; ten hours of weekday overtime at 125% are 158.43 on 182
  and 150.97 on 191;
- art. 15: 67.00 a month to a quadro Q1 and 51.00 to a Q2, for the 13th and
  14th too; Q1, Q2 and A1 share the minimo;
- art. 45 (art. 44 of 2025): the ticket is 8.00 a day worked, 10.00 "dal
  01/04/2027";
- art. 53: two months of notice for B2, B3 and C1, paid if not worked with
  the extra months (art. 2121 c.c.), from the day of the communication.
  C1 dismissed on 31 March 2026: 1,593.48 + 520.75 + 10.33 + 27.45 =
  2,152.01, x 14/12 a month; two months run from 31 March to 30 May, 61
  days with the one served, so 2 months x 60/61 = 4,939.04;
- art. 22 lett. a, NCC drivers: 55.00 a night and 30.00 a meal in Italy,
  75.00 and 35.00 abroad; with board and lodging in kind, 5.50 / 6.50 / 8.50
  for 8-12, 12-18 and 18-24 hours away (7.00 / 8.50 / 11.00 abroad).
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
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    OvertimeEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("autorimesse-ic35")

_CCNL = "autorimesse-ic35"


@pytest.mark.parametrize(
    ("week", "due"), [(42, "158.43"), (44, "150.97")], ids=["drivers", "custodians"]
)
def test_the_hour_of_a_longer_week(week: int, due: str) -> None:
    """Art. 40: the divisor follows the week of the role."""
    hours = WeeklyHours(Decimal(week))
    result = run(
        "regular",
        11,
        ccnl=_CCNL,
        events=(OvertimeEvent(date(2026, 11, 9), Decimal(10)),),
        employment={
            "level_code": "B2",
            "weekly_hours": hours,
            "full_time_weekly_hours": hours,
        },
    )
    assert amount(result, "_evt0") == Decimal(due)


@pytest.mark.parametrize(("level", "due"), [("Q1", "67.00"), ("Q2", "51.00")])
@pytest.mark.parametrize(
    ("kind", "month"), [("regular", 3), ("fourteenth", 6), ("thirteenth", 12)]
)
def test_the_function_allowance_of_a_quadro(
    kind: str, month: int, level: str, due: str
) -> None:
    """Art. 15: a quadro earns the allowance more than an A1, extra months too."""
    quadro, clerk = (
        run(kind, month, ccnl=_CCNL, employment={"level_code": code}).period_gross
        for code in (level, "A1")
    )
    assert quadro - clerk == Decimal(due)


@pytest.mark.parametrize(
    ("year", "month", "due"),
    [(2026, 3, "40.00"), (2027, 3, "40.00"), (2027, 4, "50.00")],
    ids=["2026", "march_2027", "april_2027"],
)
def test_five_meal_tickets(year: int, month: int, due: str) -> None:
    """Art. 45 (44 of 2025): 8.00 a day worked, 10.00 from April 2027."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="C1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                seniority=SeniorityFact.since(
                    date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(meal_benefit_days=5),
        )
    )
    assert sum(
        (i.amount for i in result.pay_items if i.kind == "welfare_item"), Decimal(0)
    ) == Decimal(due)


def test_the_two_months_of_notice_of_level_c1() -> None:
    """Art. 53: dismissed on 31 March 2026, the notice not worked."""
    result = run(
        "regular",
        3,
        ccnl=_CCNL,
        ended=date(2026, 3, 31),
        employment={"level_code": "C1"},
        events=(NoticeIndemnityEvent(date(2026, 3, 31)),),
    )
    assert [
        i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
    ] == [Decimal("4939.04")]


@pytest.mark.parametrize(
    ("abroad", "hours", "in_kind", "due"),
    [
        (False, "20", False, "115.00"),
        (True, "20", False, "145.00"),
        (False, "10", True, "5.50"),
        (False, "15", True, "6.50"),
        (False, "20", True, "8.50"),
        (True, "10", True, "7.00"),
        (True, "15", True, "8.50"),
        (True, "20", True, "11.00"),
    ],
    ids=[
        "italy",
        "abroad",
        "kind_italy_10h",
        "kind_italy_15h",
        "kind_italy_20h",
        "kind_abroad_10h",
        "kind_abroad_15h",
        "kind_abroad_20h",
    ],
)
def test_one_day_of_travel_of_a_driver(
    abroad: bool, hours: str, in_kind: bool, due: str
) -> None:
    """Art. 22: two meals and the night, or the band of the hours in kind."""
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        tfr_base="none",
        hours_away=Decimal(hours),
        meals=2,
        overnight=True,
        board_in_kind=in_kind,
        abroad=abroad,
    )
    employment = {"level_code": "B1", "roles": frozenset({"personale_viaggiante"})}
    plain, away = (
        run("regular", 3, ccnl=_CCNL, employment=employment, events=events)
        for events in ((), (event,))
    )
    assert away.period_gross - plain.period_gross == Decimal(due)
