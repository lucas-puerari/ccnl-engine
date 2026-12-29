"""Lavanderie industriali art. 114 and 124: operai and impiegati apart.

B1, Qualificata/Base: an operaio has one month of notice at any service, an
impiegato one month up to five years, one and a half up to ten, then two.
The operai notice runs from any day, the impiegati one from the 16th or the
1st.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

pytestmark = pytest.mark.census("lavanderie-industriali-assosistema")

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_OP, _IMP = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _notice() -> NoticeRules:
    rules = load_ccnl("lavanderie-industriali-assosistema").work_rules
    assert rules is not None
    assert rules.notice is not None
    return rules.notice


@pytest.mark.parametrize(
    ("category", "months", "cause", "length", "start"),
    [
        (_OP, 48, _D, (1, 0), NoticeStart.DAY_AFTER),
        (_OP, 150, _R, (1, 0), NoticeStart.DAY_AFTER),
        (_IMP, 60, _D, (1, 0), NoticeStart.FIRST_OR_SIXTEENTH),
        (_IMP, 61, _D, (1, 15), NoticeStart.FIRST_OR_SIXTEENTH),
        (_IMP, 121, _R, (2, 0), NoticeStart.FIRST_OR_SIXTEENTH),
    ],
)
def test_the_b1_notice_by_category(
    category: WorkerCategory,
    months: int,
    cause: TerminationCause,
    length: tuple[int, int],
    start: NoticeStart,
) -> None:
    """The category selects the table and the start."""
    rules = _notice()
    band = rules.band("B1", cause, months, category)

    assert band is not None
    assert ((band.months, band.days), band.starts or rules.starts) == (length, start)


def test_no_row_no_band() -> None:
    """The text sets no impiegato notice for A1 nor any for the quadro D2."""
    rules = _notice()

    assert rules.band("A1", _D, 12, _IMP) is None
    assert rules.band("D2", _D, 12, WorkerCategory.QUADRO) is None
