"""Unit tests for the recognised seniority fact and its ageing."""

from __future__ import annotations

from datetime import date, datetime

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SenioritySource,
)

_RECORDS = SenioritySource.EMPLOYER_RECORDS


class TestConstruction:
    """The fact holds a non-negative int, a date and a known source."""

    def test_accepts_zero_months(self) -> None:
        """A worker hired on the date has zero months of service."""
        fact = SeniorityFact(0, date(2026, 6, 1), _RECORDS)
        assert fact.months == 0

    @pytest.mark.parametrize("adjustment", [-24, 0, 18])
    def test_signed_step_adjustment_is_kept(self, adjustment: int) -> None:
        """A sanction delays; an approved progression accelerates."""
        fact = SeniorityFact(
            36, date(2026, 3, 1), _RECORDS, step_months_adjustment=adjustment
        )
        assert fact.step_months_adjustment == adjustment

    def test_normalizes_a_source_string(self) -> None:
        """The string value of a source is accepted from untyped callers."""
        fact = SeniorityFact(12, date(2026, 6, 1), "payslip")  # type: ignore[arg-type]
        assert fact.source is SenioritySource.PAYSLIP

    @pytest.mark.parametrize(
        ("name", "value", "expected"),
        [
            ("months", -1, "an int >= 0"),
            ("months", True, "an int >= 0"),
            ("months", 1.5, "an int >= 0"),
            ("step_months_adjustment", True, "an int"),
            ("step_months_adjustment", 1.5, "an int"),
            ("step_months_adjustment", "12", "an int"),
            ("as_of", "2026-06-01", "a date (not a datetime)"),
            ("as_of", datetime(2026, 6, 1, 9, 0), "a date (not a datetime)"),  # noqa: DTZ001
            ("source", "guess", "one of"),
            ("earned", "invalid", "an EarnedIncrements"),
            ("promotion", "invalid", "a SeniorityPromotion"),
            ("birth_date", "invalid", "a date (not a datetime)"),
            ("career_months", -1, "an int >= 0"),
            ("apprenticeship_months", -1, "an int >= 0"),
            ("operaio_months", -1, "an int >= 0"),
        ],
    )
    def test_rejects_invalid_fields(
        self, name: str, value: object, expected: str
    ) -> None:
        """Invalid facts identify the field and the employment feature."""
        fields: dict[str, object] = {
            "months": 0,
            "as_of": date(2026, 6, 1),
            "source": _RECORDS,
        }
        fields[name] = value
        with pytest.raises(InvalidInputError) as error:
            SeniorityFact(**fields)  # type: ignore[arg-type]
        assert error.value.field == f"SeniorityFact.{name}"
        assert error.value.feature == "employment_facts"
        assert f"SeniorityFact.{name} must be {expected}" in str(error.value)

    def test_since_starts_from_zero_months(self) -> None:
        """A recognised start date is zero months on that date."""
        fact = SeniorityFact.since(date(2024, 6, 15), SenioritySource.PAYSLIP)
        assert fact == SeniorityFact(0, date(2024, 6, 15), SenioritySource.PAYSLIP)


class TestMonthsAt:
    """A month is complete on the same day of the following month."""

    @pytest.mark.parametrize(
        ("day", "expected"),
        [
            pytest.param(date(2026, 6, 15), 24, id="anniversary"),
            pytest.param(date(2026, 6, 14), 23, id="day-before-anniversary"),
            pytest.param(date(2026, 6, 1), 23, id="first-of-anniversary-month"),
            pytest.param(date(2026, 7, 1), 24, id="first-of-next-month"),
            pytest.param(date(2024, 6, 15), 0, id="start"),
        ],
    )
    def test_ages_a_start_date(self, day: date, expected: int) -> None:
        """Service from 15 June 2024 completes 24 months on 15 June 2026."""
        fact = SeniorityFact.since(date(2024, 6, 15), _RECORDS)
        assert fact.months_at(day) == expected

    def test_counts_back_to_an_earlier_day(self) -> None:
        """Twelve months on 1 July are eleven on 1 June."""
        fact = SeniorityFact(12, date(2026, 7, 1), _RECORDS)
        assert fact.months_at(date(2026, 6, 1)) == 11

    def test_rejects_a_day_before_the_service(self) -> None:
        """No run can precede the recognised service."""
        fact = SeniorityFact.since(date(2026, 6, 15), _RECORDS)
        with pytest.raises(InvalidInputError, match="starts after 2026-06-01") as error:
            fact.months_at(date(2026, 6, 1))
        assert error.value.field == "Employment.seniority"
        assert error.value.feature == "employment_facts"
        assert (
            error.value.remediation
            == "Compute only runs from the start of the recognised service."
        )


