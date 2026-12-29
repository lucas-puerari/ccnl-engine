"""Run a group of test files in parallel, loading each file once.

The workers of ``pytest -n`` all load every file of the run, then share its
tests: with thousands of files, loading takes a third of the time.  Here the
files of a group are split into parts (``groups.py``), and each part is a
pytest of its own that loads its files alone.  As many run together as the
machine has processors, and a free one takes the next part.

With ``COVERAGE_FILE`` set, each part writes its measures to that name
followed by its number, for ``coverage combine``.  ``coverage run`` measures
them, not pytest-cov: that one also reports on the whole source at the end of
every part, which takes longer than the tests.

Usage, with the arguments of pytest after ``--``::

    python scripts/quality/test_shard/run.py --shard I/N [PATH ...] -- [ARG ...]

The script uses the standard library only.
"""

from __future__ import annotations

import argparse
import os
import subprocess  # noqa: S404
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING, Final

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.quality.test_shard.groups import ROOT, shard, suite_files

if TYPE_CHECKING:
    from collections.abc import Sequence

#: Parts of a group for each processor: enough that none waits long for the last.
_PARTS: Final = 4


def run_part(files: Sequence[str], options: Sequence[str], number: int) -> int:
    """Run pytest on ``files`` and print its output in one piece.

    Args:
        files: The test files of the part.
        options: The arguments of pytest.
        number: The number of the part, added to ``COVERAGE_FILE``.

    Returns:
        The exit status of pytest.
    """
    env = dict(os.environ)
    command = [sys.executable, "-m", "pytest", "--no-cov", *options, *files]
    if "COVERAGE_FILE" in env:
        env["COVERAGE_FILE"] += f"-{number}"
        command[1:1] = ["-m", "coverage", "run"]
    done = subprocess.run(  # noqa: S603 - test files of the repository
        command,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    print(f"== part {number}: {len(files)} files, status {done.returncode}")
    print(done.stdout, flush=True)
    return done.returncode


def run_group(
    sizes: dict[str, int], options: Sequence[str], processors: int
) -> dict[int, int]:
    """Run the files of a group in parts, ``processors`` at a time.

    Returns:
        The exit status of each part that did not pass, by its number.
    """
    count = min(len(sizes), processors * _PARTS)
    parts = {number: shard(sizes, number, count) for number in range(1, count + 1)}
    with ThreadPoolExecutor(processors) as pool:
        statuses = pool.map(lambda n: run_part(parts[n], options, n), parts)
        return {n: s for n, s in zip(parts, statuses, strict=True) if s}


def main(argv: Sequence[str] | None = None) -> int:
    """Run the group asked for.

    Returns:
        ``0`` when every part passed, else ``1``.
    """
    given = list(sys.argv[1:] if argv is None else argv)
    cut = given.index("--") if "--" in given else len(given)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shard", required=True, metavar="I/N")
    parser.add_argument("paths", nargs="*", default=["tests"], metavar="PATH")
    args = parser.parse_args(given[:cut])
    index, count = (int(part) for part in args.shard.split("/"))
    sizes = suite_files(tuple(args.paths))
    group = {file: sizes[file] for file in shard(sizes, index, count)}
    failed = run_group(group, given[cut + 1 :], os.cpu_count() or 1)
    for number, status in failed.items():
        print(f"FAIL: part {number}, pytest status {status}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
