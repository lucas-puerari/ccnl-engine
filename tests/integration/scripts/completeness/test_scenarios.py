"""Census scenarios: exact pytest node ids and reference case links."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from scripts.completeness import scenarios

if TYPE_CHECKING:
    from pathlib import Path

_TEST = "tests/integration/scripts/completeness/test_scenarios.py"
_REAL = f"{_TEST}::test_a_real_node_id_is_collected"
_CASE = "concia-unic_b1_2026"
_COMMERCIO = "commercio-confcommercio"


class HiddenFromPytest:
    """No ``Test`` prefix: pytest does not collect its methods."""

    def test_hidden(self) -> None:
        """Defined in the file, never collected."""


@pytest.mark.parametrize(
    "label", ["commercio-confcommercio", "two", "turismo-federalberghi-alberghi-minori"]
)
def test_a_parametrized_node(label: str) -> None:
    """The node ids of this test carry their parameter id."""
    assert label


@pytest.fixture(scope="module")
def collected() -> frozenset[str]:
    """Collect the node ids of this file, once.

    Returns:
        The node ids pytest collects.
    """
    return scenarios.collect((_TEST,))


@pytest.mark.census("commercio-confcommercio")
def test_a_real_node_id_is_collected(collected: frozenset[str]) -> None:
    """A function, and a parameter id as pytest prints it, are scenarios."""
    for node in (_REAL, f"{_TEST}::test_a_parametrized_node[commercio-confcommercio]"):
        assert scenarios.node_errors(node, collected, _COMMERCIO) == ()


def test_a_node_of_another_ccnl_verifies_nothing(collected: frozenset[str]) -> None:
    """A collected node that neither names nor declares the CCNL is an error.

    The Commercio test certifies no row of Edilizia ANCE, nor does the
    parameter of another CCNL.
    """
    for node in (_REAL, f"{_TEST}::test_a_parametrized_node[two]"):
        (error,) = scenarios.node_errors(node, collected, "edilizia-ance")
        assert 'declares no census("edilizia-ance")' in error


def test_a_parameter_id_must_name_the_whole_ccnl(collected: frozenset[str]) -> None:
    """The alberghi minori are not Turismo Federalberghi, which they contain."""
    node = f"{_TEST}::test_a_parametrized_node[turismo-federalberghi-alberghi-minori]"
    assert scenarios.node_errors(node, collected, "turismo-federalberghi") != ()
    assert (
        scenarios.node_errors(node, collected, "turismo-federalberghi-alberghi-minori")
        == ()
    )


@pytest.mark.census("*")
class TestAcrossCcnls:
    """A cross-CCNL test declares ``*`` and verifies the rows of any CCNL."""

    def test_any(self, collected: frozenset[str]) -> None:
        """Declared on the class: every CCNL."""
        node = f"{_TEST}::TestAcrossCcnls::test_any"
        assert scenarios.node_errors(node, collected, "edilizia-ance") == ()
        assert scenarios.declared_ccnls(node) == frozenset({"*"})


@pytest.mark.parametrize(
    "node",
    [
        pytest.param(
            f"{_TEST}::TestNone::test_a_real_node_id_is_collected", id="class"
        ),
        pytest.param(f"{_TEST}::test_a_parametrized_node[three]", id="parameter"),
        pytest.param(f"{_TEST}::test_a_parametrized_node", id="bare-parametrized"),
        pytest.param(f"{_TEST}::HiddenFromPytest::test_hidden", id="not-collected"),
        pytest.param(f"{_TEST}::test_gone", id="function"),
        pytest.param("tests/none.py::test_x", id="file"),
    ],
)
def test_a_node_pytest_does_not_collect_is_an_error(
    node: str, collected: frozenset[str]
) -> None:
    """A class, parameter or function pytest does not collect verifies nothing."""
    assert scenarios.node_errors(node, collected, _COMMERCIO) == (
        f"no collected test {node}",
    )


def test_only_existing_python_files_inside_the_repository_are_collected() -> None:
    """Reference cases, missing files and paths outside the root are left out."""
    named = (
        _REAL,
        f"{_TEST}::test_a_parametrized_node[two]",
        "reference_case:x#base_salary",
        "tests/none.py::test_x",
        "../outside.py::test_x",
        "pyproject.toml::x",
    )

    assert scenarios.scenario_files(named) == (_TEST,)


def test_nothing_to_collect_runs_no_pytest() -> None:
    """No file named: no subprocess, no node."""
    assert scenarios.collect(()) == frozenset()


def test_a_file_without_tests_collects_nothing(tmp_path: Path) -> None:
    """Exit status 5 of pytest is an empty collection, not a failure."""
    (tmp_path / "test_empty.py").write_text('"""Empty."""\n', encoding="utf-8")

    assert scenarios.collect(("test_empty.py",), tmp_path) == frozenset()


def test_a_broken_test_file_fails_the_collection(tmp_path: Path) -> None:
    """An import error never reads as a missing scenario."""
    (tmp_path / "test_broken.py").write_text("import missing_module\n", "utf-8")

    with pytest.raises(RuntimeError, match="pytest collection failed"):
        scenarios.collect(("test_broken.py",), tmp_path)


def test_a_reference_case_link_names_case_ccnl_variant_and_output() -> None:
    """The case of the census CCNL, for the row variant, with that output."""
    link = f"reference_case:{_CASE}#base_salary"

    for variant in ("all", "level_code_b1", "month_1", "year_2026"):
        assert scenarios.case_errors(link, "concia-unic", variant) == ()


@pytest.mark.parametrize(
    ("link", "ccnl", "variant", "error"),
    [
        pytest.param(
            f"reference_case:{_CASE}#base_salary",
            "commercio-confcommercio",
            "all",
            "runs concia-unic, not commercio-confcommercio",
            id="other-ccnl",
        ),
        pytest.param(
            f"reference_case:{_CASE}#gross",
            "concia-unic",
            "all",
            "does not verify gross",
            id="output",
        ),
        pytest.param(
            f"reference_case:{_CASE}#base_salary",
            "concia-unic",
            "level_code_d2",
            "does not run variant level_code_d2",
            id="variant",
        ),
    ],
)
def test_a_reference_case_of_another_scope_is_an_error(
    link: str, ccnl: str, variant: str, error: str
) -> None:
    """Another CCNL, an output it does not verify or another variant fail."""
    assert scenarios.case_errors(link, ccnl, variant) == (
        f"reference case {link} {error}",
    )


@pytest.mark.parametrize(
    ("link", "error"),
    [
        ("reference_case:gone#base_salary", "no reference case"),
        ("reference_case:#base_salary", "no reference case"),
        ("reference_case:../x#base_salary", "no reference case"),
        (f"reference_case:{_CASE}", "names no output"),
    ],
)
def test_a_reference_case_link_must_name_a_case_and_an_output(
    link: str, error: str
) -> None:
    """A missing case or a link without its output is an error."""
    (message,) = scenarios.case_errors(link, "concia-unic", "all")

    assert error in message


def _write(tmp_path: Path, name: str, case: dict[str, object]) -> None:
    (tmp_path / f"{name}.json").write_text(json.dumps(case), encoding="utf-8")


def test_an_invalid_case_verifies_nothing(tmp_path: Path) -> None:
    """A case breaking the reference case rules is no evidence."""
    _write(tmp_path, "bad", {"inputs": {"ccnl_id": "x"}, "axes": ["gross"]})

    assert scenarios.case_errors("reference_case:bad#gross", "x", "all", tmp_path) == (
        "reference case reference_case:bad#gross is not valid",
    )


def test_case_variants_are_its_scalar_inputs() -> None:
    """Every scalar input but the CCNL id, in lower snake case."""
    case = {
        "inputs": {
            "ccnl_id": "x",
            "level_code": "Q-1 A",
            "weekly_hours": 38.5,
            "flags": ["a"],
        }
    }

    assert scenarios.case_variants(case) == {
        "all",
        "level_code_q_1_a",
        "weekly_hours_38_5",
    }
    assert scenarios.case_variants({"inputs": None}) == {"all"}
