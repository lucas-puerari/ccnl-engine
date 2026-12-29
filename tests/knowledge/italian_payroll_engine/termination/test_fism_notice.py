"""FISM art. 88: the notice by level, four months on a school closure.

Level IV: two months for a dismissal or a resignation; a dismissal on the
total closure of the school or of one of its orders: four months, at any
level.  An ordinary dismissal states no ground.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.census("scuole-materne-fism")
@pytest.mark.parametrize(
    ("level", "cause", "ground", "months"),
    [
        ("IV", _D, None, 2),
        ("IV", _R, None, 2),
        ("I", _D, DismissalGround.JUSTIFIED_REASON, 1),
        ("VIII", _D, None, 3),
        ("IV", _D, DismissalGround.CLOSURE, 4),
        ("VIII", _D, DismissalGround.CLOSURE, 4),
    ],
)
def test_the_months_of_notice(
    level: str, cause: TerminationCause, ground: DismissalGround | None, months: int
) -> None:
    """The level group, or the closure whatever the level."""
    rules = load_ccnl("scuole-materne-fism").work_rules
    assert rules is not None
    assert rules.notice is not None
    band = rules.notice.band(level, cause, 12, ground=ground)

    assert band is not None
    assert (band.months, band.days) == (months, 0)
