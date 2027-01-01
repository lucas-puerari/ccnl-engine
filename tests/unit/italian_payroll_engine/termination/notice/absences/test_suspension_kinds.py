"""The absences that suspend a notice, and the causes they suspend it for.

AGIDAE art. 87 c. 2: "La sopravvenuta malattia interrompe il preavviso":
sickness alone, not the work injury.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.termination.notice.absences.rules import (
    notice_absences,
    open_absences,
)
from italian_payroll_engine.termination.notice.types import NoticeAbsence

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("scuole-private-agidae")


_CCNL = "scuole-private-agidae"
_SPAN = (date(2026, 3, 20), date(2026, 3, 24))


def _ctx(cause: TerminationCause | None = None) -> RunContext:
    episode = SicknessEpisode("s", *_SPAN)
    return cast(
        "RunContext",
        SimpleNamespace(
            opening=SimpleNamespace(
                accrual=SimpleNamespace(sickness_episodes=(episode,))
            ),
            request=SimpleNamespace(
                events=(),
                employment_period=SimpleNamespace(ended_by=cause) if cause else None,
            ),
        ),
    )


@pytest.mark.parametrize(
    ("cause", "expected"),
    [
        (TerminationCause.DISMISSAL, (_SPAN,)),
        (TerminationCause.RESIGNATION, ()),
        (None, ()),
    ],
)
def test_a_clause_on_dismissal_leaves_a_resignation_alone(
    cause: TerminationCause | None, expected: tuple[tuple[date, date], ...]
) -> None:
    """Orafi: sickness suspends the notice "nel caso di licenziamento"."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice.model_copy(
        update={
            "suspended_on": (TerminationCause.DISMISSAL,),
            "suspended_by": (NoticeAbsence.SICKNESS,),
        }
    )

    assert notice_absences(_ctx(cause), rules) == expected


@pytest.mark.parametrize(
    ("left_open", "expected"),
    [pytest.param(True, (_SPAN,), id="open"), pytest.param(False, (), id="closed")],
)
def test_a_clause_that_leaves_the_resignation_open(
    left_open: bool,
    expected: tuple[tuple[date, date], ...],
) -> None:
    """Confapi art. 75: the days not worked, without saying of which notice."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice.model_copy(
        update={
            "suspended_on": (TerminationCause.DISMISSAL,),
            "suspended_by": (NoticeAbsence.SICKNESS,),
            "open_on_resignation": left_open,
        }
    )

    assert open_absences(_ctx(TerminationCause.RESIGNATION), rules) == expected


def test_no_rules_no_absences() -> None:
    """A CCNL without a notice suspends nothing."""
    ctx = _ctx(TerminationCause.DISMISSAL)

    assert notice_absences(ctx, None) == open_absences(ctx, None) == ()
