"""Run mutmut, each mutant first against the tests nearest to its module.

mutmut hands pytest every test that reaches the mutated function, often from
hundreds of files, and pytest loads them all before the first one runs: that
takes most of the time of a mutant.  The tests in the folder that mirrors the
module notice most mutants alone.  Here they run first, and the others are
loaded only for a mutant they all let pass.  A mutant is caught when one of
its tests fails, whatever the order, so no result changes.

Usage, with the arguments of ``mutmut``::

    python scripts/quality/mutation/run.py run 'italian_payroll_engine.irpef.rules.*'
"""

from __future__ import annotations

from pathlib import PurePath
from typing import TYPE_CHECKING

from mutmut.__main__ import cli
from mutmut.runners.harness import PytestRunner

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    type RunTests = Callable[[PytestRunner, str | None, Iterable[str]], int]

__all__ = ["main", "nearest", "nearest_first"]


def nearest(mutant: str, tests: Iterable[str]) -> tuple[list[str], list[str]]:
    """Split the tests of a mutant: those next to its module, and the others.

    Args:
        mutant: The name mutmut gives it, such as
            ``italian_payroll_engine.irpef.rules.x_tax__mutmut_1``.
        tests: The node ids of its tests.

    Returns:
        The tests in the folder that mirrors the one of the module or below
        it, and the rest; each in order of name.
    """
    module = PurePath(*mutant.partition("__mutmut_")[0].split(".")[:-1])
    folder = f"/{module.parent.as_posix()}/"
    near: list[str] = []
    far: list[str] = []
    for test in sorted(tests):
        (near if folder in test.partition("::")[0] else far).append(test)
    return near, far


def nearest_first(run: RunTests) -> RunTests:
    """Return ``run`` in two steps for a mutant: nearest tests, then the others.

    Returns:
        A function with the exit code of the first step that fails, else
        that of the last.
    """

    def staged(
        runner: PytestRunner, mutant_name: str | None, tests: Iterable[str]
    ) -> int:
        if mutant_name is None:
            return run(runner, None, tests)
        near, far = nearest(mutant_name, tests)
        code = run(runner, mutant_name, near) if near else 0
        return code if code or not far else run(runner, mutant_name, far)

    return staged


def main() -> None:
    """Run ``mutmut`` with its own arguments."""
    original = PytestRunner.run_tests

    def run(runner: PytestRunner, mutant: str | None, tests: Iterable[str]) -> int:
        return original(runner, mutant_name=mutant, tests=tests)

    staged = nearest_first(run)

    def run_tests(
        self: PytestRunner, *, mutant_name: str | None, tests: Iterable[str]
    ) -> int:
        return staged(self, mutant_name, tests)

    PytestRunner.run_tests = run_tests  # type: ignore[method-assign]
    cli()


if __name__ == "__main__":
    main()
