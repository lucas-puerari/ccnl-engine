"""What is not a mapping is refused under the path and feature of the input."""

from __future__ import annotations

import pytest

from italian_payroll_engine.collection.validators import mapping_of
from italian_payroll_engine.errors import InvalidInputError


def _same(value: object, _path: str) -> object:
    return value


def test_a_list_of_pairs_is_not_a_mapping() -> None:
    """The error carries the path of the field and the feature."""
    with pytest.raises(InvalidInputError) as error:
        mapping_of([("a", 1)], "Input.amounts", _same, _same, feature="amounts")

    assert error.value.field == "Input.amounts"
    assert error.value.feature == "amounts"
