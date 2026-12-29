"""The tests of a mutant start from those nearest to its module."""

from __future__ import annotations

import pytest

from scripts.quality.mutation.order import distance, mutated_module

_MODULE = ("ccnl_engine", "termination", "notice", "handlers")


@pytest.mark.parametrize(
    ("mutant", "module"),
    [
        ("ccnl_engine.termination.notice.handlers.x__owed__mutmut_3", _MODULE),
        ("stats", ()),
        ("list_all_tests", ()),
        ("fail", ()),
        ("", ()),
    ],
)
def test_the_module_of_a_mutant(mutant: str, module: tuple[str, ...]) -> None:
    """Only a mutant has a module: the other phases keep the order of pytest."""
    assert mutated_module(mutant) == module


@pytest.mark.parametrize(
    ("test", "missed"),
    [
        ("tests/mutation/ccnl_engine/termination/notice/test_handlers.py", 0),
        ("tests/mutation/ccnl_engine/termination/notice/test_wiring.py", 0),
        ("tests/mutation/ccnl_engine/termination/test_notice.py", 0),
        ("tests/mutation/ccnl_engine/termination/test_tables.py", 1),
        ("tests/mutation/ccnl_engine/leave/notice/test_handlers.py", 2),
        ("tests/mutation/test_banked_tier_premiums.py", 3),
    ],
)
def test_the_folders_a_test_is_away(test: str, missed: int) -> None:
    """The folder of the module is at zero; one of another concept farthest."""
    assert distance(test, _MODULE) == missed
