"""Which runs a month can hold more than once."""

from __future__ import annotations

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.types import (
    PeriodId,
    RunKind,
    check_year_month,
    run_kind,
)


@pytest.mark.parametrize(
    ("case", "field"),
    [
        ("period_month", "PeriodId.month"),
        ("period_year", "PeriodId.year"),
        ("check_month", "request.month"),
        ("check_year", "request.year"),
        ("kind", "request.kind"),
    ],
)
def test_invalid_run_values_report_context(case: str, field: str) -> None:
    """Invalid run values identify their field and feature."""
    with pytest.raises(InvalidInputError) as error:
        if case == "period_month":
            PeriodId(2026, 0)
        elif case == "period_year":
            PeriodId(0, 1)
        elif case == "check_month":
            check_year_month("request", 2026, 0)
        elif case == "check_year":
            check_year_month("request", 0, 1)
        else:
            run_kind("invalid", "request.kind")
    assert error.value.field == field
    assert error.value.feature == "payroll_run"


def test_period_id_accepts_first_calendar_year() -> None:
    """The period identifier accepts year one, the calendar lower bound."""
    assert PeriodId(year=1, month=1).year == 1


def test_only_an_adjustment_repeats_in_a_month() -> None:
    """A second correction is a new run; every other kind closes once."""
    assert {kind for kind in RunKind if kind.repeats_in_month} == {RunKind.ADJUSTMENT}
