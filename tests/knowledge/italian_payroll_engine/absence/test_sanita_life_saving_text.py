"""Comparto Sanità: the days of life-saving therapies are paid in full.

CCNL 27.10.2025 art. 41 c. 1 (PDF p. 61): those days "sono esclusi dal
computo delle assenze per malattia, ai fini della maturazione del periodo di
comporto [...] In tali giornate il dipendente ha diritto all'intero
trattamento economico"; c. 3 adds those of their side effects.

A nurse has 2,298.21 a month, 88.39 a day (over 26).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.sanita_cases import run

pytestmark = pytest.mark.census("sanita-aran")

_MARCH = tuple(date(2026, 3, day) for day in range(1, 32))
_FULL = Decimal("2298.21")
_CENTS = Decimal("0.02")


def _gross(days_before: int, therapies: tuple[date, ...]) -> Decimal:
    """Return the gross of March 2026, sick since ``days_before`` its first day.

    Returns:
        The gross less the days off, once.
    """
    first = _MARCH[0] - timedelta(days=days_before)
    episode = SicknessEpisode(
        "illness", first, _MARCH[-1], excluded_comporto_days=therapies
    )
    result = run(3, episode)
    return gross_before_public_tfr(result) - paid(result, "_abs")


@pytest.mark.parametrize("days_before", [0, 270, 360, 540, 700])
def test_a_month_of_therapies_is_paid_whole(days_before: int) -> None:
    """At 90%, at 50% and past the eighteen months too."""
    assert _gross(days_before, _MARCH) == pytest.approx(_FULL, abs=_CENTS)


def test_earlier_therapies_put_off_the_reduction() -> None:
    """The 90% starts on day 271 counted: 11 March, or 21 March after ten therapies."""
    february = tuple(date(2026, 2, day) for day in range(1, 11))

    # 18 and 9 weekdays from Monday to Saturday, a tenth of 88.39 each.
    assert _gross(260, ()) == pytest.approx(_FULL - Decimal("159.11"), abs=_CENTS)
    assert _gross(260, february) == pytest.approx(_FULL - Decimal("79.55"), abs=_CENTS)


def test_the_other_sick_days_stay_reduced() -> None:
    """At 50% the first ten days of therapy are whole, the others are not."""
    # 8 weekdays from Monday to Saturday, half of 88.39 back on each.
    half = Decimal("1149.11")

    assert _gross(400, ()) == pytest.approx(half, abs=_CENTS)
    assert _gross(400, _MARCH[:10]) == pytest.approx(
        half + Decimal("353.57"), abs=_CENTS
    )
