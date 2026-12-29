"""Area Meccanica artigianato: the absences, the leaves and the fines.

EBNA print of 2026, PDF pages.

- Art. 54 (p. 180): the maternity "fino a garantire il 100% della retribuzione di
  fatto netta".  Art. 52 (p. 179): fifteen days of marriage "comprensiva di quanto
  corrisposto dall'INPS".  Art. 55: the recall to arms as the law pays it.
- Arts. 44 and 45 (pp. 174-175): 20 hours a year for the exams, 150 in three years.
- Art. 46 (p. 176) and Annex 1 (p. 255): training leave and rehabilitation, unpaid
  and out of the seniority.
- Art. 23 (p. 121): an unjustified absence, a fine of 5% to 20% of the pay lost, four
  hours of the minimum at most; art. 34 (p. 169): three hours of pay.
- Paid days: a bereavement, three (art. 43); the union hours, the exams; the 16 hours
  of training in three years (art. 48).

Level 4 in March 2026, hired in January 2020: 1,722.14 a month, 9.954566 an hour,
79.6365 a day of eight.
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
    DisciplinaryFineEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    OvertimeEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    HALF_TIME,
    crafts_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_BASE = InpsSicknessBase(Decimal("1722.14"), Decimal(0))
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _accrued(result: PeriodResult) -> tuple[list[Decimal], list[Decimal]]:
    return (
        [m.months for m in result.extra_months],
        [round(b.accrued, 2) for b in result.leave_balances],
    )


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
def test_the_month_of_maternity(category: WorkerCategory) -> None:
    """April: INPS 1,722.14 x 13 / 12 x 80%; the net of the month from the firm.

    1,722.14 - 1,492.52 / 0.9066 = 75.86; every accrual whole.
    The divisor is 1 - 0.0919 INPS - 0.0015 FSBA (10 employees).
    """
    leave = MaternityLeaveEvent(date(2026, 4, 1), date(2026, 4, 30), _BASE)
    result = crafts_run(leave, month=4, category=category)
    found = posted(result)

    assert found["evt0_inps"] == Decimal("1492.52")
    assert found["evt0_intg"] == Decimal("75.86")
    assert _accrued(result) == _accrued(crafts_run(month=4, category=category))


def test_the_parental_leave_has_inps_alone() -> None:
    """June, past the months at 80%: 1,722.14 x 13 / 12 x 30%."""
    leave = ParentalLeaveEvent(
        date(2026, 6, 1),
        date(2026, 6, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(90, 90, 0),
        single_parent=False,
        parental_base_pay=_BASE,
    )
    found = posted(crafts_run(leave, month=6))

    assert found["evt0_inps"] == Decimal("559.70")
    assert "evt0_intg" not in found


@pytest.mark.parametrize(
    ("category", "inps"), [(_OPERAIO, "463.65"), (_IMPIEGATO, "0")]
)
def test_the_marriage_leave(category: WorkerCategory, inps: str) -> None:
    """The month is paid whole; INPS refunds 7 / 26 of 1,722.14 of an operaio."""
    days = tuple(date(2026, 9, day) for day in range(7, 22))
    wedding = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    result = crafts_run(wedding, month=9, category=category)

    assert posted(result).get("evt0_inps", Decimal(0)) == Decimal(inps)
    assert result.period_gross - Decimal(inps) == Decimal("1722.14")


def test_a_month_of_recall_to_arms() -> None:
    """The month is not worked; INPS owes 1,722.14 x 13 / 12 = 1,865.65."""
    recall = MilitaryRecallEvent(date(2026, 3, 1), date(2026, 3, 31))
    found = posted(crafts_run(recall))

    assert found["evt0_abs"] == Decimal("1722.14")
    assert found["evt0_inps"] == Decimal("1865.65")


@pytest.mark.parametrize(
    ("kind", "before", "worker"),
    [
        (StudyPermitKind.RIGHT_TO_STUDY, 142, {}),
        (StudyPermitKind.RIGHT_TO_STUDY, 67, HALF_TIME),
        (StudyPermitKind.EXAM_PREPARATION, 12, {}),
    ],
    ids=["150-hours", "75-of-a-half-time", "20-hours-a-year"],
)
def test_the_hours_of_study(
    kind: StudyPermitKind, before: int, worker: dict[str, Any]
) -> None:
    """Eight hours to the last of the right stay in the month; one more does not."""

    def study(taken: int) -> StudyPermitEvent:
        return StudyPermitEvent(date(2026, 3, 10), kind, Decimal(8), Decimal(taken))

    whole = crafts_run(**worker).period_gross
    assert crafts_run(study(before), **worker).period_gross == whole
    with pytest.raises(InvalidInputError, match="the CCNL pays"):
        crafts_run(study(before + 1), **worker)


@pytest.mark.parametrize(
    ("fine", "absent", "withheld"),
    [("20", False, "20"), ("50", False, "29.86"), ("50", True, "38.31")],
    ids=["whole", "three-hours", "four-hours-of-an-absence"],
)
def test_the_most_of_a_fine(fine: str, withheld: str, *, absent: bool) -> None:
    """3 x 9.954566 = 29.86; 4 x 1,656.98 / 173 = 38.31; the gross does not move."""
    event = DisciplinaryFineEvent(
        date(2026, 3, 10),
        Decimal(fine),
        unjustified_absence=absent,
        absence_days=1 if absent else None,
    )
    result = crafts_run(event)

    assert result.period_gross == Decimal("1722.14")
    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]


def _june(reason: str | None, *, suspends: bool | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 6, 1),
        Decimal(8 * 22),
        end_date=date(2026, 6, 30),
        working_days=22,
        suspends_accrual=suspends,
        no_pay_due=True,
        reason=reason,
    )


@pytest.mark.parametrize(
    ("reason", "suspends"),
    [("drug_rehabilitation", None), ("training_leave", None), (None, True)],
    ids=["rehabilitation", "training", "after-the-comporto"],
)
def test_a_month_out_of_the_seniority(
    reason: str | None, *, suspends: bool | None
) -> None:
    """No pay, no thirteenth, no leave, no TFR."""
    result = crafts_run(_june(reason, suspends=suspends), month=6)

    assert posted(result)["evt0"] == Decimal("1722.14")
    assert [m.months for m in result.extra_months] == [Decimal(5)]
    assert [b.accrued for b in result.leave_balances if b.accrued] == []
    assert sum(amounts(result, "tfr"), Decimal(0)) == 0


@pytest.mark.parametrize(
    ("hours", "days", "last", "deducted"),
    [
        (Decimal(24), 3, 10, "238.91"),
        (Decimal(8), 1, 8, "79.64"),
        (Decimal(5), None, 8, "49.77"),
        (Decimal(16), 2, 9, "159.27"),
        (Decimal("0.5"), None, 8, "4.98"),
        (Decimal(10), None, 9, "99.55"),
        (Decimal(40), 5, 12, "398.18"),
    ],
    ids=[
        "bereavement",
        "return-or-exam",
        "union-officer",
        "training",
        "shift-meal",
        "assembly",
        "safety-representative",
    ],
)
def test_a_paid_leave_keeps_the_month_whole(
    hours: Decimal, days: int | None, last: int, deducted: str
) -> None:
    """The month is paid whole; the same time without a right is deducted."""
    unpaid = AbsenceEvent(
        date(2026, 6, 8),
        hours,
        end_date=date(2026, 6, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=True,
    )

    assert crafts_run(month=6).period_gross == Decimal("1722.14")
    assert posted(crafts_run(unpaid, month=6))["evt0"] == Decimal(deducted)


def test_the_rest_of_the_overtime_is_not_paid() -> None:
    """Art. 22 (p. 118): "del 20% quale riposo compensativo non retribuito".

    Ten hours of overtime, 124.43, are rested for two, 19.91; the ratei go on.
    """
    rest = AbsenceEvent(
        date(2026, 6, 8), Decimal(2), suspends_accrual=False, no_pay_due=True
    )
    overtime = OvertimeEvent(date(2026, 6, 4), Decimal(10))
    result = crafts_run(overtime, rest, month=6)
    found = posted(result)

    assert (found["evt0"], found["evt1"]) == (Decimal("124.43"), Decimal("19.91"))
    assert result.extra_months == crafts_run(month=6).extra_months


@pytest.mark.parametrize(("hours", "deducted"), [(8, "79.64"), (3, "29.86")])
def test_an_absence_comes_off_by_its_hours(hours: int, deducted: str) -> None:
    """Arts. 23 bis (p. 121) and 28 (p. 147): 9.954566 an hour, no day at a 26th."""
    absence = AbsenceEvent(
        date(2026, 3, 9), Decimal(hours), suspends_accrual=False, no_pay_due=True
    )

    assert posted(crafts_run(absence))["evt0"] == Decimal(deducted)


def test_a_disciplinary_suspension_takes_its_days_off() -> None:
    """Art. 34 (p. 169), three days at most: 24 x 9.954566; the thirteenth goes on."""
    suspension = AbsenceEvent(
        date(2026, 3, 9),
        Decimal(24),
        end_date=date(2026, 3, 11),
        working_days=3,
        suspends_accrual=False,
        no_pay_due=True,
        reason="disciplinary_suspension",
    )
    result = crafts_run(suspension)

    assert posted(result)["evt0"] == Decimal("238.91")
    assert result.extra_months == crafts_run().extra_months


@pytest.mark.parametrize(
    ("sector", "month", "hour"),
    [("orafi", "1727.57", "9.99"), ("restauro", "1888.71", "10.92")],
)
def test_a_suspension_the_firm_wants(sector: str, month: str, hour: str) -> None:
    """Art. 83 (p. 224): the month of the impiegati "non subiranno riduzioni".

    1,660.64 + 66.93 and 1,823.55 + 65.16, with no absence stated; an agreement that
    reduces it is stated as one, an hour at a 173rd.
    """
    worker: dict[str, Any] = {"sector": sector, "category": _IMPIEGATO}
    agreed = AbsenceEvent(
        date(2026, 3, 9), Decimal(1), suspends_accrual=False, no_pay_due=True
    )

    assert crafts_run(**worker).period_gross == Decimal(month)
    assert posted(crafts_run(agreed, **worker))["evt0"] == Decimal(hour)
