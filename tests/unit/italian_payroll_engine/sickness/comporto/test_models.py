"""The comporto window of a serious illness counted over months of its own."""

from __future__ import annotations

from italian_payroll_engine.sickness.comporto.models import (
    ComportoWindow,
    window_of_illness,
)

_LEGNO = ComportoWindow(
    seniority_months_from=0,
    comporto_days=365,
    window_months=18,
    serious_window_months=24,
)


def test_a_serious_illness_counts_its_own_months() -> None:
    """Legno-lapidei art. 49, renewal 2022: 12 months over 24, not 18."""
    window = window_of_illness((_LEGNO,), 6, serious=True)
    assert window is not None
    assert (window.window_months, window.comporto_days) == (24, 365)


def test_another_illness_keeps_the_window() -> None:
    """The ordinary 18 months; a window without serious months is kept."""
    assert window_of_illness((_LEGNO,), 6, serious=False) is _LEGNO
    plain = _LEGNO.model_copy(update={"serious_window_months": None})
    assert window_of_illness((plain,), 6, serious=True) is plain


def test_no_window() -> None:
    """A CCNL without windows has none."""
    assert window_of_illness((), 6, serious=True) is None
