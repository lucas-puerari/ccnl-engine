"""Multiservizi: the hours above the ordinary ones and those of a holiday.

CCNL of 8 June 2021 (PDF pages), level 2 in March 2026.  Eight hours are
1,303.50 x 8 / 173 = 60.28 for ANIP and 1,343.50 x 8 / 173 = 62.13 for the
cooperatives; the premiums take the retribuzione base (art. 38, p. 55:
"verranno calcolate sulla quota oraria della retribuzione base").

- Art. 38: overtime 25%, 50% at night, 65% on a holiday, 75% at night on a
  holiday; ordinary hours 50% on a holiday; "la maggiore assorbe la minore".
- Art. 30 (p. 47): the sixth day pays the hours with 25%.
- Art. 40 (p. 57): the days worked by way of derogation from the weekly rest
  are paid "per il lavoro straordinario festivo".
- Art. 41 (p. 58): the monthly pay holds "il trattamento di tutte le festività
  non lavorate": a holiday worked pays its hours too (L. 260/1949 art. 5),
  once also at night.  A holiday on the weekly rest adds "le quote giornaliere",
  and so does one of "le 4 festività religiose" of L. 54/1977 art. 1.
- Art. 33 (pp. 50-51): supplementary hours 28%, moved hours 10% of the globale.
- Art. 38 (p. 56): the premium of the continuous night work counts in ferie,
  festività, extra months, TFR, notice and sickness.
- Art. 32 (p. 49): the discontinuous work 45 hours, "a partire dalla 46° ora"
  the overtime; the month is of 40 hours (art. 19, p. 42), so x 45 / 40.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import IndividualElement, Weekday, WeeklyHours
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    OPERAIO,
    event_pay,
    month,
)

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_DAY, _HOURS = date(2026, 3, 10), Decimal(8)
_BOTH = pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])


@pytest.mark.parametrize(
    ("kind", "anip", "cooperative"),
    [
        (OvertimeKind.WEEKDAY, "75.23", "77.54"),
        (OvertimeKind.NIGHT, "90.18", "92.95"),
        (OvertimeKind.HOLIDAY, "99.15", "102.20"),
        (OvertimeKind.NIGHT_HOLIDAY, "105.13", "108.36"),
        (OvertimeKind.SATURDAY, "75.23", "77.54"),
        (OvertimeKind.REST_DAY, "99.15", "102.20"),
    ],
    ids=["day", "night", "holiday", "night-holiday", "sixth-day", "rest-day"],
)
def test_eight_hours_of_overtime(
    kind: OvertimeKind, anip: str, cooperative: str
) -> None:
    """60.28 and 14.95 for each 25%; 62.13 and 15.41 in the cooperatives."""
    event = OvertimeEvent(_DAY, _HOURS, kind=kind)

    assert event_pay(month(ANIP, 3, "2", OPERAIO, event)) == [Decimal(anip)]
    assert event_pay(month(COOP, 3, "2", OPERAIO, event)) == [Decimal(cooperative)]


@pytest.mark.parametrize(
    ("kind", "anip", "cooperative"),
    [
        (OvertimeKind.SUPPLEMENTARY, "77.02", "79.39"),
        (OvertimeKind.ELASTIC_PLACEMENT, "6.03", "6.21"),
        (OvertimeKind.ELASTIC_INCREASE, "77.92", "80.31"),
    ],
    ids=["supplementary", "moved", "added"],
)
def test_eight_hours_of_a_part_time(
    kind: OvertimeKind, anip: str, cooperative: str
) -> None:
    """28% of the base on top of the hour, 10% of the globale, 28% and 1.5%."""
    event = OvertimeEvent(_DAY, _HOURS, kind=kind)
    half: dict[str, Any] = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }
    paid = [event_pay(month(c, 3, "2", OPERAIO, event, **half)) for c in (ANIP, COOP)]

    assert paid == [[Decimal(anip)], [Decimal(cooperative)]]


@pytest.mark.parametrize(
    "kind",
    [HolidayWorkKind.HOLIDAY, HolidayWorkKind.NIGHT_HOLIDAY],
    ids=["day", "night"],
)
@pytest.mark.parametrize(
    ("ccnl", "hired", "amount"),
    [
        (ANIP, date(2026, 1, 1), "90.18"),
        (ANIP, date(2022, 1, 1), "92.69"),
        (COOP, date(2026, 1, 1), "95.38"),
        (COOP, date(2022, 1, 1), "97.89"),
    ],
    ids=["anip", "anip-seniority", "cooperative", "cooperative-seniority"],
)
def test_a_holiday_worked_pays_its_hours(
    ccnl: str, hired: date, amount: str, kind: HolidayWorkKind
) -> None:
    """2 June: 60.28 of hours and 29.90; the seniority 54.39 adds to the hours.

    With it 1,357.89 x 8 / 173 = 62.79.  Cooperatives: 1,378.50 x 8 / 173 =
    63.75, or 1,432.89 and 66.26, and 1,368.17 x 8 x 50% / 173 = 31.63, two items.
    """
    event = HolidayWorkEvent(date(2026, 6, 2), hours=_HOURS, kind=kind)

    worked = month(ccnl, 6, "2", OPERAIO, event, hired=hired)
    away = month(ccnl, 6, hired=hired)
    assert worked.period_gross - away.period_gross == Decimal(amount)


def test_the_superminimo_in_the_hours_of_a_holiday() -> None:
    """The globale of art. 18 holds it: 1,403.50 x 8 / 173 = 64.90, and 29.90."""
    more = IndividualElement("superminimo", Decimal(100), absorbable=False)
    event = HolidayWorkEvent(date(2026, 6, 2), hours=_HOURS)
    worked = month(ANIP, 6, "2", OPERAIO, event, individual_elements=(more,))
    away = month(ANIP, 6, individual_elements=(more,))

    assert worked.period_gross - away.period_gross == Decimal("94.80")


@pytest.mark.parametrize(
    ("ccnl", "number", "rest", "extra"),
    [
        (ANIP, 10, Weekday.SUNDAY, "59.25"),
        (ANIP, 11, Weekday.SUNDAY, "118.50"),
        (ANIP, 6, Weekday.SUNDAY, "0"),
        (ANIP, 6, Weekday.TUESDAY, "59.25"),
        (COOP, 10, Weekday.SUNDAY, "64.25"),
        (COOP, 11, Weekday.SUNDAY, "128.50"),
        (COOP, 6, Weekday.TUESDAY, "62.66"),
    ],
    ids=[
        "anip-4-october",
        "anip-1-and-4-november",
        "anip-2-june-on-tuesday",
        "anip-2-june-on-the-rest",
        "cooperative-4-october",
        "cooperative-1-and-4-november",
        "cooperative-2-june-on-the-rest",
    ],
)
def test_a_holiday_on_the_weekly_rest(
    ccnl: str, number: int, rest: Weekday, extra: str
) -> None:
    """A 22nd of the globale for each; 4 November counts on its Sunday."""
    result = month(ccnl, number, weekly_rest_day=rest)
    paid = sum(
        (
            d.amount or Decimal(0)
            for d in result.decisions
            if d.capability == "sunday_holiday"
        ),
        Decimal(0),
    )

    assert paid == Decimal(extra)


@pytest.mark.parametrize(
    ("number", "rest", "anip", "cooperative"),
    [
        (3, Weekday.THURSDAY, "59.25", "61.07"),
        (5, Weekday.THURSDAY, "59.25", "62.66"),
        (6, Weekday.THURSDAY, "59.25", "62.66"),
        (6, Weekday.MONDAY, "59.25", "62.66"),
        (3, Weekday.SUNDAY, "0", "0"),
    ],
    ids=["19-march", "ascension", "corpus-domini", "29-june", "sunday-rest"],
)
def test_an_abolished_holiday_on_the_weekly_rest(
    number: int, rest: Weekday, anip: str, cooperative: str
) -> None:
    """14 May and 4 June 2026 are the Thursdays 39 and 60 days after Easter."""
    for ccnl, extra in ((ANIP, anip), (COOP, cooperative)):
        away = month(ccnl, number, weekly_rest_day=rest).period_gross
        plain = {ANIP: "1303.50", COOP: "1343.50" if number == 3 else "1378.50"}
        assert away - Decimal(plain[ccnl]) == Decimal(extra)


@pytest.mark.parametrize(
    ("ccnl", "quotas"),
    [(ANIP, "118.50"), (COOP, "128.50")],
    ids=["anip", "cooperative"],
)
def test_the_abolished_holidays_worked_and_not_rested(ccnl: str, quotas: str) -> None:
    """Two of them worked and not rested in the year, paid in December 2026.

    "Tante quote giornaliere": 1,303.50 / 22 = 59.25 and 1,413.50 / 22 = 64.25.
    The caller counts the days.
    """
    owed = BonusEvent(date(2026, 12, 15), Decimal(quotas))
    paid, plain = month(ccnl, 12, "2", OPERAIO, owed), month(ccnl, 12)

    assert paid.period_gross - plain.period_gross == Decimal(quotas)


@pytest.mark.parametrize(
    ("ccnl", "gross", "overtime"),
    [(ANIP, "1466.44", "75.23"), (COOP, "1511.44", "77.54")],
    ids=["anip", "cooperative"],
)
def test_the_discontinuous_work_of_45_hours(
    ccnl: str, gross: str, overtime: str
) -> None:
    """45 / 40 of the month and the same hour above the forty-fifth."""
    event = OvertimeEvent(_DAY, _HOURS)
    long: dict[str, Any] = {
        "weekly_hours": WeeklyHours(Decimal(45)),
        "full_time_weekly_hours": WeeklyHours(Decimal(45)),
    }

    assert month(ccnl, **long).period_gross == Decimal(gross)
    worked = month(ccnl, 3, "2", OPERAIO, event, **long)
    assert event_pay(worked) == [Decimal(overtime)]


@_BOTH
def test_the_seniority_of_the_45_hours(ccnl: str) -> None:
    """The sector seniority grows too: 54.39 x 45 / 40 = 61.19."""
    long: dict[str, Any] = {
        "weekly_hours": WeeklyHours(Decimal(45)),
        "full_time_weekly_hours": WeeklyHours(Decimal(45)),
    }
    old = month(ccnl, hired=date(2022, 1, 1), **long)

    assert old.period_gross - month(ccnl, **long).period_gross == Decimal("61.19")


@pytest.mark.parametrize(
    ("ccnl", "gross", "day"),
    [(ANIP, "1363.30", "61.97"), (COOP, "1405.15", "63.87")],
    ids=["anip", "cooperative"],
)
def test_the_continuous_night_work_in_every_pay(
    ccnl: str, gross: str, day: str
) -> None:
    """Forty night hours a month in shifts, "computata" in the other pays.

    1,293.17 x 20% x 40 / 173 = 59.80, stated as a pay of every month: in the
    month, the day, the thirteenth and the TFR.  Cooperatives, 61.65 in
    March on 1,333.17.
    """
    premium = "59.80" if ccnl == ANIP else "61.65"
    night = IndividualElement(
        "notturno_continuativo",
        Decimal(premium),
        absorbable=False,
        extra_months=True,
        tfr_relevant=True,
    )
    away = AbsenceEvent(_DAY, _HOURS, working_days=1)
    elements: dict[str, Any] = {"individual_elements": (night,)}
    result = month(ccnl, 3, "2", OPERAIO, away, **elements)
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")

    assert month(ccnl, **elements).period_gross == Decimal(gross)
    assert event_pay(result) == [Decimal(day)]
    assert tfr.inputs["base"] == Decimal(gross) - Decimal(day)
    extra = month(ccnl, 12, kind="thirteenth", **elements).period_gross
    plain = month(ccnl, 12, kind="thirteenth").period_gross
    assert extra - plain == Decimal(premium)
