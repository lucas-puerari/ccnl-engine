"""Tagged JSON tree: writing, reading back, and one error per rejected node."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import StrEnum
from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

import pytest
from pydantic import BaseModel

from italian_payroll_engine.codec.serializers import encode, loads, reject
from italian_payroll_engine.codec.tree.serializers import read_tree
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Mapping


class Colour(StrEnum):
    """An enum of the tree."""

    RED = "red"


@dataclass(frozen=True)
class Leaf:
    """A dataclass that validates itself, as the inputs do."""

    amount: Decimal
    on: date | None = None

    def __post_init__(self) -> None:  # noqa: D105
        if self.amount < 0:
            msg = "Leaf.amount must be >= 0"
            raise InvalidInputError(msg, field="Leaf.amount", remediation="Fix it.")


@dataclass(frozen=True)
class Node:
    """A dataclass holding every kind of value."""

    leaves: tuple[Leaf, ...]
    tags: frozenset[str] = frozenset()
    by_key: Mapping[int | str, Leaf] = field(default_factory=dict)
    colour: Colour = Colour.RED
    note: str | None = None


@dataclass(frozen=True)
class Picky:
    """A dataclass that rejects with a field of another owner, or none."""

    mode: str

    def __post_init__(self) -> None:  # noqa: D105
        if self.mode == "other":
            msg = "rejected"
            raise InvalidInputError(msg, field="Elsewhere.mode")
        if self.mode == "whole":
            msg = "rejected"
            raise InvalidInputError(msg)
        if self.mode == "builtin":
            msg = "not a mode"
            raise ValueError(msg)


_TYPES: Mapping[str, type] = MappingProxyType({
    cls.__name__: cls for cls in (Colour, Leaf, Node, Picky)
})
_NAMES: Mapping[type, str] = MappingProxyType({v: k for k, v in _TYPES.items()})


def _read(tree: object) -> tuple[object, tuple[InvalidInputError, ...]]:
    return read_tree(tree, "Node", types=_TYPES, subject="the test", feature="test")


def _node() -> Node:
    return Node(
        leaves=(Leaf(Decimal("1.50"), date(2026, 1, 2)), Leaf(Decimal(0))),
        tags=frozenset({"b", "a"}),
        by_key={3: Leaf(Decimal(3)), "2026-12-thirteenth": Leaf(Decimal(4))},
        note="x",
    )


def test_a_tree_reads_back_equal_through_json() -> None:
    """Every kind of value survives a JSON round trip."""
    tree = json.loads(json.dumps(encode(_node(), _NAMES)))
    value, errors = _read(tree)
    assert errors == ()
    assert value == _node()


def test_values_are_written_with_their_tags() -> None:
    """Decimals as strings, dates ISO, sets sorted, maps as pairs."""
    tree = encode(_node(), _NAMES)
    assert isinstance(tree, dict)
    fields = tree["fields"]
    assert fields["leaves"]["$tuple"][0]["fields"] == {
        "amount": {"$decimal": "1.50"},
        "on": {"$date": "2026-01-02"},
    }
    assert fields["tags"] == {"$set": ["a", "b"]}
    assert [pair[0] for pair in fields["by_key"]["$map"]] == [3, "2026-12-thirteenth"]
    assert fields["colour"] == {"$enum": "Colour", "value": "red"}


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Colour.RED, {"$enum": "Shade", "value": "red"}),
        ((Colour.RED,), {"$tuple": [{"$enum": "Shade", "value": "red"}]}),
        (frozenset({Colour.RED}), {"$set": [{"$enum": "Shade", "value": "red"}]}),
        (
            {Colour.RED: Colour.RED},
            {
                "$map": [
                    [
                        {"$enum": "Shade", "value": "red"},
                        {"$enum": "Shade", "value": "red"},
                    ]
                ]
            },
        ),
        (
            Node(leaves=(), colour=Colour.RED),
            {
                "$type": "Branch",
                "fields": {
                    "leaves": {"$tuple": []},
                    "tags": {"$set": []},
                    "by_key": {"$map": []},
                    "colour": {"$enum": "Shade", "value": "red"},
                    "note": None,
                },
            },
        ),
    ],
)
def test_registry_tags_apply_at_every_depth(value: object, expected: object) -> None:
    """Custom registry names propagate through containers and object fields."""
    assert encode(value, {Colour: "Shade", Node: "Branch"}) == expected


@dataclass(frozen=True)
class OrderedFields:
    """Fields intentionally declared in reverse alphabetical order."""

    z: int
    a: int


def test_set_items_sort_by_json_with_sorted_object_keys() -> None:
    """The alphabetical first field decides the order, not declaration order."""
    assert encode(frozenset({OrderedFields(0, 1), OrderedFields(1, 0)})) == {
        "$set": [
            {"$type": "OrderedFields", "fields": {"z": 1, "a": 0}},
            {"$type": "OrderedFields", "fields": {"z": 0, "a": 1}},
        ]
    }


def test_writing_a_type_outside_the_registry_is_a_defect() -> None:
    """A registry that forgot a type fails loudly."""
    with pytest.raises(TypeError, match="Leaf"):
        encode(Leaf(Decimal(1)), {})


class Model(BaseModel):
    """A Pydantic model, as some results hold."""

    amount: Decimal
    items: list[int]


def test_an_open_tree_tags_any_class_by_its_name() -> None:
    """Without a registry, dataclasses and Pydantic models are written."""
    assert encode(Model(amount=Decimal(1), items=[1])) == {
        "$type": "Model",
        "fields": {"amount": {"$decimal": "1"}, "items": {"$tuple": [1]}},
    }


def _leaf(amount: object) -> dict[str, object]:
    return {"$type": "Leaf", "fields": {"amount": amount}}


def _tree(*leaves: object, **fields: object) -> dict[str, object]:
    return {"$type": "Node", "fields": {"leaves": {"$tuple": list(leaves)}, **fields}}


def test_independent_errors_are_all_reported_at_their_paths() -> None:
    """A malformed leaf, a rejected value and an unknown field: three errors."""
    tree = _tree(
        _leaf({"$decimal": "x"}),
        _leaf({"$decimal": "-1"}),
        colour={"$enum": "Colour", "value": "blue"},
        extra=1,
    )
    _, errors = _read(tree)
    assert sorted(e.field or "" for e in errors) == [
        "Node.colour",
        "Node.extra",
        "Node.leaves[0].amount",
        "Node.leaves[1].amount",
    ]


def test_a_constructor_error_keeps_its_message_at_the_node_path() -> None:
    """The field of a constructor moves under the path of its node.

    The parent of a rejected value is not built: it adds no consequential error.
    """
    _, (error,) = _read(_tree(_leaf({"$decimal": "-1"})))
    assert error.field == "Node.leaves[0].amount"
    assert str(error) == "Leaf.amount must be >= 0"
    assert error.remediation == "Fix it."


@pytest.mark.parametrize(
    ("mode", "message"),
    [
        pytest.param("other", "rejected", id="field-of-another-owner"),
        pytest.param("whole", "rejected", id="no-field"),
        pytest.param("builtin", "rejected by Picky: not a mode", id="builtin-error"),
    ],
)
def test_a_constructor_error_without_a_field_of_its_own_is_at_the_node(
    mode: str, message: str
) -> None:
    """An error the node cannot place within itself is the node's."""
    _, (error,) = _read({"$type": "Picky", "fields": {"mode": mode}})
    assert error.field == "Node"
    assert message in str(error)


