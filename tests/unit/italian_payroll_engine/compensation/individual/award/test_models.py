"""Direct checks of awarded individual pay ceilings and payroll flags."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import IndividualElement


def test_a_valid_award_retains_its_amount_but_takes_contractual_flags() -> None:
    """The exact ceiling applies only to a qualifying appointment in force."""
    ccnl = load_ccnl("sanita-privata-aiop-aris")
    award = ccnl.parameters.individual_awards["coordination_variable"]
    element = IndividualElement(
        "coordination_variable",
        Decimal("129.11"),
        absorbable=True,
        as_of=date(2026, 1, 1),
    )
    active = frozenset({"protected_healthcare_coordinator"})
    day = date(2026, 3, 10)
    settled = award.apply(element, active, day)
    assert settled.monthly == Decimal("129.11")
    assert not settled.absorbable
    assert not settled.extra_months
    assert not settled.tfr_relevant


@pytest.mark.parametrize("amount", ["129.10", "129.11"])
def test_award_is_already_in_force_on_its_start_date(amount: str) -> None:
    """The award keeps the recorded amount on 9 October, including its ceiling."""
    award = load_ccnl("sanita-privata-aiop-aris").parameters.individual_awards[
        "coordination_variable"
    ]
    element = IndividualElement("coordination_variable", Decimal(amount))
    result = award.apply(
        element, frozenset({"healthcare_coordinator"}), date(2020, 10, 9)
    )
    assert result.monthly == Decimal(amount)
    assert (result.extra_months, result.tfr_relevant) == (False, False)


@pytest.mark.parametrize(
    ("amount", "roles", "day", "message"),
    [
        (
            "129.11",
            frozenset[str](),
            date(2026, 3, 10),
            "coordination_variable requires a qualifying appointment in force",
        ),
        (
            "129.12",
            frozenset({"healthcare_coordinator"}),
            date(2026, 3, 10),
            "coordination_variable exceeds its monthly ceiling of 129.11",
        ),
        (
            "129.11",
            frozenset({"healthcare_coordinator"}),
            date(2020, 10, 8),
            "coordination_variable requires a qualifying appointment in force",
        ),
    ],
)
def test_a_refused_award_names_the_element_to_correct(
    amount: str, roles: frozenset[str], day: date, message: str
) -> None:
    """The error points at the declared element, as a base salary fact."""
    award = load_ccnl("sanita-privata-aiop-aris").parameters.individual_awards[
        "coordination_variable"
    ]
    element = IndividualElement("coordination_variable", Decimal(amount))
    with pytest.raises(InvalidInputError) as error:
        award.apply(element, roles, day)
    assert str(error.value) == message
    assert error.value.field == "Employment.individual_elements.coordination_variable"
    assert error.value.feature == "base_salary"
