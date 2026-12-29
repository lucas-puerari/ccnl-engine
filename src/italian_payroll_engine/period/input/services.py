"""Validation of what a caller passes to the engine facade.

A facade method may be called from an untyped caller (a JSON adapter, a
notebook): what it receives is checked here before any calculation, so a
value of the wrong type raises
:class:`~italian_payroll_engine.errors.InvalidInputError`, never an
``AttributeError``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
from italian_payroll_engine.period.inputs import PeriodInput
from italian_payroll_engine.validators import parse_enum, reject
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.closing.rules import close_tax_year
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "closing_state",
    "competence_plan",
    "next_tax_year",
    "opening_balances",
    "parse_mode",
    "period_request",
    "tax_year_plan",
]

_FEATURE = "payroll_engine"


def parse_mode(value: object) -> EngineMode:
    """Return the engine mode named ``value``.

    Args:
        value: An :class:`EngineMode` member or its value, ``"simulation"``
            or ``"operational"``; anything else is rejected.

    Returns:
        The mode.
    """
    return parse_enum(value, EngineMode, "PayrollEngine.mode", feature=_FEATURE)


def period_request(request: object) -> PeriodCalculationRequest:
    """Return the calculation request of a :class:`PeriodInput`.

    Returns:
        The request of the run; anything but a ``PeriodInput`` is rejected.
    """
    if not isinstance(request, PeriodInput):
        reject("request", "a PeriodInput", request, feature=_FEATURE)
    return request.calculation_request()


def competence_plan(plan: object) -> CompetenceYearPlan:
    """Return ``plan`` checked to be a :class:`CompetenceYearPlan`.

    Returns:
        The plan; anything else is rejected.
    """
    if not isinstance(plan, CompetenceYearPlan):
        reject("plan", "a CompetenceYearPlan", plan, feature=_FEATURE)
    return plan


def opening_balances(balances: object) -> OpeningBalances:
    """Return ``balances`` checked to be :class:`OpeningBalances`.

    Returns:
        The balances; anything else is rejected.
    """
    if not isinstance(balances, OpeningBalances):
        reject("balances", "OpeningBalances", balances, feature=_FEATURE)
    return balances


def tax_year_plan(plan: object) -> TaxYearPlan:
    """Return ``plan`` checked to be a :class:`TaxYearPlan`.

    Returns:
        The plan; anything else is rejected.
    """
    if not isinstance(plan, TaxYearPlan):
        reject("plan", "a TaxYearPlan", plan, feature=_FEATURE)
    return plan


def closing_state(state: object) -> PeriodState:
    """Return ``state`` checked to be a :class:`PeriodState`.

    Returns:
        The state; anything else is rejected.
    """
    if not isinstance(state, PeriodState):
        reject("closing_state", "a PeriodState", state, feature=_FEATURE)
    return state


def next_tax_year(state: object) -> PeriodState:
    """Open the tax year after the one ``state`` closes.

    Returns:
        The opening state of the next tax year; anything but a
        :class:`PeriodState` is rejected.
    """
    return close_tax_year(closing_state(state))
