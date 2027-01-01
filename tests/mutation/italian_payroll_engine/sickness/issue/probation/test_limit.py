"""How long after the hire the probation can still cover an illness.

Hired on 1 April 2026: the six months of D.Lgs. 104/2022 art. 7 c. 1 end on
30 September 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.issue.probation.rules import (
    Probation,
    probation_at,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_HIRED = date(2026, 4, 1)
_WORKER = SicknessWorker(hired_on=_HIRED)
_TEN_DAYS = SicknessEpisode("a", date(2026, 5, 4), date(2026, 5, 13))


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        pytest.param(date(2026, 4, 1), Probation.POSSIBLE, id="hire"),
        pytest.param(date(2026, 9, 30), Probation.POSSIBLE, id="last-day"),
        pytest.param(date(2026, 10, 1), Probation.IF_EXTENDED, id="day-after"),
        pytest.param(date(2027, 3, 31), Probation.IF_EXTENDED, id="twelfth-month"),
        pytest.param(date(2027, 4, 1), Probation.OVER, id="a-year-later"),
    ],
)
def test_the_limit_counts_from_the_hire(day: date, expected: Probation) -> None:
    """Six months of law, then the notice up to the year of the engine."""
    assert probation_at(_WORKER, day, ()) is expected


def test_a_known_sickness_extends_the_probation() -> None:
    """Ten sick days in May move the end from 30 September to 10 October."""
    last, after = date(2026, 10, 10), date(2026, 10, 11)
    assert probation_at(_WORKER, last, (_TEN_DAYS,)) is Probation.POSSIBLE
    assert probation_at(_WORKER, after, (_TEN_DAYS,)) is Probation.IF_EXTENDED


def test_a_sickness_in_the_extension_extends_it_again() -> None:
    """Five more days from 6 October, within it: the end is 15 October."""
    more = SicknessEpisode("b", date(2026, 10, 6), date(2026, 10, 10))
    known = (more, _TEN_DAYS)
    assert probation_at(_WORKER, date(2026, 10, 15), known) is Probation.POSSIBLE
    assert probation_at(_WORKER, date(2026, 10, 16), known) is Probation.IF_EXTENDED


def test_a_sickness_out_of_the_probation_extends_nothing() -> None:
    """Days after the end, of the illness itself or before the hire."""
    after = SicknessEpisode("c", date(2026, 10, 5), date(2026, 10, 30))
    before = SicknessEpisode("d", date(2026, 3, 2), date(2026, 3, 31))
    itself = SicknessEpisode("e", date(2026, 10, 1), date(2026, 10, 20))
    for episode in (after, before, itself):
        day = date(2026, 11, 2) if episode is after else date(2026, 10, 1)
        assert probation_at(_WORKER, day, (episode,)) is Probation.IF_EXTENDED


@pytest.mark.parametrize(
    ("worker", "expected"),
    [
        pytest.param(SicknessWorker(), Probation.POSSIBLE, id="no-hire-date"),
        pytest.param(
            SicknessWorker(hired_on=_HIRED, weekly_hours=Decimal(3)),
            Probation.POSSIBLE,
            id="three-hours",
        ),
        pytest.param(
            SicknessWorker(hired_on=_HIRED, weekly_hours=Decimal("3.5")),
            Probation.OVER,
            id="more-hours",
        ),
    ],
)
def test_the_decree_needs_a_hire_and_more_than_three_hours(
    worker: SicknessWorker, expected: Probation
) -> None:
    """Art. 1 c. 4 lett. b) leaves out up to three hours a week."""
    assert probation_at(worker, date(2028, 1, 10), ()) is expected
