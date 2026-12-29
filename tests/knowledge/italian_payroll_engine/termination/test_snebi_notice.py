"""Consorzi di bonifica art. 115: the notice by area, function and service.

The norma transitoria adds two months to the dismissal of a worker with 10
to 20 years of service on 31 July 1994: the hires of 31 July 1974 to 30
July 1984, all beyond 20 years of service by now.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


@pytest.mark.census("consorzi-di-bonifica-snebi")
@pytest.mark.parametrize(
    ("level", "cause", "months", "hired", "notice"),
    [
        ("A160", _D, 300, date(2001, 1, 1), (12, 0)),  # direttivo beyond 20 years
        ("A160", _D, 500, date(1980, 1, 1), (14, 0)),  # the transitional cohort
        ("A160", _D, 500, date(1974, 7, 30), (12, 0)),  # a day before it
        ("A134", _D, 500, date(1984, 7, 30), (10, 0)),  # its last day, concetto
        ("D100", _D, 500, date(1984, 7, 31), (6, 0)),  # a day after it
        ("D100", _D, 30, date(2024, 1, 1), (2, 0)),  # the rest, up to 5 years
        ("A170", _R, 200, date(2010, 1, 1), (5, 0)),  # ten months halved
        ("B128", _R, 100, date(2018, 1, 1), (1, 15)),  # three months halved
        ("B128", _R, 500, date(1980, 1, 1), (3, 0)),  # no transitional months
    ],
)
def test_the_band_of_the_level_service_and_hire(
    level: str,
    cause: TerminationCause,
    months: int,
    hired: date,
    notice: tuple[int, int],
) -> None:
    """The ladders of art. 115, halved on resignation by art. 109."""
    work = load_ccnl("consorzi-di-bonifica-snebi").work_rules
    assert work is not None
    assert work.notice is not None

    band = work.notice.band(level, cause, months, hired_on=hired)

    assert band is not None
    assert (band.months, band.days) == notice
