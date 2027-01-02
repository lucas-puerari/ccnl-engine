"""Validate period hours and rotating weekly rest inputs."""

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import AnnualAttendance
from italian_payroll_engine.period.facts.inputs import PeriodFacts, _hours

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent


@pytest.mark.parametrize(
    ("name", "value", "field", "words"),
    [
        ("hours", "bad", "hours", "hours must be a Decimal of at least 0; got 'bad'"),
        ("foreign_service", None, "PeriodFacts.foreign_service", "must be"),
        *[
            (name, 1, f"PeriodFacts.{name}", "must be")
            for name in (
                "contributable_hours",
                "ordinary_hours_worked",
                "paid_holiday_days",
                "commission",
                "home_work",
                "family_composition",
                "foreign_service",
                "regione",
                "comune_belfiore",
                "hourly_pay_elements",
                "thirteenth_reduced_ratei",
                "annual_attendance",
            )
        ],
        *[
            (name, Decimal("-0.01"), f"PeriodFacts.{name}", "must be")
            for name in (
                "agreed_diaria_average",
                "prior_year_work_allowances",
                "hourly_pay_elements",
                "thirteenth_reduced_ratei",
            )
        ],
        (
            "thirteenth_reduced_ratei",
            Decimal("12.01"),
            "PeriodFacts.thirteenth_reduced_ratei",
            "must be",
        ),
        *[
            (
                "ferie_shift_share",
                value,
                "PeriodFacts.ferie_shift_share",
                "must be a finite Decimal >= 0 and <= 1",
            )
            for value in (Decimal("-0.01"), Decimal("1.01"))
        ],
        ("ferie_shift_share", 1, "PeriodFacts.ferie_shift_share", "must be"),
        *[
            (name, value, f"PeriodFacts.{name}", "must be")
            for name, value in (
                ("meal_voucher_count", 32),
                ("thirteenth_shift_months", 13),
                ("fourteenth_shift_months", 13),
                ("meal_benefit_days", -1),
            )
        ],
        ("earlier_ordinary_hours", 42, "PeriodFacts.earlier_ordinary_hours", "must be"),
        ("annual_attendance", 258, "PeriodFacts.annual_attendance", "must be"),
        ("agile_work_days", 42, "PeriodFacts.agile_work_days", "must be"),
        (
            "agile_work_days",
            (date(2026, 1, 5), "bad"),
            "PeriodFacts.agile_work_days[1]",
            "must be",
        ),
        ("events", 42, "PeriodFacts.events", "must be"),
        ("events", (1,), "PeriodFacts.events[0]", "a WorkEvent"),
        (
            "holidays_as_permit",
            ("11-04", "11-04"),
            "PeriodFacts.holidays_as_permit",
            "each holiday once",
        ),
        (
            "weekly_rest_days",
            42,
            "PeriodFacts.weekly_rest_days",
            "PeriodFacts.weekly_rest_days must be a collection of dates; got 42",
        ),
        ("weekly_rest_days", ["bad"], "PeriodFacts.weekly_rest_days", "must be a date"),
        (
            "earlier_ordinary_hours",
            (Decimal(0), 4.5),
            "PeriodFacts.earlier_ordinary_hours[1]",
            "must be a Decimal of at least 0; got 4.5",
        ),
        (
            "earlier_ordinary_hours",
            (Decimal("-0.01"),),
            "PeriodFacts.earlier_ordinary_hours[0]",
            "must be a finite Decimal >= 0",
        ),
    ],
)
def test_invalid_facts_report_the_offending_field_and_value(
    name: str, value: object, field: str, words: str
) -> None:
    """Report the offending element's index for the historical hours."""
    if name == "hours":
        with pytest.raises(InvalidInputError) as caught:
            _hours(value, name)
    else:
        with pytest.raises(InvalidInputError) as caught:
            PeriodFacts(**{name: value})  # type: ignore[arg-type]
    assert caught.value.field == field
    assert caught.value.feature == "period_facts"
    if name == "holidays_as_permit":
        assert "('11-04', '11-04')" in str(caught.value)
    if name == "hours" or (name == "weekly_rest_days" and value == 42):
        assert str(caught.value) == words
    else:
        assert words in str(caught.value)


