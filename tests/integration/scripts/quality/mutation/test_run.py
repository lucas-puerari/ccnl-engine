"""A mutant meets the tests nearest to its module before the others."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

import pytest
from mutmut.runners.harness import PytestRunner

from scripts.quality.mutation import run

if TYPE_CHECKING:
    from collections.abc import Iterable

_MUTANT = "italian_payroll_engine.termination.notice.handlers.x__owed__mutmut_3"
_FOLDER = "tests/mutation/italian_payroll_engine/termination/notice"
_NEAR = [
    f"{_FOLDER}/period/test_rules.py::test_b",
    f"{_FOLDER}/test_handlers.py::test_a",
]
_FAR = [
    "tests/mutation/italian_payroll_engine/leave/notice/test_x.py::test_d",
    "tests/mutation/italian_payroll_engine/termination/test_tables.py::test_c",
]
_RUNNER = cast("PytestRunner", object())


def test_the_tests_next_to_the_module_are_the_nearest() -> None:
    """The folder of the module and those below it, each list in order."""
    assert run.nearest(_MUTANT, {*_FAR, *_NEAR}) == (_NEAR, _FAR)


@pytest.mark.parametrize(
    ("mutant", "tests", "codes", "code", "steps"),
    [
        pytest.param(_MUTANT, _NEAR + _FAR, [1], 1, [_NEAR], id="caught-near"),
        pytest.param(_MUTANT, _NEAR + _FAR, [0, 1], 1, [_NEAR, _FAR], id="caught-far"),
        pytest.param(_MUTANT, _NEAR + _FAR, [0, 0], 0, [_NEAR, _FAR], id="survived"),
        pytest.param(_MUTANT, _NEAR, [0], 0, [_NEAR], id="only-near"),
        pytest.param(_MUTANT, _FAR, [1], 1, [_FAR], id="only-far"),
        pytest.param(None, _FAR + _NEAR, [0], 0, [_FAR + _NEAR], id="clean-tests"),
    ],
)
def test_the_others_run_only_for_a_mutant_the_nearest_let_pass(
    mutant: str | None,
    tests: list[str],
    codes: list[int],
    code: int,
    steps: list[list[str]],
) -> None:
    """The code is that of the first step that fails, else of the last."""
    seen: list[list[str]] = []
    left = iter(codes)

    def once(_: PytestRunner, name: str | None, given: Iterable[str]) -> int:
        assert name == mutant
        seen.append(list(given))
        return next(left)

    assert run.nearest_first(once)(_RUNNER, mutant, tests) == code
    assert seen == steps


def test_mutmut_runs_with_the_two_steps(monkeypatch: pytest.MonkeyPatch) -> None:
    """The command line of mutmut meets a runner that takes two steps."""
    calls: list[tuple[str | None, list[str]]] = []

    def original(
        self: PytestRunner, *, mutant_name: str | None, tests: Iterable[str]
    ) -> int:
        assert self is _RUNNER
        calls.append((mutant_name, list(tests)))
        return 0

    def command() -> None:
        assert (
            PytestRunner.run_tests(_RUNNER, mutant_name=_MUTANT, tests=_NEAR + _FAR)
            == 0
        )

    monkeypatch.setattr(PytestRunner, "run_tests", original)
    monkeypatch.setattr(run, "cli", command)
    run.main()

    assert calls == [(_MUTANT, _NEAR), (_MUTANT, _FAR)]
