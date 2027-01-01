"""Unit tests for WorkCalendar construction and validation."""

from __future__ import annotations

from decimal import Decimal
from itertools import starmap

import pytest

from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)

_YEAR = 2026


class TestWorkCalendar:
    """WorkCalendar stores year and extra-month schedule."""

    def test_default_extra_months_empty(self) -> None:
        """WorkCalendar with no extra months has an empty tuple."""
        cal = WorkCalendar(year=_YEAR)
        assert cal.year == _YEAR
        assert cal.extra_months == ()

    @pytest.mark.parametrize(
        ("schedules", "message"),
        [
            pytest.param(
                (
                    (ExtraMonthKind.THIRTEENTH, "tredicesima", 12),
                    (ExtraMonthKind.THIRTEENTH, "tredicesima", 12),
                ),
                "duplicate extra-month kind 'thirteenth': "
                "each ExtraMonthKind may appear at most once",
                id="duplicate",
            ),
            pytest.param(
                (
                    (ExtraMonthKind.THIRTEENTH, "tredicesima-june", 6),
                    (ExtraMonthKind.THIRTEENTH, "tredicesima-dec", 12),
                ),
                "duplicate extra-month kind 'thirteenth': "
                "each ExtraMonthKind may appear at most once",
                id="duplicate_in_other_months",
            ),
            pytest.param(
                ((ExtraMonthKind.FOURTEENTH, "quattordicesima", 6),),
                "a fourteenth month requires a thirteenth month: "
                "add ExtraMonthKind.THIRTEENTH to the calendar first",
                id="fourteenth_alone",
            ),
        ],
    )
    def test_invalid_extra_months_are_rejected(
        self, schedules: tuple[tuple[ExtraMonthKind, str, int], ...], message: str
    ) -> None:
        """Each kind appears once and a fourteenth follows a thirteenth."""
        extra_months = tuple(starmap(ExtraMonthSchedule, schedules))
        with pytest.raises(InvalidInputError) as raised:
            WorkCalendar(year=_YEAR, extra_months=extra_months)
        assert raised.value.field == "WorkCalendar.extra_months"
        assert raised.value.feature == "calendar"
        assert str(raised.value) == message

    @pytest.mark.parametrize(
        ("value", "field"),
        [(None, "WorkCalendar.extra_months"), ((42,), "WorkCalendar.extra_months[0]")],
    )
    def test_invalid_extra_month_collection(self, value: object, field: str) -> None:
        """Invalid collections and items identify the calendar field and feature."""
        with pytest.raises(InvalidInputError) as raised:
            WorkCalendar(year=_YEAR, extra_months=value)  # type: ignore[arg-type]
        assert raised.value.field == field
        assert raised.value.feature == "calendar"

    def test_explicit_extra_months(self) -> None:
        """Explicitly supplied extra months are stored."""
        sched = ExtraMonthSchedule(
            kind=ExtraMonthKind.THIRTEENTH,
            name="tredicesima",
            payment_month=12,
        )
        cal = WorkCalendar(year=_YEAR, extra_months=(sched,))
        assert len(cal.extra_months) == 1
        assert cal.extra_months[0] is sched
        from_list = WorkCalendar(year=_YEAR, extra_months=[sched])  # type: ignore[arg-type]
        assert from_list.extra_months == (sched,)
        assert isinstance(from_list.extra_months, tuple)

    def test_from_additional_months_13(self) -> None:
        """from_additional_months(13) produces one extra schedule in December."""
        cal = WorkCalendar.from_additional_months(_YEAR, 13)
        assert len(cal.extra_months) == 1
        assert cal.extra_months[0].payment_month == 12
        assert cal.extra_months[0].name == "tredicesima"

    def test_from_additional_months_14(self) -> None:
        """from_additional_months(14) yields tredicesima in Dec, fourteenth in Jun."""
        cal = WorkCalendar.from_additional_months(_YEAR, 14)
        assert len(cal.extra_months) == 2
        thirteenth = cal.extra_months[0]
        fourteenth = cal.extra_months[1]
        assert thirteenth.payment_month == 12
        assert fourteenth.payment_month == 6
        assert fourteenth.name == "quattordicesima"

    def test_from_additional_months_12(self) -> None:
        """from_additional_months(12) produces no extra schedules."""
        cal = WorkCalendar.from_additional_months(_YEAR, 12)
        assert cal.extra_months == ()

    def test_from_additional_months_below_12_raises(self) -> None:
        """from_additional_months(11) raises ValueError — minimum is 12."""
        with pytest.raises(InvalidInputError, match="additional_months"):
            WorkCalendar.from_additional_months(_YEAR, 11)

    def test_frozen(self) -> None:
        """WorkCalendar is immutable."""
        cal = WorkCalendar(year=_YEAR)
        with pytest.raises(AttributeError):
            cal.year = 2025  # type: ignore[misc]

    @pytest.mark.parametrize("year", [1969, 10000])
    def test_year_outside_supported_range_raises(self, year: int) -> None:
        """The tax year must be between 1970 and 9999 inclusive."""
        with pytest.raises(InvalidInputError, match="1970") as raised:
            WorkCalendar(year=year)
        assert raised.value.field == "WorkCalendar.year"
        assert raised.value.feature == "calendar"

    @pytest.mark.parametrize(
        "field", ["thirteenth_payment_month", "fourteenth_payment_month"]
    )
    @pytest.mark.parametrize("month", [0, 13])
    def test_invalid_payment_month(self, field: str, month: int) -> None:
        """Both payment months must be calendar months, even without extra pay."""
        with pytest.raises(InvalidInputError) as raised:
            WorkCalendar.from_additional_months(_YEAR, 12, **{field: month})
        assert raised.value.field == field
        assert raised.value.feature == "calendar"

    def test_january_payment_month_is_valid(self) -> None:
        """January is a valid payment month for either extra month."""
        cal = WorkCalendar.from_additional_months(
            _YEAR, 14, thirteenth_payment_month=1, fourteenth_payment_month=1
        )
        assert tuple(s.payment_month for s in cal.extra_months) == (1, 1)

    def test_fractional_fourteenth_name_and_fraction(self) -> None:
        """A half fourteenth retains its name and half-month entitlement."""
        cal = WorkCalendar.from_additional_months(_YEAR, Decimal("13.5"))
        assert cal.extra_months[1].name == "quattordicesima"
        assert cal.extra_months[1].max_fraction == Decimal("0.5")
