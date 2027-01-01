"""Hand oracle: the trattamento integrativo of the Autoferrotranvieri.

Intesa 11 dicembre 2024, p. 2 punto 3: "Al raggiungimento dei predetti
accordi è condizionata l'erogazione di una quota del trattamento economico
complessivo nella misura di Euro 40 mensili lordi. Tale trattamento,
erogato per 12 mesi, non fa parte della retribuzione normale [...] e non è
utile ai fini del trattamento di fine rapporto. In caso di mancato
raggiungimento dell'accordo, con decorrenza 1° gennaio 2026, sarà
riconosciuto il 50% [...]. Resta facoltà delle parti a livello aziendale di
convertire tale importo in 2 giornate di permesso retribuito."  Flat at
every parametro (AGENS Tabella n. 1, cols. I and L: 40 and 20).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.option_element.rules import (
    with_option_elements,
)

_SLUG = "autoferrotranvieri-internavigatori"
_OPTION = "integrative_treatment"
_FULL, _HALF = "TRATT_INTEGRATIVO", "TRATT_INTEGRATIVO_50"


def test_before_2026_only_the_company_agreement_pays() -> None:
    """December 2025: 40 with the agreement, nothing without it."""
    ccnl = load_ccnl(_SLUG)
    day = date(2025, 12, 1)

    def paid(stated: dict[str, str]) -> dict[str, Decimal]:
        filtered, _ = with_option_elements(ccnl, "175", stated, day)
        level = filtered.level_by_code("175")
        return {
            a.code: a.monthly.value_at(day)
            for a in level.fixed_allowances
            if a.code in {_FULL, _HALF}
        }

    assert paid({_OPTION: "company_agreement"}) == {_FULL: Decimal("40.00")}
    assert paid({}) == {_HALF: Decimal("0.00")}


def test_every_level_has_both_elements_with_the_edr_flags() -> None:
    """Flat 40 and 20, 12 a year, out of the TFR, absences and indemnities."""
    ccnl = load_ccnl(_SLUG)
    elements = [
        a for lv in ccnl.levels for a in lv.fixed_allowances if a.option == _OPTION
    ]

    assert len(elements) == 2 * len(ccnl.levels)
    assert {a.months_per_year for a in elements} == {12}
    assert {
        (a.tfr_relevant, a.absence_relevant, a.indemnity_relevant) for a in elements
    } == {(False, False, False)}
    assert {(a.code, a.option_choices) for a in elements} == {
        (_FULL, ("company_agreement",)),
        (_HALF, ("no_agreement",)),
    }
    option = ccnl.parameters.employer_options[_OPTION]
    assert option.default == "no_agreement"
    assert set(option.choices) == {"company_agreement", "no_agreement", "paid_leave"}
