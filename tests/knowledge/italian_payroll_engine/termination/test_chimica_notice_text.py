"""Chimica-farmaceutica: the notice, the probation, the end of a training.

Text of 19 July 2018 (PDF 614506cd0a95):

- art. 41 (pp. 97-98): operai 15 days, whoever withdraws; qualifiche speciali
  of D 1, 1 1/2, 2 months, of E 1, 1, 1 1/2; quadri and impiegati A-B 2, 3, 4,
  C-D 1 1/2, 2, 3, E-F 1, 1 1/2, 2; up to 5 years, up to 10, beyond; a
  resignation "alla metà";
- Lubrificanti e GPL (pp. 270-271): Q1, Q2, A, B 4, 5, 6, 8; C, D, E 3, 4, 5,
  6; F, G, H and qualifiche speciali 2, 3, 4, 5, the last past 15 years;
  operai D-H 3, I 2; a resignation half;
- art. 2 (pp. 11-12): a dismissal in probation past the first month, the
  second for A and B, pays to the half or the end of the month, 2,420.26 for D1;
- art. 3 A 10 (p. 17): 15 days at the end of an apprenticeship.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import Apprentice, TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.chimica_cases import CCNL, month
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    length,
    terminate,
)

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_FIRED, _LEFT = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_OFFICE, _MANUAL = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
_QS = frozenset({"qualifica_speciale"})
_SERVICE = (24, 60, 61, 120, 121)


@pytest.mark.parametrize("cause", [_FIRED, _LEFT], ids=["dismissal", "resignation"])
@pytest.mark.parametrize("level", ["C1", "D1", "E4", "F"])
def test_the_operai_have_fifteen_days(level: str, cause: TerminationCause) -> None:
    """At any seniority."""
    for months in _SERVICE:
        assert length(CCNL, level, months, _MANUAL, cause) == (0, 15)


@pytest.mark.parametrize(
    ("levels", "roles", "dismissal", "resignation"),
    [
        (
            ("A1", "A3", "B1", "B2"),
            frozenset(),
            ((2, 0), (3, 0), (4, 0)),
            ((1, 0), (1, 15), (2, 0)),
        ),
        (
            ("C1", "C2", "D1", "D3"),
            frozenset(),
            ((1, 15), (2, 0), (3, 0)),
            ((0, 22), (1, 0), (1, 15)),
        ),
        (
            ("E1", "E4", "F"),
            frozenset(),
            ((1, 0), (1, 15), (2, 0)),
            ((0, 15), (0, 22), (1, 0)),
        ),
        (
            ("D1", "D3"),
            _QS,
            ((1, 0), (1, 15), (2, 0)),
            ((0, 15), (0, 22), (1, 0)),
        ),
        (
            ("E1", "E4"),
            _QS,
            ((1, 0), (1, 0), (1, 15)),
            ((0, 15), (0, 15), (0, 22)),
        ),
    ],
    ids=["A-B", "C-D", "E-F", "qs-D", "qs-E"],
)
def test_the_notice_by_category_and_service(
    levels: tuple[str, ...],
    roles: frozenset[str],
    dismissal: tuple[tuple[int, int], ...],
    resignation: tuple[tuple[int, int], ...],
) -> None:
    """Up to 5 years, up to 10, beyond; half of a month and a half is 22 days."""
    category = _MANUAL if roles else _OFFICE
    for cause, terms in ((_FIRED, dismissal), (_LEFT, resignation)):
        by_service = (terms[0], terms[0], terms[1], terms[1], terms[2])
        for level in levels:
            for months, term in zip(_SERVICE, by_service, strict=True):
                got = length(CCNL, level, months, category, cause, roles=roles)
                assert got == term, (level, cause, months)


@pytest.mark.parametrize(
    ("levels", "category", "roles", "terms"),
    [
        (("Q1", "Q2", "A", "B"), _OFFICE, frozenset(), (4, 5, 6, 8)),
        (("C", "D", "E"), _OFFICE, frozenset(), (3, 4, 5, 6)),
        (("F", "G", "H"), _OFFICE, frozenset(), (2, 3, 4, 5)),
        (("D", "E", "F", "G", "H"), _MANUAL, _QS, (2, 3, 4, 5)),
        (("D", "E", "F", "G", "H"), _MANUAL, frozenset(), (3, 3, 3, 3)),
        (("I",), _MANUAL, frozenset(), (2, 2, 2, 2)),
    ],
    ids=["Q-B", "C-E", "F-H", "qs", "operai", "operai-I"],
)
def test_the_notice_of_the_lubrificanti(
    levels: tuple[str, ...],
    category: WorkerCategory,
    roles: frozenset[str],
    terms: tuple[int, int, int, int],
) -> None:
    """Months up to 5, 10, 15 years and beyond; half of them to resign."""
    for months, term in zip((60, 120, 180, 181), terms, strict=True):
        half = (term // 2, 15 * (term % 2))
        for level in levels:
            for cause, expected in ((_FIRED, (term, 0)), (_LEFT, half)):
                got = length(
                    CCNL,
                    level,
                    months,
                    category,
                    cause,
                    roles=roles,
                    subsector="lubrificanti",
                )
                assert got == expected, (level, cause, months)


def _base(
    level: str,
    category: WorkerCategory,
    hired: date,
    last: int,
    cause: TerminationCause,
) -> Decimal:
    result = terminate(
        Leaver(CCNL, level, hired, category),
        date(2026, 9, last),
        cause,
        probation_until=date(2026, 12, 31),
    )
    (base,) = (i for i in result.pay_items if i.item_id.startswith("base_salary"))
    return base.amount


@pytest.mark.parametrize(
    ("level", "category", "hired", "cause", "paid_to"),
    [
        ("D1", _OFFICE, date(2026, 7, 1), _FIRED, 15),
        ("B2", _OFFICE, date(2026, 7, 1), _FIRED, 15),
        ("D1", _MANUAL, date(2026, 7, 1), _FIRED, 10),
        ("D1", _OFFICE, date(2026, 7, 1), _LEFT, 10),
        ("D1", _OFFICE, date(2026, 9, 1), _FIRED, 10),
        ("B2", _OFFICE, date(2026, 8, 1), _FIRED, 10),
    ],
    ids=[
        "impiegato",
        "third-month-of-B",
        "operaio",
        "resignation",
        "first-month",
        "second-month-of-B",
    ],
)
def test_an_exit_in_the_first_half_of_a_probation_month(
    level: str,
    category: WorkerCategory,
    hired: date,
    cause: TerminationCause,
    paid_to: int,
) -> None:
    """The 10th is paid as a resignation of the 15th, or as the days served."""
    served = _base(level, category, hired, paid_to, _LEFT)

    assert _base(level, category, hired, 10, cause) == served


def test_an_exit_in_the_second_half_pays_the_whole_month() -> None:
    """Dismissed on the 17th in the third month: 2,420.26."""
    paid = _base("D1", _OFFICE, date(2026, 7, 1), 17, _FIRED)

    assert paid == Decimal("2420.26")


@pytest.mark.parametrize("category", [_MANUAL, _OFFICE], ids=["operaio", "impiegato"])
def test_the_notice_at_the_end_of_the_training(category: WorkerCategory) -> None:
    """The minimo of D without IPO, 2,053.03, x 13 / 12 over two: 1,112.06."""
    term = date(2026, 9, 30)
    result = month(
        9,
        events=(NoticeIndemnityEvent(term),),
        hired=date(2023, 10, 1),
        ended=term,
        sector="chimica",
        employment={
            "category": category,
            "contract_type": Apprentice(
                months_elapsed=35,
                programme_months=36,
                training_ends_on=term,
                hired_on_unemployment_benefit=False,
            ),
        },
    )
    (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))

    assert paid == Decimal("1112.06")


@pytest.mark.parametrize(
    ("level", "sector", "category", "amount"),
    [
        ("D", "lubrificanti", _MANUAL, "8697.50"),
        ("D1", "chimica", _OFFICE, "3932.92"),
        ("A1", "chimica", WorkerCategory.QUADRO, "7645.04"),
    ],
    ids=["lub", "D1", "quadro"],
)
def test_the_indemnity_has_the_twelfths_of_the_extra_months(
    level: str, sector: str, category: WorkerCategory, amount: str
) -> None:
    """Dismissed on 30 September, the whole notice paid.

    Lubrificanti (p. 271): 3 months of 2,485.00 x 14 / 12; D1 1 1/2 of
    2,420.26 x 13 / 12; A1 2 of 3,528.48, the EAR in it, x 13 / 12.
    """
    result = month(
        9,
        level,
        sector,
        events=(NoticeIndemnityEvent(date(2026, 9, 30)),),
        ended=date(2026, 9, 30),
        employment={"category": category, "roles": frozenset()},
    )
    (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))

    assert paid == Decimal(amount)
