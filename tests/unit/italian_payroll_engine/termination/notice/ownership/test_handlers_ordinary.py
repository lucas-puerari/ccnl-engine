"""A resignation the change of ownership clause leaves to the ordinary notice.

Unionchimica art. 49: the quadri, within 90 days of the change.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.ownership.handlers import (
    ownership_change_effect,
)
from italian_payroll_engine.termination.notice.types import NoticeStart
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
    changed_on: date | None = date(2026, 3, 1),
    starts: NoticeStart = NoticeStart.DAY_AFTER,
    band_roles: tuple[str, ...] = (),
) -> EventEffect | None:
    chimica = notice_of("chimica-affini-pmi-unionchimica")
    assert chimica.ownership_change is not None
    rules = notice_of("poste-italiane-k700").model_copy(
        update={
            "ownership_change": chimica.ownership_change,
            "bands": (
                NoticeBand(levels=levels, causes=causes, days=30, roles=band_roles),
            ),
            "starts": starts,
        }
    )
    changes: dict[str, object] = {} if seniority_stated else {"seniority": None}
    terms = notice_terms_of(
        rules=rules,
        category=WorkerCategory.QUADRO,
        just_cause=just_cause,
        **changes,
    )
    event = NoticeIndemnityEvent(_ACT, ownership_changed_on=changed_on)
    return ownership_change_effect(event, terms, ended, _R, handler_context(terms))


@pytest.mark.parametrize(
    ("changed_on", "covered"),
    [
        (date(2026, 3, 1), True),
        (_ACT - timedelta(days=90), True),
        (_ACT - timedelta(days=91), False),
        (None, False),
    ],
    ids=["within_window", "last_eligible_day", "after_window", "unstated_change"],
)
def test_the_clause_pays_a_part_of_the_notice_of_a_dismissal(
    changed_on: date | None, covered: bool
) -> None:
    """The base case the others leave: an indemnity of the clause.

    Unionchimica art. 49 counts 90 days through the act of resignation.
    """
    effect = _effect(changed_on=changed_on)

    if not covered:
        assert effect is None
        return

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


def test_the_dismissal_start_gap_increases_the_indemnity() -> None:
    """The band starts on 16 March, five days after the default start.

    Thirty days plus five waiting days are worth 35/30 months. A third of
    2,000 x 14 / 12 x 35 / 30 rounds to 907.41 euros.
    """
    expected = Decimal("907.41")
    effect = _effect(starts=NoticeStart.FIRST_OR_SIXTEENTH_WITH_GAP)

    assert effect is not None
    (item,) = effect.items
    assert item.amount == expected


def test_the_clause_asks_for_the_role_that_selects_the_dismissal_band() -> None:
    """The resignation clause cannot price the role-specific dismissal notice."""
    effect = _effect(band_roles=("supervisor",))

    assert effect is not None
    assert effect.items == []
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == [
        ("notice_roles_unknown", "roles", True)
    ]


def test_the_indemnity_posts_to_cash_earnings_under_its_own_policy() -> None:
    """A 30-day band pays a third of 2,000 x 14 / 12, rounded to cents."""
    expected = PostingIntent(
        entry_id="ownership_change_notice-1",
        source_item_id="notice-1",
        pay_item_kind="ownership_change_indemnity_item",
        account=AccountKind.CASH_EARNINGS,
        amount=Decimal("777.78"),
        policy_decision_id="it/earning/ownership_change_indemnity",
    )
    effect = _effect()

    assert effect is not None
    assert effect.intents == [expected]


def test_the_final_decision_records_the_inputs_and_source_of_the_indemnity() -> None:
    """The award records the dates and pay basis for Unionchimica art. 49."""
    inputs = {
        "received_on": "2026-03-10",
        "ended_on": "2026-03-31",
        "ownership_changed_on": "2026-03-01",
        "indemnity_months": Decimal(1),  # A 30-day calendar band.
        "monthly_pay": Decimal(2000) * 14 / 12,
        "divisor": Decimal(3),
    }
    effect = _effect()

    assert effect is not None
    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.inputs == inputs
    assert decision.source is not None
    assert (
        decision.source.source_document.document_id
        == "unionchimica-ccnl-testo-completo-2010"
    )
    assert decision.source.page == "246"
