"""The notice of an hour priced without the week of the worker."""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_FISM = "scuole-materne-fism"
_ANINSEI = "scuole-private-laiche-aninsei"


@pytest.mark.parametrize("ccnl_id", [_FISM, _ANINSEI])
def test_the_weeks_name_levels_of_the_ccnl(ccnl_id: str) -> None:
    """A level code misspelt would never raise the notice."""
    ccnl = load_ccnl(ccnl_id)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    weeks = ccnl.work_rules.time_supplements.week_divisors

    named = {code for week in weeks for code in week.usual_levels}
    assert named
    assert named <= {level.code for level in ccnl.levels}
