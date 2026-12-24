"""The path of a reduced sick pay with days of life-saving therapy counted in."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from ccnl_engine.sickness.diagnosis import SeriousIllnessKind
from ccnl_engine.sickness.issue.rules import therapy_path
from ccnl_engine.sickness.models import SicknessEpisode

_DAY = date(2026, 3, 2)
_CCNL = SimpleNamespace(meta=SimpleNamespace(ccnl_id="some-ccnl"))
_PATH = ("some-ccnl/life_saving_therapy_counted",)
_PLAIN = SicknessEpisode("plain", _DAY, _DAY)
_STATED = SicknessEpisode("stated", _DAY, _DAY, excluded_comporto_days=(_DAY,))
_SERIOUS = SicknessEpisode("serious", _DAY, _DAY, serious_illness=True)
_KIND = SicknessEpisode(
    "kind",
    _DAY,
    _DAY,
    serious_illness=True,
    serious_illness_kind=SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY,
)


def _pay(*rates: str) -> SimpleNamespace:
    segments = tuple(SimpleNamespace(worker_rate=Decimal(r)) for r in rates)
    return SimpleNamespace(segments=segments)


@pytest.mark.parametrize(
    ("event", "pay", "earlier", "path"),
    [
        (_STATED, _pay("1", "0.9"), (), _PATH),
        (_SERIOUS, _pay("0.5"), (), _PATH),
        (_KIND, _pay("0.5"), (), _PATH),
        (_STATED, None, (), _PATH),
        (_PLAIN, _pay("0.9"), (_STATED,), _PATH),
        (_PLAIN, _pay("0.9"), (_PLAIN,), ()),
        (_STATED, _pay("1", "1"), (), ()),
    ],
    ids=[
        "stated-days",
        "serious",
        "kind",
        "nothing-paid",
        "earlier-episode",
        "no-therapy",
        "paid-in-full",
    ],
)
def test_the_path_of_a_reduced_pay_with_therapies(
    event: SicknessEpisode,
    pay: SimpleNamespace | None,
    earlier: tuple[SicknessEpisode, ...],
    path: tuple[str, ...],
) -> None:
    """Reported when a day is not paid in full and an episode states a therapy."""
    assert therapy_path(_CCNL, event, pay, earlier) == path  # type: ignore[arg-type]


def test_no_path_without_a_ccnl() -> None:
    """Terms without a CCNL name no limitation."""
    assert therapy_path(None, _STATED, None, ()) == ()
