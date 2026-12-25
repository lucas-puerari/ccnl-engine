"""A tier of the sick pay for a length of service.

Comunicazione artigianato art. 69: nothing after six months, half of the pay for
four months more over six years of service.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource
from ccnl_engine.sickness.comporto.models import ComportoWindow
from ccnl_engine.sickness.cumulation.rules import SicknessWorker
from ccnl_engine.sickness.day.models import SickPayRules
from ccnl_engine.sickness.indemnity.loaders import load_sick_pay_rates
from ccnl_engine.sickness.integration.models import SicknessRules
from ccnl_engine.sickness.integration.tier import SicknessTier
from ccnl_engine.sickness.models import SicknessEpisode, SicknessHistory

_ONE, _HALF, _ZERO = Decimal(1), Decimal("0.5"), Decimal(0)
_FIRST = date(2026, 1, 1)
_TIERS = (
    SicknessTier(month_from=7, integration_rate=_ZERO),
    SicknessTier(
        month_from=7, month_until=11, integration_rate=_HALF, seniority_months_from=72
    ),
)
_WINDOW = ComportoWindow(seniority_months_from=0, window_months=24, comporto_days=365)


def _pay(
    hired: date | None, windows: tuple[ComportoWindow, ...], days: int = 330
) -> tuple[SickPayRules, SicknessEpisode]:
    seniority = hired and SeniorityFact.since(hired, SenioritySource.PAYSLIP)
    rules = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        max_duration_days=365,
        comporto_windows=windows,
        tiers=_TIERS,
    )
    pay = SickPayRules(
        load_sick_pay_rates(),
        inps_cover=True,
        ccnl=rules,
        worker=SicknessWorker(seniority=seniority or None),
    )
    return pay, SicknessEpisode("a", _FIRST, _FIRST + timedelta(days=days - 1))


@pytest.mark.parametrize("windows", [(), (_WINDOW,)], ids=["episode", "window"])
@pytest.mark.parametrize(
    ("hired", "late"),
    [
        (date(2020, 1, 1), _HALF),
        (date(2020, 1, 2), _ZERO),
        (None, _ZERO),
    ],
    ids=["six-years", "a-day-less", "unknown"],
)
def test_the_half_pay_is_of_a_service(
    windows: tuple[ComportoWindow, ...], hired: date | None, late: Decimal
) -> None:
    """Six years on the first day of the sickness, not on a later one."""
    pay, episode = _pay(hired, windows)
    treatment = pay.treatment(episode, SicknessHistory())

    rates = [
        treatment(i, _FIRST + timedelta(days=i - 1)).rate for i in (180, 181, 300, 301)
    ]
    assert rates == [_ONE, late, late, _ZERO]


@pytest.mark.parametrize(
    ("hired", "days", "asked"),
    [
        (None, 181, True),
        (None, 180, False),
        (date(2020, 1, 1), 181, False),
    ],
)
def test_the_service_is_asked_when_it_matters(
    hired: date | None, days: int, *, asked: bool
) -> None:
    """The sickness passes the months paid whole and no seniority is stated."""
    pay, episode = _pay(hired, (_WINDOW,), days)
    year = pay.year(episode, SicknessHistory())

    assert year is not None
    assert year.seniority_reach is asked


def test_a_tier_of_everybody_asks_nothing() -> None:
    """The tier without a service is the same for all."""
    assert not _TIERS[0].needs_service(400)
