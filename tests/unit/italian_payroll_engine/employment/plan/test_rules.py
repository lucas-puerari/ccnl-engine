"""The months a clause sets for the hires of a plan, and what they change.

Logistica art. 4 bis c. 3: the permits are whole and the increments count from
the fourth year of the hire, from the third with public incentives.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.employment.plan.rules import plan_months
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.ramp.rules import ramp_factor
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.seniority.credit.rules import credited_increment_months

if TYPE_CHECKING:
    from italian_payroll_engine.leave.permit.models import PermitRules
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_PLAN, _FUNDED = "piano_assunzioni", "piano_assunzioni_incentivato"
_MONTHS = {_PLAN: 36, _FUNDED: 24}
_CCNL = load_ccnl("logistica-trasporto-confetra")


@pytest.mark.parametrize(
    ("roles", "months"),
    [
        (None, None),
        (frozenset(), None),
        (frozenset({"guardiano"}), None),
        (frozenset({_PLAN, "guardiano"}), 36),
        (frozenset({_PLAN, _FUNDED}), 24),
    ],
    ids=["unstated", "none", "other", "plan", "both"],
)
def test_the_months_of_the_role_held(
    roles: frozenset[str] | None, months: int | None
) -> None:
    """The fewest of the roles held."""
    assert plan_months(_MONTHS, roles) == months


def _rol() -> PermitRules:
    assert _CCNL.work_rules is not None
    assert _CCNL.work_rules.leave_rules is not None
    permits = _CCNL.work_rules.leave_rules.permits
    return next(p for p in permits if p.bucket is LeaveBucket.ROL)


@pytest.mark.parametrize(
    ("role", "months", "share"),
    [
        (_PLAN, 11, "0.30"),
        (_PLAN, 12, "0.60"),
        (_PLAN, 35, "0.90"),
        (_PLAN, 36, "1"),
        (_FUNDED, 23, "0.60"),
        (_FUNDED, 24, "1"),
        (None, 0, "1"),
    ],
)
def test_the_share_of_the_permits(role: str | None, months: int, share: str) -> None:
    """30%, 60% and 90%, then the whole; the whole at once outside a plan."""
    facts = AccrualFacts(
        2026,
        6,
        MonthService(30, 30),
        20,
        hired_on=date(2025, 1, 1),
        roles=frozenset({role} if role else ()),
    )
    assert ramp_factor(_rol(), facts, months) == (Decimal(share), True)


@pytest.mark.parametrize(
    ("role", "months", "counted"),
    [
        (_PLAN, 60, 24),
        (_FUNDED, 60, 36),
        (_PLAN, 35, 0),
        (None, 60, 60),
        (_PLAN, None, None),
    ],
)
def test_the_service_the_increments_count(
    role: str | None, months: int | None, counted: int | None
) -> None:
    """The months past the third year, or the second, never below none."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            roles=frozenset({role} if role else ()),
            contract_type=Permanent(),
            seniority=None,
        ),
    )
    rules = _CCNL.parameters.seniority_increments
    assert credited_increment_months(months, rules, request) == counted
