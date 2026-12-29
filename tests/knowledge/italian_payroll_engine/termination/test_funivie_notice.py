"""Funivie ANEF art. 34 and RDL 13 novembre 1924 n. 1825 art. 10.

Art. 34 c. 1 sets 60, 30 and 15 calendar days for levels I super and I, II
and III, IV to VII, "salvo quanto previsto diversamente dall'art. 10 del
RDL 1825/1924". The RDL gives a dismissed impiegato longer terms by
category and service, from the middle or the end of a month. The three
CCNL groups are read as the three RDL categories (maintainer decision of
2026-12-17, derived until the legal check):

- impiegato of level 2 dismissed after 4 years 11 months: 1 month; after 5
  years: 45 days; after 10: 2 months, all from the 1st or the 16th;
- impiegato of level 1S dismissed after 12 years: 4 months;
- impiegato of level 7 dismissed after 6 years: 30 days;
- operaio of level 2 dismissed after 12 years: the CCNL 30 days, from the
  day after;
- any resignation: the CCNL days, whatever the category and service.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.termination.notice.types import NoticeStart

_WORK = load_ccnl("funivie-anef").work_rules
_RULES = None if _WORK is None else _WORK.notice
_IMP, _OP = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_MID = NoticeStart.FIRST_OR_SIXTEENTH


@pytest.mark.parametrize(
    ("level", "category", "cause", "months", "expected"),
    [
        ("2", _IMP, _D, 59, (1, 0, _MID)),
        ("2", _IMP, _D, 60, (0, 45, _MID)),
        ("2", _IMP, _D, 120, (2, 0, _MID)),
        ("1S", _IMP, _D, 144, (4, 0, _MID)),
        ("1", WorkerCategory.QUADRO, _D, 70, (3, 0, _MID)),
        ("7", _IMP, _D, 72, (0, 30, _MID)),
        ("2", _OP, _D, 144, (0, 30, None)),
        ("1S", _IMP, _R, 144, (0, 60, None)),
        ("5", None, _R, 30, (0, 15, None)),
    ],
)
def test_the_band_of_each_case(
    level: str,
    category: WorkerCategory | None,
    cause: TerminationCause,
    months: int,
    expected: tuple[int, int, NoticeStart | None],
) -> None:
    """Months, days and start of the band the worker takes."""
    assert _RULES is not None
    band = _RULES.band(level, cause, months, category)

    assert band is not None
    assert (band.months, band.days, band.starts) == expected


def test_a_dismissal_of_an_unstated_category_has_no_band() -> None:
    """The run asks Employment.category instead of guessing it."""
    assert _RULES is not None
    assert _RULES.band("3", _D, 30, None) is None


def test_the_reading_is_derived() -> None:
    """The mapping of levels to RDL categories awaits the legal check."""
    assert _RULES is not None
    assert _RULES.provenance.status is ProvenanceStatus.DERIVED
