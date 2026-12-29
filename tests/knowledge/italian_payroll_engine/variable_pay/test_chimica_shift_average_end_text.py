"""Chimica: the average shift premium in the notice, the ferie left, the maternity.

Text of 19 July 2018.  Art. 10 (PDF p. 54) names none of the three, so each amount is
our reading of another clause:

- art. 41 (p. 97), "un'indennità pari all'importo della retribuzione", with art. 2121
  c.c., "ogni altro compenso di carattere continuativo";
- art. 13 c. 10 (p. 58): the ferie left "nella misura della retribuzione globale di
  fatto in atto al momento della liquidazione";
- art. 32 (p. 90): "fino a raggiungere il 100% della normale retribuzione globale di
  fatto".

D1, 2,420.26; the 3x7 adds 18%, 435.6468: 2,855.9068 a month.

- Notice of an impiegato, a month and a half with the twelfth of the tredicesima:
  2,855.9068 x 1.5 x 13 / 12 = 4,640.85; of an operaio, 15 days, 1,546.95.
- Ferie of September, 20 / 12 of a day of 8 / 175: 130.5557 x 1.6667 = 217.59, of a day
  worker 110.6405 x 1.6667 = 184.40.
- Maternity: 435.65 a month more; from the 1st to the 15th, 11 days of 8 hours,
  435.6468 x 88 / 175 = 219.07; past the fifth month nothing.

Abrasivi (p. 213), 2,166.50 and a day of 1 / 21.625.  3x7, 15%, 324.975: notice
4,048.65, ferie 192.02, maternity 324.98.  Two shifts, 1.5%, 32.4975, out of the
tredicesima: notice 1.5 x (2,166.50 x 13 / 12 + 32.4975) = 3,569.31, ferie 169.48,
maternity 32.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    NoticeIndemnityEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.chimica_cases import HIRED, month
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_CYCLE, _TWO = "turno_3x7", "due_turni"
_END = date(2026, 9, 30)
_OFFICE, _MANUAL = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO


def _notice(result: PeriodResult) -> Decimal:
    (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))
    return paid


@pytest.mark.parametrize(
    ("sector", "role", "category", "paid"),
    [
        pytest.param("chimica", _CYCLE, _OFFICE, "4640.85", id="D1-3x7"),
        pytest.param("chimica", _CYCLE, _MANUAL, "1546.95", id="D1-3x7-operaio"),
        pytest.param("chimica", None, _OFFICE, "3932.92", id="D1-day-work"),
        pytest.param("abrasivi", _CYCLE, _OFFICE, "4048.65", id="abrasivi-3x7"),
        pytest.param("abrasivi", _TWO, _OFFICE, "3569.31", id="abrasivi-2x5"),
    ],
)
def test_the_notice_indemnity_holds_the_average(
    sector: str, role: str | None, category: WorkerCategory, paid: str
) -> None:
    """Dismissed on 30 September, on the shifts of that day."""
    result = month(
        9,
        sector=sector,
        events=(NoticeIndemnityEvent(_END),),
        ended=_END,
        employment={
            "category": category,
            "roles": frozenset() if role is None else frozenset({role}),
        },
    )

    assert _notice(result) == Decimal(paid)


@pytest.mark.parametrize(
    ("sector", "role", "paid"),
    [
        pytest.param(None, _CYCLE, "217.59", id="3x7"),
        pytest.param(None, None, "184.40", id="day-work"),
        pytest.param("abrasivi", _CYCLE, "192.02", id="abrasivi-3x7"),
        pytest.param("abrasivi", _TWO, "169.48", id="abrasivi-2x5"),
    ],
)
def test_the_ferie_left_hold_the_average(
    sector: str | None, role: str | None, paid: str
) -> None:
    """The ferie that matured in September, paid at the end."""
    roles = frozenset() if role is None else frozenset({role})
    result = month(9, sector=sector, ended=_END, employment={"roles": roles})

    assert amount(result, "leave_ferie_2026-09-regular") == Decimal(paid)


def test_the_ferie_left_of_a_part_timer() -> None:
    """Twenty hours of forty: half of 217.5929, 108.80."""
    half = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
        "roles": frozenset({_CYCLE}),
    }
    result = month(9, ended=_END, employment=half)

    assert amount(result, "leave_ferie_2026-09-regular") == Decimal("108.80")


def test_the_permits_left_do_not_hold_the_average() -> None:
    """Art. 12 has no base of its own: the hours of ROL as for day work."""
    shifts, day = (
        month(9, ended=_END, employment={"roles": roles})
        for roles in (frozenset({_TWO}), frozenset[str]())
    )

    left = "leave_rol_2026-09-regular"
    assert amount(shifts, left) == amount(day, left) > 0


def _leave(
    first: date, last: date, base: InpsSicknessBase | None = None
) -> MaternityLeaveEvent:
    return MaternityLeaveEvent(first, last, maternity_base_pay=base)


@pytest.mark.parametrize(
    ("sector", "role", "leave", "more"),
    [
        pytest.param(None, _CYCLE, _leave(date(2026, 9, 1), _END), "435.65", id="3x7"),
        pytest.param(
            None,
            _CYCLE,
            _leave(date(2026, 9, 1), date(2026, 9, 15)),
            "219.07",
            id="half-a-month",
        ),
        pytest.param(
            None, _CYCLE, _leave(date(2026, 4, 1), _END), "0", id="sixth-month"
        ),
        pytest.param(
            "abrasivi",
            _CYCLE,
            _leave(date(2026, 9, 1), _END),
            "324.98",
            id="abrasivi-3x7",
        ),
        pytest.param(
            "abrasivi", _TWO, _leave(date(2026, 9, 1), _END), "32.50", id="abrasivi-2x5"
        ),
    ],
)
def test_a_month_of_maternity_holds_the_average(
    sector: str | None, role: str, leave: MaternityLeaveEvent, more: str
) -> None:
    """What the shifts add to the pay of September."""
    shifts, day = (
        month(9, sector=sector, events=(leave,), employment={"roles": roles})
        for roles in (frozenset({role}), frozenset[str]())
    )

    assert shifts.period_gross - day.period_gross == Decimal(more)


def test_the_premiums_in_the_inps_base_are_not_paid_twice() -> None:
    """The month before with 435.65 of premiums: INPS pays more, the firm less.

    80% of 2,855.91 with its twelfth of the tredicesima, 237.99, for 30 days of 30 is
    2,475.12: the top-up is 2,855.9068 - 2,475.12 = 380.79, the two 2,855.91.
    """
    base = InpsSicknessBase(Decimal("2855.91"), Decimal(0))
    result = month(
        9,
        events=(_leave(date(2026, 9, 1), _END, base),),
        employment={"roles": frozenset({_CYCLE}), "category": _OFFICE},
    )

    assert amount(result, "2026-09-regular_evt0_intg") == Decimal("380.79")
    assert amount(result, "2026-09-regular_evt0_inps") == Decimal("2475.12")


def test_a_resignation_owes_the_same_pay() -> None:
    """Art. 2118 c.c.: half the term, 22 days, on 3,093.8990 a month."""
    left = EmploymentPeriod(HIRED, _END, TerminationCause.RESIGNATION, just_cause=False)
    result = month(
        9,
        sector="chimica",
        events=(NoticeIndemnityEvent(_END, withheld_from_worker=True),),
        employment={
            "category": _OFFICE,
            "roles": frozenset({_CYCLE}),
            "employment_period": left,
        },
    )

    owed = amount(result, "notice_worker_debt_2026-09-regular")
    assert owed == Decimal("2268.86")
