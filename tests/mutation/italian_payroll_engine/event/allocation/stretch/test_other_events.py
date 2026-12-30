"""Dated event rates and the remaining pay in a month of changed terms."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.permit.inputs import InsuredPermitKind
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.event.allocation.stretch.services import MEAN_PAY
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    TravelAllowanceEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    SeniorityPromotion,
    WorkerCategory,
)
from tests.mutation.italian_payroll_engine.event.allocation.stretch.test_run import (
    _BORN,
    _COMMERCIO,
    _FULL,
    _HALF,
    _LOGISTICA,
    _RAISED,
    _REDUCED,
    _TAKEN,
    _amounts,
    _availability,
    _day,
    _items,
    _of,
    _overtime,
    _run,
    _standby,
    _Terms,
    _weekdays,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.event.facade import WorkEvent


@pytest.mark.parametrize(
    ("days", "expected"), [((8,), "71.46"), ((29,), "35.73"), ((15, 16), "107.19")]
)
def test_the_days_of_electoral_duty(days: tuple[int, ...], expected: str) -> None:
    """A 26th each: 71.461538 to the 15th and 35.730769 from the 16th."""
    duty = PollingDutyEvent(tuple(map(_day, days)), compensatory_rest=False)

    assert _of(_run(_REDUCED, duty), "0_polling_duty") == _amounts(expected)


@pytest.mark.parametrize(("day", "expected"), [(4, "142.92"), (24, "71.46")])
def test_a_trip_paid_on_a_share_of_the_pay(day: int, expected: str) -> None:
    """Commercio pays twice the daily pay of the date of the trip."""
    trip = TravelAllowanceEvent(
        _day(day),
        1,
        True,
        "none",
        overnight=True,
        mission_hours=Decimal(24),
        tfr_base="none",
    )

    assert _of(_run(_REDUCED, trip), "0") == _amounts(expected)


@pytest.mark.parametrize(("day", "expected"), [(4, "12.41"), (24, "13.47")])
def test_the_hours_of_travel_of_a_trip(day: int, expected: str) -> None:
    """Laterizi, three hours at 35% of the hour of the level then held.

    Minimo and contingenza over 174: 2,056.75 at level C, 2,231.55 at B.
    """
    trip = TravelAllowanceEvent(
        _day(day),
        1,
        True,
        "both",
        hours_away=Decimal(10),
        travel_hours=Decimal(3),
    )
    promoted = (("C", _FULL), ("B", _FULL))
    result = _run(promoted, trip, ccnl_id="laterizi-industria-f021")

    assert _of(result, "0") == _amounts(expected)


@pytest.mark.parametrize(
    ("first", "last", "terms", "expected"),
    [
        (2, 6, _REDUCED, ("357.31", "289.02", "356.33")),
        (23, 27, _REDUCED, ("178.66", "144.51", "178.16")),
        (23, 27, _RAISED, ("357.31", "289.02", "356.33")),
        (2, 14, _REDUCED, ("857.54", "751.46", "926.45")),
    ],
)
def test_a_leave_without_employer_pay(
    first: int, last: int, terms: tuple[_Terms, ...], expected: tuple[str, ...]
) -> None:
    """Parental at 80% and extraordinary leave, five days or thirteen, 71.461538 each.

    INPS pays a thirtieth of 1,858.00 x 14 / 12 a day, or a 365th of the pay
    of fourteen months.
    """
    parental = ParentalLeaveEvent(_day(first), _day(last), _BORN, _TAKEN)
    extraordinary = ExtraordinaryLeaveEvent(_day(first), _day(last))
    result, other = _run(terms, parental), _run(terms, extraordinary)

    assert _of(result, "0_abs", "0_inps") == _amounts(*expected[:2])
    assert _of(other, "0_abs", "0_inps") == _amounts(expected[0], expected[2])
    assert MEAN_PAY not in {i.code for i in (*result.issues, *other.issues)}


def test_a_leave_without_employer_pay_across_the_change() -> None:
    """9 to 20 November: six days at 71.461538 and five at 35.730769.

    INPS pays seven days of the calendar and five.
    """
    result = _run(_REDUCED, ParentalLeaveEvent(_day(9), _day(20), _BORN, _TAKEN))

    assert _items(result) == {
        "0_abs": Decimal("428.77"),
        "0_inps": Decimal("404.63"),
        "0_from_16_abs": Decimal("178.66"),
        "0_from_16_inps": Decimal("144.51"),
    }


@pytest.mark.parametrize(
    ("first", "last", "expected"), [(2, 14, "918.03"), (16, 27, "459.02")]
)
def test_a_long_leave_is_not_cut(first: int, last: int, expected: str) -> None:
    """Logistica, level 3 from 40 to 20 hours: ten working days, 91.802273 each.

    The eleven days left take 504.91, not eleven days at the mean of the month.
    """
    leave = ParentalLeaveEvent(_day(first), _day(last), _BORN, _TAKEN)
    result = _run((("3", _FULL), ("3", _HALF)), leave, ccnl_id=_LOGISTICA)

    assert _of(result, "0_abs") == _amounts(expected)


def test_a_month_of_leave_takes_off_all_its_pay() -> None:
    """The 1st to the 30th: the 1,374.92 of the month, at the mean, and a notice."""
    result = _run(_REDUCED, ParentalLeaveEvent(_day(1), _day(30), _BORN, _TAKEN))

    assert _of(result, "0_abs") == _amounts("1374.92")
    (notice,) = [i for i in result.issues if i.code == MEAN_PAY]
    assert notice.capability == "parental_leave"
    assert not notice.blocks
    assert "preserve the whole-month deduction" in notice.message


def test_a_split_leave_only_takes_the_remainder_at_the_end() -> None:
    """After six sick days, six leave days at 71.461538, then the balance."""
    result = _run(
        _REDUCED,
        SicknessEpisode("s", _day(1), _day(8)),
        ParentalLeaveEvent(_day(9), _day(30), _BORN, _TAKEN),
    )

    assert _of(result, "0_abs", "1_abs", "1_from_16_abs") == _amounts(
        "428.77", "428.77", "517.38"
    )
    assert _of(result, "1_inps", "1_from_16_inps") == _amounts("404.63", "433.53")
    assert MEAN_PAY not in {i.code for i in result.issues}


def test_a_month_of_one_pay() -> None:
    """Without a change nothing is priced apart and nothing is noted."""
    whole = (("4", _HALF), ("4", _HALF))
    result = _run(whole, SicknessEpisode("e", _day(9), _day(20)))

    assert _of(result, "0_abs", "0_crnz", "0_inps", "0_intg") == _amounts(
        "393.04", "107.19", "142.93", "56.01"
    )
    assert MEAN_PAY not in {i.code for i in result.issues}


def test_an_injury_of_one_day() -> None:
    """The day of the injury is paid by the employer: nothing is deducted."""
    result = _run(_REDUCED, WorkInjuryEvent(_day(10), _day(10)))

    assert not any(name.endswith("_abs") and v for name, v in _items(result).items())
    assert MEAN_PAY not in {i.code for i in result.issues}


def test_the_days_off_of_a_worker_who_rests_on_monday() -> None:
    """9 to 20 November: six days from Tuesday 10 and four from Tuesday 17.

    6 x 71.461538 = 428.77, and four at 35.730769, 142.92.
    """
    episode = SicknessEpisode("e", _day(9), _day(20))
    result = _run(_REDUCED, episode, rest_day=Weekday.MONDAY)

    assert _of(result, "0_abs", "0_from_16_abs") == _amounts("428.77", "142.92")


def test_the_third_sickness_of_the_month() -> None:
    """The first three days of the third illness of the year are paid 66%.

    From 20 to 40 hours: Monday 23 to Wednesday 25 at 71.461538, 214.38 whole.
    The two sides of the one before are one illness.
    """
    episodes = (
        SicknessEpisode(name, _day(first), _day(last), short_absence_exempt=False)
        for name, first, last in (("a", 3, 4), ("b", 13, 17), ("c", 23, 25))
    )
    result = _run(_RAISED, *episodes)

    assert _of(result, "2_crnz") == _amounts("141.49")


@pytest.mark.parametrize(("first", "expected"), [(2, "332.74"), (23, "357.17")])
def test_a_promotion_the_request_states_as_seniority(first: int, expected: str) -> None:
    """Five days of paternity at level 5 to the 15th, at level 4 from the 16th.

    1,730.23 and 1,857.28 a month; the seniority steps stay the 40.60 of level 5.
    """
    leave = PaternityLeaveEvent(_weekdays(first, first + 4))
    promoted = SeniorityPromotion(_day(16), "5")
    result = _run((("4", _FULL),) * 2, leave, promotion=promoted)

    assert _of(result, "0_abs") == _amounts(expected)


@pytest.mark.parametrize(
    ("ccnl_id", "levels", "event", "expected"),
    [
        ("anas", ("B1", "A"), _overtime, ("98.59", "0.00")),
        (
            "metalmeccanico-federmeccanica",
            ("C1", "B1"),
            _standby,
            ("5.87", "8.03"),
        ),
        (
            "studi-professionali-confprofessioni",
            ("3", "2"),
            _availability,
            ("306.31", "332.94"),
        ),
    ],
    ids=["overtime", "standby", "availability"],
)
def test_the_rules_of_the_level_of_the_day(
    ccnl_id: str,
    levels: tuple[str, str],
    event: Callable[[date], WorkEvent],
    expected: tuple[str, str],
) -> None:
    """What the clause gives the level held on the 4th, then on the 24th.

    ANAS: four hours at 130% of 2,730.06 x 13 / 12 over 156, none at level A.
    Federmeccanica: a day of standby of each band.  Studi professionali: half
    a month at 30% of 1,750.37 and of 1,902.50, with 14 months over 12.
    """
    terms = tuple((level, _FULL) for level in levels)
    found = [
        _of(_run(terms, event(_day(day)), ccnl_id=ccnl_id), "0")[0] for day in (4, 24)
    ]

    assert found == _amounts(*expected)


def test_a_marriage_leave_across_the_change() -> None:
    """INPS pays its seven days once, at the pay of the day the leave starts.

    2,097.27 x 7 / 26 = 564.65, and 623.85 with the 9.49% of the worker.
    """
    leave = DisabilityPermitEvent(
        tuple(map(_day, range(12, 27))), kind=InsuredPermitKind.MARRIAGE
    )
    result = _run(
        (("C1", _FULL), ("C1", _HALF)),
        leave,
        ccnl_id="metalmeccanico-federmeccanica",
        category=WorkerCategory.OPERAIO,
    )

    assert _items(result) == {"0_abs": Decimal("623.85"), "0_inps": Decimal("564.65")}


_LEVEL_2 = (("4", _FULL), ("2", _FULL))
_UP = (("3", _FULL), ("2", _FULL))
_DOWN = (("2", _FULL), ("3", _FULL))


def _off(first: int, last: int) -> AbsenceEvent:
    """Return an unpaid absence from ``first`` to ``last``.

    Returns:
        The absence, eight hours for each Monday to Friday.
    """
    days = len(_weekdays(first, last))
    return AbsenceEvent(
        _day(first),
        Decimal(8 * days),
        end_date=_day(last),
        working_days=days,
        no_pay_due=True,
    )


@pytest.mark.parametrize(
    ("ccnl_id", "terms", "expected", "kept"),
    [
        (_COMMERCIO, _LEVEL_2, "2101.66", "0"),
        (_LOGISTICA, _UP, "2165.88", "10.41"),
        (_LOGISTICA, _DOWN, "2152.57", "10.35"),
        (_COMMERCIO, _RAISED, "1412.08", "0"),
    ],
)
def test_a_month_without_work_takes_off_all_its_pay(
    ccnl_id: str, terms: tuple[_Terms, ...], expected: str, kept: str
) -> None:
    """Absent from the 1st to the 30th: only the holiday of Sunday the 1st is paid.

    The pay is the mean by payable day, 12 before the change and 13 after in
    Commercio, 10 and 11 in Logistica: 1,858.00 and 2,326.59; 2,019.65 and
    2,298.80; 929.00 and 1,858.00.  The cents are of the single elements.  The
    EDR of 2021 of Logistica, 9.70 and 11.06, stays: the month pays a holiday.
    """
    result = _run(terms, _off(1, 30), ccnl_id=ccnl_id)
    earned = sum(
        i.amount
        for i in result.pay_items
        if i.kind.endswith("_earning") and not i.item_id.startswith("sunday_holiday")
    )

    assert _of(result, "0") == _amounts(expected)
    assert earned == Decimal(expected) + Decimal(kept)


@pytest.mark.parametrize(
    ("ccnl_id", "terms", "expected"),
    [
        (_COMMERCIO, _LEVEL_2, ("857.54", "1244.12")),
        (_LOGISTICA, _UP, ("918.03", "1247.85")),
        (_LOGISTICA, _DOWN, ("1044.91", "1107.66")),
        (_COMMERCIO, _RAISED, ("428.77", "983.31")),
    ],
)
def test_an_absence_takes_the_rest_beside_a_sickness(
    ccnl_id: str, terms: tuple[_Terms, ...], expected: tuple[str, str]
) -> None:
    """Sick to the 15th and absent from the 16th: together all the pay.

    Sickness takes 12/26 of 1,858.00 or 929.00 in Commercio and 10/22 of
    2,019.65 or 2,298.80 in Logistica, with cents rounded by component. The
    other absence takes the balance of 2,101.66, 2,165.88, 2,152.57 or 1,412.08.
    """
    sick = SicknessEpisode("s", _day(1), _day(15))
    result = _run(terms, sick, _off(16, 30), ccnl_id=ccnl_id)

    assert _of(result, "0_abs", "1") == _amounts(*expected)


def test_the_days_worked_beside_an_absence_keep_their_quota() -> None:
    """Calzaturiero, level 4 to 8: sick 2 to 12, absent 16 to 27, four days left.

    2,288.74 less two days at 77.150385 and two at 97.917308 is 1,938.60, less
    the 771.50 of ten sick days.  The 80 hours of the absence are worth more at
    level 8, 1,212.31, and less at the mean of the month.
    """
    result = _run(
        (("4", _FULL), ("8", _FULL)),
        SicknessEpisode("s", _day(2), _day(12)),
        _off(16, 27),
        ccnl_id="calzaturiero-assocalzaturifici",
    )

    assert _of(result, "0_abs", "1") == _amounts("771.50", "1167.10")


@pytest.mark.parametrize(
    ("levels", "last", "hours", "expected"),
    [
        (("4", "2"), 30, None, "977.09"),
        (("4", "2"), 31, 100, "1023.17"),
        (("2", "4"), 30, None, "818.68"),
        (("2", "4"), 31, 92, "764.64"),
        (("4", "4"), 30, None, "812.91"),
    ],
)
def test_the_hours_worked_beside_a_sickness_are_paid(
    levels: tuple[str, str], last: int, hours: int | None, expected: str
) -> None:
    """Terme art. 35, July 2026: sick 1 to 14, absent from the 15th, one day worked.

    8/173.33 is 76.212 at level 4 (1,651.24) and 92.146 at level 2 (1,996.46);
    the ten sick days take 762.12 or 921.46.  The month pays the mean:

    - 4 to 2, the 31st worked: 1,831.36 - 92.146 - 762.12 = 977.09;
    - 100 hours off in 13 days, half a day worked: 46.073 in place of 92.146;
    - 2 to 4, the 31st worked: 1,816.35 - 76.212 - 921.46 = 818.68;
    - 92 hours off, a day and a half: the 15th at 92.146 and half of 76.212;
    - level 4 all month: 1,651.24 - 76.212 - 762.12 = 812.91.
    """
    absence = AbsenceEvent(
        date(2026, 7, 15),
        Decimal(hours or 96),
        end_date=date(2026, 7, last),
        working_days=None if hours else 12,
        no_pay_due=hours is None,
    )
    result = _run(
        ((levels[0], _FULL), (levels[1], _FULL)),
        SicknessEpisode("s", date(2026, 7, 1), date(2026, 7, 14)),
        absence,
        ccnl_id="aziende-termali-federterme",
        month=7,
    )

    assert _of(result, "0_abs", "1") == _amounts(
        "762.12" if levels[0] == "4" else "921.46", expected
    )


@pytest.mark.parametrize(
    ("day", "expected"), [(11, "71.46"), (18, "35.73")], ids=["before", "after"]
)
def test_a_day_off_at_the_hours_of_its_day(day: int, expected: str) -> None:
    """From 40 to 20 hours on the 16th: a 26th of 1,858.00, then of 929.00."""
    event = AbsenceEvent(_day(day), Decimal(4), working_days=1)

    assert _of(_run(_REDUCED, event), "0") == _amounts(expected)
