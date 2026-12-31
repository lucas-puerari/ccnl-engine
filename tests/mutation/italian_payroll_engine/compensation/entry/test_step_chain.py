"""Chains of entry steps: each step counts months on the level reached."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.step.rules import (
    chain_entry,
    hired_within_wait,
    step_started_on,
)
from italian_payroll_engine.compensation.entry.transition.rules import (
    transitioned_level,
)
from italian_payroll_engine.inputs import Permanent

_RIDERS = "logistica-trasporto-confetra-viaggiante"


@pytest.mark.parametrize(
    ("as_of", "expected"),
    [
        (date(2026, 6, 1), "L110"),
        (date(2026, 7, 1), "L116"),
        (date(2027, 3, 1), "L116"),
        (date(2027, 4, 1), "L119"),
    ],
)
def test_the_chain_walks_each_step(as_of: date, expected: str) -> None:
    """L110 from 1 January 2026: 116 after 6 months, 119 after 9 more."""
    ccnl = load_ccnl(_RIDERS)
    level = transitioned_level(
        ccnl, ccnl.level_by_code("L110"), Permanent(), as_of, date(2026, 1, 1)
    )
    assert level.code == expected


def test_a_step_starts_when_the_previous_one_is_reached() -> None:
    """The 116 reached from 110 started six months after the hire."""
    ccnl = load_ccnl(_RIDERS)
    stated, reached = ccnl.level_by_code("L110"), ccnl.level_by_code("L116")
    assert step_started_on(ccnl, stated, reached, date(2026, 1, 1)) == date(2026, 7, 1)
    # The end of a longer month falls on the last day of a shorter one.
    assert step_started_on(ccnl, stated, reached, date(2025, 8, 31)) == date(
        2026, 2, 28
    )


def test_other_levels_keep_the_stated_start() -> None:
    """The stated level, the end of the chain and an unknown start are kept."""
    ccnl = load_ccnl(_RIDERS)
    l110, l116 = ccnl.level_by_code("L110"), ccnl.level_by_code("L119")
    start = date(2026, 1, 1)
    assert step_started_on(ccnl, l110, l110, start) == start
    assert step_started_on(ccnl, l110, l116, start) == start
    assert step_started_on(ccnl, l110, ccnl.level_by_code("L116"), None) is None


def test_a_level_off_the_chain_keeps_the_stated_start() -> None:
    """A 116 stated by the caller is not reached from the 110 of another letter."""
    ccnl = load_ccnl(_RIDERS)
    stated, effective = ccnl.level_by_code("I110"), ccnl.level_by_code("L116")
    start = date(2026, 1, 1)
    assert step_started_on(ccnl, stated, effective, start) == start


def test_only_the_first_step_is_a_chain_entry() -> None:
    """110 opens the chain; 116 is reached from it; 119 steps no further."""
    ccnl = load_ccnl(_RIDERS)
    assert chain_entry(ccnl, ccnl.level_by_code("L110"))
    assert chain_entry(ccnl, ccnl.level_by_code("I110"))
    assert not chain_entry(ccnl, ccnl.level_by_code("L116"))
    assert not chain_entry(ccnl, ccnl.level_by_code("L119"))
    assert not chain_entry(ccnl, ccnl.level_by_code("C3"))


def test_a_recent_hire_cannot_have_reached_the_step() -> None:
    """L116 waits 9 months: 8 months after the hire it cannot have stepped."""
    ccnl = load_ccnl(_RIDERS)
    l116 = ccnl.level_by_code("L116")
    hired = date(2026, 7, 1)
    assert hired_within_wait(l116, hired, date(2027, 3, 1))
    assert not hired_within_wait(l116, hired, date(2027, 4, 1))
    # A level without a step is never waiting for one.
    assert not hired_within_wait(ccnl.level_by_code("L119"), hired, date(2026, 8, 1))
