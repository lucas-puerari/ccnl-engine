"""Validation and applicability of employer supplement rates."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.second_level.inputs import SecondLevelAgreement
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
    check_second_level_rates,
)
from italian_payroll_engine.working_time.supplement.models import SupplementWork


def _rate(**changes: object) -> SecondLevelRate:
    fields: dict[str, object] = {
        "work": SupplementWork.NIGHT,
        "rate": Decimal(3),
        "unit": RateUnit.PER_HOUR,
        "agreement": SecondLevelAgreement.COMPANY,
        "valid_from": date(2026, 1, 1),
        **changes,
    }
    return SecondLevelRate(**fields)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("day", "level", "expected"),
    [
        (date(2025, 12, 31), "4", False),
        (date(2026, 1, 1), "4", True),
        (date(2026, 6, 30), "4", True),
        (date(2026, 7, 1), "4", False),
        (date(2026, 3, 1), "5", False),
    ],
)
def test_rate_applies_only_within_inclusive_dates_and_listed_levels(
    day: date, level: str, expected: bool
) -> None:
    """Both endpoints are inclusive, and the level must match."""
    rate = _rate(valid_until=date(2026, 6, 30), levels=("4",))
    assert rate.applies_to(level, day) is expected


def test_single_day_period_is_valid() -> None:
    """The last day may equal the first day."""
    rate = _rate(valid_until=date(2026, 1, 1))
    assert rate.applies_to("4", date(2026, 1, 1))


@pytest.mark.parametrize(
    ("changes", "field", "got"),
    [
        ({"work": "invalid"}, "work", "'invalid'"),
        ({"rate": Decimal(0)}, "rate", "Decimal('0')"),
        ({"valid_from": "bad"}, "valid_from", "'bad'"),
        ({"valid_until": "bad"}, "valid_until", "'bad'"),
        (
            {"valid_until": date(2025, 12, 31)},
            "valid_until",
            "datetime.date(2025, 12, 31)",
        ),
        ({"levels": "4"}, "levels", "'4'"),
        ({"levels": ("",)}, "levels[0]", "''"),
        ({"hours_paid_apart": "no"}, "hours_paid_apart", "'no'"),
    ],
)
def test_invalid_rate_reports_field_feature_and_rejected_value(
    changes: dict[str, object], field: str, got: str
) -> None:
    """Rejected fields identify the input, its feature and the supplied value."""
    with pytest.raises(InvalidInputError) as caught:
        _rate(**changes)
    assert caught.value.field == f"SecondLevelRate.{field}"
    assert caught.value.feature == "second_level"
    assert str(caught.value).endswith(f"; got {got}")
    if changes == {"valid_until": date(2025, 12, 31)}:
        assert caught.value.remediation == (
            "Supply SecondLevelRate.valid_until as a day on or after valid_from."
        )
    if changes == {"levels": "4"}:
        assert caught.value.remediation == (
            "Supply SecondLevelRate.levels as a tuple of level codes."
        )


@pytest.mark.parametrize(
    ("value", "field"),
    [("bad", "rates"), (("bad",), "rates[0]"), ("duplicate", "rates")],
)
def test_invalid_rate_collection_reports_field_and_feature(
    value: object, field: str
) -> None:
    """Container, element and duplicate errors retain their input context."""
    if value == "duplicate":
        value = (_rate(), _rate())
    with pytest.raises(InvalidInputError) as caught:
        check_second_level_rates(value, "rates")
    assert caught.value.field == field
    assert caught.value.feature == "second_level"
    if value == "bad":
        assert str(caught.value).endswith("; got 'bad'")
        assert caught.value.remediation == (
            "Supply rates as a tuple or a list of SecondLevelRate."
        )
    if isinstance(value, tuple) and len(value) == 2:
        assert str(caught.value) == (
            "two second-level rates price the same work of the same levels"
        )
