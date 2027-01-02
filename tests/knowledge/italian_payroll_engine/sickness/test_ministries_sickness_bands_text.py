"""Funzioni Centrali ordinary and protected sickness in September 2026."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_DAY = date(2026, 9, 14)


def _run(
    *history: SicknessEpisode, therapy: bool = False, service: bool = False
) -> PeriodResult:
    """Price the current one-day certificate independently of the past payslips.

    Returns:
        The month with the new absence and the replacement pay.
    """
    opening = PeriodState.zero()
    return commercio_run(
        SicknessEpisode(
            "current",
            _DAY,
            _DAY,
            hospital_stays=(),
            service_cause=service,
            excluded_comporto_days=(_DAY,) if therapy else (),
        ),
        month=9,
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
        opening=replace(
            opening, accrual=replace(opening.accrual, sickness_episodes=history)
        ),
    )


def _prior(days: int) -> SicknessEpisode:
    """Build the accumulated sick leave before the current certificate.

    Returns:
        The earlier episode, ending before the current one starts.
    """
    return SicknessEpisode(
        "prior",
        _DAY - timedelta(days=days + 1),
        _DAY - timedelta(days=2),
        hospital_stays=(),
        excluded_comporto_days=(),
    )


def _paid(result: PeriodResult) -> Decimal:
    """Total the employer sickness postings.

    Returns:
        The amount paid during sickness, not the residual salary.
    """
    return sum(
        (i.amount for i in result.pay_items if i.kind == "sickness_item"), Decimal(0)
    )


@pytest.mark.parametrize(
    ("days", "amount"),
    [
        pytest.param(269, "61.15", id="last-full-day"),
        pytest.param(270, "55.04", id="first-at-90"),
        pytest.param(359, "55.04", id="last-at-90"),
        pytest.param(360, "30.58", id="first-at-50"),
        pytest.param(539, "30.58", id="last-at-50"),
        pytest.param(540, "0.00", id="beyond-protected-days"),
    ],
)
def test_ordinary_tiers(days: int, amount: str) -> None:
    """c209278 art. 24(10) p. 39: 1834.56/30 x 100%, 90%, 50%, then no pay."""
    assert _paid(_run(_prior(days))) == Decimal(amount)


def test_rolling_window_counts_the_three_year_cutoff_not_the_day_before() -> None:
    """c209278 art. 24(1) p. 38: include 15 Sep 2023, not 14 Sep 2023.

    This is the more favorable of the two anniversary readings: excluding
    the old anniversary keeps 61.15 instead of dropping to 55.04.
    """
    inside = date(2023, 9, 15)
    outside = inside - timedelta(days=1)
    assert _paid(
        _run(SicknessEpisode("outside", outside, outside), _prior(269))
    ) == Decimal("61.15")
    assert _paid(
        _run(SicknessEpisode("inside", inside, inside), _prior(269))
    ) == Decimal("55.04")


def test_certified_life_saving_day_does_not_consume_comporto() -> None:
    """c246097 art. 27(1-4) p. 38: full 61.15 even after 540 ordinary days."""
    result = _run(_prior(540), therapy=True)
    assert _paid(result) == Decimal("61.15")
    assert not any(i.code == "sickness_comporto_exceeded" for i in result.issues)


def test_recognized_service_cause_pays_full_within_the_comporto() -> None:
    """c84769 art. 39(3-4) p. 45: the eligible service case pays 61.15, not 30.58."""
    assert _paid(_run(_prior(360), service=True)) == Decimal("61.15")
    assert _paid(_run(_prior(540), service=True)) == Decimal(0)


def test_extra_months_of_a_serious_illness_are_unpaid() -> None:
    """c209278 art. 24(2) and (10)(d), pp. 38-39: no pay past eighteen months.

    The allowance of the Revenue Agency stops too: 1834.56 + 317.95 are off.
    """
    result = commercio_run(
        SicknessEpisode("long", date(2024, 1, 1), date(2026, 3, 31), hospital_stays=()),
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
        roles=frozenset({"administration_revenue_agency"}),
    )
    lost = [i.amount for i in result.pay_items if i.kind == "absence_deduction"]
    assert lost == [Decimal("2152.51")]
    assert _paid(result) == 0
