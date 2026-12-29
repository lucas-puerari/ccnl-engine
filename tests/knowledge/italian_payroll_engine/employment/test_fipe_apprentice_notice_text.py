"""FIPE ANGEM signed CCNL 32a2831b6ff1, arts. 68 and 208-209.

Art. 68, p. 74: "primo anno 80%; secondo anno 85%; terzo anno 90%;
quarto anno 95%" (scan, OCR corrected). Thus annual starts are months
0, 12, 24 and 36. Arts. 208-209, p. 144: "A e B quattro mesi"
for the first seniority band; notice in lieu equals normal pay
(scan, OCR corrected).
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_C = load_ccnl("pubblici-esercizi-fipe-angem")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_first_notice_band_for_quadro_pays_four_months() -> None:
    """The first quadro notice band pays four months' indemnity in lieu."""
    work = _C.work_rules
    if work is None or work.notice is None:
        pytest.fail("missing notice")
    bands = [b for b in work.notice.bands if "Qa" in b.levels and b.up_to_months == 60]
    assert len(bands) == 1
    assert bands[0].indemnity_months == Decimal(4)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_apprentice_pay_rises_80_85_90_95_by_year() -> None:
    """Four-year apprentices earn 80%, 85%, 90%, then 95% of level pay."""
    track = next(
        t for t in _C.apprenticeship if t.name == "professionalizzante_48_mesi"
    )
    assert [
        (p.months_from, p.percentage)
        for p in track.periods
        if p.months_from in {0, 12, 24, 36}
    ] == [
        (0, Decimal(".80")),
        (12, Decimal(".85")),
        (24, Decimal(".90")),
        (36, Decimal(".95")),
    ]
