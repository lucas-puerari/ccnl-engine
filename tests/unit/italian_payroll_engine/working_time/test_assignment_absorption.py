"""Direct conditions of the annual award test for overtime absorption."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.assignment.rules import (
    assignment_absorption,
)
from italian_payroll_engine.working_time.types import OvertimeKind

_DAY = date(2026, 3, 10)
_EVENT = OvertimeEvent(_DAY, Decimal(1))


def _terms(variable: Decimal) -> HourlyTerms:
    ccnl = load_ccnl("sanita-aran")
    allowance = ccnl.levels[0].fixed_allowances[0]
    local = allowance.model_copy(update={"code": "assignment_variable"})
    chain = MonthlyPayChain(
        Decimal(2076), Decimal(0), ((local, variable), (allowance, Decimal(10)))
    )
    return HourlyTerms(
        ccnl=ccnl,
        chain=chain,
        level_code="PROFESSIONISTI",
        roles=frozenset({"incarico_medio"}),
    )


@pytest.mark.parametrize(
    "change",
    [
        {"ccnl": None},
        {"chain": None},
        {"level_code": "SUPPORTO"},
        {"roles": None},
        {"roles": frozenset({"incarico_elevato"})},
    ],
)
def test_only_configured_assignment_can_absorb_the_hour(
    change: dict[str, object],
) -> None:
    """The option leaves ordinary hours unchanged outside its scope."""
    terms = replace(_terms(Decimal(100)), **change)  # type: ignore[arg-type]
    assert assignment_absorption(_EVENT, terms) == (terms, None)


@pytest.mark.parametrize(
    "event",
    [
        replace(_EVENT, event_date=date(2025, 10, 27)),
        replace(_EVENT, kind=OvertimeKind.SUPPLEMENTARY),
    ],
)
def test_uncovered_dates_or_kinds_fall_through(event: OvertimeEvent) -> None:
    """An out-of-scope hour keeps its usual rate and pay."""
    terms = _terms(Decimal(100))
    assert assignment_absorption(event, terms) == (terms, None)


def test_exact_threshold_is_not_absorbed_and_does_not_inflate_hourly_rate() -> None:
    """At EUR 5,000 the event stays paid, omitting only the assignment variable."""
    terms = _terms(Decimal(1000) / 13)
    hourly, decision = assignment_absorption(_EVENT, terms)
    assert decision is None
    assert hourly.chain is not None
    assert [v for _, v in hourly.chain.allowances] == [Decimal(10)]


def test_certified_explicit_call_out_is_not_absorbed() -> None:
    """The declared multiplier only overrides absorption, not the hourly pay basis."""
    terms = _terms(Decimal(100))
    hourly, decision = assignment_absorption(
        replace(_EVENT, multiplier=Decimal("1.30")), terms
    )
    assert decision is None
    assert hourly.chain is not None
    assert [v for _, v in hourly.chain.allowances] == [Decimal(10)]


def test_strictly_higher_assignment_absorbs_cash_earnings() -> None:
    """EUR 4,000 plus 13 times EUR 100 gives the documented zero decision."""
    _, decision = assignment_absorption(_EVENT, _terms(Decimal(100)))
    assert decision is not None
    assert decision.amount == 0
    assert decision.inputs["annual_award"] == 5300
    assert decision.source is not None


def test_the_decision_names_the_overtime_its_rule_and_the_hours() -> None:
    """A final zero on the overtime capability."""
    terms = _terms(Decimal(100))

    _, decision = assignment_absorption(_EVENT, terms)

    assert decision is not None
    assert (decision.capability, decision.status) == (
        "overtime",
        CalculationStatus.FINAL,
    )
    assert decision.rule == terms.rule_of(
        "work_rules.time_supplements.overtime_assignment_absorption"
    )
    assert decision.inputs["hours"] == Decimal(1)
