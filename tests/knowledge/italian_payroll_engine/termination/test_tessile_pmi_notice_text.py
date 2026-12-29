"""Tessile PMI Uniontessile, the notice of the renewal of 18 February 2025.

Read on the page images, either party:

- operai (art. 16, PDF p. 16): "2 Settimana lavorative per gli operai di 3°,
  3° bis, 4° e 5° livello", one for the others, from any day;
- intermedi (art. 8, p. 17): 1, 1 and a half, 2 months up to 5 years, up to
  10, over 10; impiegati and quadri (art. 12, p. 20): 8-7 2, 3, 4; 6-5 1 and
  a half, 2, 3; 4-3-2 1, 1 and a half, 2; both from the middle or the end of
  the month.  The impiegati have "fino a 5 anni" and "da 5 a 10 anni", the
  intermedi "da oltre 5": the day of the fifth year of an impiegato takes the
  longer notice on a dismissal and the shorter on a resignation;
- one month more for a resignation after a certified training;
- fixed term (art. 30, p. 5): half for a resignation before the term, the
  month of a training included, the operai at their whole weeks and no more,
  "entro il limite massimo di durata del rapporto".

By hand, hired on 1 June 2025, act of 10 March 2026, minimo x 13 / 12:

- level 3 1871.14, 2027.0683 a month: 14 / 30 = 945.97 to 24 March; after a
  training 1 month and 14 days, 2973.03;
- level 1 1558.00, 1687.8333: 7 / 30 = 393.83 to 17 March;
- level 5 2074.40, 2247.2667: the intermedio one month to 15 April;
- level 4 1962.56, 2126.1067: the impiegato one month, two after a training;
  on a fixed term half, 1063.05; with the term on 20 March the notice from
  the 16th leaves 5 of its 15 days, 354.35.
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
    tfr_quota,
)

pytestmark = pytest.mark.census("tessile-pmi-uniontessile")

_ID = "tessile-pmi-uniontessile"
_OP, _IM = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
_INTERMEDIO = frozenset({"intermedio"})
_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)
_OPERAIO = Leaver(_ID, "3", _HIRED, _OP)
_IMPIEGATO = Leaver(_ID, "4", _HIRED, _IM)


@_BOTH
def test_the_weeks_of_the_operai(cause: TerminationCause) -> None:
    """Two weeks from level 3 to 5, one below, whatever the service."""
    weeks = {"1": 7, "2": 7, "2bis": 7, "3": 14, "3bis": 14, "4": 14, "4s": 14, "5": 14}

    assert {
        (lv, m): length(_ID, lv, m, _OP, cause) for lv in weeks for m in (1, 200)
    } == {(lv, m): (0, days) for lv, days in weeks.items() for m in (1, 200)}


@_BOTH
def test_the_months_of_the_intermedi(cause: TerminationCause) -> None:
    """One table for the levels that hold intermedi."""
    assert {
        lv: tuple(
            length(_ID, lv, m, _IM, cause, roles=_INTERMEDIO) for m in (60, 120, 121)
        )
        for lv in ("4", "4s", "5", "6")
    } == dict.fromkeys(("4", "4s", "5", "6"), ((1, 0), (1, 15), (2, 0)))


@_BOTH
def test_the_months_of_the_impiegati(cause: TerminationCause) -> None:
    """Each cell of the table of art. 12, the bis with their level."""
    low, mid = ((1, 0), (1, 15), (2, 0)), ((1, 15), (2, 0), (3, 0))
    high = ((2, 0), (3, 0), (4, 0))
    first = 59 if cause is _D else 60

    assert {
        lv: tuple(length(_ID, lv, m, _IM, cause) for m in (first, 120, 121))
        for lv in ("8", "7", "6", "5", "4", "4s", "3bis", "3", "2bis", "2")
    } == {
        "8": high,
        "7": high,
        "6": mid,
        "5": mid,
        "4": low,
        "4s": low,
        "3bis": low,
        "3": low,
        "2bis": low,
        "2": low,
    }


@pytest.mark.parametrize(
    ("worker", "amount", "first", "last"),
    [
        (_OPERAIO, "945.97", "2026-03-11", "2026-03-24"),
        (Leaver(_ID, "1", _HIRED, _OP), "393.83", "2026-03-11", "2026-03-17"),
        (
            Leaver(_ID, "5", _HIRED, _IM, roles=_INTERMEDIO),
            "2247.27",
            "2026-03-16",
            "2026-04-15",
        ),
        (_IMPIEGATO, "2126.11", "2026-03-16", "2026-04-15"),
    ],
    ids=["operaio", "operaio-first-level", "intermedio", "impiegato"],
)
def test_the_indemnity(worker: Leaver, amount: str, first: str, last: str) -> None:
    """The operaio from the day after, the others from the 16th."""
    due = decision(terminate(worker, _ACT), "notice_indemnity_due")

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == first
    assert due.inputs["notice_last_day"] == last


@pytest.mark.parametrize(
    ("worker", "hours", "amount"),
    [
        (_OPERAIO, "0", "945.97"),
        (_OPERAIO, "8", "2973.03"),
        (Leaver(_ID, "1", _HIRED, _OP), "8", "393.83"),
        (Leaver(_ID, "5", _HIRED, _IM, roles=_INTERMEDIO), "8", "4494.53"),
        (Leaver(_ID, "2", _HIRED, _OP), "8", "445.43"),
        (Leaver(_ID, "2", _HIRED, _IM), "8", "3817.97"),
        (_IMPIEGATO, "0", "2126.11"),
        (_IMPIEGATO, "8", "4252.21"),
    ],
    ids=[
        "operaio-untrained",
        "operaio",
        "operaio-first-level",
        "intermedio",
        "operaio-second-level",
        "impiegato-second-level",
        "impiegato-untrained",
        "impiegato",
    ],
)
def test_a_certified_training_adds_a_month_to_a_resignation(
    worker: Leaver, hours: str, amount: str
) -> None:
    """The operai of levels 3 to 5 only, every intermedio and the impiegato."""
    owed = decision(
        terminate(worker, _ACT, _R, training_hours=Decimal(hours)),
        "notice_withheld_from_worker",
    )

    assert owed.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("worker", "term", "amount", "days"),
    [
        (_IMPIEGATO, date(2026, 9, 30), "1063.05", "15"),
        (_IMPIEGATO, date(2026, 3, 20), "354.35", "5"),
        (_OPERAIO, date(2026, 9, 30), "945.97", "14"),
        (_OPERAIO, date(2026, 3, 20), "675.69", "10"),
        (Leaver(_ID, "1", _HIRED, _OP), date(2026, 9, 30), "393.83", "7"),
        (
            Leaver(_ID, "5", _HIRED, _IM, roles=_INTERMEDIO),
            date(2026, 9, 30),
            "1123.63",
            "15",
        ),
    ],
    ids=[
        "impiegato",
        "impiegato-near-the-term",
        "operaio",
        "operaio-near-the-term",
        "operaio-first-level",
        "intermedio",
    ],
)
def test_an_early_resignation_of_a_fixed_term(
    worker: Leaver, term: date, amount: str, days: str
) -> None:
    """Half but for the operai; no day past the term."""
    leaver = worker._replace(contract=FixedTerm(term_ends_on=term))
    owed = decision(
        terminate(leaver, _ACT, _R, training_hours=Decimal(0)),
        "notice_withheld_from_worker",
    )

    assert owed.amount == Decimal(amount)
    assert owed.inputs["unworked_days"] == days


@pytest.mark.parametrize(
    ("worker", "amount"),
    [
        (_OPERAIO, "945.97"),
        (_IMPIEGATO, "2126.11"),
        (Leaver(_ID, "5", _HIRED, _IM, roles=_INTERMEDIO), "2247.27"),
    ],
    ids=["operaio", "impiegato", "intermedio"],
)
def test_the_training_month_is_halved_on_a_fixed_term(
    worker: Leaver, amount: str
) -> None:
    """15 days and 15 more, a whole monthly pay; none for the operaio."""
    leaver = worker._replace(contract=FixedTerm(term_ends_on=date(2026, 9, 30)))
    owed = decision(
        terminate(leaver, _ACT, _R, training_hours=Decimal(8)),
        "notice_withheld_from_worker",
    )

    assert owed.amount == Decimal(amount)


def test_a_term_not_stated_is_asked() -> None:
    """The limit cannot be read without the agreed term."""
    leaver = _IMPIEGATO._replace(contract=FixedTerm())
    result = terminate(leaver, _ACT, _R, training_hours=Decimal(0))

    assert [
        (i.code, i.fact) for i in result.issues if i.capability == "termination_notice"
    ] == [("notice_term_unknown", "term_ends_on")]


def test_the_half_table_of_the_fixed_terms() -> None:
    """1 and a half months 22 days, 3 months 1 and a half, 4 months 2."""
    from italian_payroll_engine.catalog.loaders import load_ccnl  # noqa: PLC0415

    work = load_ccnl(_ID).work_rules
    assert work is not None
    assert work.notice is not None
    clause = work.notice.fixed_term_resignation
    assert clause is not None
    halves = work.notice.model_copy(update={"bands": clause.bands})
    low, mid = ((0, 15), (0, 22), (1, 0)), ((0, 22), (1, 0), (1, 15))

    def of(level: str, roles: frozenset[str]) -> tuple[tuple[int, int], ...]:
        found = [halves.band(level, _R, m, _IM, roles=roles) for m in (60, 120, 121)]
        return tuple((b.months, b.days) for b in found if b is not None)

    assert of("7", frozenset()) == ((1, 0), (1, 15), (2, 0))
    assert of("6", frozenset()) == mid
    assert of("5", frozenset()) == mid
    assert of("4", frozenset()) == low
    assert of("6", _INTERMEDIO) == low


def test_the_indemnity_is_in_the_tfr_base() -> None:
    """It counts in the service: 945.97 / 13.5 = 70.07 less 0.50%, 4.73."""
    paid = tfr_quota(terminate(_OPERAIO, _ACT))
    worked = tfr_quota(terminate(_OPERAIO, _ACT, just_cause=True))

    assert paid - worked == Decimal("65.34")


@pytest.mark.parametrize(
    ("level", "roles", "dismissal", "resignation"),
    [
        ("7", frozenset(), ("2", "3", "3"), ("2", "2", "3")),
        ("6", frozenset(), ("1.5", "2", "2"), ("1.5", "1.5", "2")),
        ("5", frozenset(), ("1.5", "2", "2"), ("1.5", "1.5", "2")),
        ("4", frozenset(), ("1", "1.5", "1.5"), ("1", "1", "1.5")),
        ("5", _INTERMEDIO, ("1", "1", "1.5"), ("1", "1", "1.5")),
    ],
    ids=["seventh", "sixth", "fifth", "fourth", "intermedio"],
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
        decision(
            terminate(leaver, a, _R, training_hours=Decimal(0)),
            "notice_withheld_from_worker",
        )
        for a in acts
    ]

    assert [d.inputs["indemnity_months"] for d in due] == [
        Decimal(m) for m in dismissal
    ]
    assert [d.inputs["indemnity_months"] for d in owed] == [
        Decimal(m) for m in resignation
    ]
