"""ANIA art. 69 and 132: the notice by 25 years of service.

An amministrativo of level 4 dismissed for justified reason in January
2026 after ten years: 6 months; after 25 years: 9.  A Funzionario (level 7):
7 and 10.  A resignation: one month for both.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause

pytestmark = pytest.mark.census("assicurazioni-ania")


_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.parametrize(
    ("level", "months", "cause", "notice"),
    [
        ("L4", 120, _D, 6),
        ("L4", 299, _D, 6),
        ("L4", 300, _D, 9),
        ("L7", 299, _D, 7),
        ("L7", 300, _D, 10),
        ("L4", 300, _R, 1),
        ("L7", 12, _R, 1),
    ],
)
def test_the_months_of_notice(
    level: str, months: int, cause: TerminationCause, notice: int
) -> None:
    """25 years completed close the first band."""
    rules = load_ccnl("assicurazioni-ania").work_rules
    assert rules is not None
    assert rules.notice is not None
    band = rules.notice.band(level, cause, months)

    assert band is not None
    assert (band.months, band.days) == (notice, 0)
