"""What the error of an unknown CCNL suggests."""

from __future__ import annotations

from italian_payroll_engine.errors import UnknownCcnlError


def test_at_most_three_suggestions_are_shown() -> None:
    """The first three, in the order given."""
    error = UnknownCcnlError("x", ("a", "b", "c", "d"))

    assert str(error) == "Unknown CCNL: 'x' Did you mean: 'a', 'b', 'c'?"
