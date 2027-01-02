"""Direct checks of the violence maternity floor."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.violence.rules import maternity_floor
from italian_payroll_engine.catalog.loaders import load_ccnl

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


def test_maternity_floor_never_replaces_a_higher_violence_benefit() -> None:
    """The current 80 on pay of 100 supplements 60 by 20, not 100 by -20."""
    rules = _rules()
    assert maternity_floor(None, _DAY, Decimal(100), Decimal(60)) == Decimal(0)
    assert maternity_floor(
        rules.model_copy(update={"violence_maternity_floor": None}),
        _DAY,
        Decimal(100),
        Decimal(60),
    ) == Decimal(0)
    assert maternity_floor(rules, _DAY, Decimal(100), Decimal(60)) == Decimal(20)
    assert maternity_floor(rules, _DAY, Decimal(100), Decimal(100)) == Decimal(0)
    with pytest.raises(ValidationError, match="needs maternity terms"):
        InsuredAbsenceRules.model_validate({**rules.model_dump(), "maternity": None})
    partial = rules.model_copy(update={"maternity": None})
    assert maternity_floor(partial, _DAY, Decimal(100), Decimal(60)) == Decimal(0)