class TestMonthsInMonth:
    """A run counts the months completed by the first day of its month."""

    @pytest.mark.parametrize(
        ("year", "month", "expected"),
        [
            pytest.param(2026, 6, 0, id="service-starts-within-the-month"),
            pytest.param(2026, 7, 0, id="first-month-after-the-start"),
            pytest.param(2026, 8, 1, id="one-month-complete"),
        ],
    )
    def test_counts_from_a_mid_month_start(
        self, year: int, month: int, expected: int
    ) -> None:
        """Service from 15 June: the hire month and July count zero months."""
        fact = SeniorityFact.since(date(2026, 6, 15), _RECORDS)
        assert fact.months_in_month(year, month) == expected

    def test_rejects_a_month_before_the_service(self) -> None:
        """Service from 1 July cannot be counted by a June run."""
        fact = SeniorityFact.since(date(2026, 7, 1), _RECORDS)
        with pytest.raises(InvalidInputError, match="starts after 2026-06-30") as error:
            fact.months_in_month(2026, 6)
        assert error.value.field == "Employment.seniority"
        assert error.value.feature == "employment_facts"
        assert (
            error.value.remediation
            == "Compute only runs from the start of the recognised service."
        )


class TestCareerMonths:
    """The career a CCNL counts apart from the service (Farmacie Tabella C)."""

    def test_ages_the_career_with_the_runs(self) -> None:
        """100 career months on 15 March 2026 count 102 in June."""
        fact = SeniorityFact(
            months=40,
            as_of=date(2026, 3, 15),
            source=SenioritySource.EMPLOYER_RECORDS,
            career_months=100,
        )
        assert fact.career_months_in_month(2026, 6) == 102

    def test_career_is_counted_on_the_first_not_second_day(self) -> None:
        """A completion on 2 June does not count on 1 June."""
        fact = SeniorityFact(12, date(2026, 3, 2), _RECORDS, career_months=20)
        assert fact.career_months_in_month(2026, 6) == 22

    def test_an_unstated_career_reads_none(self) -> None:
        """Without the career the gate falls back to the service months."""
        fact = SeniorityFact.since(date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS)
        assert fact.career_months_in_month(2026, 6) is None
        assert fact.career_months_at(date(2026, 6, 30)) is None

    def test_ages_the_career_to_a_day(self) -> None:
        """100 career months on 15 March 2026: 102 on 15 May, 101 on 14 May.

        Before the stated day the career shrinks the same way, never below
        zero: 3 career months on 15 March count 0 on 14 December 2025.
        """
        fact = SeniorityFact(
            months=40,
            as_of=date(2026, 3, 15),
            source=SenioritySource.EMPLOYER_RECORDS,
            career_months=100,
        )
        assert fact.career_months_at(date(2026, 5, 15)) == 102
        assert fact.career_months_at(date(2026, 5, 14)) == 101
        short = SeniorityFact(
            months=40,
            as_of=date(2026, 3, 15),
            source=SenioritySource.EMPLOYER_RECORDS,
            career_months=3,
        )
        assert short.career_months_at(date(2025, 12, 14)) == 0
        assert short.career_months_at(date(2025, 12, 15)) == 0
        assert short.career_months_at(date(2026, 1, 15)) == 1
