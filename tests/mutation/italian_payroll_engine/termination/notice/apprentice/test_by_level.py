"""The notice of the level at the end of an apprenticeship, from its term.

Edilizia industria, apprenticeship annex (coordinated text of 21 February
2025, p. 84): "con preavviso decorrente dal medesimo termine", its length by
arts. 32 and 71 "con riferimento al livello di inquadramento
dell'apprendista".  The impiegati of art. 71 start a notice from the 1st or
the 16th otherwise, the operai of art. 32 count working days.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.apprentice.rules import (
    apprentice_end_period,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.models import NoticeRules
from italian_payroll_engine.termination.notice.types import NoticeStart
from tests.mutation.italian_payroll_engine.termination.notice.apprentice.builders import (  # noqa: E501
    terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_END = date(2026, 3, 20)
_ACT = NoticeIndemnityEvent(date(2026, 3, 10))
_HIRED = SeniorityFact.since(date(2023, 3, 21), SenioritySource.EMPLOYER_RECORDS)


def _provenance() -> RuleProvenance:
    work = load_ccnl("edilizia-ance").work_rules
    assert work is not None
    assert work.notice is not None
    return work.notice.provenance


def _rules(*, by_level: bool = True, days: int | None = None) -> NoticeRules:
    return NoticeRules(
        bands=(
            NoticeBand(levels=("2",), causes=(_D,), up_to_months=35, days=7),
            NoticeBand(levels=("2",), causes=(_D,), months=1),
            NoticeBand(levels=("2",), causes=(_R,), days=5, working_days=True),
        ),
        starts=NoticeStart.FIRST_OR_SIXTEENTH_WITH_GAP,
        apprentice_end_by_level=by_level,
        apprentice_end_days=days,
        provenance=_provenance(),
    )


def test_the_band_of_the_service_runs_from_the_term() -> None:
    """35 months and 18 days on the act: past 35, one month from 21 March.

    The act is of 10 March and the start of the CCNL is the 16th: neither
    counts, the notice runs from the day after the training to 20 April.
    """
    period = apprentice_end_period(_ACT, terms_of(_rules(), _HIRED, _END), _D, _END)

    assert period is not None
    assert (period.first_day, period.last_day) == (date(2026, 3, 21), date(2026, 4, 20))
    assert period.added_days == 0


@pytest.mark.parametrize(
    ("week", "last"), [(5, date(2026, 3, 27)), (6, date(2026, 3, 26))]
)
def test_working_days_count_the_week_of_the_worker(week: int, last: date) -> None:
    """Five working days from Saturday 21 March: to the 27th or the 26th."""
    terms = terms_of(_rules(), _HIRED, _END, week=week)
    period = apprentice_end_period(_ACT, terms, _R, _END)

    assert period is not None
    assert (period.first_day, period.last_day) == (date(2026, 3, 21), last)


@pytest.mark.parametrize(
    ("rules", "seniority", "level"),
    [
        (_rules(by_level=False), _HIRED, "2"),
        (_rules(), None, "2"),
        (_rules(), _HIRED, "9"),
    ],
    ids=["the-ccnl-does-not-send-to-it", "service-not-stated", "no-band"],
)
def test_without_the_band_there_is_no_notice_of_the_term(
    rules: NoticeRules, seniority: SeniorityFact | None, level: str
) -> None:
    """The ordinary path then reports what is missing."""
    terms = terms_of(rules, seniority, _END, level=level)

    assert apprentice_end_period(_ACT, terms, _D, _END) is None


def test_the_days_and_the_level_exclude_each_other() -> None:
    """A CCNL sets its own days or sends to the level, never both."""
    with pytest.raises(ValidationError, match="in days or by level"):
        _rules(days=15)
