"""Order the tests of a mutant so that the nearest to its module run first.

mutmut hands pytest every test that reaches the mutated function, in no order,
and stops at the first that fails.  The tests in the folder that mirrors the
module notice most mutants, and the end-to-end ones take seconds: running the
near ones first changes no result, only how soon it comes.
"""

from __future__ import annotations

from pathlib import PurePath

_MARK = "__mutmut_"


def mutated_module(mutant: str) -> tuple[str, ...]:
    """Return the path parts of the module of a mutant.

    Args:
        mutant: The value mutmut puts in ``MUTANT_UNDER_TEST``.

    Returns:
        ``("ccnl_engine", "irpef", "rules")`` for
        ``ccnl_engine.irpef.rules.x_tax__mutmut_1``; empty for the other
        phases of mutmut, which test no mutant.
    """
    if _MARK not in mutant:
        return ()
    return tuple(mutant.partition(_MARK)[0].split(".")[:-1])


def distance(test: str, module: tuple[str, ...]) -> int:
    """Return how many folders of ``module`` the path of ``test`` misses.

    Returns:
        ``0`` for a test in the folder of the module, or named after it.
    """
    parts = PurePath(test).with_suffix("").parts
    start = parts.index(module[0]) if module[0] in parts else len(parts)
    shared = 0
    for part, wanted in zip(parts[start:], module, strict=False):
        if part.removeprefix("test_") != wanted:
            break
        shared += 1
    return max(len(module) - 1 - shared, 0)
