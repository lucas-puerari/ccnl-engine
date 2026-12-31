"""The notice of a resignation the employer ends early, fact by fact.

Commercio art. 256 last paragraph and level 4: fifteen days from the 16th on an
act of 10 March 2026, to 30 March; out on 26 March leaves four.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice.early_end.rules import (
    early_end_period,
    ended_by_employer,
    owed_period,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_ACT = date(2026, 3, 10)
_ENDED = date(2026, 3, 26)
_EARLY = NoticeIndemnityEvent(_ACT, ended_by_employer=True)


def _rules() -> NoticeRules:
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.notice is not None
    return work.notice


def _commercio(**changes: object) -> NoticeTerms:
    return _terms(**{"rules": _rules(), "level": "4", "roles": frozenset(), **changes})


@pytest.mark.parametrize(
    ("said", "cause", "early"),
    [
        (True, _R, True),
        (False, _R, False),
        (None, _R, False),
        (False, _D, False),
        (None, _D, False),
    ],
)
def test_only_a_stated_early_end_counts(
    said: bool | None, cause: TerminationCause, early: bool
) -> None:
    """Unstated, the days left are those the worker did not work."""
    event = NoticeIndemnityEvent(_ACT, ended_by_employer=said)

    assert ended_by_employer(event, cause) is early


def test_an_early_end_is_of_a_resignation() -> None:
    """A dismissal opens no notice of the worker."""
    with pytest.raises(InvalidInputError, match="not of a dismissal") as error:
        ended_by_employer(_EARLY, _D)

    assert (error.value.field, error.value.feature) == (
        "NoticeIndemnityEvent.ended_by_employer",
        "termination_notice",
    )


def test_the_employer_owes_the_days_left_of_the_resignation_notice() -> None:
    """16 to 30 March, out on the 26th: four days."""
    found = owed_period(_EARLY, _commercio(), (_R, False), _ENDED)

    assert isinstance(found, tuple)
    period, service = found
    assert (period.first_day, period.last_day) == (
        date(2026, 3, 16),
        date(2026, 3, 30),
    )
    assert period.unworked_days(_ENDED) == 4
    assert service == "resignation"


def test_without_the_statement_the_employer_owes_nothing() -> None:
    """The resignation stays the worker's debt."""
    act = NoticeIndemnityEvent(_ACT)

    assert owed_period(act, _commercio(), (_R, False), _ENDED) is None


def test_a_just_cause_keeps_the_notice_of_a_dismissal() -> None:
    """Art. 2119 c.c.: the band of the dismissal, 20 days, not 15."""
    found = owed_period(_EARLY, _commercio(), (_R, True), _ENDED)

    assert isinstance(found, tuple)
    assert found[0].days == 20


@pytest.mark.parametrize(
    ("changes", "issue"),
    [
        ({"rules": None}, ("notice_rule_missing", None)),
        ({"seniority": None}, ("notice_seniority_unknown", "seniority")),
        ({"level": "none"}, ("notice_band_missing", None)),
    ],
)
def test_what_leaves_the_indemnity_out(
    changes: dict[str, object], issue: tuple[str, str | None]
) -> None:
    """A CCNL without notice, an unstated service, a level without a band."""
    effect = early_end_period(_EARLY, _commercio(**changes))

    assert isinstance(effect, EventEffect)
    assert [(i.code, i.fact) for i in effect.issues] == [issue]


def test_a_ccnl_that_does_not_say_owes_no_guess() -> None:
    """The clause is of the CCNL: its silence is an issue, never an amount."""
    silent = _rules().model_copy(update={"early_end_indemnity": None})
    effect = early_end_period(_EARLY, _commercio(rules=silent))

    assert isinstance(effect, EventEffect)
    (issue,) = effect.issues
    assert (issue.code, issue.fact) == ("notice_early_end_rule_missing", None)
    assert "does not say what an employer owes" in issue.message


def test_a_ccnl_that_frees_the_employer_owes_nothing() -> None:
    """FISM art. 88, 'senza obbligo di corresponsione': a nil decision."""
    freed = _rules().model_copy(update={"early_end_indemnity": False})
    effect = early_end_period(_EARLY, _commercio(rules=freed))

    assert isinstance(effect, EventEffect)
    (nil,) = effect.decisions
    assert (nil.reason_code, nil.amount) == ("notice_not_owed", Decimal(0))
    assert nil.inputs == {
        "cause": "resignation",
        "received_on": "2026-03-10",
        "ended_by_employer": "true",
    }
    assert effect.issues == []


@pytest.mark.parametrize(
    ("category", "codes"),
    [
        (WorkerCategory.IMPIEGATO, []),
        (WorkerCategory.OPERAIO, ["notice_early_end_rule_missing"]),
        (None, ["notice_early_end_rule_missing"]),
    ],
)
def test_a_clause_of_some_categories(
    category: WorkerCategory | None, codes: list[str]
) -> None:
    """Area meccanica artigianato art. 67: the impiegati alone; the others unsaid."""
    freed = _rules().model_copy(
        update={
            "early_end_indemnity": False,
            "early_end_categories": (WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO),
        }
    )
    effect = early_end_period(_EARLY, _commercio(rules=freed, category=category))

    assert isinstance(effect, EventEffect)
    assert [i.code for i in effect.issues] == codes
