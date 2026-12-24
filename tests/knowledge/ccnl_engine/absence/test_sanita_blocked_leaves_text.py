"""Comparto Sanità: the leaves the ente pays whole block a run that pays them short.

CCNL 27.10.2025 (pages of the PDF):

- Art. 39 c. 1 (p. 57): the three days a month of L. 104/1992.
- Art. 41 cc. 1 and 3 (pp. 61-62): the days of life-saving therapies are out of the
  comporto with "l'intero trattamento economico".
- Art. 44 cc. 2-4 (p. 64): "l'intera retribuzione" in the leave for maternity and
  paternity, in the first thirty days of parental leave, in thirty days a year of
  sickness of a child.

CCNL 2.11.2022 art. 53 c. 3 (p. 77): the leave of the victims of violence is paid
as the maternity.

The engine pays an INPS indemnity, an unpaid absence or the reduced sick pay in
their place: each of these runs has a blocker of its own and is not payable.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SicknessEpisode,
)
from tests.knowledge.ccnl_engine.sanita_cases import run

if TYPE_CHECKING:
    from ccnl_engine.events import WorkEvent
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")

_BASE = InpsSicknessBase(Decimal("2298.21"), Decimal("174.27"))
_BORN = date(2025, 6, 1)
_NONE_TAKEN = ParentalLeaveTaken(0, 0, 0)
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


def _absence(reason: str | None) -> AbsenceEvent:
    return AbsenceEvent(
        _WEEK[0],
        Decimal(36),
        end_date=_WEEK[-1],
        working_days=5,
        no_pay_due=False,
        suspends_accrual=False,
        reason=reason,
    )


def _sick(days_before: int, therapies: tuple[date, ...]) -> SicknessEpisode:
    first = _MARCH[0] - timedelta(days=days_before)
    return SicknessEpisode(
        "illness", first, _MARCH[-1], excluded_comporto_days=therapies
    )


@pytest.mark.parametrize(
    ("event", "variant"),
    [
        (MaternityLeaveEvent(_MARCH[0], _MARCH[-1], _BASE), "maternity_paid_by_ente"),
        (PaternityLeaveEvent(_WEEK, _BASE), "paternity_paid_by_ente"),
        (
            ParentalLeaveEvent(
                _WEEK[0], _WEEK[-1], _BORN, _NONE_TAKEN, parental_base_pay=_BASE
            ),
            "parental_paid_by_ente",
        ),
        (
            HourlyParentalLeaveEvent(
                tuple(LeaveHours(day, Decimal("3.6")) for day in _WEEK[:2]),
                _BORN,
                _NONE_TAKEN,
                Decimal("7.2"),
                parental_base_pay=_BASE,
            ),
            "parental_paid_by_ente",
        ),
        (
            GenderViolenceLeaveEvent(days=_WEEK, violence_base_pay=_BASE),
            "violence_leave_paid_by_ente",
        ),
        (DisabilityPermitEvent(_WEEK[:3]), "disability_permits_paid_by_ente"),
        (_absence("child_sickness"), "child_sickness_deducted"),
        (_sick(270, _MARCH[:10]), "life_saving_therapy_counted"),
        (_sick(540, _MARCH), "life_saving_therapy_counted"),
    ],
    ids=[
        "maternity",
        "paternity",
        "parental",
        "parental-by-the-hour",
        "violence",
        "law-104",
        "child-sickness",
        "therapy-at-90",
        "therapy-past-the-comporto",
    ],
)
def test_a_leave_the_ente_pays_whole_blocks_the_run(
    event: WorkEvent, variant: str
) -> None:
    """The run names the limitation and cannot be paid."""
    result = run(3, event)

    assert _blockers(result) == {variant}
    assert result.assurance.payability.value == "not_payable"


@pytest.mark.parametrize(
    "event",
    [_absence(None), _sick(270, ()), _sick(0, _MARCH)],
    ids=["unpaid-absence", "sickness-at-90", "therapy-in-the-first-nine-months"],
)
def test_a_run_the_text_pays_so_is_not_blocked(event: WorkEvent) -> None:
    """No limitation of the leaves for the other absences and full sick pay."""
    assert _blockers(run(3, event)) == set()
