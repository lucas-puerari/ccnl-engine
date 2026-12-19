"""Hand oracles: the therapy days that keep the job but not the pay.

Ceramica sanitaria art. 37, band up to three years: comporto 243 days, 50%
from day 184.  400 therapy days are left out of the comporto up to 243: the
job is kept up to day 486, the pay stops after day 243 (the count without
the therapy days); without ``therapy_unpaid`` the 50% runs to day 486.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.sickness.cumulation.rules import CumulativeTreatment
from ccnl_engine.sickness.cumulation.worker import SicknessWorker
from ccnl_engine.sickness.integration.cumulation import SicknessCumulation
from ccnl_engine.sickness.models import SicknessEpisode

_START = date(2026, 1, 1)
_EPISODE = SicknessEpisode(
    "a",
    _START,
    _START + timedelta(days=599),
    excluded_comporto_days=tuple(_START + timedelta(days=n) for n in range(400)),
    serious_illness=True,
)


def _cumulation() -> SicknessCumulation:
    rules = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.cumulation is not None
    return rules.sickness_rules.cumulation


def _rates(*, unpaid: bool) -> list[tuple[Decimal, Decimal, bool]]:
    rules = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria").work_rules
    assert rules is not None
    sick = rules.sickness_rules
    assert sick is not None
    cumulation = _cumulation().model_copy(update={"therapy_unpaid": unpaid})
    treatment = CumulativeTreatment(sick, cumulation, _EPISODE, (), SicknessWorker())
    days = (243, 244, 486, 487)
    return [
        (d.rate, d.carenza_rate, d.beyond_comporto)
        for n in days
        if (d := treatment.day(n, _START + timedelta(days=n - 1)))
    ]


def test_the_bundle_leaves_the_therapy_days_unpaid() -> None:
    """Ceramica sanitaria sets the flag."""
    assert _cumulation().therapy_unpaid


def test_unpaid_from_the_day_after_the_comporto_without_the_therapy() -> None:
    """Day 243 at 50%, days 244-486 unpaid within the comporto, 487 past it."""
    half, nothing = Decimal("0.50"), Decimal(0)
    assert _rates(unpaid=True) == [
        (half, half, False),
        (nothing, nothing, False),
        (nothing, nothing, False),
        (half, half, True),
    ]


def test_paid_at_half_through_the_comporto_without_the_flag() -> None:
    """Without the flag the 50% runs to day 486."""
    half = Decimal("0.50")
    assert _rates(unpaid=False) == [
        (half, half, False),
        (half, half, False),
        (half, half, False),
        (half, half, True),
    ]


def test_the_flag_defaults_to_paid() -> None:
    """A CCNL that does not set the flag pays the days."""
    assert not SicknessCumulation.model_fields["therapy_unpaid"].default
