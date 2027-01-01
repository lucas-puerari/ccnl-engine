"""Who and how many days the paid absences a CCNL names are for."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.named.validators import within_their_clause
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, BonusEvent, WorkEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.types import present

_CCNL = load_ccnl("multiservizi-anip")
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_REASON = "work_interruption_unannounced"


def _away(reason: str | None = _REASON, last: int = 10) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 3, 10), Decimal(8), end_date=date(2026, 3, last), reason=reason
    )


@pytest.mark.parametrize(
    ("ccnl_id", "event", "category"),
    [
        ("multiservizi-anip", _away(), _OPERAIO),
        ("multiservizi-anip", _away("other", 12), _IMPIEGATO),
        ("multiservizi-anip", _away(None, 12), _IMPIEGATO),
        ("multiservizi-anip", BonusEvent(date(2026, 3, 1), Decimal(10)), _IMPIEGATO),
        ("metalmeccanico-confapi", _away("child_sickness", 12), None),
        ("carta-cartone-assocarta", _away(), None),
    ],
    ids=["within", "other", "no-reason", "a-bonus", "no-limits", "no-reasons"],
)
def test_the_events_within_their_clause_are_kept(
    ccnl_id: str, event: WorkEvent, category: WorkerCategory | None
) -> None:
    """The first of them does not hide the next one."""
    events = (_away(None), event)
    assert within_their_clause(events, load_ccnl(ccnl_id), category) == events


def test_a_ccnl_without_rules_of_the_work() -> None:
    """Nothing to read a limit from."""
    bare = _CCNL.model_copy(update={"work_rules": None})
    assert within_their_clause((_away(),), bare, None) == (_away(),)


@pytest.mark.parametrize(
    ("category", "last", "why"),
    [
        (_IMPIEGATO, 10, "is for operaio alone, not for impiegato"),
        (None, 10, "is for operaio alone, not for an unstated category"),
        (_OPERAIO, 11, "covers 1 day(s), not the 2 stated"),
    ],
    ids=["impiegato", "unstated", "two-days"],
)
def test_an_absence_past_its_clause_is_refused(
    category: WorkerCategory | None, last: int, why: str
) -> None:
    """Art. 34 n. 2: "gli operai", "per la prima giornata"."""
    with pytest.raises(InvalidInputError) as refused:
        within_their_clause((_away(None), _away(last=last)), _CCNL, category)

    assert str(refused.value) == (
        f"AbsenceEvent.reason {_REASON!r} on 2026-03-10: the clause of the CCNL "
        f"{why}; state the other days as an absence without a reason"
    )
    assert refused.value.field == "AbsenceEvent.reason"
    assert refused.value.feature == "absence"


@pytest.mark.parametrize(
    ("roles", "last", "rejected"),
    [
        (frozenset({"site"}), 10, False),
        (frozenset(), 10, True),
        (frozenset({"site"}), 11, True),
    ],
)
def test_role_and_expiry_apply_after_earlier_accepted_events(
    roles: frozenset[str], last: int, *, rejected: bool
) -> None:
    """The role qualifies through March 10; the March 11 expiry is exclusive."""
    work = present(_CCNL.work_rules)
    rules = present(work.absence_rules)
    clause = next(rule for rule in rules.reasons if rule.reason == _REASON)
    scoped = clause.model_copy(
        update={
            "roles": frozenset({"site"}),
            "longest_days": None,
            "valid_until": date(2026, 3, 11),
        }
    )
    ccnl = _CCNL.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "absence_rules": rules.model_copy(update={"reasons": (scoped,)}),
                }
            )
        }
    )
    events = (_away("other"), _away(), _away(last=last))
    if rejected:
        with pytest.raises(InvalidInputError) as refused:
            within_their_clause(events, ccnl, _OPERAIO, roles)
        assert (refused.value.field, refused.value.feature) == (
            "AbsenceEvent.reason",
            "absence",
        )
    else:
        assert within_their_clause(events, ccnl, _OPERAIO, roles) == events
