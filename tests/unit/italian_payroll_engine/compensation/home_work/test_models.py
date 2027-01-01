"""The clause of the home work and the facts of a month."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.home_work.models import HomeWorkRules
from italian_payroll_engine.errors import InvalidInputError

_RULES = load_ccnl("comunicazione-artigianato-confartigianato").parameters.home_work


def _data(**changed: object) -> dict[str, object]:
    assert _RULES is not None
    return _RULES.model_dump() | changed


def test_the_shares_a_ccnl_may_not_have() -> None:
    """Legno Federlegno has no refund, another no minimum gain."""
    data = _data()
    del data["minimum_gain"], data["expenses_share"]
    rules = HomeWorkRules.model_validate(data)

    assert rules.minimum_gain is None
    assert rules.expenses_share is None


@pytest.mark.parametrize(
    "name", ["minimum_gain", "indirect_share", "tfr_share", "expenses_share"]
)
@pytest.mark.parametrize("share", ["0", "1"])
def test_a_share_is_between_zero_and_one(name: str, share: str) -> None:
    """22% is 0.22: 22 or nothing is a typing error."""
    with pytest.raises(ValidationError, match=name):
        HomeWorkRules.model_validate(_data(**{name: share}))


def test_a_field_not_of_the_clause_is_refused() -> None:
    """A typing error is not read as silence."""
    with pytest.raises(ValidationError, match="expences_share"):
        HomeWorkRules.model_validate(_data(expences_share="0.03"))


def test_the_facts_of_a_month() -> None:
    """Zero is a month without work, the hours may be unknown."""
    facts = HomeWorkFacts(Decimal(0))

    assert facts == HomeWorkFacts(tariff_pay=Decimal(0), measured_hours=None)
    assert HomeWorkFacts(Decimal(1), Decimal(0)).measured_hours == 0
    with pytest.raises(FrozenInstanceError):
        facts.tariff_pay = Decimal(1)  # type: ignore[misc]


@pytest.mark.parametrize(
    ("pay", "hours", "field"),
    [
        (Decimal(-1), None, "HomeWorkFacts.tariff_pay"),
        (None, None, "HomeWorkFacts.tariff_pay"),
        (1000, None, "HomeWorkFacts.tariff_pay"),
        (Decimal(1), Decimal(-1), "HomeWorkFacts.measured_hours"),
        (Decimal(1), 80.0, "HomeWorkFacts.measured_hours"),
    ],
)
def test_a_wrong_fact_is_named(pay: object, hours: object, field: str) -> None:
    """The field and the feature it is of."""
    with pytest.raises(InvalidInputError) as raised:
        HomeWorkFacts(pay, hours)  # type: ignore[arg-type]
    assert raised.value.field == field
    assert raised.value.feature == "base_salary"
