"""Clauses and context of a leave a public administration pays, for the unit tests.

The worker is a nurse of Comparto Sanità on 2,298.21 a month, March 2026: a day
is 1/26, so the five of a week are 441.95, and an hour 1/156.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING, Any, NamedTuple

from italian_payroll_engine.absence.insured.public.models import (
    EmployerPaidLeave,
    PublicLeave,
)
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.terms.services import event_hourly_terms
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.event.handlers import EventEffect
    from italian_payroll_engine.inputs import FixedTerm

WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
BORN = date(2025, 6, 1)
#: Path of the rule a leave the agreement pays cites.
PAID_BY_CLAUSE = "ccnl/sanita-aran:work_rules.insured_absence.employer_paid"


def clause(leave: PublicLeave, **values: Any) -> EmployerPaidLeave:  # noqa: ANN401
    """Return a clause that pays ``leave`` whole, with ``values`` in place.

    Returns:
        The clause, with the source of one of Comparto Sanità.
    """
    work = load_ccnl("sanita-aran").work_rules
    assert work is not None
    assert work.insured_absence is not None
    source = work.insured_absence.employer_paid[0].provenance
    return EmployerPaidLeave.model_validate({
        "leave": leave,
        "share": Decimal(1),
        "provenance": source.model_dump(),
        **values,
    })


def excluding(*codes: str) -> dict[str, Any]:
    """Return the value of ``not_paid`` that leaves ``codes`` out of a leave.

    Returns:
        The codes with the source of one of the clauses of Comparto Sanità.
    """
    source = clause(PublicLeave.MATERNITY).provenance
    return {"codes": codes, "provenance": source.model_dump()}


#: An allowance of the nurse, 87.79 a month: a day of it is 3.38.
NURSING = "IND_SPECIFICITA_INFERMIERISTICA"


def section(rule: EmployerPaidLeave) -> str | None:
    """Return the article ``rule`` cites.

    Returns:
        The section of its source.
    """
    return present(rule.provenance.location).section


@cache
def context(
    ccnl_id: str = "sanita-aran",
    level: str = "PROFESSIONISTI",
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    month: int = 3,
    *,
    contract: FixedTerm | None = None,
    hours_worked: int | None = None,
) -> _EventHandlerCtx:
    """Return the opening context for an insured event, normally of the nurse.

    Returns:
        The handler context with the insured and hourly terms of the request.
    """
    hired = date(2020, 1, 1)
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        category=category,
        contract_type=contract or Permanent(),
        ordinary_hours_worked=(
            None if hours_worked is None else ContributableHours(Decimal(hours_worked))
        ),
        roles=frozenset({"infermiere"}) if ccnl_id == "sanita-aran" else frozenset(),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employer=EmployerProfile(headcount=Headcount(20)),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        run=PayrollRun.regular(2026, month),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    return _EventHandlerCtx(
        evt_id="evt0",
        cp=ctx.cp,
        payment_date=request.payment_date,
        resolver=ctx.resolver,
        context=ctx.policy_context,
        fringe_threshold=fringe_threshold_of(
            ctx.var_pay_rules.fringe_benefit,
            ctx.var_pay_rules.year,
            with_children=None,
            missing_fact=None,
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        hourly=event_hourly_terms(ctx),
        insured=insured_terms(ctx),
    )


def no_hourly_base() -> _EventHandlerCtx:
    """Return the context of a run whose hourly pay cannot be derived.

    Returns:
        The context without the terms of the hour.
    """
    return replace(context(), hourly=HourlyTerms())


class Posted(NamedTuple):
    """What a handler returns, in values a test can state.

    Attributes:
        lines: Suffix, amount and units of each item.
        decision: Capability, reason, path of the rule and amount.
        inputs: Inputs of the decision, as text.
        source: Section the decision cites.
        issues: Code and capability of each issue.
        outside_tfr: What the TFS and TFR base loses.
        figurative: Lost pay in the base of the credit fund.
    """

    lines: list[tuple[str, str, str]]
    decision: tuple[str, str, str, str] | None
    inputs: dict[str, str]
    source: str | None
    issues: list[tuple[str, str | None]]
    outside_tfr: Decimal
    figurative: Decimal


def run_handler(
    handler: Callable[..., EventEffect],
    event: object,
    *clauses: EmployerPaidLeave,
    ctx: _EventHandlerCtx | None = None,
    **terms: Any,  # noqa: ANN401
) -> EventEffect:
    """Return the effect ``handler`` gives ``event`` for the nurse.

    Args:
        handler: Handler of a leave the administration pays.
        event: The leave.
        clauses: The clauses of the agreement.
        ctx: The context, that of :func:`context` by default.
        terms: Fields of the ``InsuredTerms`` to replace.

    Returns:
        The effect.
    """
    ctx = ctx or context()
    insured = replace(present(ctx.insured), **terms)
    payer = replace(present(insured.public), clauses=clauses)
    return handler(event, ctx, insured, payer)


def posted(effect: EventEffect) -> Posted:
    """Return the values of ``effect``.

    Returns:
        Its lines, its only decision, its issues and its bases.
    """
    (decision,) = effect.decisions or (None,)
    source = None if decision is None else decision.source
    return Posted(
        [
            (
                item.item_id.rsplit("_", 1)[-1],
                str(item.amount),
                str(getattr(item, "absence_days", None)),
            )
            for item in effect.items
        ],
        None
        if decision is None
        else (
            decision.capability,
            decision.reason_code,
            str(decision.rule),
            str(decision.amount),
        ),
        {} if decision is None else {k: str(v) for k, v in decision.inputs.items()},
        None if source is None else source.section,
        [(issue.code, issue.capability) for issue in effect.issues],
        effect.tfr_delta,
        effect.figurative_pay,
    )
