"""Hand oracle for reduced-hours PTA management under the 2001 agreement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.individual.rules import (
    with_individual_elements,
)

pytestmark = pytest.mark.census("dirigenza-funzioni-locali-aran")
_ID = "dirigenza-funzioni-locali-aran"
_LEVEL = "DIRIGENTE"
_PAYDAY = date(2026, 4, 27)
_ELEMENTS = (
    IndividualElement("pta_exclusivity", Decimal(500)),
    IndividualElement("pta_protected_position_addition", Decimal(120)),
    IndividualElement("ordinary_position", Decimal(500)),
)


def test_classification_is_rule_backed() -> None:
    """An element not named by the contract still scales without a source override."""
    ccnl = with_individual_elements(load_ccnl(_ID), _LEVEL, _ELEMENTS, _PAYDAY)
    level = next(lv for lv in ccnl.levels if lv.code == _LEVEL)
    lines = {a.code: a for a in level.fixed_allowances}
    assert lines["ordinary_position"].part_time_proportionable
    assert not lines["pta_exclusivity"].part_time_proportionable
    assert lines["pta_exclusivity"].provenance is not None
