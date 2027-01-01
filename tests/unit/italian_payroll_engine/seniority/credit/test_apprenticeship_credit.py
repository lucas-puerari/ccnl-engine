"""A retained apprentice reaches the first increment on fractional credit.

For a 36-month apprenticeship, 36 * 0.65 = 23.4 months. At retention
on 1 January 2025 the increment is EUR 0; after one completed month,
23.4 + 1 = 24.4 >= 24, so February pays one level-2 increment of
EUR 21.59. With no credit the first increment would pay in January 2027.
The production agreement is left unchanged: the rule is copied in memory.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.seniority.credit.rules import credited_increment_months
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.services import run_seniority
from tests.unit.italian_payroll_engine.compensation.element.builders import (
    CHAIN_SENIORITY,
    CHAIN_WORKER,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_ORIGINAL = load_ccnl("metalmeccanico-confapi")
_RULES = _ORIGINAL.parameters.seniority_increments.model_copy(
    update={"apprenticeship_credit_share": Decimal("0.65")}
)
_CCNL = _ORIGINAL.model_copy(
    update={
        "parameters": _ORIGINAL.parameters.model_copy(
            update={"seniority_increments": _RULES}
        )
    }
)
_RETENTION = date(2025, 1, 1)


def _request(duration: int | None) -> PeriodCalculationRequest:
    fact = SeniorityFact(
        0,
        _RETENTION,
        SenioritySource.EMPLOYER_RECORDS,
        apprenticeship_months=duration,
    )
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=EmploymentPeriod(_RETENTION),
            seniority=fact,
            contract_type=Permanent(),
            roles=frozenset(),
            held_roles=frozenset(),
        ),
    )


def _amount(day: date, duration: int | None) -> Decimal:
    request = _request(duration)
    months = request.seniority.months_in_month(day.year, day.month)  # type: ignore[union-attr]
    credited = credited_increment_months(months, _RULES, request)
    chain, _ = _resolve_chain(
        _CCNL,
        _CCNL.level_by_code("2"),
        Permanent(),
        day,
        worker=CHAIN_WORKER,
        service=replace(
            CHAIN_SENIORITY,
            months=months,
            increment_months=-1 if credited is None else credited,
        ),
    )
    return chain.seniority


def test_fractional_credit_moves_first_increment_to_february() -> None:
    """EUR 0 in January and EUR 21.59 in February; no credit delays two years."""
    assert _amount(_RETENTION, 36) == Decimal(0)
    assert _amount(date(2025, 2, 1), 36) == Decimal("21.59")
    assert _amount(date(2025, 2, 1), 0) == Decimal(0)
    assert _amount(date(2027, 1, 1), 0) == Decimal("21.59")


def test_initial_training_months_are_excluded_from_credit() -> None:
    """A 36-month term credits 12 months; a shorter term cannot subtract service."""
    rules = _RULES.model_copy(
        update={
            "apprenticeship_credit_share": Decimal(1),
            "apprenticeship_credit_excluded_months": 24,
        }
    )
    assert credited_increment_months(12, rules, _request(36)) == 24
    assert credited_increment_months(12, rules, _request(24)) == 12
    assert credited_increment_months(12, rules, _request(18)) == 12


def test_unknown_duration_is_noticed_and_apprentices_do_not_get_credit() -> None:
    """An absent duration counts the service alone and names the fact.

    Current apprentices have no credited step.
    """
    request = _request(None)
    assert credited_increment_months(1, _RULES, request) == 1
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=_CCNL,
                level=_CCNL.level_by_code("2"),
                tctx=SimpleNamespace(competence=date(2025, 2, 1), pay=date(2025, 2, 1)),
            ),
            request=request,
            worker_category=None,
            chain=SimpleNamespace(seniority=Decimal(0)),
            regular_chain=SimpleNamespace(seniority_by_category=False),
        ),
    )
    run = run_seniority(ctx)
    assert not run.missing
    assert run.apprenticeship_missing
    issue = run.issue()
    assert issue is not None
    assert issue.fact == "apprenticeship_months"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert not issue.blocks
    assert run.months == 1
    apprentice = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            seniority=request.seniority,
            contract_type=Apprentice(1),
            roles=frozenset(),
            held_roles=frozenset(),
        ),
    )
    assert credited_increment_months(1, _RULES, apprentice) == 1
