"""Base-stage decisions of a domestic employer outside tax withholding."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.capability.rule.services import contract_rules
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    WeeklyHours,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.period.decision.services import (
    _base_salary,
    _irpef,
    _tax_version,
    _tfr,
    base_stage_decisions,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import RunAmounts, run_amounts
from italian_payroll_engine.run.types import PeriodId


def test_non_agent_reports_contributions_and_tfr_but_no_irpef_stage() -> None:
    """DPR 600/1973 art. 23: households contribute but do not withhold IRPEF."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="lavoro-domestico-convivente",
            level_code="A",
            employer=EmployerProfile(headcount=Headcount(1)),
            weekly_hours=WeeklyHours(Decimal(40)),
            contributable_hours=ContributableHours(Decimal(100)),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    totals = variable_events(ctx)[0]
    decisions = base_stage_decisions(ctx, totals, run_amounts(ctx, totals))
    assert tuple(decision.capability for decision in decisions) == (
        "base_salary",
        "inps_employee",
        "inps_employer",
        "tfr",
    )
    # INPS 2026 domestic band for over 24 weekly hours: EUR 0.31 per paid hour.
    assert decisions[1].amount == Decimal("0.31") * 100


def _commercio(**facts: object) -> RunContext:
    """Resolve a March run of a level 4 of Commercio.

    Returns:
        The context of the run.
    """
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(50)),
        opening_state=PeriodState.zero(),
        **facts,  # type: ignore[arg-type]
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _amounts(ctx: RunContext) -> RunAmounts:
    return run_amounts(ctx, variable_events(ctx)[0])


_LEVEL_4 = {
    "level": "4",
    "run_kind": "regular",
    "minimum": Decimal("1257.46"),
    "seniority": Decimal(0),
    "allowances": Decimal("524.22"),
    "allowance_codes": "CONTINGENZA_EDR",
    "apprenticeship": "none",
}


def test_base_salary_of_a_full_month_names_the_salary_period_it_read() -> None:
    """EUR 1,257.46 of minimum plus EUR 524.22 of contingenza is EUR 1,781.68."""
    ctx = _commercio()
    decision = _base_salary(ctx)
    rule_id, provenance = contract_rules(ctx)["base_salary"][0]
    assert decision.capability == "base_salary"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "pay_chain_applied"
    assert (decision.rule, decision.rule_version) == (rule_id, "2026.2")
    assert ".base_salary[2025-11-01]" in decision.rule
    assert provenance is not None
    assert decision.source == getattr(provenance, "location", None) is not None
    assert dict(decision.inputs) == _LEVEL_4
    assert decision.amount == Decimal("1781.68")


def test_base_salary_without_a_rule_to_prorate_is_provisional() -> None:
    """A part month the CCNL cannot prorate carries no amount."""
    ctx = _commercio()
    span = (date(2026, 3, 10), date(2026, 3, 31))
    ctx = replace(ctx, proration=replace(ctx.proration, span=span, proration=None))
    decision = _base_salary(ctx)
    assert decision.status is CalculationStatus.PROVISIONAL
    assert decision.reason_code == "partial_month_rule_missing"
    assert decision.amount is None
    assert decision.inputs["employed_from"] == "2026-03-10"


def test_base_salary_of_an_apprentice_points_to_the_scaling() -> None:
    """A percentage apprenticeship scales the pay in a decision of its own."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code="3",
        employer=EmployerProfile(headcount=Headcount(5)),
        opening_state=PeriodState.zero(),
        contract_type=Apprentice(months_elapsed=10, track="gruppo_1"),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert _base_salary(ctx).inputs["apprenticeship"] == "apprenticeship_scaling"


def test_base_salary_lists_every_allowance_code() -> None:
    """Two allowances are listed with their codes, separated by a comma."""
    ctx = _commercio()
    chain = replace(ctx.chain, allowances=ctx.chain.allowances * 2)
    decision = _base_salary(replace(ctx, chain=chain))
    assert decision.inputs["allowance_codes"] == "CONTINGENZA_EDR,CONTINGENZA_EDR"
    assert decision.inputs["allowances"] == Decimal("1048.44")


def test_a_ccnl_without_ruleset_is_versioned_by_the_year(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Without a salary rule listed, the CCNL itself is named, with no source."""
    ctx = _commercio()
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    assert _base_salary(ctx).rule_version == "2026"
    monkeypatch.setattr(
        "italian_payroll_engine.period.decision.services.contract_rules",
        lambda _ctx: {"base_salary": ()},
    )
    decision = _base_salary(ctx)
    assert decision.rule == "ccnl/commercio-confcommercio"
    assert decision.rule_version == "2026"
    assert decision.source is None


def test_tax_rules_are_versioned_by_their_ruleset_or_their_year() -> None:
    """The 2026 rules of the sector are in their first version."""
    rules = _commercio().contract.year_rules
    assert _tax_version(rules) == "2026.1"
    assert _tax_version(rules.model_copy(update={"ruleset": None})) == "2026"


