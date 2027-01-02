"""Esercizi cinematografici arts. 48, 60, 61 and 64.

CCNL 2023-2026.  Art. 60 (PDF p. 46): night "fino ad 8 ore giornaliere 20%",
beyond 40%; rest day 80% and 100%; a festività of art. 61 55% and 65%.  Art.
61 (p. 47) lists "il giorno di Pasqua" and tops a sick worker up to the whole
daily pay on a festività.  Art. 64 (p. 50): the whole pay for 180 days, half
from day 181 to 360; hospital stays "non saranno conteggiate".  Art. 48
(p. 42): operai, level 1 and level A, "15 giorni calendario".

Level 4: 1,590.07 a month, 9.1912 an hour (/173), 61.1565 a day (/26), no
seniority step yet.  INPS pays no more than 180 days in a year, so from July
2026 an illness begun on 1 January is on the employer alone.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("esercizi-cinematografici-anec")


def _run(
    *events: WorkEvent,
    year: int = 2026,
    month: int = 3,
    hired: date = date(2025, 1, 1),
) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="esercizi-cinematografici-anec",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
        )
    )


def _event_pay(result: PeriodResult) -> Decimal:
    return sum((i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("service", "pay"), [(None, "7.35"), ("beyond_8", "14.71")], ids=["to-8", "beyond"]
)
def test_the_night_premium_by_the_eighth_hour(service: str | None, pay: str) -> None:
    """Four night hours within the ordinary time: 20% or 40% of 36.76."""
    event = NightShiftEvent(date(2026, 3, 10), hours=Decimal(4), service=service)

    assert _event_pay(_run(event)) == Decimal(pay)


@pytest.mark.parametrize(
    ("day", "kind", "service", "pay"),
    [
        (date(2026, 3, 8), HolidayWorkKind.REST_DAY, None, "66.17"),
        (date(2026, 3, 8), HolidayWorkKind.REST_DAY, "beyond_8", "73.52"),
        (date(2026, 4, 6), HolidayWorkKind.HOLIDAY, None, "56.98"),
        (date(2026, 4, 6), HolidayWorkKind.HOLIDAY, "beyond_8", "60.66"),
    ],
    ids=["rest-day", "rest-day-beyond", "holiday", "holiday-beyond"],
)
def test_the_festive_hours_by_the_eighth(
    day: date, kind: HolidayWorkKind, service: str | None, pay: str
) -> None:
    """Two lines: 36.76 for the hours, then 29.41, 36.76, 20.22 or 23.90."""
    event = HolidayWorkEvent(day, hours=Decimal(4), kind=kind, service=service)

    assert _event_pay(_run(event, month=day.month)) == Decimal(pay)


def test_easter_sunday_is_one_more_day() -> None:
    """28 March 2027: 1,590.07 / 26 = 61.16."""
    result = _run(year=2027, hired=date(2026, 6, 1))
    paid = [i.amount for i in result.pay_items if "sunday_holiday" in i.item_id]

    assert paid == [Decimal("61.16")]


@pytest.mark.parametrize(
    ("month", "hospital_until", "top_up"),
    [
        (9, None, "795.04"),
        (9, date(2026, 3, 19), "1192.56"),
        (12, None, "886.78"),
    ],
    ids=["past-day-180", "hospital-days-left-out", "three-festivita"],
)
def test_the_top_up_of_a_long_illness(
    month: int, hospital_until: date | None, top_up: str
) -> None:
    """Half of 1,590.07 past day 180; whole before it and on a festività.

    78 days in hospital make 16 September day 181: 13 days at 61.1565 and 13
    at half (795.04 + 397.52).  December adds half a day, 30.58, for the
    8th, the 25th and the 26th.
    """
    first = date(2026, 1, 1)
    stays = () if hospital_until is None else ((first, hospital_until),)
    episode = SicknessEpisode("a", first, date(2026, 12, 31), hospital_stays=stays)
    result = _run(episode, month=month)
    (paid,) = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]

    assert paid == Decimal(top_up)
