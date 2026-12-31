"""The quadri function allowance in the 2025-2027 ANIASA agreement."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.rules import _level_chain
from italian_payroll_engine.working_time.hourly.components.rules import components
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod


@pytest.mark.census("autorimesse-ic35")
@pytest.mark.parametrize(("level", "amount"), [("Q1", "67.00"), ("Q2", "51.00")])
def test_function_allowance_in_month_extra_months_and_tfr(
    level: str, amount: str
) -> None:
    """The monthly allowance counts for extra months and TFR, not overtime."""
    ccnl = load_ccnl("autorimesse-ic35")
    day = date(2026, 3, 1)
    chain = _level_chain(
        ccnl, ccnl.level_by_code(level), 0, frozenset(), day, is_apprentice=False
    )
    paid = {a.code: value for a, value in chain.allowances}
    assert paid["IND_FUNZIONE"] == Decimal(amount)
    for month in (13, 14):
        extra = chain.for_extra_month(month)
        extra_paid = {a.code: value for a, value in extra.allowances}
        assert extra_paid["IND_FUNZIONE"] == Decimal(amount)
    allowance = next(a for a, _ in chain.allowances if a.code == "IND_FUNZIONE")
    assert allowance.tfr_relevant
    assert allowance.contribution_relevant
    assert not allowance.absence_relevant
    assert not allowance.indemnity_relevant
    assert chain.tfr_excluded_total == Decimal("0.00")
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    assert supplements.hourly_base_method == HourlyBaseMethod.GROSS_INCL_ALLOWANCES
    assert [
        code
        for code, _ in components(
            chain, supplements.hourly_base_method, supplements.hourly_base_excluded
        )
    ] == ["base_salary", "seniority", "CONTINGENZA", "EDR", "EAR"]
