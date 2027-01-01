"""Direct thresholds of retroactive pay and serious-illness protection."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.comporto.models import ComportoWindow
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.day.episode_extension import rules
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_HALF = Decimal(".5")
_ONE = Decimal(1)


@pytest.mark.parametrize(
    ("length", "index", "beyond", "rate"),
    [
        (10, 5, False, _HALF),
        (11, 5, False, _ONE),
        (11, 6, False, _HALF),
        (11, 5, True, _HALF),
    ],
)
def test_retroactive_pay_requires_both_bounds_and_a_protected_day(
    length: int, index: int, beyond: bool, rate: Decimal
) -> None:
    """After ten days, only protected days through day five receive full pay."""
    ccnl = SicknessRules(
        carenza_integration_rate=_HALF,
        full_pay_integration_rate=_HALF,
        full_from_first_day_over=10,
        full_from_first_day_until=5,
    )
    episode = SicknessEpisode("sample", date(2026, 3, 1), date(2026, 3, length))
    day = rules.full_from_first_day(ccnl, episode, index, CcnlDay(beyond, _HALF, _HALF))
    assert (day.beyond_comporto, day.rate, day.carenza_rate) == (beyond, rate, rate)


@pytest.mark.parametrize(
    ("certified", "extra", "expected"),
    [(True, 120, 120), (True, 80, 100), (False, 120, 100)],
)
def test_serious_illness_keeps_the_greater_limit(
    certified: bool, extra: int, expected: int
) -> None:
    """Certification can increase but never shrink ordinary protection."""
    window = ComportoWindow(
        seniority_months_from=0, window_months=12, comporto_days=100
    )
    assert rules.serious_limit(100, certified, extra) == expected
    extended = rules.serious_window(window, certified, extra)
    assert extended is not None
    assert extended.comporto_days == expected
    assert rules.serious_window(None, certified, extra) is None


@pytest.mark.parametrize(
    ("retroactive", "rate", "gross"),
    [(True, _HALF, True), (False, _ONE, True), (True, _ONE, False)],
)
def test_retroactive_full_pay_uses_net_basis(
    retroactive: bool, rate: Decimal, gross: bool
) -> None:
    """Both retroactivity and the full rate are needed to switch the basis."""
    assert rules.short_band_gross(True, True, retroactive, rate) is gross
