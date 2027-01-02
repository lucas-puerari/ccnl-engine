"""TFR-only membership under D.Lgs. 252/2005 art. 8 c. 1."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.pension_fund.decision.services import pension_terms
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import PensionFundTerms
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_tfr_only_has_no_employer_or_fixed_contribution() -> None:
    """Art. 8 c. 1: TFR alone owes zero euros; art. 2095 names the category."""
    ccnl = load_ccnl("commercio-confcommercio")
    energy_fund = load_ccnl("energia-petrolio-confindustria").parameters.employer_funds[
        0
    ]
    fund = ccnl.parameters.employer_funds[0].model_copy(
        update={
            "young_member_rate": ccnl.parameters.employer_funds[0].rate,
            "erc_holder_rate": ccnl.parameters.employer_funds[0].rate,
            "pre_1996_rate": energy_fund.pre_1996_rate,
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(update={"employer_funds": (fund,)})
        }
    )
    day = date(2026, 5, 1)
    rules = ComplementaryPensionRules(
        deduction_cap=Decimal("5164.57"), solidarity_rate=Decimal("0.10")
    )
    enrolment = PensionFundEnrolment(
        fund_code="FONTE", employee_rate=Decimal(0), tfr_to_fund=True
    )
    request = SimpleNamespace(
        pension_fund=enrolment,
        contract_type=Permanent(),
        level_code="4",
        roles=None,
        employment_period=None,
        seniority=None,
        erc_amount=None,
        contribution_history=None,
    )
    runtime = SimpleNamespace(
        request=request,
        contract=SimpleNamespace(
            ccnl=ccnl,
            tctx=SimpleNamespace(competence=day),
            year_rules=SimpleNamespace(complementary_pension=rules),
            level=SimpleNamespace(code="4"),
        ),
        worker_category=None,
        chain=MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=()),
        run_kind=RunKind.REGULAR,
    )
    ctx = cast("RunContext", runtime)
    period = fund.rate.period_at(day)
    assert period is not None
    expected = PensionFundTerms(
        fund=fund,
        rate_period=period,
        employer_rate=Decimal(0),
        employee_rate=Decimal(0),
        employee_min_rate=fund.employee_min_rate.value_at(day)
        if fund.employee_min_rate is not None
        else None,
        tfr_to_fund=True,
        rules=rules,
        minimum_base=Decimal(1000),
        young_member_unknown=False,
        support_contract_unknown=True,
        erc_unknown=False,
    )
    assert pension_terms(ctx, Decimal(0)) == expected

    # With positive contributions, the synthetic pre-1996 rate is used.
    contributing = SimpleNamespace(**vars(request))
    contributing.pension_fund = replace(enrolment, employee_rate=Decimal("0.02"))
    contributing.contribution_history = ContributionHistory(date(1995, 12, 31))
    insured = cast(
        "RunContext", SimpleNamespace(**{**vars(runtime), "request": contributing})
    )
    terms = pension_terms(insured, Decimal(0))
    assert terms is not None
    assert terms.employer_rate == Decimal("0.02725")
    assert terms.pre_1996_unknown is False

    # Art. 2095 c.c.: a fund restricted to manual workers accepts an
    # explicitly stated manual worker, not an unknown category.
    restricted = fund.model_copy(
        update={"applies_to_categories": (WorkerCategory.OPERAIO,)}
    )
    restricted_ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"employer_funds": (restricted,)}
            )
        }
    )
    restricted_ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=ctx.request,
            contract=SimpleNamespace(
                ccnl=restricted_ccnl,
                tctx=ctx.contract.tctx,
                year_rules=ctx.contract.year_rules,
                level=ctx.contract.level,
            ),
            worker_category=WorkerCategory.OPERAIO,
            chain=ctx.chain,
            run_kind=ctx.run_kind,
        ),
    )
    assert pension_terms(restricted_ctx, Decimal(0)) == replace(
        expected, fund=restricted
    )
