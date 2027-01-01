"""The sickness rules of an employer of the legacy section.

Logistica art. 77: the employer of section two takes its own sickness rules
in place of those of art. 63; any other employer keeps the general ones.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.variant.rules import with_sickness_in_force

_LOGISTICA = load_ccnl("logistica-trasporto-confetra")
_MONTH = PeriodId(year=2026, month=3)


def _rules(ccnl_id: str, legacy: bool | None) -> object:
    ccnl = with_sickness_in_force(load_ccnl(ccnl_id), _MONTH, legacy)
    assert ccnl.work_rules is not None
    return ccnl.work_rules.sickness_rules


def test_the_legacy_section_takes_its_own_rules() -> None:
    """Section two: the rules of art. 77."""
    assert _LOGISTICA.work_rules is not None
    own = _LOGISTICA.work_rules.legacy_section_sickness_rules
    assert own is not None
    assert _rules("logistica-trasporto-confetra", True) == own


@pytest.mark.parametrize("legacy", [False, None])
def test_any_other_employer_keeps_the_general_rules(legacy: bool | None) -> None:
    """Section one or unstated: the rules of art. 63."""
    assert _LOGISTICA.work_rules is not None
    general = _LOGISTICA.work_rules.sickness_rules
    assert _rules("logistica-trasporto-confetra", legacy) == general


def test_a_ccnl_without_legacy_rules_is_unchanged() -> None:
    """A legacy employer of a CCNL without them keeps the general rules."""
    ccnl = load_ccnl("alimentari-federalimentare")
    assert ccnl.work_rules is not None
    assert _rules("alimentari-federalimentare", True) == ccnl.work_rules.sickness_rules
