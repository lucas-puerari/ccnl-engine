"""The groups of test files the parallel jobs run."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import pytest

from scripts.quality.test_shard.groups import ROOT, SLOW, main, shard, suite_files

if TYPE_CHECKING:
    from pathlib import Path


def test_every_test_file_is_in_exactly_one_group() -> None:
    """The groups together are the whole suite, with no file run twice."""
    sizes = suite_files(("tests",))
    groups = [shard(sizes, index, 3) for index in (1, 2, 3)]

    assert "tests/integration/scripts/quality/test_shard/test_groups.py" in sizes
    assert sorted(file for group in groups for file in group) == sorted(sizes)


def test_a_slow_file_weighs_more_than_its_size() -> None:
    """Every slow file exists, and starts in a part of its own."""
    sizes = suite_files(("tests",))
    parts = [set(shard(sizes, index, 48)) for index in range(1, 49)]

    assert all(sizes[file] > (ROOT / file).stat().st_size for file in SLOW)
    assert max(len(part & set(SLOW)) for part in parts) == 1


def test_the_groups_weigh_about_the_same() -> None:
    """No group is more than a tenth heavier than another."""
    sizes = suite_files(("tests",))
    loads = [sum(sizes[f] for f in shard(sizes, i, 3)) for i in (1, 2, 3)]

    assert max(loads) < min(loads) * 1.1


def test_both_names_pytest_collects_are_found(tmp_path: Path) -> None:
    """A file named either way is a test; a helper is not."""
    for name in ("test_a.py", "b_test.py", "helper.py"):
        (tmp_path / name).write_text("x", encoding="utf-8")

    assert list(suite_files((".",), tmp_path)) == ["b_test.py", "test_a.py"]


@pytest.mark.parametrize(("index", "count"), [(0, 3), (4, 3), (3, 3)])
def test_a_group_with_no_file_is_refused(index: int, count: int) -> None:
    """Pytest without a file runs everything, so an empty group is an error."""
    with pytest.raises(ValueError, match=r"does not exist|has no test file"):
        shard({"a": 1, "b": 1}, index, count)


def test_the_command_prints_one_file_a_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The output is the argument file pytest reads."""
    path = "tests/integration/scripts/quality"
    monkeypatch.setattr(sys, "argv", ["groups", "--shard", "1/1", path])

    main()

    assert capsys.readouterr().out.splitlines() == list(suite_files((path,)))
