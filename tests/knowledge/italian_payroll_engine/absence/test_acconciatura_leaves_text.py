"""Acconciatura: the leaves of parents and of a marriage, the study, the recall.

Renewal of 10 October 2022, PDF pages.

- Art. 32 (pp. 17-20): the maternity at the 80% of INPS, the ten days of the father
  at 100%, the parental leave at 30%, all "a carico dell'Inps" and advanced; two
  daily rests of an hour in the first year.
- Art. 44 (p. 21): "un congedo retribuito straordinario di 15 giorni consecutivi",
  for a civil union too, "per conto dell'Istituto Nazionale della Previdenza Sociale".

CCNL of 3 October 2011: art. 30 (p. 38), the recall to arms as the law pays it; art.
42 (p. 44), a fine of three hours of pay at most; art. 54 (p. 49), 150 hours of study
in three years, in proportion for a part time (art. 20, p. 26).  Renewal of 8
September 2014, art. 12 (p. 3): the injury in the probation takes the integration.

By hand, level 3 with three increments, 1,495.25 a month: an hour is 8.643064, a day
69.1445, an INPS day x 13 / 12 / 30 = 53.9951.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    StudyPermitEvent,
    StudyPermitKind,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_BASE = InpsSicknessBase(Decimal("1495.25"), Decimal(0))
_HALF: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def _run(*events: WorkEvent, month: int = 3, **worker: Any) -> PeriodResult:  # noqa: ANN401
    fields: dict[str, Any] = {
        "level_code": "3",
        "category": WorkerCategory.OPERAIO,
    } | worker
    return commercio_run(
        *events, month=month, ccnl_id="acconciatura-estetica-confartigianato", **fields
    )


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def _money(**paid: str) -> dict[str, Decimal]:
    return {k: Decimal(v) for k, v in paid.items()}


def _accrued(result: PeriodResult) -> tuple[list[Decimal], list[Decimal]]:
    return (
        [m.months for m in result.extra_months],
        [round(b.accrued, 2) for b in result.leave_balances],
    )


def test_the_month_of_maternity() -> None:
    """April: 30 x 53.9951 x 80%, and every accrual whole."""
    leave = MaternityLeaveEvent(date(2026, 4, 1), date(2026, 4, 30), _BASE)
    result = _run(leave, month=4)

    assert _items(result) == _money(abs="1495.25", inps="1295.88")
    assert _accrued(result) == _accrued(_run(month=4))


@pytest.mark.parametrize(
    ("before", "inps"), [(0, "1295.88"), (90, "485.96")], ids=["at-80", "at-30"]
)
def test_the_month_of_parental_leave(before: int, inps: str) -> None:
    """June: 30 x 53.9951, the 80% of the law in the first months, then 30%."""
    leave = ParentalLeaveEvent(
        date(2026, 6, 1),
        date(2026, 6, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(before, before, 0),
        single_parent=False,
        parental_base_pay=_BASE,
    )
    result = _run(leave, month=6)

    assert _items(result) == _money(abs="1495.25", inps=inps)
    assert _accrued(result) == _accrued(_run(month=6))


@pytest.mark.parametrize(
    ("days", "taken", "inps"),
    [(2, "69.14", "43.20"), (4, "138.29", "86.39")],
    ids=["one-day", "two-days"],
)
def test_the_parental_leave_by_the_half_day(days: int, taken: str, inps: str) -> None:
    """Art. 32 (p. 19): two halves of a day are an INPS day, 53.9951 x 80%."""
    hours = tuple(LeaveHours(date(2026, 3, 9 + n), Decimal(4)) for n in range(days))
    leave = HourlyParentalLeaveEvent(
        hours,
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        parental_base_pay=_BASE,
    )

    assert _items(_run(leave)) == _money(abs=taken, inps=inps)


def test_five_days_of_the_father() -> None:
    """5 x 53.9951 of INPS; forty hours come off, 340.35 and 5.38."""
    days = tuple(date(2026, 3, day) for day in range(2, 7))

    assert _items(_run(PaternityLeaveEvent(days, paternity_base_pay=_BASE))) == _money(
        abs="345.73", inps="269.98"
    )


def test_the_daily_rests_of_the_first_year() -> None:
    """Ten hours at 8.643064, all of INPS."""
    hours = tuple(LeaveHours(date(2026, 3, d), Decimal(2)) for d in range(2, 7))

    assert _items(_run(NursingRestEvent(hours, date(2025, 9, 1)))) == _money(
        abs="86.43", inps="86.43"
    )


@pytest.mark.parametrize(
    ("worker", "paid"),
    [
        ({}, _money(abs="402.57", inps="402.57")),
        ({"level_code": "2", "category": WorkerCategory.IMPIEGATO}, {}),
    ],
    ids=["operaio", "impiegato"],
)
def test_the_marriage_leave(worker: dict[str, Any], paid: dict[str, Decimal]) -> None:
    """The month is paid whole; INPS refunds 7 / 26 of 1,495.25 of an operaio."""
    days = tuple(date(2026, 9, day) for day in range(7, 22))
    wedding = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    result = _run(wedding, month=9, **worker)

    assert _items(result) == paid
    assert result.period_gross - paid.get("inps", Decimal(0)) == (
        _run(month=9, **worker).period_gross
    )


def test_a_month_of_recall_to_arms() -> None:
    """The month is not worked; INPS owes at least 1,495.25 x 13 / 12."""
    recall = MilitaryRecallEvent(date(2026, 3, 1), date(2026, 3, 31))
    found = _items(_run(recall))

    assert found["abs"] == Decimal("1495.25")
    assert found["inps"] >= Decimal("1619.85")


@pytest.mark.parametrize(
    ("before", "worker"), [(142, {}), (67, _HALF)], ids=["full-time", "half-time"]
)
def test_the_hours_of_study(before: int, worker: dict[str, Any]) -> None:
    """Eight hours to the 150th, or the 75th, stay in the month; one more does not."""

    def study(taken: int) -> StudyPermitEvent:
        return StudyPermitEvent(
            date(2026, 3, 10),
            StudyPermitKind.RIGHT_TO_STUDY,
            Decimal(8),
            Decimal(taken),
        )

    assert _run(study(before), **worker).period_gross == _run(**worker).period_gross
    with pytest.raises(InvalidInputError, match="the CCNL pays"):
        _run(study(before + 1), **worker)


@pytest.mark.parametrize(
    ("fine", "withheld"), [("20", "20"), ("100", "25.93")], ids=["whole", "cut"]
)
def test_the_most_of_a_fine(fine: str, withheld: str) -> None:
    """3 x 8.643064 = 25.93."""
    result = _run(DisciplinaryFineEvent(date(2026, 3, 10), Decimal(fine)))

    assert result.period_gross == Decimal("1495.25")
    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]


def test_the_injury_in_the_probation() -> None:
    """The same waiting days and the same difference as after it."""
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31))
    hired = date(2026, 1, 1)
    trial, past = (
        _items(
            _run(injury, employment_period=EmploymentPeriod(hired, probation_until=end))
        )
        for end in (date(2026, 3, 31), None)
    )

    assert trial == past
    assert trial["crnz"] == Decimal("204.21")
