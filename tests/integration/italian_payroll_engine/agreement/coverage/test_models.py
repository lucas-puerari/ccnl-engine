"""Temporal coverage of the series each bundled CCNL reads with a level.

Every series a run reads has a value or a declared gap from the first day
of the pay table it applies to.  The declared gaps are listed here, so a
new one is a reviewed change of the data, not a silent hole.
"""

from __future__ import annotations

from collections import Counter
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.coverage.rules import required_series
from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    SeriesGapError,
)
from italian_payroll_engine.catalog.loaders import list_contracts, load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_ALL_CCNL: list[CCNL] = [load_ccnl(c.ccnl_id) for c in list_contracts()]
_MISSING, _NOT_APPLICABLE = SalaryGapKind.MISSING, SalaryGapKind.NOT_APPLICABLE

#: Declared gaps of the required series: CCNL, gap kind, first date with a
#: value, and how many series declare it.
_DECLARED_GAPS: dict[tuple[str, SalaryGapKind, date], int] = {
    # Arts. 61-64: the text does not date these rates back to 1 July 2020.
    # Includes the eight Art. 62 series at DS-DS3 (fixed and protected).
    ("sanita-privata-aiop-aris", _MISSING, date(2020, 10, 9)): 48,
    # Four carried Table 2 and two Annex 6 director amounts. Art. 51
    # expressly dates the base table, not the individual awards; Annex 6
    # states current terms, not whether the prior award was absent.
    ("sanita-privata-aiop-aris", SalaryGapKind.UNKNOWN, date(2020, 10, 9)): 6,
    # VP1 and VP2 cash-handling allowance before the January 2025 snapshot.
    ("tessile-smi", _MISSING, date(2025, 1, 1)): 2,
    # Renewal of 2024, PDF pp. 2 and 34: the cash allowance of every worker
    # from 11 November 2024; clerks and sales staff had it before (10 levels).
    ("tessile-smi", _NOT_APPLICABLE, date(2024, 11, 11)): 10,
    # EDR of the 2025 renewal: not in force before 1 July 2027 (15 levels).
    ("chimica-farmaceutica-federchimica", _NOT_APPLICABLE, date(2027, 7, 1)): 15,
    # Apprentice scatto amount before the October 2024 table not recovered.
    ("acconciatura-estetica-confartigianato", _MISSING, date(2024, 10, 1)): 1,
    # Art. 13: the allowance of the Responsabile Tecnico from 20 May 2024.
    ("acconciatura-estetica-confartigianato", _NOT_APPLICABLE, date(2024, 5, 20)): 1,
    # Apprentice scatto amount before the 2025 table not recovered.
    ("panificazione-artigianato-confartigianato", _MISSING, date(2025, 1, 1)): 1,
    # EDR introduced by the verbale of 23 May 2025: not in force before.
    ("noleggio-autobus-conducente-anav", _NOT_APPLICABLE, date(2025, 7, 1)): 11,
    # Art. G37 ter: the DPI contribution from 1 July 2025.
    ("trasporto-aereo-assaeroporti", _NOT_APPLICABLE, date(2025, 7, 1)): 11,
    # Agreement of 9 December 2025, D n. 3 c: the ad personam of Q and A1 starts
    # with the new scale of 1 February 2026.
    ("igiene-ambientale-utilitalia", _NOT_APPLICABLE, date(2026, 2, 1)): 2,
    # Art. 47: the ETDR of the educatori D1 from 1 January 2025.
    ("cooperative-sociali", _NOT_APPLICABLE, date(2025, 1, 1)): 1,
    # Art. 66 CCNL 23.1.2024: the specificità sanitaria from 1 January 2022.
    ("dirigenza-sanitaria-area-sanita-aran", _NOT_APPLICABLE, date(2022, 1, 1)): 1,
    # Signed values before the first table read: fixed position pay, its minimum
    # by service, the complex-structure and role allowances of both bundles.
    ("dirigenza-sanitaria-area-sanita-aran", _NOT_APPLICABLE, date(2022, 4, 1)): 1,
    ("dirigenza-sanitaria-area-sanita-aran", _MISSING, date(2019, 12, 20)): 4,
    ("dirigenza-sanitaria-area-sanita-aran", _MISSING, date(2020, 1, 1)): 23,
    ("dirigenza-sanitaria-area-sanita-aran", _MISSING, date(2024, 1, 24)): 3,
    ("dirigenza-sanitaria-medico-veterinaria-aran", _MISSING, date(2019, 12, 20)): 6,
    ("dirigenza-sanitaria-medico-veterinaria-aran", _MISSING, date(2020, 1, 1)): 27,
    ("dirigenza-sanitaria-medico-veterinaria-aran", _MISSING, date(2024, 1, 24)): 3,
    # Art. 46: the salario di anzianità from 1 September 2025 (8 levels, 2 groups).
    ("scuole-materne-fism", _NOT_APPLICABLE, date(2025, 9, 1)): 16,
    # The ratified 2023 seniority premium is not in force before October (9 levels).
    ("rsa-aiop", _NOT_APPLICABLE, date(2023, 10, 1)): 9,
    # Art. 53 CCNL 10.12.2026: the position allowance at 10 and 20 years in
    # the level from 11 December 2026 (9 levels, 2 steps).
    ("rsa-aiop", _NOT_APPLICABLE, date(2026, 12, 11)): 18,
    # Art. 159 c. 6 CCNL 18.1.2024: the AFAM position pay and the two
    # professional assignments of the new areas, from 1 May 2024.
    ("afam-aran", _NOT_APPLICABLE, date(2024, 5, 1)): 3,
    # Art. 59 CCNL 18.1.2024: the ATA positions of the new areas, from 1 May 2024.
    ("istruzione-ricerca-aran", _NOT_APPLICABLE, date(2024, 5, 1)): 4,
    (
        "dirigenza-sanitaria-medico-veterinaria-aran",
        _NOT_APPLICABLE,
        date(2022, 4, 1),
    ): 1,
    # Scatti and F-level allowances under the 2023 table not read (18 series).
    # The apprentice increment before the 2025 renewal: the old article is not at hand.
    # The professional pay of art. 72 before the 2025 text (246 series).
    ("trasporto-ferroviario-agens", _MISSING, date(2025, 5, 22)): 247,
    ("trasporto-ferroviario-agens", _MISSING, date(2025, 6, 1)): 18,
    # Tabella 4 CCNL 27.10.2025: the tutela del malato of the assistente
    # infermiere, a profile absent from Tabella I of the 2022 text.
    ("sanita-aran", _NOT_APPLICABLE, date(2024, 1, 1)): 1,
    # Bilingual fallback: pre-2024 national rates and local schedules not inferred.
    ("sanita-aran", _MISSING, date(2024, 1, 1)): 20,
    ("dirigenza-funzioni-locali-aran", _MISSING, date(2024, 1, 1)): 4,
    # L. 207/2024 art. 1 c. 128: the advance of 2025-2027 from April 2025, by levels.
    ("dirigenza-funzioni-centrali-aran", _NOT_APPLICABLE, date(2025, 4, 1)): 3,
    ("dirigenza-funzioni-locali-aran", _NOT_APPLICABLE, date(2025, 4, 1)): 2,
    ("dirigenza-istruzione-ricerca-aran", _NOT_APPLICABLE, date(2025, 4, 1)): 2,
    ("dirigenza-sanitaria-area-sanita-aran", _NOT_APPLICABLE, date(2025, 4, 1)): 1,
    (
        "dirigenza-sanitaria-medico-veterinaria-aran",
        _NOT_APPLICABLE,
        date(2025, 4, 1),
    ): 4,
    ("sanita-aran", _NOT_APPLICABLE, date(2025, 4, 1)): 7,
    # No table found before these days: the allowance of INL, AIFA and the youth
    # agency, then of AGID, then of ENAC, ANSFISA and ANSV (with the inspectors).
    ("funzioni-centrali-aran", _MISSING, date(2023, 1, 1)): 9,
    ("funzioni-centrali-aran", _MISSING, date(2024, 11, 1)): 3,
    ("funzioni-centrali-aran", _MISSING, date(2025, 10, 1)): 4,
    # Art. 4 B c. 7: the IVC at 50% from July 2025 (16 levels).
    ("federcasa", _NOT_APPLICABLE, date(2025, 7, 1)): 16,
    # D.P.R. 53/2025 artt. 11-15: four role allowances of the 21 ranks and that of
    # the three officials from 2024; the negotiators of the prison police from 2025.
    ("forze-polizia-ordinamento-civile", _NOT_APPLICABLE, date(2024, 1, 1)): 87,
    ("forze-polizia-ordinamento-civile", _NOT_APPLICABLE, date(2025, 1, 1)): 21,
}


def _gaps(ccnl: CCNL) -> Counter[tuple[str, SalaryGapKind, date]]:
    found: Counter[tuple[str, SalaryGapKind, date]] = Counter()
    for _path, _start, series in required_series(ccnl.levels, ccnl.parameters):
        for period in series.periods:
            if period.gap_kind is not None and period.valid_until is not None:
                key = (ccnl.meta.ccnl_id, period.gap_kind, period.valid_until)
                found[key] += 1
    return found


def test_required_series_cover_their_pay_table() -> None:
    """On its first date each required series has a value or a declared gap."""
    starting_late = []
    for ccnl in _ALL_CCNL:
        for path, start, series in required_series(ccnl.levels, ccnl.parameters):
            try:
                series.value_at(start)
            except SeriesGapError as gap:
                if gap.gap_kind is None:
                    starting_late.append(f"{ccnl.meta.ccnl_id}/{path} from {start}")
    assert starting_late == []


def test_declared_gaps_are_the_reviewed_ones() -> None:
    """The bundle declares exactly the reviewed gaps."""
    found: Counter[tuple[str, SalaryGapKind, date]] = Counter()
    for ccnl in _ALL_CCNL:
        found += _gaps(ccnl)
    assert dict(found) == _DECLARED_GAPS
