"""The dates a limitation scope runs between."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.limitation.scope.models import LimitationScope

_FROM = date(2026, 1, 1)


@pytest.mark.parametrize("until", [_FROM, date(2025, 12, 31)])
def test_a_scope_ends_after_it_starts(until: date) -> None:
    """The end is the first date no longer concerned."""
    with pytest.raises(ValidationError, match="must follow effective_from"):
        LimitationScope(effective_from=_FROM, effective_until=until)


def test_a_scope_of_one_day_holds() -> None:
    """The day after the start."""
    scope = LimitationScope(effective_from=_FROM, effective_until=date(2026, 1, 2))

    assert scope.effective_until == date(2026, 1, 2)
