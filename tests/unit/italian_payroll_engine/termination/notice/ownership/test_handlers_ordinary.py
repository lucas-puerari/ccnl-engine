"""A resignation the change of ownership clause leaves to the ordinary notice.

Unionchimica art. 49: the quadri, within 90 days of the change.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.ownership.handlers import (
    ownership_change_effect,
)
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
    notice_of,
    notice_terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect

_ACT = date(2026, 3, 10)
_R = TerminationCause.RESIGNATION


def _effect(
    *,
    just_cause: bool = False,
    levels: tuple[str, ...] = ("D",),
    causes: tuple[TerminationCause, ...] = (TerminationCause.DISMISSAL,),
    seniority_stated: bool = True,
    ended: date = date(2026, 3, 31),
) -> EventEffect | None:
    chimica = notice_of("chimica-affini-pmi-unionchimica")
    assert chimica.ownership_change is not None
    rules = notice_of("poste-italiane-k700").model_copy(
        update={
            "ownership_change": chimica.ownership_change,
            "bands": (NoticeBand(levels=levels, causes=causes, days=30),),
            "starts": "day_after",
        }
    )
    changes: dict[str, object] = {} if seniority_stated else {"seniority": None}
    terms = notice_terms_of(
        rules=rules,
        category=WorkerCategory.QUADRO,
        just_cause=just_cause,
        **changes,
    )
    event = NoticeIndemnityEvent(_ACT, ownership_changed_on=date(2026, 3, 1))
    return ownership_change_effect(event, terms, ended, _R, handler_context(terms))


def test_the_clause_pays_a_part_of_the_notice_of_a_dismissal() -> None:
    """The base case the others leave: an indemnity of the clause."""
    effect = _effect()

    assert effect is not None
    assert [d.reason_code for d in effect.decisions] == [
        "ownership_change_indemnity_due"
    ]


def test_a_resignation_for_just_cause_is_owed_the_whole_indemnity() -> None:
    """The ordinary rules pay it, not the clause."""
    assert _effect(just_cause=True) is None


@pytest.mark.parametrize(
    ("levels", "ended"),
    [
        # No dismissal band of the level, and a notice of 30 days worked in
        # full: it ends on 9 April.
        (("other",), date(2026, 3, 31)),
        (("D",), date(2026, 4, 9)),
    ],
    ids=["no_band", "nothing_left"],
)
def test_without_a_notice_left_the_clause_pays_nothing(
    levels: tuple[str, ...], ended: date
) -> None:
    """The resignation follows the ordinary rules."""
    assert _effect(levels=levels, ended=ended) is None


def test_a_missing_service_is_asked_by_the_clause() -> None:
    """The band of the dismissal depends on it."""
    effect = _effect(seniority_stated=False)

    assert effect is not None
    assert effect.items == []
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == [
        ("notice_seniority_unknown", "seniority", True)
    ]
