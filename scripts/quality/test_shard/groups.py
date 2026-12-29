"""Share the test files among parallel jobs, each file in exactly one.

The whole suite on one machine is the longest wait of a pull request.  The
gates run it in groups on several machines instead: ``--shard I/N`` prints
the files of group I, one a line, and pytest reads them with ``@FILE``.
Every group measures its coverage, and the job that needs them all combines
the measures and holds the sum to 100%.

The files are those pytest collects by default (``test_*.py`` and
``*_test.py``), split by weight: a file goes, heaviest first, to the lightest
group.  The weight is the size, plus the running time of the few files whose
tests go through every agreement (``SLOW``).  The split depends on the tree
alone, so every job of a commit computes the same one.

Usage::

    python scripts/quality/test_shard/groups.py --shard I/N [PATH ...]

The script uses the standard library only.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Final

ROOT: Final = Path(__file__).resolve().parents[3]
_PATTERNS: Final = ("test_*.py", "*_test.py")
#: Seconds on one processor of the files that take far longer than their size
#: tells, measured on 29 December 2026.  An old figure only makes the groups
#: less even.
SLOW: Final[dict[str, int]] = {
    "tests/integration/italian_payroll_engine/api/test_series_coverage.py": 35,
    (
        "tests/knowledge/italian_payroll_engine/period/validation_packet/"
        "test_packets.py"
    ): 20,
    "tests/integration/scripts/completeness/test_report.py": 16,
    "tests/knowledge/italian_payroll_engine/leave/"
    "test_unionchimica_sickness_past_comporto_text.py": 12,
    "tests/integration/italian_payroll_engine/api/test_gate_a_pilots.py": 8,
    (
        "tests/integration/italian_payroll_engine/catalog/loaders/"
        "test_discovery_validity.py"
    ): 5,
    (
        "tests/integration/italian_payroll_engine/period/services/"
        "test_bundled_contracts.py"
    ): 4,
}
#: Bytes of ordinary tests that run in a second on the same processor.
_BYTES_A_SECOND: Final = 80_000


def suite_files(paths: tuple[str, ...], root: Path = ROOT) -> dict[str, int]:
    """Return the test files under ``paths`` with their weight.

    Returns:
        The size in bytes, plus the time of a slow file as bytes, by path
        relative to ``root``, in path order.
    """
    found = {
        file
        for path in paths
        for pattern in _PATTERNS
        for file in (root / path).rglob(pattern)
    }
    names = {file.relative_to(root).as_posix(): file for file in sorted(found)}
    return {
        name: file.stat().st_size + SLOW.get(name, 0) * _BYTES_A_SECOND
        for name, file in names.items()
    }


def shard(sizes: dict[str, int], index: int, count: int) -> list[str]:
    """Return the files of group ``index`` of ``count``, in path order.

    Returns:
        The files of the group.

    Raises:
        ValueError: When ``index`` is not between 1 and ``count``, or the
            group is empty: pytest without arguments runs everything.
    """
    if not 1 <= index <= count:
        msg = f"shard {index} of {count} does not exist"
        raise ValueError(msg)
    loads = [0] * count
    owner: dict[str, int] = {}
    for file in sorted(sizes, key=lambda f: (-sizes[f], f)):
        lightest = loads.index(min(loads))
        owner[file] = lightest
        loads[lightest] += sizes[file]
    chosen = [file for file in sizes if owner[file] == index - 1]
    if not chosen:
        msg = f"shard {index} of {count} has no test file"
        raise ValueError(msg)
    return chosen


def main() -> None:
    """Print the files of the shard asked for."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shard", required=True, metavar="I/N")
    parser.add_argument("paths", nargs="*", default=["tests"], metavar="PATH")
    args = parser.parse_args()
    index, count = (int(part) for part in args.shard.split("/"))
    print("\n".join(shard(suite_files(tuple(args.paths)), index, count)))


if __name__ == "__main__":
    main()
