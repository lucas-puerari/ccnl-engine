"""Tests for FrozenDict — the immutable serializable dict primitive."""

import copy
import pickle
from collections.abc import Callable
from operator import itemgetter

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.types import FrozenDict, present, validate_open_sequence


class TestFrozenDictMutation:
    """Every in-place mutation method must raise TypeError."""

    def _fd(self) -> FrozenDict[str, int]:
        return FrozenDict({"a": 1, "b": 2})

    def test_setitem_raises(self) -> None:
        """Item assignment raises TypeError."""
        fd = self._fd()
        with pytest.raises(TypeError, match="does not support item assignment"):
            fd["c"] = 3

    def test_delitem_raises(self) -> None:
        """Item deletion raises TypeError."""
        fd = self._fd()
        with pytest.raises(TypeError, match="does not support item deletion"):
            del fd["a"]

    def test_update_raises(self) -> None:
        """update() raises TypeError."""
        fd = self._fd()
        with pytest.raises(TypeError, match="does not support update"):
            fd.update({"c": 3})

    def test_pop_raises(self) -> None:
        """pop() raises TypeError."""
        fd = self._fd()
        with pytest.raises(TypeError, match="does not support pop"):
            fd.pop("a")

    def test_popitem_raises(self) -> None:
        """popitem() raises TypeError."""
        fd = self._fd()
        with pytest.raises(TypeError, match="does not support popitem"):
            fd.popitem()

    def test_clear_raises(self) -> None:
        """clear() raises TypeError."""
        fd = self._fd()
        with pytest.raises(TypeError, match="does not support clear"):
            fd.clear()

    def test_setdefault_raises(self) -> None:
        """setdefault() raises TypeError."""
        fd = self._fd()
        with pytest.raises(TypeError, match="does not support setdefault"):
            fd.setdefault("c", 0)

    def test_ior_raises(self) -> None:
        """In-place |= raises TypeError."""
        fd: FrozenDict[str, int] = self._fd()
        with pytest.raises(TypeError, match=r"does not support \|="):
            fd |= {"c": 3}


class TestFrozenDictRead:
    """FrozenDict must behave as a normal Mapping for reads."""

    def test_getitem(self) -> None:
        """Item access works normally."""
        fd: FrozenDict[str, int] = FrozenDict({"x": 42})
        assert fd["x"] == 42

    def test_len(self) -> None:
        """len() returns the element count."""
        assert len(FrozenDict({"a": 1, "b": 2})) == 2

    def test_iter(self) -> None:
        """Iteration yields all keys."""
        fd: FrozenDict[str, int] = FrozenDict({"a": 1, "b": 2})
        assert set(fd) == {"a", "b"}

    def test_contains(self) -> None:
        """Membership test works."""
        fd: FrozenDict[str, int] = FrozenDict({"a": 1})
        assert "a" in fd
        assert "z" not in fd

    def test_repr(self) -> None:
        """Repr identifies the type."""
        fd: FrozenDict[str, int] = FrozenDict({"a": 1})
        assert repr(fd) == "FrozenDict({'a': 1})"

    def test_empty(self) -> None:
        """Empty FrozenDict is falsy."""
        assert not FrozenDict()


class TestFrozenDictCopy:
    """FrozenDict supports deepcopy and model_copy (N15)."""

    def test_deepcopy_produces_frozen_dict(self) -> None:
        """copy.deepcopy returns a FrozenDict."""
        fd: FrozenDict[str, int] = FrozenDict({"a": 1})
        cloned = copy.deepcopy(fd)
        assert isinstance(cloned, FrozenDict)

    def test_deepcopy_values_are_equal(self) -> None:
        """Deepcopied values equal originals."""
        fd: FrozenDict[str, int] = FrozenDict({"a": 1, "b": 2})
        cloned = copy.deepcopy(fd)
        assert dict(cloned) == {"a": 1, "b": 2}

    def test_deepcopy_result_is_frozen(self) -> None:
        """Deepcopied FrozenDict still blocks mutation."""
        fd: FrozenDict[str, int] = FrozenDict({"a": 1})
        cloned = copy.deepcopy(fd)
        with pytest.raises(TypeError):
            cloned["b"] = 2

    def test_nested_deepcopy(self) -> None:
        """Nested FrozenDicts survive deepcopy."""
        inner: FrozenDict[str, int] = FrozenDict({"x": 1})
        outer: FrozenDict[str, FrozenDict[str, int]] = FrozenDict({"inner": inner})
        cloned = copy.deepcopy(outer)
        assert isinstance(cloned["inner"], FrozenDict)
        assert cloned["inner"]["x"] == 1


class TestFrozenDictLimitations:
    """Document known non-guarantees of the FrozenDict subclass approach."""

    def test_dict_setitem_bypass_is_known_behaviour(self) -> None:
        """dict.__setitem__ bypasses the override — documented non-guarantee.

        FrozenDict guards against accidental mutation (``fd["k"] = v`` raises
        TypeError) but is not an absolute security boundary.  Direct base-class
        access bypasses all overrides and is intentionally not blocked; see
        the class docstring for the rationale.
        """
        fd: FrozenDict[str, int] = FrozenDict({"a": 1})
        dict.__setitem__(fd, "a", 99)  # noqa: PLC2801
        assert fd["a"] == 99  # base-class bypass is a known non-guarantee


def test_a_frozen_dict_pickles_to_an_equal_frozen_dict() -> None:
    """A result holding frozen mappings can cross a process boundary."""
    frozen = FrozenDict({"a": 1})
    restored = pickle.loads(pickle.dumps(frozen))

    assert restored == frozen
    assert type(restored) is FrozenDict


def test_a_frozen_dict_hashes_by_its_items() -> None:
    """Equal mappings hash alike; an unhashable value cannot be hashed."""
    assert hash(FrozenDict({"a": 1, "b": 2})) == hash(FrozenDict({"b": 2, "a": 1}))
    assert hash(FrozenDict({"a": 1})) == hash(frozenset({("a", 1)}))
    with pytest.raises(TypeError):
        hash(FrozenDict({"a": [1]}))


class TestPresent:
    """A value the bundle guarantees is returned, a missing one is an error."""

    def test_a_set_value_is_returned(self) -> None:
        """Zero and False are set values."""
        assert present(0) == 0
        assert present(False) is False

    def test_a_missing_value_is_an_integrity_error(self) -> None:
        """``None`` raises, whatever ``python -O`` does to asserts."""
        with pytest.raises(DataIntegrityError) as error:
            present(None)
        assert str(error.value) == "a value the bundle or the run guarantees is missing"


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