def test_a_missing_required_field_is_named() -> None:
    """A field the constructor requires is reported, not a TypeError."""
    _, (error,) = _read({"$type": "Node", "fields": {}})
    assert error.field == "Node.leaves"
    assert "missing" in str(error)


@pytest.mark.parametrize(
    ("tree", "path"),
    [
        pytest.param([1], "Node", id="bare-list"),
        pytest.param({"x": 1}, "Node", id="untagged"),
        pytest.param({"$decimal": 1}, "Node", id="decimal-not-text"),
        pytest.param({"$date": "2026-13-01"}, "Node", id="date-malformed"),
        pytest.param({"$date": None}, "Node", id="date-not-text"),
        pytest.param({"$tuple": {}}, "Node", id="tuple-not-a-list"),
        pytest.param({"$set": {}}, "Node", id="set-not-a-list"),
        pytest.param({"$set": [[1]]}, "Node[0]", id="set-of-a-list"),
        pytest.param({"$map": {}}, "Node", id="map-not-a-list"),
        pytest.param({"$map": [[True, 1]]}, "Node[0]", id="map-bool-key"),
        pytest.param({"$map": [[1]]}, "Node[0]", id="map-not-a-pair"),
        pytest.param({"$map": [[1, [2]]]}, "Node[1]", id="map-bad-value"),
        pytest.param({"$enum": "Missing", "value": 1}, "Node", id="unknown-enum"),
        pytest.param({"$enum": "Leaf", "value": 1}, "Node", id="type-as-enum"),
        pytest.param({"$type": "Colour", "fields": {}}, "Node", id="enum-as-type"),
        pytest.param({"$type": 1, "fields": {}}, "Node", id="tag-not-a-string"),
        pytest.param({"$type": "Node", "fields": []}, "Node", id="fields-a-list"),
    ],
)
def test_a_malformed_node_is_one_error_at_its_path(tree: object, path: str) -> None:
    """Each malformed shape is an InvalidInputError naming its node."""
    _, (error,) = _read(tree)
    assert error.field == path
    assert error.feature == "test"
    assert str(error).startswith("cannot read the test: ")


