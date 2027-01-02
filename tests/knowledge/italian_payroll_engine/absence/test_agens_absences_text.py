"""Railway agreement of 22 May 2025, arts. 8-11, 31-42, 57 and 65: the absences.

Level C2 from June 2026 has 2,074.62 and 64.00 of professional pay: a day of 1/26
is 82.2546.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    NursingRestEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import PeriodState, Weekday
from tests.knowledge.italian_payroll_engine.agens_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")


@pytest.mark.parametrize(
    ("reason", "hours"),
    [
        ("bereavement", "22.8"),
        ("serious_family_illness", "22.8"),
        ("study_exam", "22.8"),
        ("union_officer", "22.8"),
        ("union_assembly", "2"),
        ("safety_representative", "8"),
        ("relocation_move", "15.2"),
        ("precautionary_suspension", "22.8"),
    ],
)
def test_a_paid_absence_keeps_the_month_whole(reason: str, hours: str) -> None:
    """Art. 42 (p. 99), 39 (p. 97), 8, 10 and 11 (pp. 14-16), 78 and 65.

    Days of 7.6 hours: nothing is taken off 2,138.62.
    """
    event = AbsenceEvent(date(2026, 9, 8), Decimal(hours), reason=reason)

    result = run(events=(event,))

    assert result.unpaid_absence_deduction == Decimal(0)
    assert result.period_gross == Decimal("2138.62")


@pytest.mark.parametrize(
    ("first", "last", "days", "taken_off"),
    [
        (date(2026, 9, 8), date(2026, 9, 8), 1, "82.25"),
        (date(2026, 9, 7), date(2026, 9, 10), 4, "329.02"),
        (date(2026, 9, 7), date(2026, 9, 16), 8, "658.04"),
    ],
    ids=["one-day", "four-days", "ten-days"],
)
def test_a_suspension_without_pay(
    first: date, last: date, days: int, taken_off: str
) -> None:
    """Art. 57 point 1 d (p. 110), one to ten days: 2,138.62 / 26 a working day.

    Ten days of the calendar from Monday 7 September hold eight of them.
    """
    event = AbsenceEvent(
        first,
        Decimal("7.6") * days,
        end_date=last,
        working_days=days,
        reason="disciplinary_suspension",
    )

    assert run(events=(event,)).unpaid_absence_deduction == Decimal(taken_off)


@pytest.mark.parametrize(
    ("level", "cap"), [("C2", "53.47"), ("Q1", "78.88")], ids=["c2", "q1"]
)
def test_a_fine_stops_at_four_hours(level: str, cap: str) -> None:
    """Art. 57 point 1 c (p. 110): four hours of the pay without art. 71.

    C2 4 x 2,138.62 / 160; Q1 4 x 3,155.09 / 160, without the 250.00.
    """
    fine = DisciplinaryFineEvent(date(2026, 9, 8), amount=Decimal(200))

    assert run(level).period_net - run(level, events=(fine,)).period_net == Decimal(cap)


def test_leave_after_the_illness_has_no_pay_and_no_accrual() -> None:
    """Art. 31 point 9 (p. 84): "non è considerato utile ad alcun effetto"."""
    event = AbsenceEvent(
        date(2026, 9, 1),
        Decimal("167.2"),
        end_date=date(2026, 9, 30),
        working_days=22,
        reason="unpaid_health_leave",
    )

    result = run(events=(event,))

    assert result.period_gross - result.unpaid_absence_deduction == Decimal(0)
    assert sum(i.amount for i in result.pay_items if i.kind == "tfr_accrual_item") == 0
    assert not any(b.accrued_twelfths for b in result.leave_balances)


def test_the_leave_for_the_wedding_is_paid_whole() -> None:
    """Art. 42 point 2 c (p. 99): fifteen calendar days at the ordinary pay."""
    days = tuple(date(2026, 9, day) for day in range(7, 22))
    event = DisabilityPermitEvent(days=days, kind=InsuredPermitKind.MARRIAGE)

    assert run(events=(event,)).period_gross == Decimal("2138.62")


def _ill(first: date, *, serious: bool, last: date = date(2026, 9, 30)) -> PeriodResult:
    episode = SicknessEpisode(
        "one", first, last, serious_illness=serious, hospital_stays=()
    )
    return run(
        hired=date(2015, 1, 1),
        events=(episode,),
        worker={"weekly_rest_day": Weekday.SUNDAY},
    )


@pytest.mark.parametrize(
    ("first", "serious", "pay"),
    [
        (date(2025, 11, 1), False, "1828.70"),
        (date(2025, 9, 1), False, "1142.94"),
        (date(2025, 11, 1), True, "2285.87"),
        (date(2024, 10, 1), True, "1600.11"),
    ],
    ids=["eleventh-month", "thirteenth-month", "serious-11", "serious-24"],
)
def test_a_month_of_a_long_illness(first: date, serious: bool, pay: str) -> None:
    """Art. 31 points 6 and 8 (p. 83), September 2026, the INPS days all used.

    Five increments: 2,074.62 + 147.25 + 64.00 = 2,285.87.  80% in the eleventh
    month and 50% in the thirteenth; a serious illness 100% for eighteen months
    and then 70%.
    """
    (decision,) = [
        d for d in _ill(first, serious=serious).decisions if d.capability == "sickness"
    ]

    assert decision.amount == Decimal(pay)


def test_the_first_month_of_an_illness_keeps_the_net() -> None:
    """Art. 31 point 6 (p. 83): the whole net for the first nine months."""
    well = run(hired=date(2015, 1, 1))

    assert _ill(date(2026, 9, 1), serious=False).period_net == well.period_net


_WEEK = tuple(date(2026, 9, day) for day in range(7, 12))
_PAY = InpsSicknessBase(Decimal("2138.62"), recurring_annual=Decimal(0))


@pytest.mark.parametrize(
    ("event", "inps"),
    [
        (
            DisabilityPermitEvent(days=_WEEK[:3], kind=InsuredPermitKind.DISABILITY),
            "246.76",
        ),
        (
            NursingRestEvent(
                hours=tuple(LeaveHours(day, Decimal(2)) for day in _WEEK),
                child_born_on=date(2026, 3, 1),
            ),
            "133.66",
        ),
        (GenderViolenceLeaveEvent(days=_WEEK, violence_base_pay=_PAY), "415.84"),
    ],
    ids=["law-104", "nursing", "violence"],
)
def test_the_leaves_of_the_law_are_advanced_for_inps(
    event: WorkEvent, inps: str
) -> None:
    """Art. 45 points 3-4, 33 point 5.5 and 46 (pp. 89, 101-103): INPS, in full.

    Three days at 2,138.62 / 26, ten hours at 2,138.62 / 160 and five days at
    2,138.62 x 14 / 12 / 30 = 83.17.
    """
    result = run(events=(event,))

    (paid,) = [i.amount for i in result.pay_items if i.item_id.endswith("_inps")]
    assert paid == Decimal(inps)
    assert not [i for i in result.pay_items if i.item_id.endswith("_intg")]


@pytest.mark.parametrize(
    ("before", "last", "pay"),
    [
        ((date(2025, 8, 1), date(2026, 6, 30)), (date(2026, 7, 15), 30), "1142.94"),
        ((date(2025, 8, 1), date(2026, 6, 30)), (date(2026, 8, 2), 10), "70.33"),
        ((date(2025, 8, 1), date(2026, 6, 30)), (date(2026, 8, 2), 11), "465.97"),
        ((date(2025, 8, 1), date(2026, 7, 31)), (date(2026, 8, 3), 30), "0.00"),
    ],
    ids=["over-forty", "forty", "forty-one", "begun-after-the-end"],
)
def test_the_last_of_several_illnesses(
    before: tuple[date, date], last: tuple[date, int], pay: str
) -> None:
    """Art. 31 point 6 (p. 83): fifteen months "di durata superiore a 40 giorni".

    The first illness has 334 days, so the twelve months end on 14 August or on 1
    September.  September at 2,285.87: a whole month at 50%; 2,285.87 / 26 x 80% for
    the 1st alone, when the illness ends on its fortieth day; with one day more, nine
    working days at 50% too, 87.92 x (0.8 + 4.5).  An illness begun after the twelve
    months was not in course as they ended.
    """
    first, until = last
    opening = PeriodState.zero()
    past = (SicknessEpisode("old", *before, hospital_stays=()),)
    episode = SicknessEpisode("last", first, date(2026, 9, until), hospital_stays=())
    result = run(
        hired=date(2015, 1, 1),
        events=(episode,),
        worker={"weekly_rest_day": Weekday.SUNDAY},
        opening=replace(
            opening, accrual=replace(opening.accrual, sickness_episodes=past)
        ),
    )

    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.amount == Decimal(pay)
