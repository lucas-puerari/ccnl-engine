"""The amount the CCNL cap of a disciplinary fine reaches."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.personal_withholding.fine.inputs import (
    DisciplinaryFineEvent,
)
from italian_payroll_engine.personal_withholding.fine.rules import cap_amount
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod


def test_a_cap_on_the_minimo_leaves_the_other_elements_out() -> None:
    """Federmeccanica: 3 hours of the minimo, 1,730 / 173 = 10 an hour, is 30.

    The hour with the allowance of 173 is 11, and would give 33.
    """
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    assert ccnl.work_rules is not None
    cap = next(c for c in ccnl.work_rules.fine_caps if c.of_minimum)
    base = HourlyBase(
        rate=Decimal(11),
        monthly=Decimal(1903),
        divisor=Decimal(173),
        method=HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
        components=(("base_salary", Decimal(1730)), ("allowance", Decimal(173))),
    )
    event = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(20))

    assert cap_amount(cap, event, HourlyTerms(), base) == Decimal("30.00")
