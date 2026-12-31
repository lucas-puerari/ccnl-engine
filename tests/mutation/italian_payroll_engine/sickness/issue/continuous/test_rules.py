"""The notice of an unbroken absence past the days the job is kept for."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.issue.continuous.rules import continuous_issues
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

_START = date(2025, 10, 1)
_END = date(2026, 7, 31)
#: The 180th and the 181st day from 1 October 2025.
_D180, _D181 = date(2026, 3, 29), date(2026, 3, 30)
_EPISODE = SicknessEpisode("a", _START, _END)
_SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="x", title="x", kind=SourceKind.ASSOCIAZIONE
    )
)


def _pay(*days: date) -> EpisodePay:
    segments = tuple(SimpleNamespace(last=day) for day in days)
    return cast("EpisodePay", SimpleNamespace(segments=segments))


def _terms(
    limit: int | None = 180, *earlier: SicknessEpisode, rules: bool = True
) -> SicknessTerms:
    ccnl = SimpleNamespace(continuous_comporto_days=limit)
    return cast(
        "SicknessTerms",
        SimpleNamespace(
            rules=SimpleNamespace(ccnl=ccnl) if rules else None,
            history=SicknessHistory(earlier),
            source=_SOURCE,
        ),
    )


def test_the_notice_of_the_181st_day() -> None:
    """One day past: named, and no blocker of the run."""
    (issue,) = continuous_issues(_EPISODE, _pay(_D180, _D181), _terms())

    assert issue.code == "sickness_continuous_comporto_passed"
    assert issue.message == (
        "sickness episode 'a': absent without a break since 2025-10-01, 181 days "
        "counted, and the CCNL keeps the job for 180: the employer may end the "
        "employment (art. 2110 c. 2 c.c.); the sick pay does not change"
    )
    assert (issue.status, issue.cause, issue.blocks, issue.capability) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
        False,
        "sickness",
    )
    assert issue.source is _SOURCE


@pytest.mark.parametrize(
    ("pay", "terms"),
    [
        (_pay(_D180), _terms()),
        (_pay(), _terms()),
        (_pay(_D181), _terms(None)),
        (_pay(_D181), _terms(rules=False)),
    ],
)
def test_no_notice(pay: EpisodePay, terms: SicknessTerms) -> None:
    """The 180th day, no day paid, no clause, no rules."""
    assert continuous_issues(_EPISODE, pay, terms) == ()


def test_the_therapy_days_are_left_out() -> None:
    """One of them on the last day counted; one after it changes nothing."""
    inside = SicknessEpisode("a", _START, _END, excluded_comporto_days=(_D181,))
    after = SicknessEpisode(
        "a", _START, _END, excluded_comporto_days=(date(2026, 3, 31),)
    )

    assert continuous_issues(inside, _pay(_D181), _terms()) == ()
    assert len(continuous_issues(after, _pay(_D181), _terms())) == 1


@pytest.mark.parametrize(("end", "found"), [(30, 1), (29, 0)])
def test_an_illness_next_to_another(end: int, found: int) -> None:
    """Counted from the first one when no day of work is between them."""
    first = SicknessEpisode("a", date(2025, 9, 1), date(2025, 9, end))
    second = SicknessEpisode("b", _START, _END)

    assert len(continuous_issues(second, _pay(_D180), _terms(180, first))) == found
