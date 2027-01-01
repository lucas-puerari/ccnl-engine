"""Unit tests for CalendarOverride validation against the standard calendar."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from tests.unit.italian_payroll_engine.refusals import assert_refused

_YEAR = 2026
_PAYMENT_MONTH = CalendarOverrideReason.PAYMENT_MONTH
_MORE_FAVOURABLE = CalendarOverrideReason.MORE_FAVOURABLE_TREATMENT


def _override(
    calendar: WorkCalendar, reason: CalendarOverrideReason
) -> CalendarOverride:
    return CalendarOverride(calendar=calendar, reason=reason, note="test")


def _months(value: str, **payment_months: int) -> WorkCalendar:
    return WorkCalendar.from_additional_months(_YEAR, Decimal(value), **payment_months)


class TestConstruction:
    """The override carries a calendar, a known reason and a note."""

    def test_reason_values_are_stable(self) -> None:
        """Reasons serialize to their snake_case value."""
        assert _PAYMENT_MONTH == "payment_month"
        assert _MORE_FAVOURABLE == "more_favourable_treatment"

    def test_calendar_must_be_a_work_calendar(self) -> None:
        """A non-calendar value is rejected."""
        with pytest.raises(InvalidInputError, match="WorkCalendar") as raised:
            CalendarOverride(
                calendar=14,  # type: ignore[arg-type]
                reason=_PAYMENT_MONTH,
                note="test",
            )
        assert raised.value.field == "CalendarOverride.calendar"
        assert raised.value.feature == "calendar_override"

    def test_reason_value_is_normalized(self) -> None:
        """The string value of a reason is accepted as the reason."""
        override = CalendarOverride(
            calendar=_months("13"),
            reason="payment_month",  # type: ignore[arg-type]
            note="test",
        )
        assert override.reason is CalendarOverrideReason.PAYMENT_MONTH

    def test_reason_must_name_an_override_reason(self) -> None:
        """A string that names no reason is rejected with its field."""
        with pytest.raises(InvalidInputError, match="one of") as raised:
            CalendarOverride(
                calendar=_months("13"),
                reason="bonus",  # type: ignore[arg-type]
                note="test",
            )
        assert raised.value.field == "CalendarOverride.reason"
        assert raised.value.feature == "calendar_override"

    @pytest.mark.parametrize("note", ["", "   ", None])
    def test_note_must_not_be_blank(self, note: str | None) -> None:
        """The justification is mandatory."""
        with pytest.raises(InvalidInputError, match="note") as raised:
            CalendarOverride(
                calendar=_months("13"),
                reason=_PAYMENT_MONTH,
                note=note,  # type: ignore[arg-type]
            )
        assert raised.value.field == "CalendarOverride.note"
        assert raised.value.feature == "calendar_override"


class TestResolve:
    """resolve() accepts only overrides that keep the CCNL entitlement."""

    def test_year_mismatch_is_rejected(self) -> None:
        """The override must be for the payroll year."""
        override = _override(
            WorkCalendar.from_additional_months(2025, 13), _PAYMENT_MONTH
        )
        with pytest.raises(InvalidInputError, match="year 2025"):
            override.resolve(_months("13"))

    def test_payment_month_moves_the_quattordicesima(self) -> None:
        """Same entitlement paid in July is returned as the effective calendar."""
        july = _months("14", fourteenth_payment_month=7)
        assert _override(july, _PAYMENT_MONTH).resolve(_months("14")) is july

    @pytest.mark.parametrize(
        ("kind", "payment_month", "window_start"),
        [
            (ExtraMonthKind.FOURTEENTH, 7, 7),
            (ExtraMonthKind.FOURTEENTH, 6, 1),
            (ExtraMonthKind.THIRTEENTH, 11, 1),
        ],
    )
    def test_window_not_ending_at_payment_is_rejected(
        self, kind: ExtraMonthKind, payment_month: int, window_start: int
    ) -> None:
        """A window that does not end in the payment month pays less."""
        moved = ExtraMonthSchedule(
            kind,
            kind.value,
            payment_month=payment_month,
            accrual_window_start_month=window_start,
        )
        others = tuple(s for s in _months("14").extra_months if s.kind is not kind)
        calendar = WorkCalendar(year=_YEAR, extra_months=(*others, moved))
        override = _override(calendar, _PAYMENT_MONTH)
        with pytest.raises(InvalidInputError, match="must accrue over the 12 months"):
            override.resolve(_months("14"))

    @pytest.mark.parametrize("reason", list(CalendarOverrideReason))
    def test_dropping_an_extra_month_is_rejected(
        self, reason: CalendarOverrideReason
    ) -> None:
        """No reason may remove the quattordicesima the CCNL grants."""
        override = _override(_months("13"), reason)
        with pytest.raises(
            InvalidInputError, match="drops or lowers the fourteenth"
        ) as raised:
            override.resolve(_months("14"))
        assert raised.value.feature == "calendar_override"

    @pytest.mark.parametrize("reason", list(CalendarOverrideReason))
    def test_lowering_a_fraction_is_rejected(
        self, reason: CalendarOverrideReason
    ) -> None:
        """Half a quattordicesima is less than the full one the CCNL grants."""
        override = _override(_months("13.5"), reason)
        with pytest.raises(InvalidInputError, match="fraction 1"):
            override.resolve(_months("14"))

    def test_payment_month_cannot_add_an_extra_month(self) -> None:
        """Granting more needs the more-favourable reason."""
        override = _override(_months("14"), _PAYMENT_MONTH)
        with pytest.raises(InvalidInputError, match="more_favourable_treatment"):
            override.resolve(_months("13"))

    def test_more_favourable_adds_an_extra_month(self) -> None:
        """A company agreement may grant a quattordicesima."""
        fourteen = _months("14")
        assert _override(fourteen, _MORE_FAVOURABLE).resolve(_months("13")) is fourteen

    def test_more_favourable_raises_a_fraction(self) -> None:
        """A full quattordicesima is more than the half the CCNL grants."""
        fourteen = _months("14")
        assert (
            _override(fourteen, _MORE_FAVOURABLE).resolve(_months("13.5")) is fourteen
        )

    def test_more_favourable_must_grant_more(self) -> None:
        """An override equal to the CCNL entitlement is not more favourable."""
        override = _override(_months("13"), _MORE_FAVOURABLE)
        with pytest.raises(InvalidInputError, match="payment_month"):
            override.resolve(_months("13"))


_BETTER = CalendarOverrideReason.MORE_FAVOURABLE_TREATMENT
_ONE_EXTRA = WorkCalendar.from_additional_months(2026, 13)
_TWO_EXTRAS = WorkCalendar.from_additional_months(2026, 14, fourteenth_payment_month=7)


def _resolve(
    calendar: WorkCalendar, reason: CalendarOverrideReason, standard: WorkCalendar
) -> WorkCalendar:
    return CalendarOverride(calendar, reason, "agreement").resolve(standard)


@pytest.mark.parametrize(
    ("calendar", "reason", "standard"),
    [
        (_TWO_EXTRAS, _PAYMENT_MONTH, _TWO_EXTRAS),
        (_TWO_EXTRAS, _BETTER, _ONE_EXTRA),
    ],
)
def test_an_override_that_keeps_its_reason_is_the_calendar_of_the_year(
    calendar: WorkCalendar, reason: CalendarOverrideReason, standard: WorkCalendar
) -> None:
    """A moved payment keeps the months; better treatment adds to them."""
    assert _resolve(calendar, reason, standard) == calendar


@pytest.mark.parametrize(
    ("calendar", "reason", "standard", "message"),
    [
        (
            _TWO_EXTRAS,
            _PAYMENT_MONTH,
            _ONE_EXTRA,
            (
                "a payment_month override must keep the CCNL extra months and "
                "fractions unchanged; use more_favourable_treatment to grant more"
            ),
        ),
        (
            _TWO_EXTRAS,
            _BETTER,
            _TWO_EXTRAS,
            (
                "a more_favourable_treatment override must add an extra month or "
                "raise a fraction; use payment_month to only move payments"
            ),
        ),
    ],
)
def test_an_override_against_its_reason_is_refused(
    calendar: WorkCalendar,
    reason: CalendarOverrideReason,
    standard: WorkCalendar,
    message: str,
) -> None:
    """The message says which reason allows what."""
    assert_refused(
        partial(_resolve, calendar, reason, standard),
        message,
        None,
        "calendar_override",
    )


@pytest.mark.parametrize(
    ("paid_in", "window_start"), [(12, 2), (7, 7), (6, 1)], ids=str
)
def test_a_window_that_does_not_end_at_the_payment_is_refused(
    paid_in: int, window_start: int
) -> None:
    """The twelve months start the month after the payment month."""
    thirteenth = replace(
        _ONE_EXTRA.extra_months[0],
        payment_month=paid_in,
        accrual_window_start_month=window_start,
        max_fraction=Decimal(1),
    )
    calendar = replace(_ONE_EXTRA, extra_months=(thirteenth,))
    start = {12: 1, 7: 8, 6: 7}[paid_in]

    assert_refused(
        partial(_resolve, calendar, _PAYMENT_MONTH, _ONE_EXTRA),
        f"the thirteenth extra month paid in month {paid_in} must accrue over the "
        f"12 months ending in its payment month "
        f"(accrual_window_start_month={start}); got {window_start}, which pays "
        f"less than its fraction",
        None,
        "calendar_override",
    )


def test_an_override_of_another_year_is_refused() -> None:
    """The message gives both years."""
    standard = WorkCalendar.from_additional_months(2027, 13)

    assert_refused(
        partial(_resolve, _ONE_EXTRA, _PAYMENT_MONTH, standard),
        "calendar override year 2026 does not match the payroll year 2027",
        None,
        "calendar_override",
    )