def test_tfr_decision_records_the_quota_and_the_ivs_taken_off_it() -> None:
    """EUR 1,781.68 over 13.5 is 131.98, less 0.5% of 1,782 (8.91): 123.07."""
    ctx = _commercio()
    decision = _tfr(ctx, variable_events(ctx)[0], _amounts(ctx))
    assert (decision.capability, decision.reason_code) == ("tfr", "accrued")
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule == "tax/2026/terziario:tfr"
    assert decision.rule_version == "2026.1"
    assert decision.source is not None
    assert dict(decision.inputs) == {
        "base": Decimal("1781.68"),
        "in_kind": Decimal(0),
        "accrual_divisor": Decimal("13.5"),
        "quota": Decimal("131.98"),
        "additional_ivs_base": Decimal(1782),
        "additional_ivs_rate": Decimal("0.005"),
        "additional_ivs_deduction": Decimal("8.91"),
        "treasury_fund": "unknown",
        "account": "tfr_accrual",
        "fund_share": Decimal(0),
    }
    assert decision.amount == Decimal("123.07")


def test_tfr_base_adds_the_events_that_enter_it() -> None:
    """EUR 100 of events are added to the EUR 1,781.68 of the month."""
    ctx = _commercio()
    totals = replace(variable_events(ctx)[0], tfr_base=Decimal(100))
    assert _tfr(ctx, totals, _amounts(ctx)).inputs["base"] == Decimal("1881.68")


@pytest.mark.parametrize(("treasury", "text"), [(True, "true"), (False, "false")])
def test_tfr_says_whether_it_goes_to_the_treasury_fund(
    *, treasury: bool, text: str
) -> None:
    """A stated destination is recorded in lower case."""
    ctx = _commercio()
    run = _amounts(ctx)
    tfr = replace(run.amounts.tfr, treasury_fund=treasury)
    run = replace(run, amounts=replace(run.amounts, tfr=tfr))
    decision = _tfr(ctx, variable_events(ctx)[0], run)
    assert decision.inputs["treasury_fund"] == text


@pytest.mark.parametrize(
    ("public", "rate", "key", "value"),
    [
        (PublicEndOfService.TFR_INPS, "0.069", "accrual_rate", "0.069"),
        (PublicEndOfService.TFR_INPS, None, "accrual_divisor", "13.5"),
        (None, "0.069", "accrual_divisor", "13.5"),
    ],
)
def test_only_the_tfr_at_inps_accrues_by_the_public_rate(
    public: PublicEndOfService | None, rate: str | None, key: str, value: str
) -> None:
    """DPCM 20 dicembre 1999: the rate applies to the TFR accrued at INPS."""
    ctx = _commercio()
    run = _amounts(ctx)
    rules = ctx.contract.year_rules
    terms = rules.tfr.model_copy(
        update={"public_rate": None if rate is None else Decimal(rate)}
    )
    rules = rules.model_copy(update={"tfr": terms})
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=rules))
    tfr = replace(run.amounts.tfr, public=public)
    run = replace(run, amounts=replace(run.amounts, tfr=tfr))
    inputs = _tfr(ctx, variable_events(ctx)[0], run).inputs
    assert inputs[key] == Decimal(value)
    assert len({"accrual_rate", "accrual_divisor"} & set(inputs)) == 1


@pytest.mark.parametrize(
    ("ordinary", "reason"),
    [
        ("0.50", "withheld"),
        ("0", "nothing_due"),
        ("-0.50", "refunded"),
    ],
)
def test_irpef_reason_follows_the_sign_of_the_withholding(
    ordinary: str, reason: str
) -> None:
    """A positive amount is withheld, a negative one refunded."""
    ctx = _commercio()
    run = _amounts(ctx)
    computation = replace(run.tax_computation, ordinary_tax=Decimal(ordinary))
    decision = _irpef(ctx, replace(run, tax_computation=computation))
    assert decision.reason_code == reason
    assert decision.amount == Decimal(ordinary)


def test_irpef_decision_records_the_annual_tax_and_its_credits() -> None:
    """The annual components, the slots and the credit decisions netted with it."""
    ctx = _commercio()
    run = _amounts(ctx)
    decision = _irpef(ctx, run)
    assert decision.capability == "irpef"
    assert decision.rule == "tax/2026/terziario:irpef_brackets"
    assert decision.rule_version == "2026.1"
    computation = run.tax_computation
    assert dict(decision.inputs) == {
        "projected_taxable": run.amounts.projected_taxable,
        **{c.name: c.amount for c in computation.components},
        "withholding_due": computation.withholding_due,
        "withholding_slots": "14",
        "decisions": "ulteriore_detrazione_lavoro,trattamento_integrativo",
    }
    assert decision.amount == computation.ordinary_tax


def test_irpef_without_projection_or_credits_says_none() -> None:
    """Nothing recorded is written as none."""
    ctx = _commercio()
    run = _amounts(ctx)
    run = replace(
        run, amounts=replace(run.amounts, projected_taxable=None, decisions=())
    )
    inputs = _irpef(ctx, run).inputs
    assert inputs["projected_taxable"] == "none"
    assert inputs["decisions"] == "none"
