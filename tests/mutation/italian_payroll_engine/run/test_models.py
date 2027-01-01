"""Tests for structured payroll run validation errors."""

from __future__ import annotations

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId, RunKind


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
