"""A second-level element validates its fields when it is built."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
    check_second_level_elements,
)
from italian_payroll_engine.errors import InvalidInputError

_DAY = date(2026, 1, 1)


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"code": "not a code"}, "SecondLevelElement.code"),
        ({"monthly": Decimal(0)}, "SecondLevelElement.monthly"),
        ({"agreement": "national"}, "SecondLevelElement.agreement"),
        ({"valid_from": "2026-01-01"}, "SecondLevelElement.valid_from"),
        ({"valid_until": "2026-01-01"}, "SecondLevelElement.valid_until"),
        ({"valid_until": date(2025, 12, 31)}, "SecondLevelElement.valid_until"),
        ({"levels": "4"}, "SecondLevelElement.levels"),
        ({"levels": ("",)}, "SecondLevelElement.levels[0]"),
        ({"extra_months": "yes"}, "SecondLevelElement.extra_months"),
        ({"tfr_relevant": "yes"}, "SecondLevelElement.tfr_relevant"),
        ({"apprenticeship_pct": "yes"}, "SecondLevelElement.apprenticeship_pct"),
    ],
)
def test_an_invalid_field_is_named(changes: dict[str, object], field: str) -> None:
    """Each invalid value raises InvalidInputError at its field."""
    fields: dict[str, object] = {
        "code": "premio",
        "monthly": Decimal(10),
        "agreement": "company",
        "valid_from": _DAY,
    } | changes
    with pytest.raises(InvalidInputError) as raised:
        SecondLevelElement(**fields)  # type: ignore[arg-type]
    assert (raised.value.field, raised.value.feature) == (field, "second_level")
    if changes == {"valid_until": date(2025, 12, 31)}:
        assert str(raised.value) == (
            "SecondLevelElement.valid_until must be a day on or after valid_from; "
            "got datetime.date(2025, 12, 31)"
        )
    if changes == {"levels": "4"}:
        assert str(raised.value) == (
            "SecondLevelElement.levels must be a tuple of level codes; got '4'"
        )


def test_the_agreement_is_parsed_and_the_levels_kept_as_a_tuple() -> None:
    """A string agreement becomes the enum; a list of levels a tuple."""
    element = SecondLevelElement(
        "premio",
        Decimal(10),
        "territorial",  # type: ignore[arg-type]
        _DAY,
        levels=["4", "5"],  # type: ignore[arg-type]
    )
    assert element.agreement is SecondLevelAgreement.TERRITORIAL
    assert element.levels == ("4", "5")
    assert element.applies_to("4", _DAY)
    assert not element.applies_to("3", _DAY)
    assert not element.applies_to("4", date(2025, 12, 31))


def test_a_one_day_element_applies_on_both_boundaries() -> None:
    """The EUR 10 element applies on January 1 only."""
    element = SecondLevelElement(
        "premio", Decimal(10), SecondLevelAgreement.COMPANY, _DAY, _DAY
    )
    assert element.applies_to("4", _DAY)
    assert not element.applies_to("4", date(2026, 1, 2))


@pytest.mark.parametrize(
    ("form", "suffix"), [("scalar", ""), ("member", "[1]"), ("duplicate", "")]
)
def test_invalid_element_collections_report_the_location(
    form: str, suffix: str
) -> None:
    """Reject the wrong container, its bad member, or a duplicate code."""
    element = SecondLevelElement(
        "premio", Decimal(10), SecondLevelAgreement.COMPANY, _DAY
    )
    path = "EmployerProfile.second_level_elements"
    value = {
        "scalar": "premio",
        "member": [element, "premio"],
        "duplicate": (element, element),
    }[form]
    with pytest.raises(InvalidInputError) as caught:
        check_second_level_elements(value, path)
    assert (caught.value.field, caught.value.feature) == (path + suffix, "second_level")
    if form == "scalar":
        assert str(caught.value) == (
            f"{path} must be a tuple or a list of SecondLevelElement; got 'premio'"
        )
