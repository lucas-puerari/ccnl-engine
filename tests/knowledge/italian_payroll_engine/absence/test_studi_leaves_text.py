"""Studi professionali: the leaves, the illness and the absences.

Testo ufficiale of April 2026, PDF pages.

- Art. 19 ter (pp. 37-38): the leave of the victims of violence, "prorogato per
  ulteriori 90 giorni con il pagamento a carico del datore di lavoro".
- Art. 104 (p. 98): the permits of L. 104/1992, paid by INPS.
- Art. 109 (p. 100): 40 paid hours of study a year.
- Art. 111 (p. 103): an adoption gives the leaves of a birth.
- Art. 113 (pp. 104-111): the parental leave at the INPS indemnity alone, in
  the service for the ferie, the permits and the extra months; two hours of
  rest a day, paid by INPS, to the father too; 10 or 20 days of paternity.
- Art. 121 (p. 117): 100% for three days, 75% to the 20th, 100% after; for a
  serious illness 100% in the months 7 and 8, 70% in the 9th; nothing when INPS
  denies the indemnity, and no more on an indemnity INPS reduces.
- Art. 137 (pp. 122-123): a day is a 26th, an hour a 170th; art. 155 (p. 133)
  withholds the hours of a late start.
- Arts. 97 B (p. 94) and 157 (pp. 133-134): no holiday is paid in a
  disciplinary suspension; a criminal case suspends pay and seniority.

By hand, level 3 with two scatti, 1,750.37: a day 67.3219, an hour 10.2963.
An INPS day of the leaves is 1,750.37 x 14 / 12 / 30 = 68.0699.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SicknessEpisode,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_PAY = Decimal("1750.37")
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_BORN = date(2025, 6, 1)
_BASE = InpsSicknessBase(_PAY, Decimal(0))


def _run(*events: WorkEvent, month: int = 3, **worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(
        *events,
        month=month,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
        **worker,
    )


def _items(result: PeriodResult) -> dict[str, Decimal]:
    """Return the amounts of the event by the end of their identifiers.

    Returns:
        ``abs``, ``inps``, ``intg``, ``crnz`` and ``own`` when posted.
    """
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def _accrued(result: PeriodResult) -> tuple[list[Decimal], list[int]]:
    return (
        [m.months for m in result.extra_months],
        [round(b.accrued * 12) for b in result.leave_balances],
    )


def _absence(first: date, last: date, days: int, **facts: Any) -> AbsenceEvent:  # noqa: ANN401
    return AbsenceEvent(
        first,
        Decimal(8 * days),
        end_date=last,
        working_days=days,
        no_pay_due=True,
        **{"suspends_accrual": False, **facts},
    )


@pytest.mark.parametrize(
    ("taken_before", "paid"),
    [(0, {"inps": "340.35"}), (90, {"own": "336.61"})],
    ids=["first-90-by-inps", "90-more-by-the-employer"],
)
def test_the_leave_of_the_victims_of_violence(
    taken_before: int, paid: dict[str, str]
) -> None:
    """Five days: 68.07 each from INPS, then 67.32 each from the employer."""
    result = _run(
        GenderViolenceLeaveEvent(
            days=_WEEK, days_taken_before=Decimal(taken_before), violence_base_pay=_BASE
        )
    )

    expected = {"abs": Decimal("336.61")} | {k: Decimal(v) for k, v in paid.items()}
    assert _items(result) == expected
    assert _accrued(result) == _accrued(_run())


def test_the_permits_of_the_disabled() -> None:
    """Three days, or two hours on each of five days: in the place of the pay."""
    days = _run(DisabilityPermitEvent(_WEEK[:3]))
    two = tuple(LeaveHours(day, Decimal(2)) for day in _WEEK)
    hours = _run(DisabilityPermitEvent((), two))

    assert _items(days) == {"abs": Decimal("201.97"), "inps": Decimal("201.97")}
    assert set(_items(hours).values()) == {Decimal("102.96")}
    assert _accrued(days) == _accrued(hours) == _accrued(_run())


def test_the_longer_parental_leave_for_a_disabled_child() -> None:
    """April past the indemnified months: 30% of 68.07 for thirty days."""
    leave = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        _BORN,
        ParentalLeaveTaken(270, 90, 90),
        single_parent=True,
        parental_base_pay=_BASE,
        prolonged=True,
    )

    assert _items(_run(leave, month=4)) == {"abs": _PAY, "inps": Decimal("612.63")}


def test_the_forty_hours_of_study() -> None:
    """The fortieth hour is in the pay, the one after it is refused."""

    def study(before: int) -> StudyPermitEvent:
        return StudyPermitEvent(
            _WEEK[0], StudyPermitKind.RIGHT_TO_STUDY, Decimal(1), Decimal(before)
        )

    assert _run(study(39)).period_gross == _PAY
    with pytest.raises(InvalidInputError, match=r"of the 40(\.0)? the CCNL pays"):
        _run(study(40))


@pytest.mark.parametrize(
    ("days_taken", "single", "paid"),
    [(0, False, "1633.68"), (90, False, "612.63"), (240, True, "612.63")],
    ids=["first-month-80", "fourth-month-30", "ninth-month-of-one-parent"],
)
def test_the_month_of_parental_leave(
    days_taken: int, paid: str, *, single: bool
) -> None:
    """April, thirty days of 68.07 at 80% or 30%, and every accrual whole."""
    leave = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        _BORN,
        ParentalLeaveTaken(days_taken, min(days_taken, 90), 0),
        single_parent=single,
        parental_base_pay=_BASE,
    )
    result = _run(leave, month=4)

    assert _items(result) == {"abs": _PAY, "inps": Decimal(paid)}
    assert _accrued(result) == _accrued(_run(month=4))
    codes = {i.code for i in result.issues}
    assert "insured_absence_ccnl_not_modelled" not in codes


@pytest.mark.parametrize(
    ("last", "paid"),
    [
        (date(2026, 2, 28), {"inps": "1524.77", "intg": "50.56"}),
        (date(2026, 3, 31), {"inps": "1688.13"}),
        (date(2026, 4, 30), {"inps": "1633.68", "intg": "25.72"}),
    ],
    ids=["28-days", "31-days", "30-days-and-two-holidays"],
)
def test_the_month_of_maternity(last: date, paid: dict[str, str]) -> None:
    """80% of 68.0699 a day, for the mother or the father in her place.

    90% of the month is 1,575.33 (art. 113): INPS gives less in the 28 days of
    February alone.  On 6 and 25 April the rest of 67.32 (art. 110 c. 8).
    """
    result = _run(
        MaternityLeaveEvent(last.replace(day=1), last, _BASE), month=last.month
    )

    assert _items(result) == {"abs": _PAY} | {k: Decimal(v) for k, v in paid.items()}
    assert _accrued(result) == _accrued(_run(month=last.month))


def test_the_parental_leave_of_an_adoption() -> None:
    """A child of ten years, in the family since June 2025: 80% as at a birth."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        date(2016, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
        entered_family_on=_BORN,
        parental_base_pay=_BASE,
    )

    assert _items(_run(leave)) == {"abs": _PAY, "inps": Decimal("1688.13")}


