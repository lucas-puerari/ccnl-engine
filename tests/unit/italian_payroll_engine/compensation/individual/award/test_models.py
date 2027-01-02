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
    element = IndividualElement("coordination_variable", Decimal("129.11"))
    active = frozenset({"protected_healthcare_coordinator"})
    day = date(2026, 3, 10)
    settled = award.apply(element, active, day)
    assert settled.monthly == Decimal("129.11")
    assert not settled.extra_months
    assert not settled.tfr_relevant
    with pytest.raises(InvalidInputError, match="requires a qualifying appointment"):
        award.apply(element, active, date(2020, 10, 8))
    with pytest.raises(InvalidInputError, match="requires a qualifying appointment"):
        award.apply(element, frozenset(), day)
    with pytest.raises(InvalidInputError, match="monthly ceiling"):
        award.apply(IndividualElement(element.code, Decimal("129.12")), active, day)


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
