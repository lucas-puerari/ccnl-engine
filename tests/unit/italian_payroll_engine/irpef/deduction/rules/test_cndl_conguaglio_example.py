"""The year-end conguaglio of a public worked example, deduction by deduction.

Source: CNDL (Centro Nazionale Dottori Commercialisti e Consulenti del
Lavoro), "Passaggio dalla somma C4 ad ulteriore detrazione C6 con
restituzione della somma C4 in unica soluzione: conguaglio di fine anno",
19 December 2025, esempio 1
(https://cndl.it/wp-content/uploads/2025/12/art.-19.12.25.pdf, sha256
1155ca9c8b83202902c22681f8b824c9ce094580f1ddbc116848e74d2476933f, p. 2):

    Imponibile IRPEF: 21.000 euro
    IRPEF lorda dovuta: 4.830 euro
    Detrazione lavoro dipendente spettante/art 13 tuir: 2.550,70 euro
    Detrazione coniuge spettante/art 12 tuir: 690 euro
    Detrazione 1 figlio a carico 100% per 12 mesi spettante (art. 12 c1
    lett c/ tuir): 739,96 euro
    [...] = 849,34 euro
    Ulteriore detrazione (art. 1 c6 legge 207 24) applicabile: 849,34 euro
    (fino all'azzeramento dell'imposta [...])

A full-time open-ended worker employed all of 2025 (365 days), spouse and
one child of 22 at full share for twelve months (p. 1-2).  The example is of
tax year 2025; the rules it applies are those of the 2026 bundle unchanged:
the first IRPEF bracket (23% up to 28,000 EUR), art. 13 c. 1 lett. b TUIR,
art. 12 c. 1 lett. a-c TUIR and the 1,000 EUR of L. 207/2024 art. 1 c. 6
lett. a for 20,000 < RC <= 32,000.  L. 199/2025 changed only the second
bracket, which this income does not reach.

The example pins the four-decimal truncation of art. 13 c. 6 TUIR on a
worked figure: 1,910 + 1,190 x 0.5384 = 2,550.70, where the untruncated
ratio 0.538461... would give 2,550.77; and on the child of art. 12:
950 x 0.7789 = 739.96 (0.778947... untruncated gives 740.00).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.family.child.rules import children_deductions
from italian_payroll_engine.family.inputs import DependentRelationship
from italian_payroll_engine.family.loaders import load_family_deduction_rules
from italian_payroll_engine.family.spouse.rules import spouse_annual
from italian_payroll_engine.irpef.deduction.rules import work_income_deduction
from italian_payroll_engine.irpef.rules import irpef_gross
from italian_payroll_engine.irpef.work_deduction.loaders import (
    load_work_deduction_rules,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.tax_credit.rules import ulteriore_detrazione_lavoro
from tests.integration.italian_payroll_engine.family.builders import declared_dependent
from tests.knowledge.italian_payroll_engine.irpef.oracles import employment_deduction

_D = Decimal
_YEAR = 2026
#: Imponibile IRPEF of the example: 16,500 to November and 4,500 in December.
_INCOME = _D(21000)
#: The child of the example, 22 years old during the whole year.
_CHILD_BORN = date(_YEAR - 22, 6, 1)


def test_gross_irpef_is_the_printed_4830() -> None:
    """21,000 in the 23% bracket: 4,830.00."""
    rules = load_year_rules(_YEAR, TaxSector.TERZIARIO, 10)

    assert irpef_gross(_INCOME, rules) == _D("4830.00")


def test_work_deduction_truncates_the_ratio_to_four_decimals() -> None:
    """Art. 13 c. 6 TUIR: 2,550.70 as printed, not 2,550.77."""
    deduction = work_income_deduction(
        _INCOME, constants=load_work_deduction_rules(_YEAR)
    )

    assert deduction == _D("2550.70")


def test_independent_oracle_agrees_with_the_worked_example() -> None:
    """The oracle written from the statute gives the printed 2,550.70 too."""
    assert employment_deduction(_INCOME) == _D("2550.70")


def test_spouse_deduction_is_the_flat_690() -> None:
    """Art. 12 c. 1 lett. a n. 2: 690 between 15,000 and 40,000."""
    rules = load_family_deduction_rules(_YEAR)

    assert money(spouse_annual(_INCOME, rules)) == _D("690.00")


def test_child_deduction_truncates_the_ratio_to_four_decimals() -> None:
    """Art. 12 c. 1 lett. c and c. 4: 950 x 0.7789 = 739.96 for twelve months."""
    child = declared_dependent(
        relationship=DependentRelationship.CHILD, birth_date=_CHILD_BORN
    )

    (deduction,) = children_deductions(
        [child], _INCOME, load_family_deduction_rules(_YEAR), sole_parent=False
    )

    assert money(deduction.amount) == _D("739.96")


def test_tax_left_for_the_further_deduction_is_the_printed_849_34() -> None:
    """4,830 - 2,550.70 - 690 - 739.96 = 849.34; 1,000 due, 849.34 usable."""
    year_rules = load_year_rules(_YEAR, TaxSector.TERZIARIO, 10)
    family = load_family_deduction_rules(_YEAR)
    child = declared_dependent(
        relationship=DependentRelationship.CHILD, birth_date=_CHILD_BORN
    )
    (child_deduction,) = children_deductions(
        [child], _INCOME, family, sole_parent=False
    )
    left = (
        irpef_gross(_INCOME, year_rules)
        - work_income_deduction(_INCOME, constants=load_work_deduction_rules(_YEAR))
        - money(spouse_annual(_INCOME, family))
        - money(child_deduction.amount)
    )
    assert year_rules.ulteriore_detrazione is not None
    further = ulteriore_detrazione_lavoro(_INCOME, year_rules.ulteriore_detrazione)

    assert (left, further, min(left, further)) == (
        _D("849.34"),
        _D("1000.00"),
        _D("849.34"),
    )
