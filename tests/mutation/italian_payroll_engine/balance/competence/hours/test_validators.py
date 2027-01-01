"""The entry absence hours of a state are pairs of a day and its hours."""

from __future__ import annotations

from functools import partial

from italian_payroll_engine.balance.competence.hours.validators import checked_hours
from tests.mutation.italian_payroll_engine.refusals import assert_refused


def test_a_value_that_is_not_a_pair_is_refused_with_its_place() -> None:
    """The error names the entry."""
    assert_refused(
        partial(checked_hours, (("2026-03-02",),), "State.hours"),
        "State.hours[0] must be a (day, positive hours) pair; got ('2026-03-02',)",
        "State.hours[0]",
        "accrual_state",
    )
