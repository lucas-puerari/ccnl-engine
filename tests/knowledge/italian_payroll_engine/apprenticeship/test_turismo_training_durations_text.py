"""Federalberghi apprenticeship, PDF 9785d1f8ad11.

Art. 13, p. 7: "la durata massima è fissata in quarantotto mesi" for
artisan-equivalent figures; the table gives level 6 "24" months
(scan, OCR corrected). Allegato 4, p. 42: "4° livello — durata massima
42 mesi" (scan, OCR corrected). Art. 14 bis, PDF c81ff0334a9d, p. 12,
reduces 36 to 34, 24 to 22, 48 to 46, and 42 to 40 months.
Art. 9, p. 6: "primo anno 80%; secondo anno 85%; terzo anno 90%;
dal quarto anno 95%" (scan, OCR corrected). Year starts at months
0, 12, 24 and 36 respectively.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("turismo-federalberghi")
def test_artisan_level_four_lasts_42_months() -> None:
    """The artisan-equivalent fourth-level track lasts at most 42 months."""
    track = next(
        a
        for a in load_ccnl("turismo-federalberghi").apprenticeship
        if a.name == "artigiano_4" and isinstance(a, ApprenticeshipPercentage)
    )
    assert (track.destination_levels, track.maximum_months) == (("4",), 42)


@pytest.mark.census("turismo-federalberghi")
def test_artisan_equivalent_profiles_last_48_or_42_months() -> None:
    """Artisan-equivalent levels 2 and 3 last 48 months, level 4 lasts 42."""
    tracks = load_ccnl("turismo-federalberghi").apprenticeship
    assert [
        (a.destination_levels, a.maximum_months)
        for a in tracks
        if a.name in {"artigiano_2", "artigiano_3", "artigiano_4"}
        and isinstance(a, ApprenticeshipPercentage)
    ] == [(("2",), 48), (("3",), 48), (("4",), 42)]


@pytest.mark.census("turismo-federalberghi")
def test_conditional_reduction_subtracts_two_months() -> None:
    """Art. 14 bis cuts each eligible maximum by two months."""
    tracks = load_ccnl("turismo-federalberghi").apprenticeship
    assert [
        (a.destination_levels, a.maximum_months)
        for a in tracks
        if a.name.startswith("professionalizzante_14bis_")
        and isinstance(a, ApprenticeshipPercentage)
    ] == [
        (("2", "3"), 34),
        (("4", "5", "6s"), 34),
        (("6",), 22),
        (("2",), 46),
        (("3",), 46),
        (("4",), 40),
    ]


@pytest.mark.census("turismo-federalberghi")
def test_apprentice_pay_rises_from_80_to_95_percent_by_year() -> None:
    """Apprentice pay rises from 80% to 85%, 90%, then 95% by year."""
    track = next(
        a
        for a in load_ccnl("turismo-federalberghi").apprenticeship
        if a.name == "standard"
    )
    assert [(p.months_from, p.percentage) for p in track.periods] == [
        (0, Decimal(".80")),
        (12, Decimal(".85")),
        (24, Decimal(".90")),
        (36, Decimal(".95")),
    ]


@pytest.mark.census("turismo-federalberghi")
def test_standard_level_six_apprenticeship_lasts_24_months() -> None:
    """Standard level-six professionalising apprenticeship lasts 24 months."""
    track = next(
        a
        for a in load_ccnl("turismo-federalberghi").apprenticeship
        if a.name == "standard_livello_6" and isinstance(a, ApprenticeshipPercentage)
    )
    assert (track.destination_levels, track.maximum_months) == (("6",), 24)
