"""Edilizia PMI Confapi Aniem: two apprenticeship tracks reach level 2.

Art. 94 F-H: the operai of the 4th group (36 months) and of the 3rd group
(48 months, eight semesters at 74, 76, 79, 79, 86, 86, 91, 96%) are both
classified at level 2.  The 4th group is the default; the 3rd is paid when
the caller names it.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import Apprentice, WorkerCategory

_CCNL = load_ccnl("edilizia-pmi-confapi-aniem")
_LEVEL = _CCNL.level_by_code("2")


def _rate(track: ApprenticeshipPercentage, months: int) -> Decimal:
    return next(
        p.percentage
        for p in track.periods
        if p.months_from <= months
        and (p.months_until is None or months < p.months_until)
    )


def test_level_2_takes_the_fourth_group_by_default() -> None:
    """Month 40 of the 36-month track is past the end: 100%."""
    track = select_track(
        _CCNL, _LEVEL, Apprentice(months_elapsed=40), WorkerCategory.OPERAIO
    )

    assert track.name == "gruppo_4_operai"
    assert isinstance(track, ApprenticeshipPercentage)
    assert _rate(track, 40) == Decimal("1.00")


def test_the_third_group_is_paid_when_named() -> None:
    """Month 40 is the seventh semester of 48 months: 91%."""
    track = select_track(
        _CCNL,
        _LEVEL,
        Apprentice(months_elapsed=40, track="gruppo_3_operai"),
        WorkerCategory.OPERAIO,
    )

    assert isinstance(track, ApprenticeshipPercentage)
    assert track.named_only
    assert track.reference_level == "2"
    assert [_rate(track, m) for m in (0, 18, 24, 42, 48)] == [
        Decimal("0.74"),
        Decimal("0.79"),
        Decimal("0.86"),
        Decimal("0.96"),
        Decimal("1.00"),
    ]
    assert _rate(track, 40) == Decimal("0.91")
