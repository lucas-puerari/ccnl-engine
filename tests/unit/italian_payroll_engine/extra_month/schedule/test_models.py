"""Unit tests for ExtraMonthSchedule fields and validation."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
    ExtraMonthSchedule,
)


class TestExtraMonthSchedule:
    """ExtraMonthSchedule stores name and payment month."""

    def test_stored_fields(self) -> None:
        """Name and payment_month are stored and retrievable."""
        s = ExtraMonthSchedule(
            kind=ExtraMonthKind.THIRTEENTH,
            name="tredicesima",
            payment_month=12,
        )
        assert s.name == "tredicesima"
        assert s.payment_month == 12

    def test_frozen(self) -> None:
        """ExtraMonthSchedule is immutable."""
        s = ExtraMonthSchedule(
            kind=ExtraMonthKind.THIRTEENTH,
            name="tredicesima",
            payment_month=12,
        )
        with pytest.raises(AttributeError):
            s.payment_month = 6  # type: ignore[misc]


class TestExtraMonthScheduleValidation:
    """ExtraMonthSchedule rejects invalid payment months."""

    def test_payment_month_zero_raises(self) -> None:
        """payment_month=0 raises ValueError."""
        with pytest.raises(InvalidInputError, match=">= 1 and <= 12"):
            ExtraMonthSchedule(
                kind=ExtraMonthKind.THIRTEENTH,
                name="tredicesima",
                payment_month=0,
            )

    def test_payment_month_13_raises(self) -> None:
        """payment_month=13 raises ValueError."""
        with pytest.raises(InvalidInputError, match=">= 1 and <= 12"):
            ExtraMonthSchedule(
                kind=ExtraMonthKind.THIRTEENTH,
                name="tredicesima",
                payment_month=13,
            )

    def test_kind_must_be_an_extra_month_kind(self) -> None:
        """The kind selects the run; its string value is not accepted."""
        with pytest.raises(InvalidInputError, match="an ExtraMonthKind") as raised:
            ExtraMonthSchedule(
                kind="thirteenth",  # type: ignore[arg-type]
                name="tredicesima",
                payment_month=12,
            )
        assert raised.value.field == "ExtraMonthSchedule.kind"
        assert raised.value.feature == "calendar"
        assert "'thirteenth'" in str(raised.value)

    def test_empty_name_raises(self) -> None:
        """Empty name raises ValueError."""
        with pytest.raises(InvalidInputError, match="non-blank") as raised:
            ExtraMonthSchedule(
                kind=ExtraMonthKind.THIRTEENTH, name="", payment_month=12
            )
        assert raised.value.field == "ExtraMonthSchedule.name"
        assert raised.value.feature == "calendar"

    @pytest.mark.parametrize(
        ("kwargs", "field"),
        [
            ({"payment_month": 13}, "payment_month"),
            ({"max_fraction": Decimal("1.5")}, "max_fraction"),
        ],
    )
    def test_invalid_bounds_report_calendar_feature(
        self, kwargs: dict[str, object], field: str
    ) -> None:
        """Calendar bounds reject out-of-range values with their context."""
        values: dict[str, object] = {
            "kind": ExtraMonthKind.THIRTEENTH,
            "name": "extra",
            "payment_month": 12,
        }
        values.update(kwargs)
        with pytest.raises(InvalidInputError) as raised:
            ExtraMonthSchedule(**values)  # type: ignore[arg-type]
        assert raised.value.field == f"ExtraMonthSchedule.{field}"
        assert raised.value.feature == "calendar"

    def test_equal_start_and_payment_month_stays_in_payment_year(self) -> None:
        """Equal months do not cross the year boundary."""
        schedule = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "extra", 6, 6)
        assert schedule.accrual_window(2026) == AccrualWindow(
            date(2026, 6, 1), date(2026, 6, 1), date(2026, 6, 30)
        )


def test_a_window_out_of_order_gives_its_three_dates() -> None:
    """The first day counted is not before the nominal start."""
    with pytest.raises(ValueError, match="nominal_start") as refused:
        AccrualWindow(date(2026, 2, 1), date(2026, 1, 1), date(2026, 12, 31))

    assert str(refused.value) == (
        "accrual window dates must satisfy nominal_start <= start <= end; got "
        "2026-02-01, 2026-01-01, 2026-12-31"
    )
