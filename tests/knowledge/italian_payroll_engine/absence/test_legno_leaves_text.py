"""Legno arredamento: paid leaves of the family, of violence and of study.

Renewal of 3 September 2026, art. 33: F (PDF p. 33) the ten days of paternity
and "ulteriori 2 giorni", G (p. 34) after the three months of the law "un
ulteriore periodo di permesso retribuito della durata di due mesi", counted as
60 days.  CCNL of 2020, art. 42 (p. 47): 16 calendar days for a marriage or a
civil union at the normal pay, "dedotto quanto corrisposto dall'Istituto".
CCNL of 2010, art. 45 (p. 93): 150 paid hours of study in three years.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    PaternityLeaveEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.legno_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_IMPIEGATO = WorkerCategory.IMPIEGATO
_WEEK = tuple(date(2026, 10, d) for d in range(5, 10))
_TWO_WEEKS = (*_WEEK, *(date(2026, 10, d) for d in range(12, 17)))
_BASE = InpsSicknessBase(Decimal("2333.39"), Decimal(0), 26)


def _item(result: PeriodResult, ending: str) -> Decimal:
    found = [i.amount for i in result.pay_items if i.item_id.endswith(ending)]
    return sum(found, Decimal(0))


def test_two_more_months_after_violence() -> None:
    """Past the 90 days of INPS: five days whole, 2,333.39 x 5 / 26 = 448.73."""
    leave = GenderViolenceLeaveEvent(
        days=_WEEK, days_taken_before=Decimal(90), violence_base_pay=_BASE
    )
    result = month("AS2", (2026, 10), leave, category=_IMPIEGATO)

    assert _item(result, "_own") == Decimal("448.73")
    assert _item(result, "_inps") == 0


def test_the_two_months_end() -> None:
    """60 days of the firm after the 90: nobody pays the days after 150."""
    leave = GenderViolenceLeaveEvent(
        days=_WEEK, days_taken_before=Decimal(150), violence_base_pay=_BASE
    )

    with pytest.raises(InvalidInputError, match="past the 90 days"):
        month("AS2", (2026, 10), leave, category=_IMPIEGATO)


@pytest.mark.parametrize(("more", "firm"), [(0, "0"), (2, "179.49")])
def test_two_more_days_of_paternity(more: int, firm: str) -> None:
    """The firm pays days 11 and 12: 2,333.39 x 2 / 26 = 179.49."""
    days = (*_TWO_WEEKS, date(2026, 10, 19), date(2026, 10, 20))[: 10 + more]
    result = month("AS2", (2026, 10), PaternityLeaveEvent(days), category=_IMPIEGATO)

    assert _item(result, "_own") == Decimal(firm)


def test_a_marriage_keeps_the_whole_pay() -> None:
    """16 days from 7 September: the seven of INPS are off and given back.

    AS1: 2,257.04 x 7 / 26 = 607.66, advanced by the firm for INPS; the other
    days stay inside the pay of the month.
    """
    days = tuple(date(2026, 9, 7) + timedelta(n) for n in range(16))
    leave = DisabilityPermitEvent(kind=InsuredPermitKind.MARRIAGE, days=days)
    result = month("AS1", (2026, 9), leave)

    assert _item(result, "_abs") == Decimal("607.66")
    assert _item(result, "_inps") == Decimal("607.66")


def test_150_hours_of_study() -> None:
    """Twenty hours inside the pay; twenty after 140 taken are too many."""
    day, study = date(2026, 9, 9), StudyPermitKind.RIGHT_TO_STUDY
    first = StudyPermitEvent(day, study, Decimal(20))
    later = StudyPermitEvent(day, study, Decimal(20), Decimal(140))

    gross = month("AS1", (2026, 9), first).period_gross
    assert gross == month("AS1", (2026, 9)).period_gross
    with pytest.raises(InvalidInputError, match="10 left of the 150"):
        month("AS1", (2026, 9), later)
