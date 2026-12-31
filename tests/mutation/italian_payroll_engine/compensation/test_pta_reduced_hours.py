"""Hand oracle for reduced-hours PTA management under the 2001 agreement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.individual.rules import (
    with_individual_elements,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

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


def test_reduced_hours_keep_exclusivity_whole() -> None:
    """At 60%, 500 ordinary becomes 300, but 500 exclusivity and 120 stay whole."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            ccnl_id=_ID,
            level_code=_LEVEL,
            period_id=PeriodId(year=2026, month=4),
            payment_date=_PAYDAY,
            opening_state=PeriodState.zero(),
            roles=frozenset({"pta"}),
            weekly_hours=WeeklyHours(Decimal("22.8")),
            full_time_weekly_hours=WeeklyHours(Decimal(38)),
            individual_elements=_ELEMENTS,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    amounts = {getattr(i, "allowance_code", None): i.amount for i in result.pay_items}
    assert amounts["ordinary_position"] == Decimal(300)
    assert amounts["pta_exclusivity"] == Decimal(500)
    assert amounts["pta_protected_position_addition"] == Decimal(120)
