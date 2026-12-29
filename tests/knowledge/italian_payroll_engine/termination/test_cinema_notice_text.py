"""Cineaudiovisivo, art. 2 of the Testo unificato (CCNL of 23 July 2025).

Read on the page images (PDF pp. 49-50):

- operai, either party, any day: 15 working days, 30 over 5 years; "in caso
  di adozione della settimana corta, il sabato [...] non lavorati saranno
  considerati giorni lavorativi", "la giornata lavorativa equivale ad 1/6
  dell'orario settimanale";
- impiegati from the middle or the end of the month, "fino a 5 anni", "da 5 a
  10", "oltre i 10": 6 to 7S 2, 4, 5 months; 5-5S 1 and a half, 2 and a half,
  4; 1 to 4S 1, 2, 3; half on a resignation.  The day of the fifth year is in
  two rows: the longer notice of a dismissal, the shorter of a resignation;
- "ai soli fonici è riconosciuto un preavviso pari a quello fissato per il 6°
  livello".

By hand, hired on 1 June 2025, act of 10 March 2026, minimo x 14 / 12:

- level 3 1554.53, 1813.6183 a month: the operaio 15 / 26 = 1046.32, from
  Wednesday 11 March to Friday 27 (4 + 6 + 5 days, the Saturdays 14 and 21
  counted on a week of five days); the impiegato one month, 1813.62;
- level 5 1866.36, 2177.42: the impiegato 1 month and a half, 3266.13, a
  resignation 22 / 30, 1596.77; the fonico two months, 4354.84, a
  resignation one, 2177.42;
- level 6 2091.03, 2439.535: two months, 4879.07.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
)

pytestmark = pytest.mark.census("cinema-audiovisivi-industria")

_ID = "cinema-audiovisivi-industria"
_OP, _IM = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
_FONICO = frozenset({"fonico"})
_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)

type _Row = tuple[tuple[int, int] | None, ...]


def _row(level: str, cause: TerminationCause, roles: frozenset[str]) -> _Row:
    # The last month of service each column covers.
    first = 59 if cause is _D else 60
    return tuple(
        length(_ID, level, m, _IM, cause, roles=roles) for m in (first, 120, 121)
    )


@_BOTH
def test_the_working_days_of_the_operai(cause: TerminationCause) -> None:
    """15 to five years, 30 past them; no operaio from the 6th level up."""
    levels = ("1", "2", "3", "4", "4S", "5", "5S")

    assert {
        lv: tuple(length(_ID, lv, m, _OP, cause) for m in (60, 61)) for lv in levels
    } == dict.fromkeys(levels, ((0, 15), (0, 30)))


@pytest.mark.parametrize(
    ("levels", "dismissal", "resignation"),
    [
        (
            ("1", "2", "3", "4", "4S"),
            ((1, 0), (2, 0), (3, 0)),
            ((0, 15), (1, 0), (1, 15)),
        ),
        (("5", "5S"), ((1, 15), (2, 15), (4, 0)), ((0, 22), (1, 7), (2, 0))),
        (
            ("6", "6S", "7", "7S"),
            ((2, 0), (4, 0), (5, 0)),
            ((1, 0), (2, 0), (2, 15)),
        ),
    ],
    ids=["first-to-fourth-super", "fifth", "sixth-to-seventh-super"],
)
def test_the_months_of_the_impiegati(
    levels: tuple[str, ...], dismissal: _Row, resignation: _Row
) -> None:
    """Each cell of the table and its half."""
    for level in levels:
        assert _row(level, _D, frozenset()) == dismissal
        assert _row(level, _R, frozenset()) == resignation


@pytest.mark.parametrize("level", ["5", "5S", "6"])
def test_the_fonici_take_the_sixth_level(level: str) -> None:
    """The fonici of the 5th and 5th super; those of the 6th have it already."""
    assert _row(level, _D, _FONICO) == ((2, 0), (4, 0), (5, 0))
    assert _row(level, _R, _FONICO) == ((1, 0), (2, 0), (2, 15))


@pytest.mark.parametrize(
    ("level", "category", "roles", "amount", "first", "last"),
    [
        ("3", _OP, frozenset(), "1046.32", "2026-03-11", "2026-03-27"),
        ("3", _IM, frozenset(), "1813.62", "2026-03-16", "2026-04-15"),
        ("5", _IM, frozenset(), "3266.13", "2026-03-16", "2026-04-30"),
        ("5", _IM, _FONICO, "4354.84", "2026-03-16", "2026-05-15"),
        ("6", _IM, frozenset(), "4879.07", "2026-03-16", "2026-05-15"),
    ],
    ids=["operaio", "third", "fifth", "fonico", "sixth"],
)
def test_the_indemnity_of_a_dismissal(
    level: str,
    category: WorkerCategory,
    roles: frozenset[str],
    amount: str,
    first: str,
    last: str,
) -> None:
    """The operaio from any day, the impiegato from the 16th."""
    leaver = Leaver(_ID, level, _HIRED, category, roles=roles)
    due = decision(terminate(leaver, _ACT), "notice_indemnity_due")

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == first
    assert due.inputs["notice_last_day"] == last


def test_thirty_working_days_past_five_years() -> None:
    """Hired on 1 January 2021: 30 days to 15 April, 30 / 26 of the month.

    From 11 March: 4 in the week, 6 a week to 11 April (28, Easter Monday 6
    April skipped: 27), then 13, 14 and 15 April.
    """
    leaver = Leaver(_ID, "3", date(2021, 1, 1), _OP)
    due = decision(terminate(leaver, _ACT), "notice_indemnity_due")

    assert due.inputs["notice_last_day"] == "2026-04-15"
    assert due.inputs["indemnity_months"] == Decimal(30) / 26


@pytest.mark.parametrize(
    ("category", "roles", "amount"),
    [
        (_IM, frozenset(), "1596.77"),
        (_IM, _FONICO, "2177.42"),
        (_OP, frozenset(), "1256.20"),
    ],
    ids=["impiegato", "fonico", "operaio"],
)
def test_the_worker_who_resigns(
    category: WorkerCategory, roles: frozenset[str], amount: str
) -> None:
    """The impiegato and the fonico owe half, the operaio his 15 days."""
    leaver = Leaver(_ID, "5", _HIRED, category, roles=roles)
    owed = decision(terminate(leaver, _ACT, _R), "notice_withheld_from_worker")

    assert owed.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "roles", "dismissal", "resignation"),
    [
        ("3", frozenset(), ("1", "2", "2"), ("0.5", "0.5", "1")),
        ("6", frozenset(), ("2", "4", "4"), ("1", "1", "2")),
        ("5", _FONICO, ("2", "4", "4"), ("1", "1", "2")),
    ],
    ids=["third", "sixth", "fonico"],
)
def test_the_day_of_the_fifth_year(
    level: str,
    roles: frozenset[str],
    dismissal: tuple[str, ...],
    resignation: tuple[str, ...],
) -> None:
    """Hired on 10 March 2021: acts of 9, 10 and 11 March 2026, in months."""
    leaver = Leaver(_ID, level, date(2021, 3, 10), _IM, roles=roles)
    acts = [date(2026, 3, d) for d in (9, 10, 11)]
    due = [decision(terminate(leaver, a), "notice_indemnity_due") for a in acts]
    owed = [
        decision(terminate(leaver, a, _R), "notice_withheld_from_worker") for a in acts
    ]

    assert [d.inputs["indemnity_months"] for d in due] == [
        Decimal(m) for m in dismissal
    ]
    assert [d.inputs["indemnity_months"] for d in owed] == [
        Decimal(m) for m in resignation
    ]
