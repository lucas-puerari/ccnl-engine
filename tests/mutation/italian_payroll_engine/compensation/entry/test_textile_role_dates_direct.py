"""Direct date-boundary validation of a mandatory role passage."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import RoleTransition


def test_role_passage_end_must_not_precede_start() -> None:
    """The day before is invalid; the cutoff and day after are valid."""
    ccnl = load_ccnl("tessile-smi")
    passage = next(rule for level in ccnl.levels for rule in level.role_transitions)
    values = passage.model_dump()
    start = date(2026, 1, 2)
    for end in (date(2026, 1, 2), date(2026, 1, 3)):
        assert (
            RoleTransition.model_validate(
                values | {"from_day": start, "until_day": end}
            ).until_day
            == end
        )
    with pytest.raises(ValidationError, match="role transition end precedes its start"):
        RoleTransition.model_validate(
            values | {"from_day": start, "until_day": date(2026, 1, 1)}
        )
