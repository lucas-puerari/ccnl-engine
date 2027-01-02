"""Unpaid overseas pay must not alter other runs' pension and tax bases."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.personal_withholding.foreign.services import (
    _applies,
    foreign_salary_decision,
    foreign_salary_due,
    foreign_salary_issue,
    reduce_foreign_salary,
)
from italian_payroll_engine.run.types import RunKind
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(
    *,
    rule: bool,
    abroad: bool,
    kind: RunKind,
    monthly: Decimal | None = Decimal("120.00"),
) -> RunContext:
    """Set only the overseas salary facts read by the rule.

    Returns:
        Minimal run context for the salary reduction switch.
    """
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    parameters=SimpleNamespace(
                        foreign_iis_deduction=object() if rule else None
                    )
                )
            ),
            request=SimpleNamespace(
                foreign_service=abroad, foreign_iis_monthly=monthly
            ),
            run_kind=kind,
        ),
    )


def test_deduction_requires_overseas_service_and_rule() -> None:
    """A stated EUR 120 is not removed for a domestic or extra-month run."""
    assert _applies(_ctx(rule=True, abroad=True, kind=RunKind.REGULAR))
    assert not _applies(_ctx(rule=False, abroad=True, kind=RunKind.REGULAR))
    assert not _applies(_ctx(rule=True, abroad=False, kind=RunKind.REGULAR))
    assert not _applies(_ctx(rule=True, abroad=True, kind=RunKind.THIRTEENTH))


def test_missing_amount_defaults_to_zero() -> None:
    """An applicable clause without a declared amount has no reduction yet."""
    ctx = _ctx(rule=True, abroad=True, kind=RunKind.REGULAR, monthly=None)
    assert foreign_salary_due(ctx) == Decimal(0)


def test_declared_amount_is_not_reversed() -> None:
    """EUR 120 unpaid cash is a positive reduction, not a net deduction."""
    assert foreign_salary_due(
        _ctx(rule=True, abroad=True, kind=RunKind.REGULAR)
    ) == Decimal("120.00")
    assert foreign_salary_due(_ctx(rule=False, abroad=True, kind=RunKind.REGULAR)) == 0
    assert foreign_salary_due(_ctx(rule=True, abroad=False, kind=RunKind.REGULAR)) == 0


_FOREIGN = "personal monthly amount"


def _abroad(monthly: Decimal | None = None) -> RunContext:
    return run_context(
        "universita-aran", "CEL", foreign_service=True, foreign_iis_monthly=monthly
    )


def test_an_unstated_amount_abroad_is_asked_for() -> None:
    """The clause is cited; a stated amount and a domestic run ask nothing."""
    issue = foreign_salary_issue(_abroad())

    assert issue is not None
    assert (issue.code, issue.fact, issue.status) == (
        "foreign_iis_unknown",
        "foreign_iis_monthly",
        CalculationStatus.INCOMPLETE,
    )
    assert _FOREIGN in issue.message
    assert (issue.capability, issue.blocks) == ("base_salary", True)
    assert foreign_salary_issue(_abroad(Decimal(120))) is None
    assert foreign_salary_issue(run_context("universita-aran", "CEL")) is None


def test_the_amount_leaves_cash_and_stays_in_pension_and_severance_bases() -> None:
    """120 off the base salary, 120 back into the INPS and TFR bases."""
    ctx = _abroad(Decimal(120))
    totals = run_events(ctx).totals

    reduced, adjusted = reduce_foreign_salary(ctx, totals)

    assert reduced.chain.base == ctx.chain.base - 120
    assert adjusted.inps_base == totals.inps_base + 120
    assert adjusted.tfr_base == totals.tfr_base + 120
    assert adjusted.irpef_base == totals.irpef_base
    (decision,) = foreign_salary_decision(ctx)
    assert (decision.reason_code, decision.amount) == (
        "foreign_salary_reduced",
        Decimal(120),
    )
    assert decision.inputs == {"historic_monthly_amount": "120"}
    clause = ctx.contract.ccnl.parameters.foreign_iis_deduction
    assert clause is not None
    assert (decision.capability, decision.status) == (
        "base_salary",
        CalculationStatus.FINAL,
    )
    assert (decision.rule, decision.rule_version, decision.source) == (
        "parameters.foreign_iis_deduction",
        "2026",
        clause.location,
    )


def test_without_the_amount_nothing_changes() -> None:
    """No reduction and no decision."""
    ctx = _abroad()
    totals = run_events(ctx).totals

    assert reduce_foreign_salary(ctx, totals) == (ctx, totals)
    assert foreign_salary_decision(ctx) == ()


@pytest.mark.parametrize("located", [True, False], ids=["article", "contract"])
def test_the_request_cites_the_clause(*, located: bool) -> None:
    """The section of the clause, or the contract when it has no location."""
    ctx = _abroad()
    clause = ctx.contract.ccnl.parameters.foreign_iis_deduction
    assert clause is not None
    assert clause.location is not None
    section = clause.location.section
    assert section
    if not located:
        bare = clause.model_copy(update={"location": None})
        parameters = ctx.contract.ccnl.parameters.model_copy(
            update={"foreign_iis_deduction": bare}
        )
        ccnl = ctx.contract.ccnl.model_copy(update={"parameters": parameters})
        ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))

    issue = foreign_salary_issue(ctx)

    assert issue is not None
    assert issue.message == (
        "state foreign_iis_monthly, the historic personal monthly amount "
        f"({section if located else 'contract'})"
    )
