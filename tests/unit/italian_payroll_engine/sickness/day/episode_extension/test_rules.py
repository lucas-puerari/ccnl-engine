"""Direct thresholds of retroactive pay and serious-illness protection."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.comporto.disability.models import (
    DisabilityBand,
    DisabilityExtension,
)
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


def _extension(protected: int | None = None) -> DisabilityExtension:
    return DisabilityExtension(
        valid_from=date(2024, 7, 16),
        bands=(
            DisabilityBand(seniority_months_from=0, extra_days=90),
            DisabilityBand(seniority_months_from=60, extra_days=120),
        ),
        rate=Decimal(0),
        protected_days=protected,
        paid_days=protected,
    )


@pytest.mark.parametrize(
    ("extension", "months", "first", "days"),
    [
        (None, 0, date(2026, 1, 1), 455),
        (_extension(300), 0, date(2026, 1, 1), 455),
        (_extension(), 0, date(2026, 1, 1), 364),
        (_extension(), 59, date(2026, 1, 1), 364),
        (_extension(), 60, date(2026, 1, 1), 394),
        (_extension(), 0, date(2024, 7, 16), 364),
        (_extension(), 0, date(2024, 7, 15), 274),
    ],
    ids=[
        "one-number",
        "by-episode",
        "ninety-more",
        "before-five-years",
        "by-seniority",
        "first-day",
        "day-before",
    ],
)
def test_the_days_of_a_disabled_worker(
    extension: DisabilityExtension | None, months: int, first: date, days: int
) -> None:
    """One number of the CCNL, or the nine months with the days added to them."""
    ccnl = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        disabled_comporto_days=455,
        disability_extension=extension,
    )
    assert rules.disability_days(ccnl, months, first, 274) == days


def test_the_days_added_need_no_number_of_their_own() -> None:
    """Without either there is none; the days added stand alone."""
    plain = SicknessRules(carenza_integration_rate=_ONE, full_pay_integration_rate=_ONE)
    added = plain.model_copy(update={"disability_extension": _extension()})
    assert rules.disability_days(plain, 0, date(2026, 1, 1), 274) is None
    assert rules.disability_days(added, 0, date(2026, 1, 1), 365) == 455
