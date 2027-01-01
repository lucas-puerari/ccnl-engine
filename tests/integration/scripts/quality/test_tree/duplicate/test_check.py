"""No two tests are copies of each other, and the gate that says so."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from scripts.quality.test_tree.duplicate.check import copies, main

if TYPE_CHECKING:
    from pathlib import Path

_TEST = "def test_one():\n    assert build(_CCNL) == 1\n"


def _write(root: Path, **files: str) -> None:
    for name, source in files.items():
        path = root / "tests" / "unit" / f"{name}.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")


def _found(root: Path) -> list[list[str]]:
    return [[test.removeprefix("tests/unit/") for test in g] for g in copies(root)]


def test_the_repository_has_no_copies() -> None:
    """A behaviour of a module is asserted once."""
    assert copies() == []


def test_a_copy_in_one_file_is_named_with_both_tests(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The name and the docstring do not make a test different."""
    _write(
        tmp_path,
        test_a='def test_one():\n    """A."""\n    assert 1\n\n'
        'def test_two():\n    """B."""\n    assert 1\n',
    )
    assert main(tmp_path) == 1
    out = capsys.readouterr().out
    assert "tests/unit/test_a.py::test_one" in out
    assert "tests/unit/test_a.py::test_two" in out


def test_no_copy_passes(tmp_path: Path) -> None:
    """Two different bodies are two tests."""
    _write(
        tmp_path,
        test_a="def test_one():\n    assert 1\n\ndef test_two():\n    assert 2\n",
    )
    assert main(tmp_path) == 0


@pytest.mark.parametrize(
    "helper",
    [
        "from tests.unit.helpers import build\n",
        "from .helpers import build\n",
    ],
    ids=["absolute", "relative"],
)
def test_a_copy_through_a_shared_helper_is_found(tmp_path: Path, helper: str) -> None:
    """The same constant and the same imported builder in two files."""
    source = f'{helper}_CCNL = "a"\n{_TEST}'
    _write(
        tmp_path,
        helpers="def build(ccnl):\n    return 1\n",
        test_a=source,
        test_b=source,
    )
    assert _found(tmp_path) == [["test_a.py::test_one", "test_b.py::test_one"]]


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ('_CCNL = "a"\n', '_CCNL = "b"\n'),
        (
            "from tests.unit.helpers import build\n",
            "from tests.unit.others import build\n",
        ),
        (
            "def _n():\n    return _M\n_M = 1\ndef build(c):\n    return _n()\n",
            "def _n():\n    return _M\n_M = 2\ndef build(c):\n    return _n()\n",
        ),
        ("from pkg.one import build\n", "from pkg.two import build\n"),
        (
            "def test_one():\n    from pkg.one import build\n    assert build\n",
            "def test_one():\n    from pkg.two import build\n    assert build\n",
        ),
        (
            "@pytest.fixture(autouse=True)\ndef _f():\n    return 1\n",
            "@pytest.fixture(autouse=True)\ndef _f():\n    return 2\n",
        ),
    ],
    ids=["constant", "builder", "transitive", "package", "local-import", "autouse"],
)
def test_the_same_text_over_other_definitions_is_not_a_copy(
    tmp_path: Path, first: str, second: str
) -> None:
    """What a name stands for is part of the test."""
    _write(
        tmp_path,
        helpers="def build(ccnl):\n    return 1\n",
        others="def build(ccnl):\n    return 2\n",
        test_a=first if "def test_one" in first else first + _TEST,
        test_b=second if "def test_one" in second else second + _TEST,
    )
    assert _found(tmp_path) == []


def test_other_decorator_parameters_are_not_a_copy(tmp_path: Path) -> None:
    """The cases of a parametrised test are part of it."""
    source = "@pytest.mark.parametrize('n', [{}])\ndef test_one(n):\n    assert n\n"
    _write(tmp_path, test_a=source.format(1), test_b=source.format(2))
    assert _found(tmp_path) == []


def test_a_fixture_of_a_nearer_conftest_is_another_test(tmp_path: Path) -> None:
    """The same argument name can stand for two fixtures."""
    test = "def test_one(value):\n    assert value\n"
    fixture = "@pytest.fixture\ndef value():\n    return {}\n"
    _write(
        tmp_path,
        **{
            "a/conftest": fixture.format(1),
            "a/test_a": test,
            "b/conftest": fixture.format(2),
            "b/test_b": test,
        },
    )
    assert _found(tmp_path) == []


def test_a_label_mark_of_the_module_does_not_hide_a_copy(tmp_path: Path) -> None:
    """Two census marks over one call are one behaviour."""
    source = "pytestmark = pytest.mark.census('{}')\ndef test_one():\n    assert 1\n"
    _write(tmp_path, test_a=source.format("a"), test_b=source.format("b"))
    assert len(_found(tmp_path)) == 1


def test_methods_of_classes_are_read(tmp_path: Path) -> None:
    """Two classes with the same members hold the same test."""
    source = (
        "class TestA:\n    _N = 1\n    def test_one(self):\n        assert self._N\n"
    )
    _write(tmp_path, test_a=source, test_b=source)
    assert _found(tmp_path) == [
        ["test_a.py::TestA::test_one", "test_b.py::TestA::test_one"]
    ]


@pytest.mark.parametrize(
    "member",
    [
        "    _N = {}\n",
        "    def _make(self):\n        return {}\n    _N = property(_make)\n",
        "    _N = 0\n    def setup_method(self):\n        self.x = {}\n",
    ],
    ids=["attribute", "through-a-helper", "setup"],
)
def test_other_class_members_are_not_a_copy(tmp_path: Path, member: str) -> None:
    """What ``self`` holds is part of a method."""
    source = "class TestA:\n{}    def test_one(self):\n        assert self._N\n"
    _write(
        tmp_path,
        test_a=source.format(member.format(1)),
        test_b=source.format(member.format(2)),
    )
    assert _found(tmp_path) == []
