"""Aziende termali Federterme, art. 42: the notice by level and service.

Up to five years of service completed: level 5 gives 20 days, levels 2-3
one month; beyond five years level 5 gives one month, levels 2-3 one month
and a half; from the 15th or the end of each month, for a dismissal or a
resignation, the notice in the TFR.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

_RULES = load_ccnl("aziende-termali-federterme").work_rules
_NOTICE = None if _RULES is None else _RULES.notice


@pytest.mark.parametrize(
    ("level", "months_of_service", "length"),
    [
        ("5", 60, (0, 20)),
        ("5", 61, (1, 0)),
        ("3", 60, (1, 0)),
        ("3", 61, (1, 15)),
        ("1SA", 61, (3, 0)),
        ("6", 12, (0, 15)),
    ],
)
@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_the_band_of_the_level_and_the_service(
    level: str,
    months_of_service: int,
    length: tuple[int, int],
    cause: TerminationCause,
) -> None:
    """Five years completed close the first band."""
    assert _NOTICE is not None
    band = _NOTICE.band(level, cause, months_of_service)

    assert band is not None
    assert (band.months, band.days) == length


def test_the_notice_starts_mid_or_end_of_month_and_is_in_the_tfr() -> None:
    """Art. 42 IX and IV."""
    assert _NOTICE is not None
    assert (_NOTICE.starts, _NOTICE.tfr_base) == (
        NoticeStart.FIRST_OR_SIXTEENTH,
        True,
    )
