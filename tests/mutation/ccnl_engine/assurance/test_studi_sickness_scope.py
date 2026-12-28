"""Boundary cases for the two unresolved Studi sickness paths."""

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from ccnl_engine.assurance.limitation.services import _studi_sickness_paths
from ccnl_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from ccnl_engine.event.total.handlers import _EventTotals
    from ccnl_engine.period.context.services import RunContext

_ID = "studi-professionali-confprofessioni"


def _paths(
    month: date, *episodes: SicknessEpisode, ccnl_id: str = _ID
) -> frozenset[str]:
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=SimpleNamespace(meta=SimpleNamespace(ccnl_id=ccnl_id)),
            tctx=SimpleNamespace(competence=month),
        )
    )
    events = SimpleNamespace(sickness_episodes=episodes)
    return _studi_sickness_paths(cast("RunContext", ctx), cast("_EventTotals", events))


def test_ordinary_and_other_agreements_have_no_sickness_path() -> None:
    """An event alone does not imply the old serious or extended band."""
    assert _paths(date(2026, 12, 1)) == frozenset()
    illness = SicknessEpisode("one", date(2026, 12, 1), date(2026, 12, 3))
    assert _paths(date(2026, 12, 1), illness) == frozenset()
    assert _paths(date(2026, 12, 1), illness, ccnl_id="other") == frozenset()


def test_old_band_only_blocks_serious_sickness_touching_pre_signature_days() -> None:
    """Only a pre-signature serious day can take the earlier 70% rate."""
    old = SicknessEpisode(
        "one", date(2026, 4, 7), date(2026, 12, 3), serious_illness=True
    )
    assert f"{_ID}/studi_sickness_december_boundary" in _paths(date(2026, 12, 1), old)
    before_band = SicknessEpisode(
        "short", date(2026, 4, 8), date(2026, 12, 3), serious_illness=True
    )
    assert f"{_ID}/studi_sickness_december_boundary" not in _paths(
        date(2026, 12, 1), before_band
    )
    new = SicknessEpisode(
        "two", date(2026, 4, 7), date(2026, 12, 31), serious_illness=False
    )
    assert f"{_ID}/studi_sickness_december_boundary" not in _paths(
        date(2026, 12, 1), new
    )
    assert f"{_ID}/studi_sickness_december_boundary" not in _paths(
        date(2027, 1, 1), old
    )


def test_day_271_crosses_the_unimplemented_disability_limit() -> None:
    """Day 271 blocks while day 270 does not cross the old cap."""
    illness = SicknessEpisode("one", date(2026, 4, 5), date(2026, 12, 31))
    assert f"{_ID}/studi_disability_comporto_360" in _paths(date(2026, 12, 1), illness)
    short = SicknessEpisode("two", date(2026, 4, 6), date(2026, 12, 31))
    assert f"{_ID}/studi_disability_comporto_360" not in _paths(
        date(2026, 12, 1), short
    )
