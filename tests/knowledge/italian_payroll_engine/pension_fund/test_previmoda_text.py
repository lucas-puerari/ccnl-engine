"""Previmoda on the CCNLs of the moda, rates and enrolment fee.

A worker hired on 1 January 2026 who joins on 10 March.  Amounts: employer
(rate plus the insurance for death and disability), worker, solidarity 10%
of the employer part.  The fee (nota informativa, scheda 'I costi', p. 8) is
5 EUR each for tessile, calzature and concia, 2.58 EUR of the worker for
lavanderie industriali and occhialeria.

- Calzature, Protocollo n. 2 (PDF pp. 150-152): 2% + 0.24%, 1.5% of the
  minimo.  Level 4, 1930.50: 43.24, 28.96, 4.32; with the fee 48.24, 33.96,
  4.82.  December, 1980.50, paid as thirteenth too: 44.36, 29.71, 4.44.
- Concia, art. 56 (PDF pp. 72-73): 2% + 0.20%, 1.5% of the minimo tabellare,
  EDR and IPO out.  Level D1, 2041.99: 44.92, 30.63, 4.49; with the fee
  49.92, 35.63, 4.99.
- Tessile, renewal of 11 November 2024 (pp. 25-26): 2% + 0.24%, from July
  2026 2.30% + 0.24%, 1.5% of the ERN.  Level 4, 1938.95: 43.43, 29.08, 4.34;
  with the fee 48.43, 34.08, 4.84; July 49.25, 29.08, 4.93.
- Lavanderie, arts. 102 and 104: 2% + 0.24%, 2%, from the month after the
  application.  Level B1, 1847.54 + 59.76 = 1907.30: 42.72, 38.15, 4.27;
  April, with the fee, 40.73 of the worker.  May 1957.30: 43.84, 39.15, 4.38.
- Occhiali, art. 47 (p. 18 of the renewal of 30 January 2026): 2% + 0.24%,
  1.7%.  Level 4, 2042.96: 45.76, 34.73, 4.58; with the fee 37.31 of the
  worker.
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
_CALZATURE = ("calzaturiero-assocalzaturifici", "4", ("PREVIMODA", "0.015"))
_CONCIA = ("concia-unic", "D1", ("PREVIMODA", "0.015"))
_TESSILE = ("tessile-smi", "4", ("PREVIMODA", "0.015"))
_LAVANDERIE = ("lavanderie-industriali-assosistema", "B1", ("PREVIMODA", "0.02"))
_OCCHIALI = ("occhiali-occhialeria-industria", "4", ("PREVIMODA", "0.017"))


@pytest.mark.census("calzaturiero-assocalzaturifici")
def test_calzature_in_the_month_of_joining() -> None:
    """5 and 5 EUR in March, the rates alone in April."""
    march = member_run(*_CALZATURE, 3, _JOINED)
    april = member_run(*_CALZATURE, 4, _JOINED)
    assert posted(march) == shares("48.24", "33.96", "4.82")
    assert posted(april) == shares("43.24", "28.96", "4.32")


@pytest.mark.census("calzaturiero-assocalzaturifici")
def test_calzature_on_the_thirteenth_payment() -> None:
    """The thirteenth of December pays as the month does, without the fee."""
    joined = date(2026, 12, 1)
    thirteenth = member_run(*_CALZATURE, 12, joined, thirteenth=True)
    assert posted(thirteenth) == shares("44.36", "29.71", "4.44")


@pytest.mark.census("concia-unic")
def test_concia_in_the_month_of_joining() -> None:
    """5 and 5 EUR in March, the rates alone in April."""
    assert posted(member_run(*_CONCIA, 3, _JOINED)) == shares("49.92", "35.63", "4.99")
    assert posted(member_run(*_CONCIA, 4, _JOINED)) == shares("44.92", "30.63", "4.49")


@pytest.mark.census("tessile-smi")
def test_tessile_in_the_month_of_joining() -> None:
    """5 and 5 EUR in March, the rates alone in April."""
    assert posted(member_run(*_TESSILE, 3, _JOINED)) == shares("48.43", "34.08", "4.84")
    assert posted(member_run(*_TESSILE, 4, _JOINED)) == shares("43.43", "29.08", "4.34")


@pytest.mark.census("tessile-smi")
def test_tessile_from_july() -> None:
    """2.30% of the employer from 1 July 2026, and the insurance."""
    assert posted(member_run(*_TESSILE, 7, _JOINED)) == shares("49.25", "29.08", "4.93")


@pytest.mark.census("lavanderie-industriali-assosistema")
def test_lavanderie_in_the_month_after_the_joining() -> None:
    """2.58 EUR of the worker in April, the rates alone in May."""
    april = member_run(*_LAVANDERIE, 4, _JOINED)
    may = member_run(*_LAVANDERIE, 5, _JOINED)
    assert posted(april) == shares("42.72", "40.73", "4.27")
    assert posted(may) == shares("43.84", "39.15", "4.38")


@pytest.mark.census("occhiali-occhialeria-industria")
def test_occhiali_in_the_month_of_joining() -> None:
    """2.58 EUR of the worker in March, the rates alone in April."""
    march = member_run(*_OCCHIALI, 3, _JOINED)
    april = member_run(*_OCCHIALI, 4, _JOINED)
    assert posted(march) == shares("45.76", "37.31", "4.58")
    assert posted(april) == shares("45.76", "34.73", "4.58")
