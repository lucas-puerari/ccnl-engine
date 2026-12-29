"""Alimentari PMI, art. 58 of the CCNL of 18 March 2026 (PDF p. 159).

Page image: quadri, impiegati and intermedi in calendar periods up to 4
years, up to 10, over 10: Quadri, 1 and 2 2, 3, 4 months; 3 1, 1 and a half,
2; the others half a month, 1, 1 and a half; operai 6, 9, 12 days of a
six-day week up to 5 years, up to 10, over 10.  A fixed-term worker may
resign with the same terms, "che comunque non potranno superare il periodo
intercorrente tra la data delle dimissioni e la scadenza del contratto".
Art. 7 (p. 33): the probation ends "senza obbligo di preavviso né di
indennità sostitutiva".

By hand, level 5 hired on 1 June 2025, act of 10 March 2026: 2447.7367 a
month; the impiegato 15 days to 25 March, 1223.87, with the term on 20 March
10 of them, 815.91; the operaio 6 / 26, 564.86, five days on a week of five,
to 17 March: a term on the 20th takes none, one on the 13th leaves 3 of 5,
338.92.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
)

pytestmark = pytest.mark.census("alimentari-pmi-unionalimentari")

_ID = "alimentari-pmi-unionalimentari"
_OP, _IM = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)
_HIGH, _MID = ((2, 0), (3, 0), (4, 0)), ((1, 0), (1, 15), (2, 0))
_LOW = ((0, 15), (1, 0), (1, 15))


@_BOTH
def test_the_table_of_quadri_and_impiegati(cause: TerminationCause) -> None:
    """Each cell, with the levels of the industrial bakery (notes * and **)."""
    expected = {
        **dict.fromkeys(("Q", "1", "2", "P1", "P2"), _HIGH),
        **dict.fromkeys(("3", "P3A"), _MID),
        **dict.fromkeys(("4", "5", "6", "7", "8", "P3B", "P4", "P5", "P6"), _LOW),
    }

    assert {
        lv: tuple(length(_ID, lv, m, _IM, cause) for m in (48, 120, 121))
        for lv in expected
    } == expected


@_BOTH
def test_the_table_of_the_operai(cause: TerminationCause) -> None:
    """The same days at every level, at both edges of service."""
    assert {
        lv: tuple(length(_ID, lv, m, _OP, cause) for m in (60, 61, 120, 121))
        for lv in ("3", "4", "5", "6", "7", "8", "P4", "P5", "P6")
    } == dict.fromkeys(
        ("3", "4", "5", "6", "7", "8", "P4", "P5", "P6"),
        ((0, 6), (0, 9), (0, 9), (0, 12)),
    )


@pytest.mark.parametrize(
    ("category", "amount", "last"),
    [(_OP, "564.86", "2026-03-17"), (_IM, "1223.87", "2026-03-25")],
    ids=["operaio", "impiegato"],
)
def test_the_indemnity(category: WorkerCategory, amount: str, last: str) -> None:
    """From the day after the act."""
    due = decision(
        terminate(Leaver(_ID, "5", _HIRED, category), _ACT), "notice_indemnity_due"
    )

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_last_day"] == last


@pytest.mark.parametrize(
    ("category", "term", "amount", "days"),
    [
        (_IM, date(2026, 9, 30), "1223.87", "15"),
        (_IM, date(2026, 3, 20), "815.91", "10"),
        (_OP, date(2026, 3, 20), "564.86", "5"),
        (_OP, date(2026, 3, 13), "338.92", "3"),
    ],
    ids=["far", "impiegato-near", "operaio-within", "operaio-near"],
)
def test_a_fixed_term_owes_no_day_past_the_term(
    category: WorkerCategory, term: date, amount: str, days: str
) -> None:
    """The days left to the term, each at the pay of the whole notice."""
    leaver = Leaver(_ID, "5", _HIRED, category, FixedTerm(term_ends_on=term))
    owed = decision(terminate(leaver, _ACT, _R), "notice_withheld_from_worker")

    assert owed.amount == Decimal(amount)
    assert owed.inputs["unworked_days"] == days


@_BOTH
def test_the_probation_owes_none(cause: TerminationCause) -> None:
    """Hired on 1 February, probation to 20 March: nothing either way."""
    leaver = Leaver(_ID, "5", date(2026, 2, 1), _OP)
    result = terminate(leaver, _ACT, cause, probation_until=date(2026, 3, 20))

    assert decision(result, "notice_not_owed_in_probation").amount == 0
