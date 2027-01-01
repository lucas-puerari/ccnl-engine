"""What a persisted state is migrated through and rejected with."""

from __future__ import annotations

import json
from functools import partial

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.serializers import (
    FIRST_SCHEMA_VERSION,
    migrate_state,
    period_state_from_json,
    period_state_to_json,
)
from italian_payroll_engine.errors import InvalidInputError
from tests.mutation.italian_payroll_engine.refusals import assert_refused

_CURRENT = PeriodState.SCHEMA_VERSION


def _text(state: object, schema: object = _CURRENT) -> str:
    return json.dumps({"schema_version": schema, "state": state})


def test_each_step_migrates_the_tree_the_one_before_returned() -> None:
    """From schema 1 to 3: the step of 1, then the step of 2."""
    tree = migrate_state(
        "a",
        1,
        migrations={1: lambda t: f"{t}b", 2: lambda t: f"{t}c"},
        target=3,
    )

    assert tree == "abc"


def test_the_envelope_cannot_name_the_keys_of_the_state() -> None:
    """A defect of the caller of the codec, named."""
    with pytest.raises(TypeError) as refused:
        period_state_to_json(PeriodState.zero(), envelope={"state": 1})

    assert str(refused.value) == "the envelope of a state cannot name ['state']"


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        (_text({}, "1"), "schema_version '1' is not an integer"),
        (
            _text({}, _CURRENT + 1),
            (
                f"schema_version {_CURRENT + 1}, newer than {_CURRENT}: a state "
                "written by a later engine is read by that engine"
            ),
        ),
        (
            _text({}, FIRST_SCHEMA_VERSION - 1),
            (
                f"schema_version {FIRST_SCHEMA_VERSION - 1}; oldest readable "
                f"version is {FIRST_SCHEMA_VERSION}: recompute the state or import "
                "opening balances"
            ),
        ),
        (
            _text({}, FIRST_SCHEMA_VERSION),
            "the state cannot be migrated: 'fields'",
        ),
        (_text({"$decimal": "1"}), "the state is not a PeriodState"),
    ],
)
def test_a_text_that_holds_no_state_says_why(text: str, reason: str) -> None:
    """The whole text is rejected, with no field."""
    assert_refused(
        partial(period_state_from_json, text),
        f"cannot read the persisted state: {reason}",
        None,
        "period_state",
    )


def test_the_first_bad_node_of_the_state_is_the_one_reported() -> None:
    """Two bad nodes: the error is that of the first read."""
    tree = json.loads(period_state_to_json(PeriodState.zero(), envelope={}))
    fields = tree["state"]["fields"]
    first, second = list(fields)[:2]
    fields[first], fields[second] = {"$decimal": "x"}, {"$decimal": "y"}

    with pytest.raises(InvalidInputError) as refused:
        period_state_from_json(json.dumps(tree))

    assert refused.value.field == f"PeriodState.{first}"
