"""Portieri Confedilizia: notice by profile, lodging and service.

Art. 133: "In caso di eliminazione del servizio di portierato, il datore di
lavoro è tenuto [...] a dare un preavviso di mesi 12".
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.causes.types import DismissalGround
from italian_payroll_engine.employment.period.inputs import TerminationCause

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(
    ("level", "cause", "months", "ground", "expected"),
    [
        ("A2", _R, 30, None, (3, 0)),
        ("A1", _D, 30, None, (0, 45)),
        ("A1", _D, 30, DismissalGround.CLOSURE, (12, 0)),
        ("B5", _R, 30, None, (0, 14)),
        ("C1", _D, 30, None, (0, 60)),
        ("C4_PRIMO_IMPIEGO", _D, 80, None, (0, 30)),
        ("D3", _R, 80, None, (0, 45)),
    ],
)
def test_the_band_by_profile(
    level: str,
    cause: TerminationCause,
    months: int,
    ground: DismissalGround | None,
    expected: tuple[int, int],
) -> None:
    """Lodging, service and the elimination of the porterage set the notice."""
    work = load_ccnl("portieri-fabbricati-confedilizia").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, months, None, date(2015, 1, 1), ground)

    assert band is not None
    assert (band.months, band.days) == expected
