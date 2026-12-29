"""Apprenticeship of ABI and operai agricoli from the full texts.

- ABI, testo coordinato of 23 November 2023 (FABI, sha256
  4d92bc5226736682ddb1eedfaf7940df989fdc3cbbd99d0fa6347fd91979a933), Art. 36:
  every 3a area level is a destination, one level below for 18 months.
- Operai agricoli, CCNL 23 May 2022 (FLAI, sha256
  49ae5803f2081985a0e1a10f64e9019e1b999e808da9d3681eaab24c3dee674c),
  Allegato n. 10: the under-classification counts provincial levels inside
  the area, none paid below its minimo, so the apprentice keeps the area.
"""

from __future__ import annotations

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.catalog.loaders import load_ccnl


def test_abi_terza_area_destinations() -> None:
    """3A1 to 3A4."""
    (track,) = load_ccnl("bancari-abi").apprenticeship

    assert set(track.destination_levels) == {"3A1", "3A2", "3A3", "3A4"}


def test_agricoli_apprentices_keep_the_area() -> None:
    """Every area is a destination, paid its own minimo in every period."""
    (track,) = load_ccnl("operai-agricoli-florovivaisti").apprenticeship

    assert isinstance(track, ApprenticeshipUnderClassification)
    assert set(track.destination_levels) == {"Area1", "Area2", "Area3"}
    assert [p.levels_below for p in track.periods] == [0]
