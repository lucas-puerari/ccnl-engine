"""Whether the overtime maggiorazione is measured apart from the hour."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.hourly.rules import _premium_apart
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

_DAY = date(2026, 3, 16)


def _apart(roles: frozenset[str]) -> bool:
    terms = HourlyTerms(
        ccnl=load_ccnl("metalmeccanico-federmeccanica"),
        chain=MonthlyPayChain(base=Decimal(1730), seniority=Decimal(0), allowances=()),
        level_code="D1",
        roles=roles,
    )
    base = HourlyBase(
        rate=Decimal(10),
        monthly=Decimal(1730),
        divisor=Decimal(173),
        method=HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
        components=(("base_salary", Decimal(1730)),),
    )
    return _premium_apart(base, _DAY, terms, None)


def test_the_minimum_profit_sets_the_premium_of_a_pieceworker_apart() -> None:
    """The maggiorazione of a cottimista holds the minimum profit, the hour not."""
    assert _apart(frozenset({"cottimista"})) is True


def test_a_worker_paid_by_time_has_one_rate() -> None:
    """Without the role the minimo alone counts in both."""
    assert _apart(frozenset()) is False
