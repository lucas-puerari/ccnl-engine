"""The enrolment fee of the industry funds, once, in the month each fund sets.

A worker hired on 1 January 2026.  Amounts: employer, worker, solidarity 10%
of the employer part.

- Previmoda (scheda 'I costi', p. 8): 5 EUR each "all'atto dell'adesione".
  Pelli level 3, ERN 1911.70: 2.50% 47.79, 1.50% 28.68, 4.78; in the month of
  joining 52.79, 33.68, 5.28.
- Arco (scheda 'I costi', p. 1): 10.33 EUR of the worker, "solo per gli
  Associati con contribuzione ordinaria": none for the TFR alone.  Laterizi
  level C, 2012.08: 1.80% 36.22, 1.50% 30.18, 3.62; in the month of joining
  the worker pays 40.51.
- Fonchim (manuale operativo aziende 2026, pp. 6-8): 12 and 4 EUR
  "unitamente alla prima contribuzione utile", which starts "dal mese
  successivo a quello dell'iscrizione".  Vetro level D, 2091.25: 1.75% 36.60,
  1.50% 31.37, 3.66; with the fee 48.60, 35.37, 4.86.  Chimica level D1,
  2360.26, the elemento perequativo out of the TFR pay (CCNL 2018 art. 42):
  2.35% 55.47, 1.20% 28.32, 5.55; with the fee 67.47, 32.32, 6.75.
- Cometa (CCNL 2021 art. 15, vademecum aziende pp. 10-12): 5.16 EUR each, the
  month after for a worker who joins at the hiring, "sulle competenze di
  luglio" for one in service who joins from March to May.  Level C3: 2158.26,
  2% 43.17, 1.2% 25.90, 4.32; February with the fee 48.33, 31.06, 4.83; from
  July 2211.43: 44.23, 26.54, 4.42; with the fee 49.39, 31.70, 4.94.

Fonchim and Cometa collect nothing before those months: the caller states the
enrolment from the first contribution, so no run before it is asserted here.
"""

from __future__ import annotations

from datetime import date

import pytest

from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)

_VETRO = ("vetro-meccanizzato-assovetro", "D", ("FONCHIM", "0.015"))
_CHIMICA = ("chimica-farmaceutica-federchimica", "D1", ("FONCHIM", "0.012"))
_COMETA = ("metalmeccanico-federmeccanica", "C3", ("COMETA", "0.012"))
_UNKNOWN = "pension_fund_enrolled_on_unknown"


@pytest.mark.census("pelli-cuoio-industria-assopellettieri")
def test_previmoda_in_the_month_of_joining() -> None:
    """5 and 5 EUR in March, the rates alone in April."""
    pelli = ("pelli-cuoio-industria-assopellettieri", "3", ("PREVIMODA", "0.015"))
    joined = date(2026, 3, 10)
    assert posted(member_run(*pelli, 3, joined)) == shares("52.79", "33.68", "5.28")
    assert posted(member_run(*pelli, 4, joined)) == shares("47.79", "28.68", "4.78")


@pytest.mark.census("laterizi-industria-f021")
def test_arco_of_the_worker_alone() -> None:
    """10.33 EUR of the worker in March, nothing more of the employer."""
    laterizi = ("laterizi-industria-f021", "C", ("ARCO", "0.015"))
    joined = date(2026, 3, 10)
    assert posted(member_run(*laterizi, 3, joined)) == shares("36.22", "40.51", "3.62")
    assert posted(member_run(*laterizi, 4, joined)) == shares("36.22", "30.18", "3.62")


@pytest.mark.census("laterizi-industria-f021")
def test_arco_none_for_the_tfr_alone() -> None:
    """A worker who confers the TFR alone owes no fee and no day of joining."""
    laterizi = ("laterizi-industria-f021", "C", ("ARCO", "0"))
    assert posted(member_run(*laterizi, 3, date(2026, 3, 10))) == shares("0", "0", "0")
    hiring = member_run(*laterizi, 1, None)
    assert _UNKNOWN not in {i.code for i in hiring.issues}


@pytest.mark.census("vetro-meccanizzato-assovetro")
def test_fonchim_on_the_glass_industry() -> None:
    """Joined in March: 12 and 4 EUR in April, the rates alone in May."""
    joined = date(2026, 3, 10)
    assert posted(member_run(*_VETRO, 4, joined)) == shares("48.60", "35.37", "4.86")
    assert posted(member_run(*_VETRO, 5, joined)) == shares("36.60", "31.37", "3.66")


@pytest.mark.census("vetro-meccanizzato-assovetro")
def test_fonchim_joined_in_december() -> None:
    """In service since 2024, joined in December 2025: the fee in January."""
    january = member_run(*_VETRO, 1, date(2025, 12, 10), hired=date(2024, 5, 2))
    assert posted(january) == shares("48.60", "35.37", "4.86")


@pytest.mark.census("chimica-farmaceutica-federchimica")
def test_fonchim_on_the_chemical_industry() -> None:
    """Joined in April: 12 and 4 EUR in May."""
    joined = date(2026, 4, 10)
    before = date(2025, 4, 10)
    assert posted(member_run(*_CHIMICA, 5, joined)) == shares("67.47", "32.32", "6.75")
    assert posted(member_run(*_CHIMICA, 5, before)) == shares("55.47", "28.32", "5.55")


@pytest.mark.census("chimica-farmaceutica-federchimica")
def test_fonchim_on_the_chemical_industry_from_2027() -> None:
    """2.30% and the 0.25% of the insurance on 2420.26 (renewal 2025, p. 47)."""
    member = member_run(*_CHIMICA, 1, date(2025, 4, 10), year=2027)
    assert posted(member) == shares("61.72", "29.04", "6.17")


@pytest.mark.parametrize(("month", "unknown"), [(1, False), (2, True), (3, False)])
def test_fonchim_asks_for_the_day_in_the_month_after_the_hiring(
    month: int, unknown: bool
) -> None:
    """The run that would carry the fee of a worker who joined at the hiring."""
    result = member_run(*_VETRO, month, None)
    assert (_UNKNOWN in {i.code for i in result.issues}) is unknown


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_cometa_of_a_worker_in_service() -> None:
    """Joined in March: 5.16 each in July, the rates alone in August."""
    joined = date(2026, 3, 10)
    assert posted(member_run(*_COMETA, 7, joined)) == shares("49.39", "31.70", "4.94")
    assert posted(member_run(*_COMETA, 8, joined)) == shares("44.23", "26.54", "4.42")


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_cometa_joined_in_october() -> None:
    """In service since 2024, joined in October 2025: the window of January."""
    january = member_run(*_COMETA, 1, date(2025, 10, 10), hired=date(2024, 5, 2))
    assert posted(january) == shares("48.33", "31.06", "4.83")


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_cometa_of_a_new_hire() -> None:
    """Joined in the month of the hiring: 5.16 each the month after."""
    joined = date(2026, 1, 12)
    assert posted(member_run(*_COMETA, 2, joined)) == shares("48.33", "31.06", "4.83")
    assert posted(member_run(*_COMETA, 3, joined)) == shares("43.17", "25.90", "4.32")
