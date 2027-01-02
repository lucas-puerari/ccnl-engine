"""Sickness of the child and first day of a congedo straordinario, civil police.

An agente in March 2026 has 1,801.53 of stipend and 617.52 of pensionable
allowance, 2,419.05 a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")
_D = Decimal
_MONDAY = date(2026, 3, 9)


def _run(*events: AbsenceEvent, level: str = "AGENTE") -> PeriodResult:
    return commercio_run(
        *events, ccnl_id="forze-polizia-ordinamento-civile", level_code=level
    )


def _child(last: date, working: int, before: int, born: date) -> AbsenceEvent:
    return AbsenceEvent(
        _MONDAY,
        _D(6 * working),
        end_date=last,
        working_days=working,
        suspends_accrual=False,
        no_pay_due=False,
        reason="child_sickness",
        child_born_on=born,
        child_paid_days_before=before,
    )


@pytest.mark.parametrize(
    ("last", "working", "before", "born", "lost"),
    [
        pytest.param(date(2026, 3, 15), 5, 0, date(2023, 3, 16), "0", id="five-paid"),
        pytest.param(_MONDAY, 1, 4, date(2025, 1, 1), "0", id="fifth-of-the-year"),
        pytest.param(_MONDAY, 1, 5, date(2025, 1, 1), "80.63", id="sixth"),
        pytest.param(_MONDAY, 1, 0, date(2023, 3, 9), "80.63", id="past-three-years"),
    ],
)
def test_sickness_of_the_child(
    last: date, working: int, before: int, born: date, lost: str
) -> None:
    """D.P.R. 39/2018 art. 8 c. 3 p. 15: "cinque giorni lavorativi", until three.

    A week from Monday to Sunday holds five of them.  The days after them, and
    those of c. 4 from the third birthday, have no pay: 1,801.53 / 30 = 60.05 and
    617.52 / 30 = 20.58, each rounded, are 80.63.
    """
    event = _child(last, working, before, born)
    assert _run().paid_gross - _run(event).paid_gross == _D(lost)


def _first_day(last: date | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        _MONDAY,
        _D(6),
        end_date=last,
        working_days=1,
        suspends_accrual=False,
        no_pay_due=False,
        reason="extraordinary_leave_first_day",
    )


@pytest.mark.parametrize(
    ("level", "lost"), [("AGENTE", "26.88"), ("COMM_CAPO", "39.83")]
)
def test_first_day_of_an_extraordinary_leave(level: str, lost: str) -> None:
    """L. 537/1993 art. 3 c. 39: "tutti gli assegni, ridotti di un terzo".

    2,419.05 / 30 / 3 = 26.88; commissario capo 3,584.25 / 30 / 3 = 39.83.
    """
    event = _first_day()
    less = _run(level=level).paid_gross - _run(event, level=level).paid_gross
    assert less == _D(lost)


def test_only_the_first_day_is_stated() -> None:
    """The other days of the leave are paid whole and need no event."""
    with pytest.raises(InvalidInputError, match=r"covers 1 day\(s\), not the 2"):
        _run(_first_day(date(2026, 3, 10)))
