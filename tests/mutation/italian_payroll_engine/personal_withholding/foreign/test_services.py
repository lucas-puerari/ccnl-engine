"""Unpaid overseas pay must not alter other runs' pension and tax bases."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.period import services as period_services
from italian_payroll_engine.personal_withholding.foreign.services import (
    _applies,
    foreign_salary_decision,
    foreign_salary_due,
    foreign_salary_issue,
    reduce_foreign_salary,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import RunKind
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext

#: Art. 84 c. 6 of the university agreement of 16 October 2008, p. 60.
_MONTHLY = Decimal("120.00")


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


@cache
def _real_run() -> tuple[RunContext, _EventTotals]:
    """Return the context and event totals of a March 2026 run abroad.

    A funzionario of ``universita-aran`` with EUR 120.00 of historic IIS.

    Returns:
        What the run hands to the salary reduction.
    """
    seen: list[tuple[RunContext, _EventTotals]] = []
    original = vars(period_services)["reduce_foreign_salary"]

    def keep(ctx: RunContext, totals: _EventTotals) -> tuple[RunContext, _EventTotals]:
        seen.append((ctx, totals))
        result: tuple[RunContext, _EventTotals] = original(ctx, totals)
        return result

    request = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 31),
        employment=Employment(
            ccnl_id="universita-aran",
            level_code="FUNZIONARIO",
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        employer=EMPLOYER,
        facts=PeriodFacts(foreign_service=True, foreign_iis_monthly=_MONTHLY),
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(period_services, "reduce_foreign_salary", keep)
        PayrollEngine.bundled().calculate_period(request)
    return seen[0]


def _unstated(ctx: RunContext) -> RunContext:
    return replace(ctx, request=replace(ctx.request, foreign_iis_monthly=None))


def test_the_unpaid_amount_leaves_the_salary_and_stays_in_the_bases() -> None:
    """The base loses 120.00, that the INPS and TFR bases get back."""
    ctx, totals = _real_run()

    reduced, adjusted = reduce_foreign_salary(ctx, totals)

    assert reduced == replace(
        ctx, chain=replace(ctx.chain, base=ctx.chain.base - _MONTHLY)
    )
    assert adjusted == replace(
        totals,
        inps_base=totals.inps_base + _MONTHLY,
        tfr_base=totals.tfr_base + _MONTHLY,
    )


def test_without_a_stated_amount_nothing_moves() -> None:
    """The salary is not reduced by a guess, and nothing is decided."""
    ctx, totals = _real_run()
    unstated = _unstated(ctx)

    assert reduce_foreign_salary(unstated, totals) == (unstated, totals)
    assert foreign_salary_decision(unstated) == ()


def test_the_reduction_is_traced_to_the_clause() -> None:
    """The decision holds the declared amount and the page of the clause."""
    ctx, _ = _real_run()
    rule = ctx.contract.ccnl.parameters.foreign_iis_deduction
    assert rule is not None

    assert foreign_salary_decision(ctx) == (
        CalculationDecision(
            capability="base_salary",
            status=CalculationStatus.FINAL,
            reason_code="foreign_salary_reduced",
            rule="parameters.foreign_iis_deduction",
            rule_version="2026",
            source=rule.location,
            inputs={"historic_monthly_amount": "120.00"},
            amount=_MONTHLY,
        ),
    )


def test_a_stated_amount_raises_no_issue() -> None:
    """The fact is there: nothing to ask."""
    ctx, _ = _real_run()

    assert foreign_salary_issue(ctx) is None


def test_the_missing_amount_is_asked_with_the_clause_it_serves() -> None:
    """The issue names the fact and the article of the agreement."""
    ctx, _ = _real_run()

    issue = foreign_salary_issue(_unstated(ctx))

    assert issue is not None
    assert (issue.code, issue.capability, issue.fact) == (
        "foreign_iis_unknown",
        "base_salary",
        "foreign_iis_monthly",
    )
    assert issue.status is CalculationStatus.INCOMPLETE
    assert "foreign_iis_monthly" in issue.message
    assert issue.message.endswith("(Art. 84 c. 6)")


def test_a_clause_without_a_located_source_is_called_the_contract() -> None:
    """No page nor article recorded: the message points at the contract."""
    ctx, _ = _real_run()
    ccnl = ctx.contract.ccnl
    parameters = ccnl.parameters.model_copy(
        update={
            "foreign_iis_deduction": RuleProvenance(status=ProvenanceStatus.MISSING)
        }
    )
    contract = replace(
        ctx.contract, ccnl=ccnl.model_copy(update={"parameters": parameters})
    )

    issue = foreign_salary_issue(_unstated(replace(ctx, contract=contract)))

    assert issue is not None
    assert issue.message.endswith("(contract)")
