"""Medical permits and marriage leaves the CCNL or the facts leave open.

Edilizia PMI has no rule on a medical permit, the impiegati of Edilizia ANCE none on a
marriage leave.  A PMI impiegato of level 1 in March 2026 has
1,087.99 of minimo, 513.46 of contingenza and 10.33 of EDR: 1,611.78.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.permit.models import MarriageLeaveRules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.types import present

_FEDERMECCANICA = ("metalmeccanico-federmeccanica", "C3")


def test_the_hours_of_the_leave_are_in_the_month_or_apart() -> None:
    """A clause says one of the two."""
    rule = _marriage_rule()
    both = {**rule.model_dump(), "paid_hours": Decimal(104), "hours_in_month": True}
    with pytest.raises(ValidationError, match="or its hours_in_month, not both"):
        MarriageLeaveRules.model_validate(both)
    assert not rule.hours_in_month
    assert MarriageLeaveRules.model_validate({**both, "paid_hours": None})


def _marriage_rule() -> MarriageLeaveRules:
    """Return the clause of Metalmeccanica Federmeccanica.

    Returns:
        The rule of the bundle.
    """
    rules = present(load_ccnl(_FEDERMECCANICA[0]).work_rules)
    return present(present(rules.insured_absence).marriage_leave)
