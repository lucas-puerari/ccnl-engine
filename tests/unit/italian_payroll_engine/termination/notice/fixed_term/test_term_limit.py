"""The notice of a fixed-term worker who resigns, held to the agreed term.

Alimentari PMI art. 58 (CCNL 2024-2028, PDF p. 159): the terms "comunque non
potranno superare il periodo intercorrente tra la data delle dimissioni e la
scadenza del contratto".
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.fixed_term.rules import held_to_term
from italian_payroll_engine.termination.notice.rules import NoticePeriod

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_BAND = NoticeBand(levels=("5",), causes=(TerminationCause.RESIGNATION,), days=30)


def _rules(*, clause: bool = True, within: bool = True) -> NoticeRules:
    resignation = SimpleNamespace(within_term=within) if clause else None
    return cast("NoticeRules", SimpleNamespace(fixed_term_resignation=resignation))


@pytest.mark.parametrize(
    ("rules", "contract", "expected"),
    [
        (_rules(), FixedTerm(), True),
        (_rules(within=False), FixedTerm(), False),
        (_rules(clause=False), FixedTerm(), False),
        (None, FixedTerm(), False),
        (_rules(), None, False),
    ],
    ids=["clause", "clause-without-limit", "no-clause", "no-notice", "open-ended"],
)
def test_only_the_clause_holds_a_fixed_term(
    rules: NoticeRules | None, contract: FixedTerm | None, expected: bool
) -> None:
    """The limit needs the clause and a contract with a term."""
    assert held_to_term(rules, contract) is expected


@pytest.mark.parametrize(
    ("ends_by", "calendar", "working"),
    [
        (None, 20, 14),
        (date(2026, 4, 30), 20, 14),
        (date(2026, 3, 31), 11, 7),
        (date(2026, 3, 20), 0, 0),
        (date(2026, 3, 10), 0, 0),
    ],
    ids=["no-limit", "term-after", "term-within", "term-on-the-end", "term-before"],
)
def test_the_days_past_the_term_are_not_owed(
    ends_by: date | None, calendar: int, working: int
) -> None:
    """Notice from 11 March to 9 April, the employment ended on the 20th.

    21 March to 9 April are 20 calendar days and 14 weekdays; up to a term
    of 31 March 11 and 7.  The whole notice, the measure of a day, stays.
    """
    first, last = date(2026, 3, 11), date(2026, 4, 9)
    plain = NoticePeriod(first, last, _BAND, ends_by=ends_by)
    week = NoticePeriod(first, last, _BAND, week_days=5, ends_by=ends_by)

    assert plain.unworked_days(date(2026, 3, 20)) == calendar
    assert week.unworked_days(date(2026, 3, 20)) == working
    assert (plain.counted, week.counted) == (30, 22)
