"""Which runs a month can hold more than once."""

from __future__ import annotations

from italian_payroll_engine.run.types import PeriodId, RunKind


def test_period_id_accepts_first_calendar_year() -> None:
    """The period identifier accepts year one, the calendar lower bound."""
    assert PeriodId(year=1, month=1).year == 1


def test_only_an_adjustment_repeats_in_a_month() -> None:
    """A second correction is a new run; every other kind closes once."""
    assert {kind for kind in RunKind if kind.repeats_in_month} == {RunKind.ADJUSTMENT}
