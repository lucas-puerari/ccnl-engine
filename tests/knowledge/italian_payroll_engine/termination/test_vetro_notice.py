"""Vetro meccanizzato art. 73, 2023 coordinated text, derived (2026-12-17).

First-working (meccanizzati) tables:

- operaio of level D after 7 years: 16 working days, either cause, from
  the day after;
- qualifica speciale of level C after 12 years: 2 months on dismissal, 1
  month on resignation;
- impiegato of level E2 after 3 years: 1 1/2 months on dismissal, 22 days
  on resignation, from the middle or the end of the month;
- quadro of level A after 11 years: 4 months on dismissal.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

_WORK = load_ccnl("vetro-meccanizzato-assovetro").work_rules
_RULES = None if _WORK is None else _WORK.notice
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_QS = frozenset({"qualifica_speciale"})


@pytest.mark.parametrize(
    ("level", "category", "roles", "cause", "months", "expected"),
    [
        ("D", WorkerCategory.OPERAIO, frozenset(), _D, 84, (0, 16, True)),
        ("D", WorkerCategory.OPERAIO, frozenset(), _R, 84, (0, 16, True)),
        ("C", None, _QS, _D, 144, (2, 0, False)),
        ("C", None, _QS, _R, 144, (1, 0, False)),
        ("E", WorkerCategory.OPERAIO, _QS, _D, 36, (0, 15, False)),
        ("D", WorkerCategory.IMPIEGATO, _QS, _R, 36, (0, 15, False)),
        ("E2", WorkerCategory.IMPIEGATO, frozenset(), _D, 36, (1, 15, False)),
        ("E2", WorkerCategory.IMPIEGATO, frozenset(), _R, 36, (0, 22, False)),
        ("A", WorkerCategory.QUADRO, frozenset(), _D, 132, (4, 0, False)),
    ],
)
def test_the_band_of_each_gruppo(
    level: str,
    category: WorkerCategory | None,
    roles: frozenset[str],
    cause: TerminationCause,
    months: int,
    expected: tuple[int, int, bool],
) -> None:
    """Months, days and whether the days are working days."""
    assert _RULES is not None
    band = _RULES.band(level, cause, months, category, roles=roles)

    assert band is not None
    assert (band.months, band.days, band.working_days) == expected


def test_the_starts() -> None:
    """Gruppi 1 and 2 from the 1st or the 16th, the operai from the day after."""
    assert _RULES is not None
    assert _RULES.starts is NoticeStart.FIRST_OR_SIXTEENTH
    band = _RULES.band("F", _D, 12, WorkerCategory.OPERAIO)
    assert band is not None
    assert band.starts is NoticeStart.DAY_AFTER
