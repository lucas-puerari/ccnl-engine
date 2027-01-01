"""Decision records preserve the facts and rule identities used by a run."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import ApprenticeshipScaling
from italian_payroll_engine.decision.rules import (
    apprenticeship_scaling_decision,
    contract_decisions,
    contract_decisions_for_run,
    pdr_decision,
    worker_category_decision,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules


def test_worker_category_records_declared_category_and_year() -> None:
    """An open level records the declared category and fallback rule version."""
    ccnl = load_ccnl("servizi-postali-appalto-fise").model_copy(
        update={"ruleset": None}
    )
    decision = worker_category_decision(
        ccnl, ccnl.level_by_code("2"), "impiegato", WorkerCategory.IMPIEGATO, 2026
    )
    assert decision is not None
    assert decision.capability == "worker_category"
    assert decision.reason_code == "declared"
    assert decision.rule_version == "2026"
    assert decision.inputs == {
        "category": "impiegato",
        "declared": "impiegato",
        "level": "2",
    }


def test_worker_category_records_fixed_level() -> None:
    """A fixed-category level identifies the level as the source."""
    ccnl = load_ccnl("commercio-confcommercio")
    decision = worker_category_decision(
        ccnl, ccnl.level_by_code("Q"), None, WorkerCategory.QUADRO, 2026
    )
    assert decision is not None
    assert decision.reason_code == "fixed_by_level"


def test_scaling_records_components_and_cap() -> None:
    """The trace lists both component groups and the net cap reduction."""
    ccnl = load_ccnl("commercio-confcommercio").model_copy(update={"ruleset": None})
    scaling = ApprenticeshipScaling(
        Decimal("0.8"),
        ("base_salary", "allowance"),
        ("seniority", "other"),
        Decimal(50),
    )
    decision = apprenticeship_scaling_decision(ccnl, scaling, 2026)
    assert decision is not None
    assert decision.capability == "apprenticeship_scaling"
    assert decision.rule_version == "2026"
    assert decision.inputs == {
        "percentage": Decimal("0.8"),
        "scaled": "base_salary,allowance",
        "unscaled": "seniority,other",
        "net_cap_reduction": Decimal(50),
    }


def test_scaling_omits_zero_cap_and_marks_empty_components() -> None:
    """No unscaled components is represented by none, with no cap entry."""
    ccnl = load_ccnl("commercio-confcommercio")
    decision = apprenticeship_scaling_decision(
        ccnl, ApprenticeshipScaling(Decimal("0.8"), ("base_salary",), ()), 2026
    )
    assert decision is not None
    assert decision.inputs == {
        "percentage": Decimal("0.8"),
        "scaled": "base_salary",
        "unscaled": "none",
    }


def test_pdr_splits_eligible_and_ordinary_amounts() -> None:
    """The ordinary amount is the base less the eligible amount."""
    rules = load_variable_pay_rules(2026).pdr.model_copy(update={"ruleset": None})
    decision = pdr_decision(Decimal(100), Decimal(60), Decimal(3), rules, 2026)
    assert decision is not None
    assert decision.rule == "pdr"
    assert decision.rule_version == "2026"
    assert decision.reason_code == "substitute_tax_applied"
    assert decision.inputs == {
        "eligible_amount": Decimal(60),
        "ordinary_amount": Decimal(40),
    }
    assert decision.amount == Decimal(3)


def test_pdr_records_exhausted_limit() -> None:
    """A routed bonus with no eligibility has reached the annual limit."""
    rules = load_variable_pay_rules(2026).pdr
    decision = pdr_decision(Decimal(100), Decimal(0), Decimal(0), rules, 2026)
    assert decision is not None
    assert decision.reason_code == "annual_limit_reached"
    assert (
        decision.rule == rules.ruleset.id
        if rules.ruleset is not None
        else decision.rule == "pdr"
    )


def test_contract_records_its_component_decisions() -> None:
    """Contract decisions include the category and apprenticeship scaling."""
    ccnl = load_ccnl("servizi-postali-appalto-fise").model_copy(
        update={"ruleset": None}
    )
    level = ccnl.level_by_code("2")
    seniority = worker_category_decision(
        ccnl, level, None, WorkerCategory.IMPIEGATO, 2026
    )
    assert seniority is not None
    scaling = ApprenticeshipScaling(Decimal("0.8"), ("base_salary",), ())
    decisions = contract_decisions(
        ccnl, level, "impiegato", WorkerCategory.IMPIEGATO, seniority, 2026, scaling
    )
    assert len(decisions) == 3
    assert decisions[0].inputs["declared"] == "impiegato"
    assert decisions[0].rule_version == "2026"
    assert decisions[2].rule_version == "2026"
    assert decisions[2].inputs["percentage"] == Decimal("0.8")


def test_contract_records_declared_completion_date() -> None:
    """A completed apprenticeship records its qualified level and end date."""
    ccnl = load_ccnl("commercio-confcommercio").model_copy(update={"ruleset": None})
    level = ccnl.level_by_code("4")
    seniority = worker_category_decision(
        ccnl, level, None, WorkerCategory.IMPIEGATO, 2026
    )
    assert seniority is not None
    apprentice = Apprentice(
        months_elapsed=48, track="livelli_2_5", training_ends_on=date(2025, 12, 31)
    )
    decisions = contract_decisions(
        ccnl,
        level,
        None,
        None,
        seniority,
        2026,
        contract_type=apprentice,
        competence=date(2026, 1, 1),
    )
    completion = decisions[-1]
    assert completion.capability == "base_salary"
    assert completion.rule_version == "2026"
    assert completion.inputs == {
        "destination_level": "4",
        "training_ends_on": "2025-12-31",
    }


def test_pdr_uses_supplied_ruleset_identity() -> None:
    """An identified ruleset takes precedence over the fallback year."""
    identity = load_ccnl("commercio-confcommercio").ruleset
    assert identity is not None
    rules = load_variable_pay_rules(2026).pdr.model_copy(update={"ruleset": identity})
    decision = pdr_decision(Decimal(100), Decimal(60), Decimal(3), rules, 2026)
    assert decision is not None
    assert (decision.rule, decision.rule_version) == (identity.id, identity.version)


def test_contract_records_derived_completion() -> None:
    """A 36-month track begun in 2022 ends in 2024 without suspensions."""
    ccnl = load_ccnl("commercio-confcommercio")
    level = ccnl.level_by_code("4")
    seniority = worker_category_decision(
        ccnl, level, None, WorkerCategory.IMPIEGATO, 2026
    )
    assert seniority is not None
    apprentice = Apprentice(48, track="livelli_2_5", suspension_days=())
    decisions = contract_decisions(
        ccnl,
        level,
        None,
        None,
        seniority,
        2026,
        contract_type=apprentice,
        competence=date(2026, 1, 1),
        hired_on=date(2022, 1, 1),
    )
    assert decisions[-1].inputs == {
        "destination_level": "4",
        "training_ends_on": "derived_from_suspensions",
    }


def test_run_records_context_category_scaling_and_year() -> None:
    """The run passes its resolved category, scaling and competence year."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    scaling = ApprenticeshipScaling(Decimal("0.8"), ("base_salary",), ())
    ctx = replace(
        ctx,
        contract=replace(ctx.contract, ccnl=ccnl),
        worker_category=WorkerCategory.IMPIEGATO,
        apprenticeship=scaling,
    )
    seniority = worker_category_decision(
        ccnl, ctx.contract.level, None, WorkerCategory.IMPIEGATO, 2026
    )
    assert seniority is not None
    decisions = contract_decisions_for_run(ctx, seniority)
    assert len(decisions) == 3
    assert decisions[0].inputs["category"] == "impiegato"
    assert decisions[0].rule_version == "2026"
    assert decisions[-1].inputs["percentage"] == Decimal("0.8")
    assert decisions[-1].rule_version == "2026"


def test_run_records_completed_apprentice() -> None:
    """A converted request retains the original apprentice completion decision."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        contract_type=Apprentice(
            48, track="livelli_2_5", training_ends_on=date(2025, 12, 31)
        ),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    seniority = worker_category_decision(
        ctx.contract.ccnl, ctx.contract.level, None, WorkerCategory.IMPIEGATO, 2026
    )
    assert seniority is not None
    decisions = contract_decisions_for_run(ctx, seniority)
    assert decisions[-1].capability == "base_salary"
    assert decisions[-1].inputs["training_ends_on"] == "2025-12-31"


def test_a_run_without_a_bonus_has_no_pdr_decision() -> None:
    """Nothing routed to the substitute tax records nothing."""
    rules = load_variable_pay_rules(2026).pdr

    assert pdr_decision(Decimal(0), Decimal(0), Decimal(0), rules, 2026) is None
