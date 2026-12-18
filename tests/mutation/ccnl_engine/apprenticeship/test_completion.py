"""Assofarm training ends after three years, subject to suspension extensions."""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.apprenticeship.completion import completed_contract
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.services import _resolve_chain
from ccnl_engine.employment.inputs import Apprentice, Permanent
from ccnl_engine.errors import MissingRequiredFactError

_CCNL = load_ccnl("farmacie-municipalizzate-assofarm")
_LEVEL = _CCNL.level_by_code("4")
_START = date(2023, 1, 1)
_JANUARY = date(2026, 1, 1)


def _base(apprentice: Apprentice) -> Decimal:
    chain, _ = _resolve_chain(_CCNL, _LEVEL, apprentice, _JANUARY, hired_on=_START)
    return chain.base


def test_communicated_completion_pays_qualified_level() -> None:
    """EUR 1,522.17 becomes EUR 1,652.61, a EUR 130.44 base increase."""
    assert _base(
        Apprentice(36, programme_months=36, training_ends_on=date(2025, 12, 31))
    ) == Decimal("1652.61")
    assert _base(
        Apprentice(37, programme_months=36, training_ends_on=date(2025, 12, 31))
    ) == Decimal("1652.61")


def test_suspension_threshold_and_extended_date() -> None:
    """30 days leave EUR 1,652.61; 31 extend to 31 January, EUR 1,522.17."""
    assert _base(Apprentice(36, programme_months=36, suspension_days=(30,))) == Decimal(
        "1652.61"
    )
    assert _base(Apprentice(37, programme_months=36, suspension_days=(31,))) == Decimal(
        "1522.17"
    )
    assert _base(
        Apprentice(37, programme_months=36, training_ends_on=date(2026, 1, 31))
    ) == Decimal("1522.17")
    assert isinstance(
        completed_contract(
            _CCNL,
            _LEVEL,
            Apprentice(37, suspension_days=(31,)),
            date(2026, 2, 1),
            _START,
        ),
        Permanent,
    )


def test_other_tracks_keep_their_open_ended_progression() -> None:
    """An unrelated CCNL does not infer a 36-month conversion or base change."""
    other = load_ccnl("multiservizi-anip")
    apprentice = Apprentice(37, programme_months=36)
    assert (
        completed_contract(other, other.levels[0], apprentice, _JANUARY, _START)
        is apprentice
    )


def test_a_stated_end_closes_a_track_of_no_set_length() -> None:
    """Commercio sets no length: the stated end converts the apprentice."""
    commercio = load_ccnl("commercio-confcommercio")
    level = commercio.level_by_code("4")
    stated = Apprentice(36, track="livelli_2_5", training_ends_on=date(2025, 12, 31))
    unstated = Apprentice(36, track="livelli_2_5")

    assert isinstance(
        completed_contract(commercio, level, stated, _JANUARY, _START), Permanent
    )
    assert completed_contract(commercio, level, unstated, _JANUARY, _START) is unstated


def test_unknown_end_blocks_before_repeating_apprentice_pay() -> None:
    """The missing suspension history cannot silently produce EUR 1,522.17."""
    with pytest.raises(MissingRequiredFactError, match="training end"):
        _base(Apprentice(37, programme_months=36))
    assert _base(Apprentice(35, programme_months=36)) == Decimal("1522.17")


def test_without_the_start_the_completion_cannot_be_dated() -> None:
    """Past the training months with no hire day nor stated end: a fact missing."""
    with pytest.raises(MissingRequiredFactError, match="start date"):
        completed_contract(
            _CCNL,
            _LEVEL,
            Apprentice(37, programme_months=36, suspension_days=(30,)),
            _JANUARY,
            None,
        )


def test_a_suspension_extension_needs_the_training_months() -> None:
    """The extension counts from the training end, which must be stated."""
    track = next(
        t
        for t in _CCNL.apprenticeship
        if getattr(t, "suspension_extension_over_days", None) is not None
    )
    data = track.model_dump()
    data["training_months"] = None

    with pytest.raises(ValueError, match="requires training_months"):
        type(track).model_validate(data)
