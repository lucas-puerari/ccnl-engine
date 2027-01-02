"""The rejection of a value the engine cannot derive."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.working_time.hourly.validators import reject_underived


def test_a_missing_rule_without_a_caller_field_blames_no_input() -> None:
    """Only the reason and what else can be stated, not an unstated value."""
    day = date(2026, 3, 10)

    with pytest.raises(MissingRuleError) as raised:
        reject_underived(None, "sickness", day, "the base is unknown", "State it.")

    error = raised.value
    assert (error.detail, error.remediation) == ("the base is unknown", "State it.")
    assert (error.as_of, error.feature) == (day, "sickness")
