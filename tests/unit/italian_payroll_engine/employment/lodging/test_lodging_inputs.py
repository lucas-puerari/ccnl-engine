"""The service lodging fact and its fringe value (art. 51 c. 4 lett. c TUIR)."""

from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import LodgingHeating, ServiceLodging


def test_heating_is_parsed_from_its_value() -> None:
    """A string names the regime."""
    lodging = ServiceLodging(heating="autonomous")  # type: ignore[arg-type]
    assert lodging.heating is LodgingHeating.AUTONOMOUS


def test_unknown_heating_is_rejected() -> None:
    """A regime outside the three of art. 119 is refused."""
    with pytest.raises(InvalidInputError, match=r"ServiceLodging\.heating") as error:
        ServiceLodging(heating="district")  # type: ignore[arg-type]
    assert error.value.feature == "service_lodging"
    assert error.value.field == "ServiceLodging.heating"


@pytest.mark.parametrize("name", ["cadastral_income", "employer_expenses", "rent_paid"])
def test_negative_amounts_are_rejected(name: str) -> None:
    """Each amount is at least zero."""
    with pytest.raises(InvalidInputError, match=rf"ServiceLodging\.{name}") as error:
        ServiceLodging(heating=LodgingHeating.CENTRAL, **{name: Decimal(-1)})  # type: ignore[arg-type]
    assert error.value.feature == "service_lodging"


def test_rent_paid_is_required_to_be_a_decimal() -> None:
    """The rent is not optional: zero states the free lodging."""
    with pytest.raises(InvalidInputError, match=r"ServiceLodging\.rent_paid"):
        ServiceLodging(heating=LodgingHeating.CENTRAL, rent_paid=None)  # type: ignore[arg-type]


def test_zero_amounts_are_accepted() -> None:
    """Zero is a stated amount."""
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL,
        cadastral_income=Decimal(0),
        employer_expenses=Decimal(0),
    )
    assert lodging.monthly_fringe == Decimal(0)


def test_monthly_fringe_is_thirty_percent_of_the_difference_over_twelve() -> None:
    """(600 + 1200 - 120) x 30% / 12 = 42.00."""
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL,
        cadastral_income=Decimal(600),
        employer_expenses=Decimal(1200),
        rent_paid=Decimal(120),
    )
    assert lodging.monthly_fringe == Decimal("42.00")


def test_rent_above_the_value_gives_no_fringe() -> None:
    """A rent above rendita and expenses leaves nothing, not a negative value."""
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL,
        cadastral_income=Decimal(100),
        employer_expenses=Decimal(100),
        rent_paid=Decimal(300),
    )
    assert lodging.monthly_fringe == Decimal(0)


@pytest.mark.parametrize(
    ("income", "expenses"),
    [(None, Decimal(1)), (Decimal(1), None), (None, None)],
)
def test_fringe_is_unknown_without_rendita_or_expenses(
    income: Decimal | None, expenses: Decimal | None
) -> None:
    """Both amounts are needed."""
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL,
        cadastral_income=income,
        employer_expenses=expenses,
    )
    assert lodging.monthly_fringe is None


def test_lodging_value_needs_in_kind() -> None:
    """A lodging value is a benefit in kind."""
    with pytest.raises(ValueError, match="in kind mismatch"):
        Allowance.model_validate({
            "code": "X",
            "description": "x",
            "monthly": {
                "periods": [
                    {"valid_from": "2026-01-01", "valid_until": None, "value": "1"}
                ]
            },
            "lodging": "housing",
        })


@pytest.mark.parametrize(
    ("months", "field"),
    [
        (frozenset({0}), "ServiceLodging.heating_months[0]"),
        (frozenset({13}), "ServiceLodging.heating_months[13]"),
        ({1}, "ServiceLodging.heating_months"),
        ([1], "ServiceLodging.heating_months"),
    ],
)
def test_heating_months_are_a_frozenset_of_months(months: object, field: str) -> None:
    """Months 1-12, as a frozenset."""
    with pytest.raises(
        InvalidInputError, match=r"ServiceLodging\.heating_months"
    ) as error:
        ServiceLodging(heating=LodgingHeating.SUBSTITUTE, heating_months=months)  # type: ignore[arg-type]
    assert error.value.feature == "service_lodging"
    assert error.value.field == field


def test_heating_months_are_kept() -> None:
    """A valid frozenset subclass is normalized to a plain frozenset."""

    class HeatingMonths(frozenset[int]):
        """A valid immutable collection of heating months."""

    lodging = ServiceLodging(
        heating=LodgingHeating.SUBSTITUTE, heating_months=HeatingMonths({1, 12})
    )
    assert lodging.heating_months == frozenset({1, 12})
    assert type(lodging.heating_months) is frozenset


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("non_resident_rooms", 0),
        ("non_resident_rooms", True),
        ("lodging_from", "2026-01-01"),
        ("autonomous_heating_refund", Decimal(-1)),
        ("energy_substitute", Decimal(-1)),
    ],
)
def test_invalid_lodging_facts_are_rejected(name: str, value: object) -> None:
    """Rooms at least one, a date, amounts at least zero."""
    with pytest.raises(InvalidInputError, match=rf"ServiceLodging\.{name}") as error:
        ServiceLodging(heating=LodgingHeating.CENTRAL, **{name: value})  # type: ignore[arg-type]
    assert error.value.feature == "service_lodging"
    assert error.value.field == f"ServiceLodging.{name}"


def test_one_non_resident_room_is_accepted() -> None:
    """The minimum number of rooms is one."""
    lodging = ServiceLodging(heating=LodgingHeating.CENTRAL, non_resident_rooms=1)
    assert lodging.non_resident_rooms == 1


def test_lodging_cash_element_must_not_be_in_kind() -> None:
    """A substitute is paid in cash."""
    with pytest.raises(ValueError, match="in kind mismatch"):
        Allowance.model_validate({
            "code": "X",
            "description": "x",
            "monthly": {
                "periods": [
                    {"valid_from": "2026-01-01", "valid_until": None, "value": "1"}
                ]
            },
            "lodging": "heating_substitute",
            "in_kind": True,
        })