def test_a_tree_nested_too_deeply_is_rejected() -> None:
    """Nesting beyond the recursion limit is input, not a crash."""
    tree: object = 1
    for _ in range(5000):
        tree = {"$tuple": [tree]}
    _, (error,) = _read(tree)
    assert "nested too deeply" in str(error)


@pytest.mark.parametrize("text", ["not json", "[1]", "[" * 100_000])
def test_a_text_that_is_not_a_json_object_is_rejected(text: str) -> None:
    """The envelope must be a JSON object."""
    with pytest.raises(InvalidInputError, match="cannot read the test"):
        loads(text, subject="the test", feature="test")


def test_a_json_object_is_loaded() -> None:
    """A JSON object is returned as a dict."""
    assert loads('{"a": 1}', subject="the test", feature="test") == {"a": 1}


def test_rejecting_a_text_names_no_field() -> None:
    """An envelope error concerns the whole text."""
    with pytest.raises(InvalidInputError) as caught:
        reject("the test", "too old", feature="test")
    assert caught.value.field is None
    assert str(caught.value) == "cannot read the test: too old"


class _Rate(BaseModel):
    code: str
    value: Decimal


_RATE = _Rate(code="a", value=Decimal("1.50"))


@pytest.mark.parametrize(("names", "tag"), [(None, "_Rate"), ({_Rate: "Rate"}, "Rate")])
def test_a_model_is_written_by_its_fields_under_its_tag(
    names: dict[type, str] | None, tag: str
) -> None:
    """Every field, each with the tag of its type."""
    assert encode(_RATE, names) == {
        "$type": tag,
        "fields": {"code": "a", "value": {"$decimal": "1.50"}},
    }


def test_a_type_outside_the_registry_is_a_defect() -> None:
    """The error names the type that was not registered."""
    with pytest.raises(TypeError) as refused:
        encode(_RATE, {})

    assert str(refused.value) == "_Rate is not a registered type of the tree"


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        (
            "{",
            (
                "not JSON: Expecting property name enclosed in double quotes: "
                "line 1 column 2 (char 1)"
            ),
        ),
        ("[]", "not a JSON object"),
    ],
)
def test_a_text_that_is_not_an_object_is_rejected_whole(text: str, reason: str) -> None:
    """The message names what was being read; no field."""
    assert_refused(
        partial(loads, text, subject="the request", feature="interchange"),
        f"cannot read the request: {reason}",
        None,
        "interchange",
    )
