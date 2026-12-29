"""The parts of a group run apart, and one that fails fails the group."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from scripts.quality.test_shard import run

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    import pytest


def test_every_file_is_in_one_part_and_a_failure_is_kept(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ten files on two processors are eight parts; only the failed one is told."""
    sizes = {f"test_{n}.py": n + 1 for n in range(10)}
    seen: dict[int, list[str]] = {}

    def part(files: Sequence[str], options: Sequence[str], number: int) -> int:
        assert options == ["--durations=5"]
        seen[number] = list(files)
        return 1 if "test_3.py" in files else 0

    monkeypatch.setattr(run, "run_part", part)
    failed = run.run_group(sizes, ["--durations=5"], 2)

    assert len(seen) == 8
    assert sorted(file for files in seen.values() for file in files) == sorted(sizes)
    assert list(failed.values()) == [1]
    assert "test_3.py" in seen[next(iter(failed))]


def test_a_part_runs_pytest_and_keeps_its_own_measures(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A test that passes, one that fails, one that reads the coverage file."""
    (tmp_path / "test_good.py").write_text("def test_a(): pass\n", encoding="utf-8")
    (tmp_path / "test_bad.py").write_text("def test_b(): 1 / 0\n", encoding="utf-8")
    (tmp_path / "test_name.py").write_text(
        "import os\ndef test_c(): assert os.environ['COVERAGE_FILE'] == 'measures-3'\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setenv("COVERAGE_FILE", "measures")
    options = ["-p", "no:cacheprovider", "-q"]

    assert run.run_part(["test_good.py", "test_name.py"], options, 3) == 0
    assert "2 passed" in capsys.readouterr().out
    assert (tmp_path / "measures-3").is_file()
    monkeypatch.delenv("COVERAGE_FILE")
    assert run.run_part(["test_bad.py"], options, 1) == 1
    assert "ZeroDivisionError" in capsys.readouterr().out


def test_the_command_runs_the_group_with_the_arguments_after_the_dashes(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Group 2 of 2 of a folder: status 0 when all pass, 1 with the part told."""
    groups: list[tuple[list[str], list[str], int]] = []
    outcome: dict[int, int] = {}

    def group(
        sizes: dict[str, int], options: Sequence[str], processors: int
    ) -> dict[int, int]:
        groups.append((list(sizes), list(options), processors))
        return outcome

    monkeypatch.setattr(run, "run_group", group)
    folder = "tests/integration/scripts/quality/test_shard"
    assert run.main(["--shard", "2/2", folder, "--", "-x", "-q"]) == 0
    outcome[7] = 2
    assert run.main(["--shard", "1/2", folder]) == 1

    (second, options, processors), (first, none, _) = groups
    assert (options, none, processors) == (["-x", "-q"], [], os.cpu_count())
    assert sorted(first + second) == [
        f"{folder}/test_groups.py",
        f"{folder}/test_run.py",
    ]
    assert "FAIL: part 7, pytest status 2" in capsys.readouterr().out
