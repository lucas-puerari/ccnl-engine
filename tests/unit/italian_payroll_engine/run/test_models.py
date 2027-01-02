"""Unit tests for PayrollRun domain type."""

from __future__ import annotations

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import (
    PayrollRun,
    PayrollRunId,
    RunKind,
    run_identifier,
)


class TestPayrollRun:
    """PayrollRun stores run identity, kind, month, and year."""

    def test_regular_factory(self) -> None:
        """regular() produces a deterministic run_id and run_kind='regular'."""
        run = PayrollRun.regular(2026, 3)
        assert run.run_id == "2026-03-regular"
        assert run.run_kind == "regular"
        assert run.month == 3
        assert run.year == 2026

    def test_thirteenth_factory(self) -> None:
        """thirteenth() produces run_kind='thirteenth' paid in the given month."""
        run = PayrollRun.thirteenth(2026, 12)
        assert run.run_id == "2026-12-thirteenth"
        assert run.run_kind == "thirteenth"
        assert run.month == 12

    def test_fourteenth_factory(self) -> None:
        """fourteenth() produces run_kind='fourteenth' paid in the given month."""
        run = PayrollRun.fourteenth(2026, 6)
        assert run.run_id == "2026-06-fourteenth"
        assert run.run_kind == "fourteenth"
        assert run.month == 6

    def test_run_id_computed_not_settable(self) -> None:
        """run_id is computed from year/month/run_kind; not a constructor arg."""
        run = PayrollRun(run_kind=RunKind.REGULAR, month=1, year=2026)
        assert run.run_id == "2026-01-regular"

    def test_string_run_kind_is_normalized_to_enum(self) -> None:
        """Passing a plain string run_kind is normalized to a RunKind member."""
        run = PayrollRun(run_kind="thirteenth", month=12, year=2026)  # type: ignore[arg-type]
        assert run.run_kind is RunKind.THIRTEENTH

    def test_invalid_run_kind_raises(self) -> None:
        """An unrecognised run_kind string raises ValueError at construction."""
        with pytest.raises(InvalidInputError, match="run_kind") as caught:
            PayrollRun(run_kind="monthly", month=1, year=2026)  # type: ignore[arg-type]
        assert caught.value.field == "PayrollRun.run_kind"

    def test_frozen(self) -> None:
        """PayrollRun is immutable: attribute assignment raises AttributeError."""
        run = PayrollRun.regular(2026, 1)
        with pytest.raises(AttributeError):
            run.month = 2  # type: ignore[misc]

    def test_month_zero_raises(self) -> None:
        """month=0 raises ValueError."""
        with pytest.raises(InvalidInputError, match="month") as caught:
            PayrollRun(run_kind=RunKind.REGULAR, month=0, year=2026)
        assert caught.value.field == "PayrollRun.month"

    def test_month_thirteen_raises(self) -> None:
        """month=13 raises ValueError."""
        with pytest.raises(InvalidInputError, match="month"):
            PayrollRun(run_kind=RunKind.REGULAR, month=13, year=2026)

    def test_year_too_old_raises(self) -> None:
        """Year < 1970 raises ValueError."""
        with pytest.raises(InvalidInputError, match="year"):
            PayrollRun(run_kind=RunKind.REGULAR, month=1, year=1969)

    def test_equality(self) -> None:
        """Two PayrollRun instances with the same fields are equal."""
        a = PayrollRun.regular(2026, 1)
        b = PayrollRun.regular(2026, 1)
        assert a == b

    def test_inequality_different_kind(self) -> None:
        """PayrollRun instances with different run_kind are not equal."""
        a = PayrollRun.regular(2026, 12)
        b = PayrollRun.thirteenth(2026, 12)
        assert a != b


