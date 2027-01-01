"""Tests for shared immutable mappings and validation diagnostics."""

import copy
import pickle
from collections.abc import Callable
from operator import itemgetter

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.types import FrozenDict, present, validate_open_sequence


def test_deepcopy_preserves_mapping_contents_and_type() -> None:
    """Deep copying retains the contents in an immutable mapping."""
    original = FrozenDict({"a": [1]})
    cloned = copy.deepcopy(original)
    assert type(cloned) is FrozenDict
    assert cloned == {"a": [1]}
    assert cloned["a"] is not original["a"]


def test_deepcopy_preserves_shared_values_across_container() -> None:
    """The deepcopy memo preserves aliases shared with the surrounding object."""
    shared = [1]
    original = (shared, FrozenDict({"a": shared}))
    cloned = copy.deepcopy(original)
    assert cloned[1]["a"] is cloned[0]
    assert cloned[0] is not shared


def test_pickle_roundtrip_preserves_mapping_type_and_contents() -> None:
    """Pickling reconstructs the frozen mapping from its items."""
    restored = pickle.loads(pickle.dumps(FrozenDict({"a": 1})))
    assert type(restored) is FrozenDict
    assert restored == {"a": 1}


def test_repr_identifies_mapping_and_contents() -> None:
    """Representation includes both the type and the underlying items."""
    assert repr(FrozenDict({"a": 1})) == "FrozenDict({'a': 1})"


@pytest.mark.parametrize(
    ("operation", "description"),
    [
        (lambda d: d.__delitem__("a"), "item deletion"),
        (lambda d: d.update({"b": 2}), "update"),
        (lambda d: d.pop("a"), "pop"),
        (lambda d: d.popitem(), "popitem"),
        (lambda d: d.clear(), "clear"),
        (lambda d: d.setdefault("b", 2), "setdefault"),
        (lambda d: d.__ior__({"b": 2}), "|="),
    ],
)
def test_mutation_error_identifies_operation(
    operation: Callable[[FrozenDict[str, int]], object], description: str
) -> None:
    """Mutation errors identify the frozen type and rejected operation."""
    with pytest.raises(TypeError) as error:
        operation(FrozenDict({"a": 1}))
    assert str(error.value) == f"'FrozenDict' object does not support {description}"


@pytest.mark.parametrize(
    ("items", "message"),
    [
        ([], "bands: sequence must not be empty"),
        ([(0, None), (1, None)], "bands[0]: only the last item may have no end"),
        ([(0, 1), (2, None)], "bands[0]: end 1 does not match next start 2"),
        ([(0, 1)], "bands: last item must have no end (open-ended)"),
    ],
)
def test_invalid_sequence_error_explains_problem(
    items: list[tuple[int, int | None]], message: str
) -> None:
    """Each invalid sequence reports its specific structural error."""
    with pytest.raises(ValueError, match="bands") as error:
        validate_open_sequence(items, itemgetter(0), itemgetter(1), "bands")
    assert str(error.value) == message


def test_missing_present_value_explains_integrity_error() -> None:
    """A missing guaranteed value reports the integrity problem."""
    with pytest.raises(DataIntegrityError) as error:
        present(None)
    assert str(error.value) == "a value the bundle or the run guarantees is missing"