def test_the_two_hours_of_rest_of_a_parent() -> None:
    """Ten hours: 102.96 off the pay and back from INPS."""
    rests = tuple(LeaveHours(day, Decimal(2)) for day in _WEEK)

    assert _items(_run(NursingRestEvent(rests, _BORN))) == {
        "abs": Decimal("102.96"),
        "inps": Decimal("102.96"),
    }


@pytest.mark.parametrize(
    ("before", "multiple"), [(5, False), (15, True)], ids=["ten-days", "twenty-days"]
)
def test_the_days_of_the_father(before: int, *, multiple: bool) -> None:
    """The last five of 10, or of 20 for twins, at the whole pay from INPS."""
    leave = PaternityLeaveEvent(
        _WEEK,
        paternity_base_pay=_BASE,
        multiple_birth=multiple,
        days_taken_before=before,
    )

    assert _items(_run(leave)) == {"abs": Decimal("336.61"), "inps": Decimal("340.35")}


@pytest.mark.parametrize("before", [6, 10])
def test_the_eleventh_day_of_the_father_is_refused(before: int) -> None:
    """Ten days for one child."""
    with pytest.raises(InvalidInputError):
        _run(PaternityLeaveEvent(_WEEK, days_taken_before=before))


def _illness(first: date, last: date, **facts: Any) -> SicknessEpisode:  # noqa: ANN401
    return SicknessEpisode("s", first, last, inps_base=_BASE, **facts)


