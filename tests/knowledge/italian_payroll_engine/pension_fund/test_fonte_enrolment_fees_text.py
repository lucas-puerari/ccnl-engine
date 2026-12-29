"""Fon.Te. outside Commercio: the rates of each CCNL and the enrolment fee.

Fon.Te., operating instructions of 28 November 2025, p. 11: "Per i lavoratori
dipendenti 15,50 EUR, di cui EUR 11,88 a carico del datore di lavoro ed EUR
3,62 a carico del lavoratore", once, "nella prima distinta di contribuzione
utile".  FIAIP art. 15 and FIAVET art. 160 c. 3 print the same split, Studi
art. 18 c. 1 d) refers the fee to the fund, the Confesercenti protocol of 1997
(Allegato 10 point 4) sets 30,000 lire, 7,000 of the worker.

A worker hired on 1 January 2026 joins on 10 March: March adds 11.88 and 3.62
to the rates, April has the rates alone.  Rates on the TFR base (employer,
worker, solidarity 10% of the employer part), without and with the fee:

- FIAIP II, 2206.00: 1.55% 34.19, 0.55% 12.13, 3.42; 46.07, 15.75, 4.61;
- FIAVET 4, 1640.69: 0.55% 9.02 each, 0.90; 20.90, 12.64, 2.09;
- DMO IV, 1257.46 + 524.22 + 2.07 = 1783.75: 1.55% 27.65, 0.55% 9.81, 2.77;
  39.53, 13.43, 3.95;
- Ortofrutticoli 4, 1728.13: 1% 17.28 each, 1.73; 29.16, 20.90, 2.92;
- Studi 3, 1706.37: 1.55% 26.45, 0.55% 9.39, 2.65; 38.33, 13.01, 3.83;
- Confesercenti IV, 1781.68 + 2.07 = 1783.75: as DMO.

An apprentice of DMO (art. 50 c. 2) and Confesercenti (art. 57) has 1.05% of
the employer "per tutto il periodo di apprendistato".  Level V, first period,
paid at level VII: DMO 873.22 + 517.51 + 5.16 + 2.07, Confesercenti 1395.89 +
2.07, both 1397.96: 14.68, 7.69, 1.47; with the fee 26.56, 11.31, 2.66.
"""

from __future__ import annotations

from datetime import date

import pytest

from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)

_JOINED = date(2026, 3, 10)
_FONTE = ("FONTE", "0.0055")


@pytest.mark.census("agenti-immobiliari-fiaip")
def test_fiaip_art_15() -> None:
    """1.55% and 0.55%, 11.88 and 3.62 in the month of joining."""
    ccnl = ("agenti-immobiliari-fiaip", "II", _FONTE)
    assert posted(member_run(*ccnl, 3, _JOINED)) == shares("46.07", "15.75", "4.61")
    assert posted(member_run(*ccnl, 4, _JOINED)) == shares("34.19", "12.13", "3.42")


@pytest.mark.census("agenzie-viaggio-fiavet")
def test_fiavet_art_160() -> None:
    """0.55% each, 11.88 and 3.62 in the month of joining."""
    ccnl = ("agenzie-viaggio-fiavet", "4", _FONTE)
    assert posted(member_run(*ccnl, 3, _JOINED)) == shares("20.90", "12.64", "2.09")
    assert posted(member_run(*ccnl, 4, _JOINED)) == shares("9.02", "9.02", "0.90")


@pytest.mark.census("dmo-federdistribuzione")
def test_dmo_art_95() -> None:
    """1.55% and 0.55%, 11.88 and 3.62 in the month of joining."""
    ccnl = ("dmo-federdistribuzione", "IV", _FONTE)
    assert posted(member_run(*ccnl, 3, _JOINED)) == shares("39.53", "13.43", "3.95")
    assert posted(member_run(*ccnl, 4, _JOINED)) == shares("27.65", "9.81", "2.77")


@pytest.mark.census("ortofrutticoli-agrumari")
def test_ortofrutticoli_art_16() -> None:
    """1% each, 11.88 and 3.62 in the month of joining."""
    ccnl = ("ortofrutticoli-agrumari", "4", ("FONTE", "0.01"))
    assert posted(member_run(*ccnl, 3, _JOINED)) == shares("29.16", "20.90", "2.92")
    assert posted(member_run(*ccnl, 4, _JOINED)) == shares("17.28", "17.28", "1.73")


@pytest.mark.census("studi-professionali-confprofessioni")
def test_studi_art_18() -> None:
    """1.55% and 0.55%, 11.88 and 3.62 in the month of joining."""
    ccnl = ("studi-professionali-confprofessioni", "3", _FONTE)
    assert posted(member_run(*ccnl, 3, _JOINED)) == shares("38.33", "13.01", "3.83")
    assert posted(member_run(*ccnl, 4, _JOINED)) == shares("26.45", "9.39", "2.65")


@pytest.mark.census("terziario-confesercenti")
def test_confesercenti_art_107() -> None:
    """1.55% and 0.55%, 11.88 and 3.62 in the month of joining."""
    ccnl = ("terziario-confesercenti", "IV", _FONTE)
    assert posted(member_run(*ccnl, 3, _JOINED)) == shares("39.53", "13.43", "3.95")
    assert posted(member_run(*ccnl, 4, _JOINED)) == shares("27.65", "9.81", "2.77")


@pytest.mark.parametrize(
    "ccnl_id",
    [
        pytest.param(slug, marks=pytest.mark.census(slug))
        for slug in ("dmo-federdistribuzione", "terziario-confesercenti")
    ],
)
def test_the_apprentice_rate(ccnl_id: str) -> None:
    """1.05% and 0.55%, the fee of any other member."""
    joined = member_run(ccnl_id, "V", _FONTE, 3, _JOINED, apprentice=True)
    member = member_run(ccnl_id, "V", _FONTE, 4, _JOINED, apprentice=True)
    assert posted(joined) == shares("26.56", "11.31", "2.66")
    assert posted(member) == shares("14.68", "7.69", "1.47")
