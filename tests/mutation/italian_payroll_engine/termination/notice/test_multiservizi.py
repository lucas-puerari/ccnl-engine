"""Multiservizi ANIP, art. 57 of the CCNL of 31 May 2011: the notice by category.

Operai 15 days on dismissal and 7 on resignation; impiegati of level 7 and
quadri 2 months 15 days, 3 months 15 days, 4 months 15 days up to 5, up to
10, over 10 years, the resignation half of it, a half day rounded down.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.parametrize(
    ("level", "category", "cause", "service", "term"),
    [
        ("3", WorkerCategory.OPERAIO, _D, 200, (0, 15)),
        ("3", WorkerCategory.OPERAIO, _R, 200, (0, 7)),
        ("7", WorkerCategory.IMPIEGATO, _D, 130, (4, 15)),
        ("7", WorkerCategory.IMPIEGATO, _R, 130, (2, 7)),
        ("Q", WorkerCategory.QUADRO, _D, 30, (2, 15)),
        ("4", WorkerCategory.IMPIEGATO, _R, 70, (0, 22)),
    ],
)
def test_the_multiservizi_notice(
    level: str,
    category: WorkerCategory,
    cause: TerminationCause,
    service: int,
    term: tuple[int, int],
) -> None:
    """Art. 57: operai in days, impiegati and quadri by level and service."""
    work = load_ccnl("multiservizi-anip").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, service, category)
    assert band is not None
    assert (band.months, band.days) == term
