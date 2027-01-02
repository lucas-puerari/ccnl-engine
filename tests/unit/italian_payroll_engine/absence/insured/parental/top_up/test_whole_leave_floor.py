"""Direct checks of optional parental caps."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    ParentalRateStep,
)
from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules

_DAY = date(2026, 3, 10)
_STD = Decimal("0.30")


def _rules() -> InsuredAbsenceRules:
    """Use a contract that has both floors but no additional paid days.

    Returns:
        The insured absence terms.
    """
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    assert work.insured_absence is not None
    return work.insured_absence


def test_a_whole_approved_parental_leave_needs_no_contract_counter() -> None:
    """An uncapped rule can cover an unindemnified day within approved leave."""
    clause = _rules().parental
    assert clause is not None
    assert not clause.requires_history
    assert clause.max_days_on(_DAY) is None
    assert clause.covers(_DAY, None, _STD)
    assert not clause.covers(date(2020, 10, 8), None, _STD)
    assert not clause.model_copy(update={"covers_unindemnified": False}).covers(
        _DAY, None, _STD
    )
    assert clause.model_copy(update={"max_days": 90}).requires_history
    step = ParentalRateStep(valid_from=_DAY, rate=_STD, max_days=90)
    assert clause.model_copy(update={"later_rates": (step,)}).requires_history
    assert not clause.model_copy(
        update={"later_rates": (step.model_copy(update={"max_days": None}),)}
    ).requires_history
