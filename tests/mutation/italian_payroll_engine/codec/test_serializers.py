"""The tagged tree of a model, and the refusal of a text that holds none."""

from __future__ import annotations

from decimal import Decimal
from functools import partial

import pytest
from pydantic import BaseModel

from italian_payroll_engine.codec.serializers import encode, loads
from tests.mutation.italian_payroll_engine.refusals import assert_refused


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