class TestPayrollRunId:
    """Typed run identifier: parse, format and order."""

    def test_round_trips_the_run_id_text(self) -> None:
        """str() of the identifier is the run_id of the run."""
        run = PayrollRun.fourteenth(2026, 6)

        assert run.identifier == PayrollRunId(2026, 6, RunKind.FOURTEENTH)
        assert str(run.identifier) == run.run_id
        assert PayrollRunId.parse(run.run_id) == run.identifier

    @pytest.mark.parametrize(
        ("text", "match"),
        [
            (None, "must be a run id such as"),
            ("2026_01", "must be a run id such as"),
            ("2026-13-regular", "month must be an int >= 1 and <= 12"),
            ("1969-01-regular", "year must be an int >= 1970"),
            ("2026-01-bonus", "kind must be one of"),
            ("2026-12-adjustment-1", "must be a run id such as"),
            ("2026-12-adjustment-02", "must be a run id such as"),
            ("2026-12-regular-2", "sequence must be 1"),
        ],
    )
    def test_parse_rejects_a_malformed_id(self, text: str | None, match: str) -> None:
        """Only the engine's run id text is accepted."""
        with pytest.raises(InvalidInputError, match=match) as caught:
            PayrollRunId.parse(text)  # type: ignore[arg-type]
        if text == "2026-01-bonus":
            assert caught.value.field == "PayrollRunId.kind"

    @pytest.mark.parametrize(
        ("month", "kind", "field"),
        [(1, "bonus", "PayrollRunId.kind"), (0, "regular", "PayrollRunId.month")],
    )
    def test_invalid_identifier_reports_field(
        self, month: int, kind: str, field: str
    ) -> None:
        """Invalid identifier values identify their field."""
        with pytest.raises(InvalidInputError) as caught:
            PayrollRunId(2026, month, kind)  # type: ignore[arg-type]
        assert caught.value.field == field

    def test_string_kind_is_normalized_to_enum(self) -> None:
        """A string kind is stored as a RunKind member."""
        identifier = PayrollRunId(2026, 12, "thirteenth")  # type: ignore[arg-type]

        assert identifier.kind is RunKind.THIRTEENTH

    def test_orders_regular_before_extra_months_and_termination(self) -> None:
        """Payment order inside a month."""
        keys = [
            PayrollRunId(2026, 12, kind).order_key
            for kind in (RunKind.REGULAR, RunKind.THIRTEENTH, RunKind.TERMINATION)
        ]

        assert keys == sorted(keys)
        assert PayrollRunId(2026, 11, RunKind.TERMINATION).order_key < keys[0]

    def test_bare_period_closes_its_regular_run(self) -> None:
        """Without a run, a period closes the regular run of its month."""
        assert run_identifier(None, 2026, 3) == PayrollRunId.parse("2026-03-regular")
        run = PayrollRun.thirteenth(2026, 12)
        assert run_identifier(run, 2026, 12) == run.identifier


class TestAdjustmentSequence:
    """A month holds several adjustment runs, each with its sequence number."""

    def test_second_adjustment_carries_its_sequence(self) -> None:
        """The first adjustment keeps the plain id; the second is suffixed."""
        first = PayrollRun.adjustment(2026, 12)
        second = PayrollRun.adjustment(2026, 12, sequence=2)

        assert first.run_id == "2026-12-adjustment"
        assert second.run_id == "2026-12-adjustment-2"
        assert PayrollRun.of(PayrollRunId.parse(second.run_id)) == second

    def test_sequences_pay_and_order_apart(self) -> None:
        """Two adjustments of a month are two payments, in sequence order."""
        first = PayrollRun.adjustment(2026, 12).identifier
        second = PayrollRun.adjustment(2026, 12, sequence=2).identifier

        assert first.payment_key != second.payment_key
        assert first.order_key < second.order_key

    @pytest.mark.parametrize(
        ("kind", "sequence", "match"),
        [
            (RunKind.REGULAR, 2, "a regular run closes once per month"),
            (RunKind.ADJUSTMENT, 0, "sequence must be an int >= 1"),
        ],
    )
    def test_rejects_an_invalid_sequence(
        self, kind: RunKind, sequence: int, match: str
    ) -> None:
        """Only an adjustment repeats in a month, and numbers start at 1."""
        with pytest.raises(InvalidInputError, match=match) as caught:
            PayrollRun(run_kind=kind, month=12, year=2026, sequence=sequence)
        assert caught.value.feature == "payroll_run"
        assert caught.value.field == "PayrollRun.sequence"


@pytest.mark.parametrize("year", [1969, 9999, 10_000])
def test_a_year_outside_1970_9998_is_invalid_input(year: int) -> None:
    """A run of year 10000 used to escape as a ValueError of ``date``."""
    with pytest.raises(InvalidInputError):
        PayrollRun.regular(year, 12)


def test_regular_run_rejects_second_sequence() -> None:
    """A regular run closes once per month and identifies the invalid field."""
    with pytest.raises(InvalidInputError) as caught:
        PayrollRunId(2026, 1, RunKind.REGULAR, 2)

    error = caught.value
    assert error.field == "PayrollRunId.sequence"
    assert error.feature == "payroll_run"
    assert str(error) == (
        "PayrollRunId.sequence must be 1: a regular run closes once per month; got 2"
    )


def test_malformed_run_id_reports_input_and_expected_format() -> None:
    """A malformed identifier reports its field, feature, format and value."""
    with pytest.raises(InvalidInputError) as caught:
        PayrollRunId.parse("bad-id")

    error = caught.value
    assert error.field == "PayrollRunId"
    assert error.feature == "payroll_run"
    assert str(error) == (
        "PayrollRunId must be a run id such as '2026-01-regular'; got 'bad-id'"
    )
