"""Tests for tree validation and structured error paths."""

from dataclasses import dataclass, field
from enum import StrEnum

import pytest

from italian_payroll_engine.codec.tree.serializers import _rebased, read_tree
from italian_payroll_engine.errors import InvalidInputError


class Colour(StrEnum):
    """A recognised enum."""

    RED = "red"


@dataclass
class Leaf:
    """A node with required and optional fields."""

    amount: int
    label: str = "default"
    tags: list[str] = field(default_factory=list)


@dataclass
class Reject:
    """A node that rejects its input."""

    mode: str

    def __post_init__(self) -> None:  # noqa: D105
        if self.mode == "structured":
            msg = "bad value"
            raise InvalidInputError(
                msg, field="Reject.mode", feature="f", ruleset="r", remediation="fix"
            )
        msg = "bad mode"
        raise ValueError(msg)


def read(value: object) -> tuple[object, tuple[InvalidInputError, ...]]:
    """Read with a small registry.

    Returns:
        The decoded value and validation errors.
    """
    return read_tree(
        value,
        "root",
        types={"Leaf": Leaf, "Colour": Colour, "Reject": Reject},
        subject="tree",
        feature="codec",
    )


@pytest.mark.parametrize(
    ("tree", "path", "reason"),
    [
        ([], "root", "a list outside a $tuple, a $set or a $map"),
        (
            {"z": 1, "a": 2},
            "root",
            "an object with keys ['a', 'z'], not a tagged value",
        ),
        ({"$tuple": 1}, "root", "a $tuple that is not a list"),
        ({"$map": 1}, "root", "a $map that is not a list"),
        ({"$map": [[True, 1]]}, "root[0]", "not an [int or str key, value] pair"),
        ({"$map": [["x", 1], ["x", 2]]}, "root[1]", "the key 'x' a second time"),
        ({"$decimal": 1}, "root", "a $decimal that is not a string"),
        ({"$decimal": "no"}, "root", "a $decimal 'no' that is not a number"),
        ({"$date": "no"}, "root", "a $date 'no' that is not an ISO date"),
        ({"$enum": "Colour", "value": "blue"}, "root", "'blue', not a value of Colour"),
        ({"$enum": "Leaf", "value": "x"}, "root", "tagged 'Leaf', not an enum of tree"),
        (
            {"$type": "Colour", "fields": {}},
            "root",
            "tagged 'Colour', not a dataclass of tree",
        ),
        (
            {"$type": "Leaf", "fields": []},
            "root",
            "a $type whose fields are not an object",
        ),
        ({"$type": "Leaf", "fields": {}}, "root.amount", "missing: Leaf requires it"),
        (
            {"$type": "Leaf", "fields": {"amount": 1, "extra": 2}},
            "root.extra",
            "not a field of Leaf",
        ),
        (
            {"$type": "Reject", "fields": {"mode": "other"}},
            "root",
            "rejected by Reject: bad mode",
        ),
    ],
)
def test_rejected_node_has_structured_error(
    tree: object, path: str, reason: str
) -> None:
    """A rejected node reports its path, feature and reason."""
    _, errors = read(tree)
    assert len(errors) == 1
    assert errors[0].field == path
    assert errors[0].feature == "codec"
    assert str(errors[0]) == f"cannot read tree: {path} is {reason}"


def test_optional_fields_use_both_default_kinds() -> None:
    """A default and a default factory are not required."""
    value, errors = read({"$type": "Leaf", "fields": {"amount": 3}})
    assert errors == ()
    assert value == Leaf(3)


def test_map_reads_values_and_keys() -> None:
    """Valid map entries retain their decoded values."""
    value, errors = read({"$map": [["a", {"$tuple": [1, 2]}], [4, 5]]})
    assert errors == ()
    assert value == {"a": (1, 2), 4: 5}


def test_map_reports_errors_after_invalid_and_duplicate_entries() -> None:
    """Invalid and repeated keys do not prevent checking later entries."""
    _, errors = read({"$map": [["a", 1], ["a", 2], [True, 1], ["b", []]]})
    assert [error.field for error in errors] == ["root[1]", "root[2]", "root['b']"]


def test_constructor_error_is_rebased_with_metadata() -> None:
    """Constructor validation retains its metadata at the nested path."""
    _, errors = read({
        "$tuple": [{"$type": "Reject", "fields": {"mode": "structured"}}]
    })
    assert len(errors) == 1
    error = errors[0]
    assert (
        str(error),
        error.field,
        error.feature,
        error.ruleset,
        error.remediation,
    ) == ("bad value", "root[0].mode", "f", "r", "fix")


@pytest.mark.parametrize(
    ("found", "expected"),
    [
        (None, "root"),
        ("Other.x", "root"),
        ("Leaf", "root"),
        ("Leaf.x", "root.x"),
        ("Leaf[0]", "root[0]"),
    ],
)
def test_rebase_matches_owner_boundary(found: str | None, expected: str) -> None:
    """Only a constructor's own path is relocated."""
    error = _rebased(InvalidInputError("bad", field=found), "Leaf", "root")
    assert error.field == expected


def test_deep_tree_reports_recursion_error() -> None:
    """Excessive nesting becomes a structured input error."""
    tree: object = 0
    for _ in range(1500):
        tree = {"$tuple": [tree]}
    _, errors = read(tree)
    assert len(errors) == 1
    assert errors[0].field == "root"
    assert errors[0].feature == "codec"
    assert str(errors[0]) == "cannot read tree: root is nested too deeply"
