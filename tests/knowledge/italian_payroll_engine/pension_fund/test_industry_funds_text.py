"""Cometa, Arco, Priamo, Previambiente and Fondo Gomma Plastica.

A worker hired on 1 January 2026.  Amounts: employer, worker, solidarity 10%
of the employer part.

- Orafi, art. 44: 2% on the minimo with the function allowances, 1.2% of the
  worker, 2.2% for one who joined under 35; 5.16 EUR each "contestualmente al
  primo versamento", July for one in service who joins in March (vademecum of
  Cometa, pp. 10-12).  Level 5S, 2058.07: 41.16, 24.70, 4.12; under 35 45.28,
  4.53; with the fee 46.32, 29.86, 4.63.  Level 7Q, 2405.58 + 114.00 =
  2519.58: 50.39, 30.23, 5.04.
- Legno, art. 57 of the renewal of 3 September 2026: 2.30%, from 2027 2.40%,
  1.30% of the TFR pay; 10.33 EUR of the worker.  Level AE1, 1230.69 + 512.16
  + 10.33 = 1753.18: 40.32, 22.79, 4.03; with the fee 33.12 of the worker.
  2027, 1853.18: 44.48, 24.09, 4.45.
- Gomma plastica, 2020 Titolo III p. 13: «€ 3,62 per ciascun dipendente in
  forza a carico delle aziende ... che non abbiano già provveduto» and «€ 3,62
  a carico di ciascun lavoratore ... al momento dell'iscrizione». Renewal
  2026-2028 p. 12: 1.56% each, employer 1.78% from 2027. Level D, 2162.08:
  minimum 2162.08 plus 42 substitute = 2204.08: 34.38 each and 3.44
  solidarity; with the fee 38.00 each, 3.80 solidarity. 2027 includes
  the same substitute in the contribution base.
- Autoferrotranvieri: 2% each, 5.16 EUR each to Priamo (nota informativa,
  p. 9), and 81.60 / 12 = 6.80 a month of the contractual contribution.
  Parameter 158, 1735.35: 34.71 + 6.80 = 41.51, 34.71, 4.15; with the fee
  46.67, 39.87, 4.67.
- Logistica, art. 50: 1% each of minimo and EPA, the same fee.  Level 3S,
  2000.37: 20.00, 20.00, 2.00; with the fee 25.16, 25.16, 2.52.  Travelling
  staff G1, 1849.41 + 26.67 = 1876.08: 18.76, 18.76, 1.88; with the fee
  23.92, 23.92, 2.39.
- Multiservizi, art. 54 and Allegato 18: 1% each of the bases of 1 January
  2001 (PDF p. 86), 5.16 EUR each in the month after the joining.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)

_JOINED = date(2026, 3, 10)
_ORAFI = "orafi-argentieri-industria-federorafi"
_COMETA = ("COMETA", "0.012")
_LEGNO = ("legno-arredamento-federlegno", "AE1", ("ARCO", "0.013"))
_GOMMA = (
    "gomma-plastica-federazione-gomma-plastica",
    "D",
    ("FONDOGOMMAPLASTICA", "0.0156"),
)
_AUTO = ("autoferrotranvieri-internavigatori", "158", ("PRIAMO", "0.02"))
_LOGISTICA = ("logistica-trasporto-confetra", "3S", ("PRIAMO", "0.01"))
_VIAGGIANTE = ("logistica-trasporto-confetra-viaggiante", "G1", ("PRIAMO", "0.01"))
_MULTISERVIZI = "multiservizi-anip"
_OPERAIO = WorkerCategory.OPERAIO
_PREVIAMBIENTE = ("PREVIAMBIENTE", "0.01")


@pytest.mark.census("orafi-argentieri-industria-federorafi")
def test_cometa_on_the_goldsmiths() -> None:
    """Joined in March: 5.16 each in July, the rates alone in August."""
    july = member_run(_ORAFI, "5S", _COMETA, 7, _JOINED, young_member=False)
    august = member_run(_ORAFI, "5S", _COMETA, 8, _JOINED, young_member=False)
    assert posted(july) == shares("46.32", "29.86", "4.63")
    assert posted(august) == shares("41.16", "24.70", "4.12")


@pytest.mark.census("orafi-argentieri-industria-federorafi")
def test_cometa_on_the_goldsmiths_under_35() -> None:
    """2.2% of the employer."""
    august = member_run(_ORAFI, "5S", _COMETA, 8, _JOINED, young_member=True)
    assert posted(august) == shares("45.28", "24.70", "4.53")


@pytest.mark.census("orafi-argentieri-industria-federorafi")
def test_cometa_on_an_apprentice_goldsmith() -> None:
    """The clause names every enrolled worker: 2% and 1.2% of the pay due.

    First year at 85%: 1749.36; 34.99, 20.99, 3.50.
    """
    august = member_run(
        _ORAFI, "5S", _COMETA, 8, _JOINED, young_member=False, apprentice=True
    )
    assert posted(august) == shares("34.99", "20.99", "3.50")


@pytest.mark.census("orafi-argentieri-industria-federorafi")
def test_cometa_counts_the_function_allowance() -> None:
    """The 114.00 of a quadro are in the base."""
    august = member_run(_ORAFI, "7Q", _COMETA, 8, _JOINED, young_member=False)
    assert posted(august) == shares("50.39", "30.23", "5.04")


@pytest.mark.census("legno-arredamento-federlegno")
def test_arco_on_the_wood_industry() -> None:
    """10.33 EUR of the worker in March, the rates alone in April."""
    assert posted(member_run(*_LEGNO, 3, _JOINED)) == shares("40.32", "33.12", "4.03")
    assert posted(member_run(*_LEGNO, 4, _JOINED)) == shares("40.32", "22.79", "4.03")


@pytest.mark.census("legno-arredamento-federlegno")
def test_arco_on_the_wood_industry_in_2027() -> None:
    """2.40% of the employer on the pay of February 2027."""
    february = member_run(*_LEGNO, 2, _JOINED, year=2027)
    assert posted(february) == shares("44.48", "24.09", "4.45")


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_fondo_gomma_plastica() -> None:
    """Joined in March: 3.62 EUR from each party then, not in May or July."""
    joined = date(2026, 3, 10)
    assert posted(member_run(*_GOMMA, 3, joined)) == shares("38.00", "38.00", "3.80")
    assert posted(member_run(*_GOMMA, 5, joined)) == shares("34.38", "34.38", "3.44")
    assert posted(member_run(*_GOMMA, 7, joined)) == shares("34.38", "34.38", "3.44")


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_fondo_gomma_plastica_in_2027() -> None:
    """1.78% of the employer on the pay of February 2027."""
    february = member_run(*_GOMMA, 2, _JOINED, year=2027)
    assert posted(february) == shares("39.23", "34.38", "3.92")


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_priamo_on_the_local_transport() -> None:
    """5.16 each in March, the rates alone in April."""
    assert posted(member_run(*_AUTO, 3, _JOINED)) == shares("46.67", "39.87", "4.67")
    assert posted(member_run(*_AUTO, 4, _JOINED)) == shares("41.51", "34.71", "4.15")


@pytest.mark.census("logistica-trasporto-confetra")
def test_priamo_on_logistics() -> None:
    """5.16 each in March, the rates alone in April."""
    march = member_run(*_LOGISTICA, 3, _JOINED)
    april = member_run(*_LOGISTICA, 4, _JOINED)
    assert posted(march) == shares("25.16", "25.16", "2.52")
    assert posted(april) == shares("20.00", "20.00", "2.00")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_priamo_on_the_travelling_staff() -> None:
    """5.16 each in March, the rates alone in April."""
    march = member_run(*_VIAGGIANTE, 3, _JOINED)
    april = member_run(*_VIAGGIANTE, 4, _JOINED)
    assert posted(march) == shares("23.92", "23.92", "2.39")
    assert posted(april) == shares("18.76", "18.76", "1.88")


@pytest.mark.census("multiservizi-anip")
def test_previambiente_enrolment_fee() -> None:
    """Joined in March, level 2: 5.16 each in April, 8.93 alone in May."""
    april = member_run(
        _MULTISERVIZI, "2", _PREVIAMBIENTE, 4, _JOINED, category=_OPERAIO
    )
    may = member_run(_MULTISERVIZI, "2", _PREVIAMBIENTE, 5, _JOINED, category=_OPERAIO)
    assert posted(april) == shares("14.09", "14.09", "1.41")
    assert posted(may) == shares("8.93", "8.93", "0.89")


@pytest.mark.census("multiservizi-anip")
@pytest.mark.parametrize(
    ("level", "share", "solidarity"),
    [
        ("Q", "12.23", "1.22"),
        ("7", "12.23", "1.22"),
        ("6", "10.90", "1.09"),
        ("5", "9.77", "0.98"),
        ("4par125", "9.53", "0.95"),
        ("4", "9.58", "0.96"),
        ("3", "9.20", "0.92"),
        ("2par115", "9.13", "0.91"),
        ("2", "8.93", "0.89"),
        ("1", "8.71", "0.87"),
    ],
    ids=["Q", "7", "6", "5", "4par125", "4", "3", "2par115", "2", "1"],
)
def test_previambiente_on_the_bases_of_2001(
    level: str, share: str, solidarity: str
) -> None:
    """1% of the printed base; Q and 7 print 12.28 for 1% of 1222.75."""
    category = _OPERAIO if level in {"2", "3", "4", "5", "6"} else None
    may = member_run(
        _MULTISERVIZI, level, _PREVIAMBIENTE, 5, _JOINED, category=category
    )
    assert posted(may) == shares(share, share, solidarity)
