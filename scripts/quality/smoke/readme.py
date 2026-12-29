"""README smoke test: run the two README examples and check what they show.

CI runs this script with the interpreter of a clean virtual environment
that holds only the built wheel, so the examples import the distribution
that is published, not the source tree.  The checks cover every value they
print: of the payslip, the two totals compared; of the year, the contract and
its levels, the three annual totals, the payability under the default mode and
the blockers.  The integration tests run the same checks against the source
tree.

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
    from italian_payroll_engine import CompetenceYearResult, PayrollEngine
    from italian_payroll_engine.catalog import ContractSummary
    from italian_payroll_engine.results import TotalsComparison

_README = Path(__file__).resolve().parents[3] / "README.md"
_PYTHON_BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)
_EXAMPLES = 2


class ReadmeExampleError(AssertionError):
    """A README example ran but shows something it should not."""


def examples(readme: Path) -> list[str]:
    """Return the two Python examples of ``readme``.

    Args:
        readme: Path of the README.

    Returns:
        The sources of its fenced ``python`` blocks: the payslip, the year.

    Raises:
        ReadmeExampleError: The README does not hold two Python blocks.
    """
    blocks: list[str] = _PYTHON_BLOCK.findall(readme.read_text("utf-8"))
    if len(blocks) != _EXAMPLES:
        message = f"{readme} has {len(blocks)} python blocks, not {_EXAMPLES}"
        raise ReadmeExampleError(message)
    return blocks


def run(readme: Path) -> dict[str, Any]:
    """Execute each README example on its own, as ``__main__``.

    Args:
        readme: Path of the README.

    Returns:
        The global names the examples leave.
    """
    left: dict[str, Any] = {}
    for source in examples(readme):
        namespace: dict[str, Any] = {"__name__": "__main__"}
        exec(compile(source, str(readme), "exec"), namespace)  # noqa: S102
        left = namespace | left
    return left


def check(namespace: dict[str, Any]) -> None:
    """Check the values the README examples print and document.

    Args:
        namespace: The globals the examples left.

    Raises:
        ReadmeExampleError: A value differs from what the README states.
    """
    failures = _failures(namespace["contract"], namespace["engine"], namespace["year"])
    failures += _comparison_failures(namespace["comparison"])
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


def _comparison_failures(comparison: TotalsComparison) -> list[str]:
    """Compare the payslip example with what the README states.

    Returns:
        A message when the gross differs or the net does not.
    """
    lines = {d.total: d.within_tolerance for d in comparison.differences}
    if lines == {"gross": True, "net": False} and not comparison.matches:
        return []
    return [f"the payslip should differ in the net alone: {lines}"]


def main(argv: list[str]) -> int:
    """Run and check the README examples.

    Args:
        argv: Optional path of the README; the repository README otherwise.

    Returns:
        0 when the examples run and show what the README states, 1 otherwise.
    """
    readme = Path(argv[0]) if argv else _README
    try:
        check(run(readme))
    except Exception as error:  # noqa: BLE001 - any failure fails the smoke test
        failure = f"{type(error).__name__}: {error}"
        print(f"README examples failed: {failure}", file=sys.stderr)
        return 1
    print("README examples: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