@pytest.mark.parametrize(
    "name", ["agreed_diaria_average", "hourly_pay_elements", "thirteenth_reduced_ratei"]
)
def test_decimal_facts_accept_zero(name: str) -> None:
    """Zero is an explicit known value, not missing data."""
    facts = PeriodFacts(**{name: Decimal(0)})  # type: ignore[arg-type]
    assert getattr(facts, name) == Decimal(0)


@pytest.mark.parametrize("share", [Decimal(0), Decimal(1)])
def test_the_share_of_the_ferie_goes_from_none_to_all(share: Decimal) -> None:
    """A year never on shifts and one always on them."""
    assert PeriodFacts(ferie_shift_share=share).ferie_shift_share == share


@pytest.mark.parametrize(
    "name", ["meal_voucher_count", "thirteenth_shift_months", "fourteenth_shift_months"]
)
def test_counts_accept_zero(name: str) -> None:
    """Zero counts explicitly state that none qualified."""
    facts = PeriodFacts(**{name: 0})  # type: ignore[arg-type]
    assert getattr(facts, name) == 0


def test_events_normalize_an_empty_list() -> None:
    """A supplied event list is stored as a tuple."""
    facts = PeriodFacts(events=cast("tuple[WorkEvent, ...]", []))
    assert facts.events == ()
    assert isinstance(facts.events, tuple)


@pytest.mark.parametrize(
    ("name", "value", "field", "feature"),
    [
        (
            "cash_duty_days",
            ((Decimal(2), Decimal(1)),),
            "PeriodFacts.cash_duty_days",
            "presence_allowances",
        ),
        (
            "qualifying_presence_days",
            {"HOME_CARE_UPPER_DAY": Decimal(-1)},
            "PeriodFacts.qualifying_presence_days.HOME_CARE_UPPER_DAY",
            "presence_allowances",
        ),
        (
            "qualifying_presence_days",
            {"ward": Decimal("31.01")},
            "PeriodFacts.qualifying_presence_days.ward",
            "presence_allowances",
        ),
        ("regione", "invalid", "PeriodFacts.regione", "addizionale_regionale"),
        (
            "comune_belfiore",
            "invalid",
            "PeriodFacts.comune_belfiore",
            "addizionale_comunale",
        ),
    ],
)
def test_invalid_special_facts(
    name: str, value: object, field: str, feature: str
) -> None:
    """Special validators reject invalid durations and jurisdiction codes."""
    with pytest.raises(InvalidInputError) as caught:
        PeriodFacts(**{name: value})  # type: ignore[arg-type]
    assert caught.value.field == field
    assert caught.value.feature == feature


def test_annual_attendance_is_kept() -> None:
    """The certified counts of the award year reach the run unchanged."""
    counts = AnnualAttendance(worked_days=256, protected_days=2)
    assert PeriodFacts(annual_attendance=counts).annual_attendance is counts


def test_agile_work_days_become_a_tuple() -> None:
    """The dates keep their order."""
    days = [date(2026, 1, 7), date(2026, 1, 5)]
    facts = PeriodFacts(agile_work_days=cast("tuple[date, ...]", days))
    assert facts.agile_work_days == (date(2026, 1, 7), date(2026, 1, 5))
    assert isinstance(facts.agile_work_days, tuple)


def test_weekly_rest_days_normalizes_dates() -> None:
    """A supplied collection becomes an immutable set of dates."""
    day = date(2026, 1, 4)
    facts = PeriodFacts(weekly_rest_days=cast("frozenset[date]", [day, day]))
    assert facts.weekly_rest_days == frozenset({day})
    assert isinstance(facts.weekly_rest_days, frozenset)


def test_previous_hours_preserve_month_order_and_accept_zero() -> None:
    """A month without work can still occur between months with fractional hours."""
    hours = [Decimal("152.5"), Decimal(0), Decimal("120.75")]
    facts = PeriodFacts(earlier_ordinary_hours=cast("tuple[Decimal, ...]", hours))
    assert facts.earlier_ordinary_hours == (
        Decimal("152.5"),
        Decimal(0),
        Decimal("120.75"),
    )