@pytest.mark.parametrize(
    ("facts", "paid"),
    [
        ({}, {"inps": "850.84", "intg": "243.14", "crnz": "201.97"}),
        (
            {"hospital_stays": ((date(2026, 3, 2), date(2026, 3, 27)),)},
            {"inps": "367.57", "intg": "243.13", "crnz": "201.97"},
        ),
        ({"inps_recognized": False}, {"crnz": "201.97"}),
    ],
    ids=["whole-indemnity", "reduced-in-hospital", "denied-by-inps"],
)
def test_the_bands_of_the_illness(facts: dict[str, Any], paid: dict[str, str]) -> None:
    """2 to 27 March, 23 days of 26: the waiting days, 75% and 100%.

    INPS pays 50% of 68.0699 a day to the 20th day and two thirds after it.  The
    top-up does not grow when INPS pays two fifths, and is not due when INPS
    denies; the three waiting days, which INPS never pays, stay due (declared).
    """
    facts = {"has_dependants": False} | facts
    result = _run(_illness(date(2026, 3, 2), date(2026, 3, 27), **facts))

    expected = {k: Decimal(v) for k, v in paid.items()}
    assert _items(result) == {"abs": Decimal("1548.40")} | expected


def test_the_illness_in_the_probation() -> None:
    """The same treatment, on 1,706.37 without a scatto."""
    period = EmploymentPeriod(date(2026, 2, 2), probation_until=date(2026, 6, 1))
    result = _run(
        SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 27)),
        employment_period=period,
    )

    assert _items(result)["crnz"] == Decimal("196.89")
    assert _items(result)["intg"] == Decimal("355.52")


@pytest.mark.parametrize(
    ("first", "firm"),
    [(date(2025, 8, 15), "343.73"), (date(2025, 7, 10), "64.36")],
    ids=["seventh-and-eighth-month", "into-the-ninth"],
)
def test_the_serious_illness_past_day_180(first: date, firm: str) -> None:
    """March 2026: the days at 100% of the pay, then those at 70%."""
    result = _run(_illness(first, date(2026, 3, 31), serious_illness=True))

    assert _items(result)["intg"] == Decimal(firm)


@pytest.mark.parametrize(
    ("last", "days", "lost"),
    [
        (date(2026, 3, 2), 1, "67.32"),
        (date(2026, 3, 27), 20, "1346.44"),
        (date(2026, 3, 31), 22, "1750.37"),
    ],
    ids=["a-day", "twenty-days", "the-month"],
)
def test_an_absence_without_pay(last: date, days: int, lost: str) -> None:
    """A twenty-sixth a day; a month without a day at work pays nothing."""
    result = _run(_absence(date(2026, 3, 2), last, days))

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(lost)]


def test_the_hour_of_a_late_start() -> None:
    """10.30."""
    late = AbsenceEvent(_WEEK[0], Decimal(1), no_pay_due=False, suspends_accrual=False)

    assert amounts(_run(late), "2026-03-regular_evt0") == [Decimal("10.30")]


@pytest.mark.parametrize(
    ("reason", "holidays"),
    [
        ("disciplinary_suspension", []),
        ("unjustified_absence", []),
        (None, [Decimal("134.64")]),
    ],
)
def test_no_holiday_in_a_suspension_for_a_fault(
    reason: str | None, holidays: list[Decimal]
) -> None:
    """1 November, a Sunday, with the 4th kept on it."""
    days = _absence(date(2026, 11, 1), date(2026, 11, 10), 7, reason=reason)

    assert amounts(_run(days, month=11), "sunday_holiday") == holidays


def test_a_criminal_case_stops_pay_and_seniority() -> None:
    """The whole of April: no pay, no TFR, no ferie, no twelfth."""
    days = _absence(date(2026, 4, 1), date(2026, 4, 30), 22, suspends_accrual=True)
    result = _run(days, month=4)

    assert amounts(result, "2026-04-regular_evt0") == [_PAY]
    assert tfr_quota(result) == Decimal(0)
    assert _accrued(result) == ([Decimal(3), Decimal(9)], [0, 0, 0])
