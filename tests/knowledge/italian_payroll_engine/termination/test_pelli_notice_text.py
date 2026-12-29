"""Pelli arts. 81, 89 and 98 (official text of 22 December 2023, PDF pp. 123-134).

Every cell of the tables, read through the bundle bands:

- operai (art. 81), either cause: "Fino a 5 anni compiuti | 4 settimane |
  2 settimane", "Oltre i 5 anni e fino a 10 | 5 settimane | 3 settimane",
  "Oltre i 10 anni | 6 settimane | 4 settimane" for levels 4-4S and 2-3;
- intermedi (art. 89, levels 5-4S-4): 1 month and a half, 2 months, 2 and a
  half on dismissal;
- impiegati (art. 98): level 6 2, 3, 4 months; levels 5-4S-4 1 and a half,
  2, 2 and a half (the page image: not 3 and a half); levels 3-2 1, 1 and
  a half, 2.

A resignation of an intermedio or impiegato owes half (ipotesi of 1 March
2021, pp. 19-20: "i predetti termini di preavviso sono ridotti alla metà"),
a month of 30 days and a half day rounded down.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory

pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_SERVICE = (60, 120, 121)
_OPERAI = {"4": (28, 35, 42), "4S": (28, 35, 42), "3": (14, 21, 28), "2": (14, 21, 28)}
_IMPIEGATI = {
    "6": ((2, 0), (3, 0), (4, 0)),
    "5": ((1, 15), (2, 0), (2, 15)),
    "4S": ((1, 15), (2, 0), (2, 15)),
    "4": ((1, 15), (2, 0), (2, 15)),
    "3": ((1, 0), (1, 15), (2, 0)),
    "2": ((1, 0), (1, 15), (2, 0)),
}
_INTERMEDI = dict.fromkeys(("5", "4S", "4"), _IMPIEGATI["5"])


def _term(
    level: str,
    cause: TerminationCause,
    months: int,
    category: WorkerCategory,
    roles: frozenset[str] = frozenset(),
) -> tuple[int, int]:
    work = load_ccnl("pelli-cuoio-industria-assopellettieri").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, months, category, roles=roles)
    assert band is not None
    return band.months, band.days


def _half(term: tuple[int, int]) -> tuple[int, int]:
    days = (term[0] * 30 + term[1]) // 2
    return divmod(days, 30)


@pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
def test_the_operai_weeks(cause: TerminationCause) -> None:
    """Art. 81: calendar weeks by level and service, the same for both."""
    got = {
        lv: tuple(_term(lv, cause, m, WorkerCategory.OPERAIO)[1] for m in _SERVICE)
        for lv in _OPERAI
    }

    assert got == _OPERAI


@pytest.mark.parametrize(
    ("category", "roles", "table"),
    [
        (WorkerCategory.IMPIEGATO, frozenset(), _IMPIEGATI),
        (WorkerCategory.OPERAIO, frozenset({"intermedio"}), _INTERMEDI),
    ],
    ids=["impiegati", "intermedi"],
)
def test_the_dismissal_months(
    category: WorkerCategory,
    roles: frozenset[str],
    table: dict[str, tuple[tuple[int, int], ...]],
) -> None:
    """Arts. 89 and 98: months and half months by level and service."""
    got = {
        lv: tuple(_term(lv, _D, m, category, roles) for m in _SERVICE) for lv in table
    }

    assert got == table


@pytest.mark.parametrize(
    ("category", "roles", "table"),
    [
        (WorkerCategory.IMPIEGATO, frozenset(), _IMPIEGATI),
        (WorkerCategory.OPERAIO, frozenset({"intermedio"}), _INTERMEDI),
    ],
    ids=["impiegati", "intermedi"],
)
def test_a_resignation_owes_half(
    category: WorkerCategory,
    roles: frozenset[str],
    table: dict[str, tuple[tuple[int, int], ...]],
) -> None:
    """Half of each dismissal term: 22 days for 1 month and a half."""
    got = {
        lv: tuple(_term(lv, _R, m, category, roles) for m in _SERVICE) for lv in table
    }

    assert got == {lv: tuple(_half(t) for t in terms) for lv, terms in table.items()}
    assert _term("4", _R, 60, category, roles) == (0, 22)
    assert _term("4", _R, 121, category, roles) == (1, 7)


def test_a_quadro_takes_the_level_6_terms() -> None:
    """Art. 100: the quadri take the rules of the impiegati of level 6."""
    assert _term("6", _D, 121, WorkerCategory.QUADRO) == (4, 0)
    assert _term("6", _R, 121, WorkerCategory.QUADRO) == (2, 0)
