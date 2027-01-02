"""Industria turistica: part-time hours, divisors, holidays worked and rests.

CCNL of 14 November 2016 (PDF pages).  Level C2 in September 2026: 1,706.59 /
172 = 9.922035 an hour; travel firms 1,686.59.  Ten hours unless said.

- Art. 45, pp. 79-80: the supplementary hours with a flat "30 per cento della
  retribuzione oraria di fatto" for the 13th, the 14th and the ferie: 128.99.
  The TFR is not among them: 128.99 / 13.5, less the 0.5% of art. 3 L.
  297/1982 on the same sum, 8.91 more.
- Art. 47, p. 81: hours moved "1,5 per cento": 1.49.  Art. 48, p. 81: hours
  added "31,5 per cento": 130.47.  Art. 49, p. 82: "comprensive di ogni riflesso
  economico su tutti gli istituti contrattuali e di legge": no TFR, and the 0.5%
  stays, 0.01 and 0.65.
- Art. 109, pp. 117-118: 172 at 40 hours, 190 at 44, 192 at 45: 1,706.59 / 190 x
  10 x 1.30 = 116.77; travel, 1,686.59 / 192 x 10 x 1.30 = 114.20.  Art. 173,
  p. 157: 38 hours in a hotel chain, 165: 134.46; its overtime is raised to 35%
  (p. 158), stated by the firm whose agreement opens the regime: 139.63.
- Art. 106, p. 117: "eventuali trattamenti integrativi salariali" are in the pay
  the hour is taken from: with 172.00 more, 141.99.
- Art. 76, pp. 99-100, and art. 82, p. 102: the hours of the long weeks of a
  programme are not overtime.
- Arts. 86 and 87, pp. 104-105: 8 December worked pays the hours and the rise,
  79.38 and 15.88; 78.45 and 40%, 31.38, in the travel firms; 4 November
  "senza alcuna maggiorazione": 79.38 and 78.45.  A suspension for
  discipline does not pay the holidays of art. 86, on 1 November 65.64; art. 87
  has no such comma.
- Arts. 147 and 148, pp. 140-141, send the TFR to L. 297/1982: overtime that is
  not occasional is in it: (1,706.59 + 128.99) / 13.5 = 135.97, else 126.41.
- Art. 52, p. 83: the seasonal overtime rested at the end of the term pays
  nothing in the month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    FixedTerm,
    NaspiExclusion,
    Weekday,
    WeeklyHours,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.federturismo_cases import amount, items, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_DAY = date(2026, 9, 15)
_PART_TIME = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def _tfr(*events: OvertimeEvent) -> Decimal:
    result = run(9, events=events, employment=_PART_TIME)
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("kind", "expected", "tfr"),
    [
        (OvertimeKind.SUPPLEMENTARY, "128.99", "8.91"),
        (OvertimeKind.ELASTIC_PLACEMENT, "1.49", "-0.01"),
        (OvertimeKind.ELASTIC_INCREASE, "130.47", "-0.65"),
    ],
    ids=["supplementary", "moved", "added"],
)
def test_the_hours_of_a_part_time(kind: OvertimeKind, expected: str, tfr: str) -> None:
    """Ten hours; the TFR grows on the supplementary ones alone."""
    event = OvertimeEvent(_DAY, Decimal(10), kind=kind)
    paid = amount(run(9, events=(event,), employment=_PART_TIME), "_evt0")
    assert paid == Decimal(expected)
    assert _tfr(event) - _tfr() == Decimal(tfr)


@pytest.mark.parametrize(
    ("subsector", "hours", "multiplier", "expected"),
    [
        ("stabilimenti_balneari", 44, None, "116.77"),
        ("imprese_viaggi_turismo", 45, None, "114.20"),
        ("strutture_alberghiere", 38, None, "134.46"),
        ("strutture_alberghiere", 38, "1.35", "139.63"),
    ],
)
def test_the_divisor_of_the_week(
    subsector: str, hours: int, multiplier: str | None, expected: str
) -> None:
    """190, 192 and 165 in place of 172."""
    week = WeeklyHours(Decimal(hours))
    overtime = OvertimeEvent(
        _DAY,
        Decimal(10),
        multiplier=None if multiplier is None else Decimal(multiplier),
    )
    result = run(
        9,
        subsector,
        events=(overtime,),
        employment={"weekly_hours": week, "full_time_weekly_hours": week},
    )
    assert amount(result, "_evt0") == Decimal(expected)


def test_the_individual_pay_is_in_the_hour() -> None:
    """(1,706.59 + 172.00) / 172 x 10 x 1.30."""
    element = IndividualElement(code="superminimo", monthly=Decimal(172))
    result = run(
        9,
        events=(OvertimeEvent(_DAY, Decimal(10)),),
        employment={"individual_elements": (element,)},
    )
    assert amount(result, "_evt0") == Decimal("141.99")


def test_the_long_weeks_of_a_programme_are_not_overtime() -> None:
    """Eight hours over the week, given back in a short one."""
    event = OvertimeEvent(_DAY, Decimal(8), None, kind=OvertimeKind.MULTIWEEK)
    assert run(9, events=(event,)).period_gross == Decimal("1706.59")


@pytest.mark.parametrize(
    ("subsector", "month", "day", "expected"),
    [
        ("strutture_alberghiere", 12, 8, "79.38 15.88"),
        ("aria_aperta", 12, 8, "79.38 15.88"),
        ("pubblici_esercizi", 12, 8, "79.38 15.88"),
        ("stabilimenti_balneari", 12, 8, "79.38 15.88"),
        ("imprese_viaggi_turismo", 12, 8, "78.45 31.38"),
        ("strutture_alberghiere", 11, 4, "79.38"),
        ("aria_aperta", 11, 4, "79.38"),
        ("pubblici_esercizi", 11, 4, "79.38"),
        ("stabilimenti_balneari", 11, 4, "79.38"),
        ("imprese_viaggi_turismo", 11, 4, "78.45"),
    ],
)
def test_the_fourth_of_november_worked_has_no_rise(
    subsector: str, month: int, day: int, expected: str
) -> None:
    """Eight hours on top of the month."""
    event = HolidayWorkEvent(date(2026, month, day), hours=Decimal(8))
    result = run(month, subsector, events=(event,))
    paid = {str(a) for a in items(result, "_evt0").values() if a}
    assert paid == set(expected.split())


@pytest.mark.parametrize(
    ("first", "reason", "rest", "expected"),
    [
        (1, "disciplinary_suspension", Weekday.SUNDAY, "0"),
        (1, "unpaid_leave", Weekday.SUNDAY, "65.64"),
        (2, "disciplinary_suspension", Weekday.WEDNESDAY, "65.64"),
    ],
    ids=["first-of-november", "another-reason", "fourth-of-november"],
)
def test_a_holiday_in_a_suspension(
    first: int, reason: str, rest: Weekday, expected: str
) -> None:
    """The rest day on a holiday pays a day, but in a suspension."""
    event = AbsenceEvent(
        date(2026, 11, first),
        Decimal(16),
        end_date=date(2026, 11, first + 2),
        working_days=2,
        reason=reason,
    )
    result = run(11, events=(event,), weekly_rest_day=rest)
    assert sum(items(result, "sunday_holiday").values()) == Decimal(expected)


def _rested(business: str, contract: dict[str, object]) -> Decimal:
    result = run(
        9,
        "stabilimenti_balneari",
        events=(OvertimeEvent(_DAY, Decimal(10), banked=True),),
        employment=contract,
        employer={"options": {"seasonal_business": business}},
    )
    return amount(result, "_evt0")


def test_the_seasonal_overtime_can_be_rested_at_the_end() -> None:
    """Of the seasonal terms of a seasonal business alone."""
    contract: dict[str, object] = {
        "contract_type": FixedTerm(
            renewals=0,
            naspi_exclusion=NaspiExclusion.SEASONAL,
            term_ends_on=date(2026, 9, 30),
        )
    }
    assert _rested("seasonal", contract) == 0
    with pytest.raises(MissingRuleError):
        _rested("seasonal", {})


@pytest.mark.parametrize(
    ("regular", "quota"), [(True, "135.97"), (False, "126.41")], ids=["yes", "no"]
)
def test_the_regular_overtime_is_in_the_tfr(regular: bool, quota: str) -> None:
    """Ten hours by day."""
    event = OvertimeEvent(_DAY, Decimal(10), non_occasional=regular)
    result = run(9, events=(event,))
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    assert decision.inputs["quota"] == Decimal(quota)


@pytest.mark.parametrize(
    ("subsector", "roles", "expected"),
    [
        ("strutture_alberghiere", frozenset[str](), "19.84"),
        ("strutture_alberghiere", frozenset({"qualifica_notturna"}), "9.53"),
        ("pubblici_esercizi", frozenset[str](), "19.84"),
        ("aria_aperta", frozenset[str](), "19.84"),
    ],
    ids=["hotel", "qualifica-notturna", "pubblici-esercizi", "aria-aperta"],
)
def test_the_night_hours(subsector: str, roles: frozenset[str], expected: str) -> None:
    """Eight hours from midnight, at 1,706.59 / 172.

    25% in the hotels, 12% for their qualifica notturna (art. 174, p. 158), 25% in
    the pubblici esercizi (art. 263) and in the open air (art. 337).
    """
    night = NightShiftEvent(_DAY, hours=Decimal(8))
    result = run(9, subsector, events=(night,), employment={"roles": roles})

    assert amount(result, "_evt0") == Decimal(expected)


def test_a_sunday_worked_with_the_rest_on_another_day() -> None:
    """Art. 85 (pp. 103-104): 10% alone of eight hours, 1,706.59 / 172 x 8 x 10%."""
    sunday = HolidayWorkEvent(
        date(2026, 9, 13), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
    )
    result = run(9, events=(sunday,), weekly_rest_day=Weekday.WEDNESDAY)

    assert amount(result, "_evt0") == Decimal("7.94")
