"""FISM: strikes, sickness, injury, parents, recall.

CCNL of 28 May 2025, read on the page images.  Level VI, a teacher of 32 hours in a
school of ten: 1,659.55 a month, a day 63.828846 (art. 51, over 26), an hour
11.939209 (over 139).  The worker pays INPS 9.4567% of the top-ups.

- Art. 12 (p. 9): a day of strike takes 1/26, hours of it their quota.  A day of 6.4
  hours takes 63.83 and not 76.41; two hours 23.88.
- Art. 69 (pp. 45-47): "il 100% della retribuzione mensile netta per un massimo di
  180 giorni nell'anno solare", from the first day.  9 to 20 March: 11 days, 702.12
  off, three of waiting whole, 191.49; INPS 50% of eight, 255.32; the employer 510.63
  - 255.32 / 0.905433 = 228.64.
- Same article, an illness from 1 October 2025 to 31 July 2026: the calendar year
  counts again from January, so April is paid (1,659.55 - 1,106.26 / 0.905433 =
  437.75), June to the 29th, the 180th day of 2026, and July has no pay.  The days
  of a life-saving therapy are paid whole and are out of every count: two of them in
  July, 127.65.
- Same article, the place is kept for 365 days in three calendar years: the run says
  when they are over.  The other limit, 180 days in a row, moves no pay.
- The clause covers the apprentices and, within the term, a fixed term.
- Art. 70 (p. 47): 100% from the first to the 180th day of an injury.  9 March is
  worked, 10 days off for 638.29, three whole 191.49, the other seven 446.80 less the
  60% of INAIL on 8 days, 11.939209 x 32 / 6 x 13 / 12 x 0.6 x 8 = 331.11: 115.69.
  From 1 October, 180 days end on 30 March: nothing is due in April.
- Art. 74 (p. 48): 90% of the net pay in the maternity.  INPS gives 80% of the pay
  with its 13th, 1,486.22, more than 90% of the net: no top-up.  With a month before
  the leave of 1,200.00 INPS gives 1,076.73: 1,659.55 x 0.9 x 0.905433 = 1,352.35,
  less 1,076.73, over 0.905433 = 304.41.
- Annex 6 (pp. 82-88): the leaves of D.Lgs. 151/2001, paid by INPS: 30% of the
  parental leave past the three months of the law, 1,659.55 x 13 / 12 x 0.3 = 539.35;
  the paternity whole, 5 x 1,659.55 x 13 / 12 / 30 = 299.64; two hours a day of
  nursing, 10 x 11.939209 = 119.39; a child's sickness has no pay.
- Arts. 69 b), 76 and 77 (pp. 46 and 49): the unpaid leaves out of the seniority, a
  whole month of no pay, 13th, ferie and TFR.
- Art. 75 (p. 49): a month of recall, 1,659.55 x 13 / 12 = 1,797.85.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import Apprentice, FixedTerm
from tests.knowledge.italian_payroll_engine.fism_cases import (
    balance,
    item,
    items,
    school,
)

pytestmark = pytest.mark.census("scuole-materne-fism")

_DAY = date(2026, 3, 10)
_BORN = date(2025, 12, 1)
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))
_LONG = (date(2025, 10, 1), date(2026, 7, 31))
_WEEKS = SicknessEpisode("ill", date(2026, 3, 9), date(2026, 3, 20))


@pytest.mark.parametrize(("hours", "taken"), [("6.4", "63.83"), ("2", "23.88")])
def test_a_strike(hours: str, taken: str) -> None:
    """A whole day of a five-day week, and two hours."""
    event = AbsenceEvent(_DAY, Decimal(hours), reason="strike", no_pay_due=True)

    assert item(school(event), "evt0") == Decimal(taken)


def test_two_weeks_of_sickness() -> None:
    """The waiting days whole, the rest topped up to the net pay."""
    result = school(_WEEKS)

    assert [item(result, f"_{part}") for part in ("abs", "crnz", "intg")] == [
        Decimal("702.12"),
        Decimal("191.49"),
        Decimal("228.64"),
    ]
    assert item(result, "evt0_inps") == Decimal("255.32")


@pytest.mark.parametrize(
    "contract",
    [
        Apprentice(months_elapsed=26, track="livelli_4_8"),
        FixedTerm(renewals=0, term_ends_on=date(2026, 8, 31)),
    ],
    ids=["apprentice", "fixed-term"],
)
def test_the_clause_covers_every_contract(contract: Apprentice | FixedTerm) -> None:
    """The waiting days are paid, and the rest is topped up."""
    result = school(_WEEKS, hired=date(2025, 1, 1), contract_type=contract)

    assert item(result, "_crnz") == Decimal("191.49")
    assert item(result, "_intg") >= Decimal("228.64")


def test_what_inps_refuses_is_not_topped_up() -> None:
    """The waiting days alone, which are not of INPS."""
    refused = SicknessEpisode(
        "ill", date(2026, 3, 9), date(2026, 3, 20), inps_recognized=False
    )
    result = school(refused)

    assert item(result, "_crnz") == Decimal("191.49")
    assert items(result, "_intg") == []


@pytest.mark.parametrize(("month", "topped"), [(4, "437.75"), (6, "420.91"), (7, None)])
def test_the_180_days_are_of_the_calendar_year(month: int, topped: str | None) -> None:
    """An illness of ten months over two years."""
    result = school(SicknessEpisode("ill", *_LONG), month=month)

    assert items(result, "_intg") == ([] if topped is None else [Decimal(topped)])


def test_the_days_of_a_life_saving_therapy() -> None:
    """Two days of July, past the 180: paid whole."""
    days = (date(2026, 7, 6), date(2026, 7, 7))
    event = SicknessEpisode("ill", *_LONG, excluded_comporto_days=days)

    assert item(school(event, month=7), "_intg") == Decimal("127.65")


@pytest.mark.parametrize(
    ("started", "month", "past"),
    [
        (date(2025, 10, 1), 3, True),
        (date(2025, 10, 3), 3, False),
        (date(2025, 10, 3), 4, True),
    ],
)
def test_the_180_continuous_days(started: date, month: int, *, past: bool) -> None:
    """The 180th day of an illness from 3 October 2025 is 31 March 2026."""
    result = school(SicknessEpisode("ill", started, date(2026, 7, 31)), month=month)
    found = [i for i in result.issues if "continuous" in i.code]

    assert [(i.code, i.blocks) for i in found] == (
        [("sickness_continuous_comporto_passed", False)] if past else []
    )


@pytest.mark.parametrize(("month", "past"), [(9, False), (10, True)])
def test_the_comporto_of_365_days(month: int, past: bool) -> None:
    """From 1 October 2025 the 365th day is 30 September 2026."""
    ill = SicknessEpisode("ill", date(2025, 10, 1), date(2026, 12, 31))
    codes = {i.code for i in school(ill, month=month).issues}

    assert ("sickness_beyond_comporto" in codes) is past


def test_an_injury() -> None:
    """The waiting days whole and the top-up on the INAIL indemnity."""
    result = school(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 20)))

    assert item(result, "_abs") == Decimal("638.29")
    assert item(result, "_crnz") == Decimal("191.49")
    assert item(result, "_intg") == Decimal("115.69")


@pytest.mark.parametrize(("month", "topped"), [(3, "43.62"), (4, None)])
def test_an_injury_past_the_180th_day(month: int, topped: str | None) -> None:
    """Topped up to 30 March: 25 days of pay less 30 at 75% of INAIL."""
    event = WorkInjuryEvent(date(2025, 10, 1), date(2026, 4, 30))
    result = school(event, month=month)

    assert items(result, "_intg") == ([] if topped is None else [Decimal(topped)])


@pytest.mark.parametrize(
    ("before", "inps", "topped"),
    [(None, "1486.22", []), ("1200.00", "1076.73", ["304.41"])],
)
def test_the_maternity_reaches_90_percent(
    before: str | None, inps: str, topped: list[str]
) -> None:
    """A top-up only after a month before the leave paid less.  The ferie accrue."""
    base = None if before is None else InpsSicknessBase(Decimal(before), Decimal(30))
    result = school(MaternityLeaveEvent(*_MARCH, maternity_base_pay=base))

    assert item(result, "_inps") == Decimal(inps)
    assert items(result, "_intg") == [Decimal(amount) for amount in topped]
    assert balance(result, "ferie", 2026).accrued == Decimal("2.5")


def test_the_parental_leave() -> None:
    """30% of INPS in the fourth month, and no top-up."""
    event = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(90, 0, 0),
    )
    result = school(event, month=4)

    assert item(result, "_inps") == Decimal("539.35")
    assert items(result, "_intg") == []


def test_the_paternity_leave() -> None:
    """Five days off the pay, 319.14, and back from INPS on their daily base."""
    days = tuple(date(2026, 3, day) for day in range(2, 7))
    result = school(PaternityLeaveEvent(days))

    assert item(result, "_abs") == Decimal("319.14")
    assert item(result, "_inps") == Decimal("299.64")


def test_the_nursing_rests() -> None:
    """Two hours a day for a week."""
    rests = tuple(LeaveHours(date(2026, 3, day), Decimal(2)) for day in range(2, 7))
    result = school(NursingRestEvent(rests, _BORN))

    assert (item(result, "_abs"), item(result, "_inps")) == (
        Decimal("119.39"),
        Decimal("119.39"),
    )


@pytest.mark.parametrize("reason", ["child_sickness", "personal"])
def test_an_unpaid_leave(reason: str) -> None:
    """The sickness of a child and the ten days of art. 67: a day is 63.83."""
    event = AbsenceEvent(_DAY, Decimal("6.4"), reason=reason, no_pay_due=True)

    assert item(school(event), "evt0") == Decimal("63.83")


@pytest.mark.parametrize(
    "reason", ["personal_leave", "leave_after_comporto", "public_office_leave"]
)
def test_a_month_out_of_the_seniority(reason: str) -> None:
    """No pay, no thirteenth, no ferie, no TFR; one of the ten days keeps them."""
    month = AbsenceEvent(
        _MARCH[0],
        Decimal("140.8"),
        end_date=_MARCH[1],
        working_days=22,
        reason=reason,
        no_pay_due=True,
    )
    day = AbsenceEvent(_DAY, Decimal("6.4"), reason="personal", no_pay_due=True)
    out, kept = school(month), school(day)

    assert item(out, "evt0") == Decimal("1659.55")
    assert [m.months for m in out.extra_months] == [
        m.months - 1 for m in kept.extra_months
    ]
    assert [b.accrued for b in out.leave_balances if b.accrued] == []
    assert sum(items(out, "tfr")) == 0
    assert sum(items(kept, "tfr")) > 0


def test_a_month_of_recall() -> None:
    """The indemnity holds the twelfth of the 13th."""
    result = school(MilitaryRecallEvent(*_MARCH))

    assert item(result, "_abs") == Decimal("1659.55")
    assert item(result, "_inps") == Decimal("1797.85")
