"""Commercio arts. 196-197: the paid aspettativa of a serious illness (2026 text).

Art. 196 (PDF p. 210) lets a worker with a "patologia grave e continuativa
che comporti terapie salvavita" stay away past the 180 days of art. 190;
art. 197 (PDF p. 211): "i primi 60 giorni [...] saranno indennizzati nella
misura prevista al n. 3 lett. b dell'art. 191", the 100% of the net pay.
An illness from 1 January 2026: day 181 is past the comporto of an
ordinary illness; for a serious one days 181 to 240 are paid at 100% and
day 241 is past it (the rest of the aspettativa is unpaid).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.mutation.italian_payroll_engine.sickness.cumulation.year.test_serious_illness import (  # noqa: E501
    _day,
    _rules,
)

_START = date(2026, 1, 1)
_END = _START + timedelta(days=270)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("serious", "index", "beyond", "rate"),
    [
        (False, 180, False, "1"),
        (False, 181, True, "1"),
        (True, 4, False, "0.75"),
        (True, 181, False, "1"),
        (True, 240, False, "1"),
        (True, 241, True, "1"),
    ],
)
def test_the_sixty_paid_days_of_art_197(
    *, serious: bool, index: int, beyond: bool, rate: str
) -> None:
    """Whether the day is past the comporto, and its integration rate."""
    episode = SicknessEpisode("episode", _START, _END, serious_illness=serious)

    assert _day(_rules("commercio-confcommercio"), episode, index) == (
        beyond,
        Decimal(rate),
    )
