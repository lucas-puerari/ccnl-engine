"""Comparto Sanità: a life-saving therapy blocks a run that pays it short.

CCNL 27.10.2025 art. 41 cc. 1 and 3 (PDF pp. 61-62): the days of life-saving
therapies are out of the comporto with "l'intero trattamento economico".  The
engine counts them, so past the ninth month it pays the reduced sick pay in
their place: that run has a blocker of its own and is not payable.

The permits of L. 106/2025 and the marriage leave are no leave of the
agreement INPS would pay a public employee: those runs have no clause.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    InsuredPermitKind,
    LeaveHours,
    SicknessEpisode,
)
from tests.knowledge.ccnl_engine.sanita_cases import run

if TYPE_CHECKING:
    from ccnl_engine.events import WorkEvent
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")

_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_MARCH = tuple(date(2026, 3, day) for day in range(1, 32))


def _blockers(result: PeriodResult) -> set[str]:
    """Return the open limitations that block the run.

    Returns:
        Their variants, less the renewal of 2025-2027, open in every run.
    """
    found = {
        b.detail.removeprefix("sanita-aran/")
        for b in result.assurance.blockers
        if b.code.value == "open_limitation"
    }
    return found - {"renewal_2025_2027_not_modelled"}


def _absence() -> AbsenceEvent:
    return AbsenceEvent(
        _WEEK[0],
        Decimal(36),
        end_date=_WEEK[-1],
        working_days=5,
        no_pay_due=False,
        suspends_accrual=False,
    )


def _sick(days_before: int, therapies: tuple[date, ...]) -> SicknessEpisode:
    first = _MARCH[0] - timedelta(days=days_before)
    return SicknessEpisode(
        "illness", first, _MARCH[-1], excluded_comporto_days=therapies
    )


@pytest.mark.parametrize(
    "event",
    [_sick(270, _MARCH[:10]), _sick(540, _MARCH)],
    ids=["therapy-at-90", "therapy-past-the-comporto"],
)
def test_a_therapy_paid_short_blocks_the_run(event: WorkEvent) -> None:
    """The run names the limitation and cannot be paid."""
    result = run(3, event)

    assert _blockers(result) == {"life_saving_therapy_counted"}
    assert result.assurance.payability.value == "not_payable"


@pytest.mark.parametrize(
    "event",
    [
        DisabilityPermitEvent(
            (),
            hours=(LeaveHours(_WEEK[0], Decimal(3)),),
            kind=InsuredPermitKind.MEDICAL,
        ),
        DisabilityPermitEvent(_WEEK, kind=InsuredPermitKind.MARRIAGE),
    ],
    ids=["medical-permits", "marriage-leave"],
)
def test_a_leave_without_a_clause_is_never_an_inps_indemnity(event: WorkEvent) -> None:
    """Nothing is posted, and the run says the clause is not read."""
    result, worked = run(3, event), run(3)

    assert [i.amount for i in result.pay_items] == [i.amount for i in worked.pay_items]
    assert "public_leave_clause_unread" in {i.code for i in result.issues}
    assert result.assurance.payability.value == "not_payable"


@pytest.mark.parametrize(
    "event",
    [_absence(), _sick(270, ()), _sick(0, _MARCH)],
    ids=["unpaid-absence", "sickness-at-90", "therapy-in-the-first-nine-months"],
)
def test_a_run_the_text_pays_so_is_not_blocked(event: WorkEvent) -> None:
    """No limitation of the leaves for the other absences and full sick pay."""
    assert _blockers(run(3, event)) == set()
