"""Art. 12 TUIR deductions of a whole family on the 2026 bundle."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.family.deduction.rules import compute_family_deductions
from italian_payroll_engine.family.inputs import (
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.family.loaders import load_family_deduction_rules
from tests.integration.italian_payroll_engine.family.builders import (
    declared_dependent,
)

_D = Decimal
_RULES = load_family_deduction_rules(2026)
_SPOUSE = DependentRelationship.SPOUSE
_CHILD = DependentRelationship.CHILD
_ASCENDANT = DependentRelationship.ASCENDANT


def test_family_sums_each_dependent() -> None:
    """R 30,000: spouse 710, child 649.99, ascendant 750 x 0.625 = 468.75.

    Child: (95,000 - 30,000) / 95,000 = 0.684210... -> 0.6842, 649.99.
    Ascendant: (80,000 - 30,000) / 80,000 = 0.625.
    """
    family = FamilyComposition(
        dependents=(
            declared_dependent(relationship=_ASCENDANT),
            declared_dependent(relationship=_CHILD, birth_date=date(2001, 3, 1)),
            declared_dependent(relationship=_SPOUSE),
        )
    )
    deductions = compute_family_deductions(family, _D(30000), _RULES)
    assert deductions.of(_SPOUSE) == _D(710)
    assert deductions.of(_CHILD) == _D("649.99")
    assert deductions.of(_ASCENDANT) == _D("468.75")
    assert deductions.total == _D("1828.74")
    assert [d.dependent.relationship for d in deductions.dependents] == [
        _SPOUSE,
        _CHILD,
        _ASCENDANT,
    ]
    assert deductions.entitled


def test_negative_income_counts_as_zero() -> None:
    """No income: the spouse ratio of number 1) is zero, not due (c. 4)."""
    family = FamilyComposition(dependents=(declared_dependent(relationship=_SPOUSE),))
    assert compute_family_deductions(family, _D(-100), _RULES).total == _D(0)


def test_entitled_is_about_months_not_amounts() -> None:
    """Above every ceiling the amount is zero but the spouse is entitled."""
    spouse = FamilyComposition(dependents=(declared_dependent(relationship=_SPOUSE),))
    assert compute_family_deductions(spouse, _D(200000), _RULES).entitled
    child = FamilyComposition(
        dependents=(
            declared_dependent(relationship=_CHILD, birth_date=date(2015, 1, 1)),
        )
    )
    deductions = compute_family_deductions(child, _D(20000), _RULES)
    assert not deductions.entitled
    assert deductions.total == _D(0)


def test_a_month_takes_a_twelfth_of_each_dependent() -> None:
    """R 30,000: spouse 710 / 12 = 59.17, ascendant 468.75 / 12 = 39.06."""
    family = FamilyComposition(
        dependents=(
            declared_dependent(relationship=_SPOUSE),
            declared_dependent(relationship=_ASCENDANT),
        )
    )
    deductions = compute_family_deductions(family, _D(30000), _RULES)

    assert deductions.of_month(3) == _D("98.23")


def test_a_family_without_dependents_sums_to_a_decimal_zero() -> None:
    """The sums are declared Decimal, also with nothing to add."""
    deductions = compute_family_deductions(
        FamilyComposition(dependents=()), _D(30000), _RULES
    )

    assert str(deductions.of(_SPOUSE).quantize(_D("0.01"))) == "0.00"
    assert str(deductions.of_month(3).quantize(_D("0.01"))) == "0.00"


def test_the_eldest_child_of_a_sole_parent_takes_the_spouse_deduction() -> None:
    """Art. 12 c. 1 lett. c: at R 30,000 the spouse's 710 beats the child's 649.99."""
    child = declared_dependent(relationship=_CHILD, birth_date=date(2001, 3, 1))
    family = FamilyComposition(dependents=(child,), sole_parent=True)

    deductions = compute_family_deductions(family, _D(30000), _RULES)

    assert deductions.of(_CHILD) == _D(710)
