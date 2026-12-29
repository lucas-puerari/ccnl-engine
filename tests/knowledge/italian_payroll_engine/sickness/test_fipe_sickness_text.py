"""Pubblici esercizi FIPE arts. 190 and 194, sickness (2018 text).

Art. 190 c. 3: INPS pays 80% ("nella misura dell'80 per cento"), the
employer adds nothing but "la normale retribuzione [...] per i primi tre
giorni di malattia (periodo di carenza) qualora la durata della malattia
superi i cinque giorni"; c. 5 leaves the stabilimenti balneari to their
own part.  Art. 194: 180 days in the calendar year, the illnesses of the
year summed.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_WORK = load_ccnl("pubblici-esercizi-fipe-angem").work_rules
_RULES = None if _WORK is None else _WORK.sickness_rules


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_measures_of_art_190() -> None:
    """80% of INPS, no top-up, the carenza in full past five days."""
    assert _RULES is not None

    assert (
        _RULES.inps_regime,
        _RULES.full_pay_integration_rate,
        _RULES.carenza_integration_rate,
        _RULES.carenza_min_days,
        _RULES.day_bands,
    ) == ("pubblici_esercizi", Decimal("0.8"), Decimal(1), 5, ())


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_comporto_of_art_194() -> None:
    """180 days from 1 January to 31 December."""
    assert _RULES is not None
    assert (_RULES.max_duration_days, _RULES.comporto_calendar_year) == (180, True)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize("subsector", ["stabilimenti_balneari", "alberghi_diurni"])
def test_the_sections_of_arts_250_and_266(subsector: str) -> None:
    """The carenza in full from the first day, 28% on top of INPS, 180 days.

    Art. 250 (balneari) and art. 266 (alberghi diurni): "alla normale
    retribuzione per i primi tre giorni di malattia" with no five-day
    condition, "una integrazione [...] pari al 28 per cento della
    retribuzione", the comporto of art. 194 for all.  C. 1 a) has INPS at the
    general 50% and two thirds: no regime of the pubblici esercizi.
    """
    assert _WORK is not None
    rules = _WORK.subsector_rules[subsector].sickness_rules
    assert rules is not None
    assert rules.inps_regime is None

    assert (
        rules.carenza_integration_rate,
        rules.carenza_min_days,
        rules.employer_share,
        rules.full_pay_integration_rate,
        rules.max_duration_days,
        rules.comporto_calendar_year,
    ) == (Decimal(1), None, Decimal("0.28"), Decimal(0), 180, True)
