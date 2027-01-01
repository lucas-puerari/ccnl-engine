"""A mapping of discontinuous workers admits somebody."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from italian_payroll_engine.contribution.fpls.models import FplsDiscontinuousWorkers
from italian_payroll_engine.employment.category.models import WorkerCategory


@pytest.mark.parametrize(
    "fields",
    [
        {"all_fixed_terms": True},
        {"categories": frozenset({next(iter(WorkerCategory))})},
        {"subsectors": frozenset({"a"})},
    ],
)
def test_any_one_of_the_three_admits_workers(fields: dict[str, Any]) -> None:
    """Fixed terms, categories or sub-sectors."""
    built = FplsDiscontinuousWorkers(**fields)

    assert built.model_dump(exclude_defaults=True) == fields


def test_a_mapping_that_admits_nobody_is_refused() -> None:
    """All three left out."""
    with pytest.raises(ValidationError, match="needs all_fixed_terms"):
        FplsDiscontinuousWorkers()
