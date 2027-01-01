"""The tasks the caller states."""

from __future__ import annotations

from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.compensation.task.inputs import frozen_tasks
from italian_payroll_engine.errors import InvalidInputError


def test_the_stated_tasks_are_kept_immutable() -> None:
    """A copy the caller's dict does not reach; ``None`` stays not stated."""
    stated = {"lifts": Decimal(2), "on_call": Decimal(0)}
    kept = frozen_tasks(stated)
    stated["lifts"] = Decimal(9)

    assert kept == {"lifts": Decimal(2), "on_call": Decimal(0)}
    assert frozen_tasks(None) is None
    with pytest.raises(TypeError):
        cast("dict[str, Decimal]", kept)["lifts"] = Decimal(1)


@pytest.mark.parametrize(
    ("stated", "field"),
    [
        (["lifts"], "Employment.assigned_tasks"),
        ({" ": Decimal(1)}, "Employment.assigned_tasks code"),
        ({1: Decimal(1)}, "Employment.assigned_tasks code"),
        ({"lifts": 2}, "Employment.assigned_tasks['lifts']"),
        ({"lifts": Decimal(-1)}, "Employment.assigned_tasks['lifts']"),
        ({"lifts": Decimal("NaN")}, "Employment.assigned_tasks['lifts']"),
    ],
)
def test_anything_else_is_refused(stated: object, field: str) -> None:
    """The error names the field and the feature."""
    with pytest.raises(InvalidInputError) as caught:
        frozen_tasks(stated)

    assert (caught.value.field, caught.value.feature) == (field, "employment_facts")
    if isinstance(stated, list):
        assert str(caught.value) == (
            "Employment.assigned_tasks must be a mapping of task codes to units; "
            "got ['lifts']"
        )
