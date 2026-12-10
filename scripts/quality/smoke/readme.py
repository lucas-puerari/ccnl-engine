"""README smoke test: run the README example and check what it shows.

CI runs this script with the interpreter of a clean virtual environment
that holds only the built wheel, so the example imports the distribution
that is published, not the source tree.  The checks cover every value the
example prints: the contract and its levels, the three annual totals, the
payability under the default mode and the blockers.  The integration tests
run the same checks against the source tree.

Usage::

    python scripts/quality/smoke/readme.py [README.md]
"""

from __future__ import annotations

import re
import sys
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ccnl_engine import CompetenceYearResult, PayrollEngine
    from ccnl_engine.catalog import ContractSummary

_README = Path(__file__).resolve().parents[3] / "README.md"
_PYTHON_BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)


class ReadmeExampleError(AssertionError):
    """The README example ran but shows something it should not."""


def quickstart(readme: Path) -> str:
    """Return the one Python example of ``readme``.

    Args:
        readme: Path of the README.

    Returns:
        The source of its single fenced ``python`` block.

    Raises:
        ReadmeExampleError: The README holds no Python block or several.
    """
    blocks: list[str] = _PYTHON_BLOCK.findall(readme.read_text("utf-8"))
    if len(blocks) != 1:
        message = f"{readme} has {len(blocks)} python blocks, not 1"
        raise ReadmeExampleError(message)
    return blocks[0]


def run(readme: Path) -> dict[str, Any]:
    """Execute the README example as ``__main__``.

    Args:
        readme: Path of the README.

    Returns:
        The global namespace the example leaves.
    """
    namespace: dict[str, Any] = {"__name__": "__main__"}
    exec(compile(quickstart(readme), str(readme), "exec"), namespace)  # noqa: S102
    return namespace


def check(namespace: dict[str, Any]) -> None:
    """Check the values the README example prints and documents.

    Args:
        namespace: The globals the example left.

    Raises:
        ReadmeExampleError: A value differs from what the README states.
    """
    failures = _failures(namespace["contract"], namespace["engine"], namespace["year"])
    if failures:
        raise ReadmeExampleError("; ".join(failures))


def _failures(
    contract: ContractSummary, engine: PayrollEngine, year: CompetenceYearResult
) -> list[str]:
    """Compare what the example computed with what the README states.

    Returns:
        One message per value that differs, empty when every value holds.
    """
    levels = [level.code for level in engine.list_levels(contract.ccnl_id)]
    totals = (year.annual_gross, year.annual_net, year.annual_employer_cost)
    checks = (
        (contract.ccnl_id == "commercio-confcommercio", f"ccnl_id {contract.ccnl_id}"),
        ("4" in levels, f"level 4 missing from {levels}"),
        (str(engine.mode) == "simulation", f"default mode {engine.mode}"),
        (all(isinstance(t, Decimal) for t in totals), f"totals {totals}"),
        (
            all(isinstance(t, Decimal) for t in totals)
            and Decimal(0) < year.annual_net < year.annual_gross
            and year.annual_gross < year.annual_employer_cost,
            f"net, gross and employer cost out of order: {totals}",
        ),
        (year.is_payable is False, "the year is payable with facts left unstated"),
        (bool(year.blockers), "a year that is not payable lists no blocker"),
        (
            all(b.code.value and b.detail for b in year.blockers[:3]),
            f"a blocker without code or detail in {year.blockers[:3]}",
        ),
    )
    return [message for passed, message in checks if not passed]


def main(argv: list[str]) -> int:
    """Run and check the README example.

    Args:
        argv: Optional path of the README; the repository README otherwise.

    Returns:
        0 when the example runs and shows what the README states, 1 otherwise.
    """
    readme = Path(argv[0]) if argv else _README
    try:
        check(run(readme))
    except Exception as error:  # noqa: BLE001 - any failure fails the smoke test
        failure = f"{type(error).__name__}: {error}"
        print(f"README example failed: {failure}", file=sys.stderr)
        return 1
    print("README example: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
