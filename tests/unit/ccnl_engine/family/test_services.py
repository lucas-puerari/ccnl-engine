"""The family of a run without the art. 12 TUIR rules of its year."""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.family.inputs import FamilyComposition
from ccnl_engine.family.services import resolve_family


@pytest.mark.parametrize("family", [None, FamilyComposition()])
def test_without_the_rules_of_the_year_there_is_no_family_deduction(
    family: FamilyComposition | None,
) -> None:
    """An employer who withholds no tax loads no rules: nothing is decided."""
    resolved = resolve_family(family, None, None, Decimal(25000), conguaglio=False)

    assert resolved is None
