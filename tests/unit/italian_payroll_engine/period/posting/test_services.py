"""Direct checks of period posting adjustments."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    SOMMA_ESENTE_RECOVERY,
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import ContributableHours, WeeklyHours
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome
from italian_payroll_engine.irpef.results import TaxComputation, TaxLineItem
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.posting.services import (
    _no_credits,
    _recovery_adjustment,
    post_run,
    run_credits,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.tax_credit.account.models import SommaEsenteAccount
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req
from tests.unit.italian_payroll_engine.ledger.test_services_cases import _amounts
from tests.unit.italian_payroll_engine.reconciliation.builders import ledger_entry


def _tax(annual: Decimal | None) -> TaxComputation:
    components = (
        ()
        if annual is None
        else (
            TaxLineItem(name="somma_esente", amount=annual, rule_id="r", fonte="law"),
            TaxLineItem(
                name="somma_esente_period",
                amount=Decimal(100),
                rule_id="r",
                fonte="law",
            ),
        )
    )
    return TaxComputation(
        ordinary_tax=Decimal(0),
        trattamento_integrativo=Decimal(0),
        withholding_due=Decimal(0),
        components=components,
    )


def test_non_agent_rejects_opening_tax_with_structured_feature() -> None:
    """An employer outside withholding cannot inherit withheld IRPEF."""
    opening = PeriodState.zero()
    tax = replace(opening.cash.tax, irpef=Decimal(1))
    opening = replace(opening, cash=replace(opening.cash, tax=tax))
    ctx = build_context(
        _req(3, opening=opening), bundled_repository(), bundled_policies()
    )
    with pytest.raises(InvalidInputError) as error:
        _no_credits(ctx)
    assert error.value.feature == "withholding_agent"


def test_post_run_records_delegated_union_dues_decision() -> None:
    """The stated delegation withholds ten euros and records its decision."""
    request = replace(
        _req(3, slug="gomma-plastica-federazione-gomma-plastica", level="F"),
        union_dues_amount=Decimal(10),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    result = post_run(ctx, _amounts(), ())
    assert tuple(
        d.amount for d in result.personal.decisions if d.capability == "union_dues"
    ) == (Decimal(10),)
    assert tuple(
        e.amount for e in result.personal.entries if "union_dues" in e.entry_id
    ) == (Decimal(10),)


def test_household_posting_has_no_tax_credits_or_recoveries() -> None:
    """DPR 600/1973 art. 23: households pay no credits or recoveries."""
    request = replace(
        _req(3, slug="lavoro-domestico-convivente", level="A", category=None),
        weekly_hours=WeeklyHours(Decimal(40)),
        contributable_hours=ContributableHours(Decimal(100)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    outcome = run_credits(ctx, _tax(None), None)
    assert outcome.somma.amount == 0
    assert outcome.somma.plan is None
    assert outcome.somma.entries == outcome.carried.entries == ()
    assert outcome.carried.remaining == ()


def test_withholding_cap_rebuilds_the_tax_posting_on_the_cash_left() -> None:
    """EUR 2,158.26 less EUR 2,100 unpaid leave and EUR 5.50 INPS leaves 52.76."""
    ctx = build_context(_req(3), bundled_repository(), bundled_policies())
    gross, absence, inps = Decimal("2158.26"), Decimal(2100), Decimal("5.50")
    requested_tax = Decimal(100)
    amounts = replace(
        _amounts(),
        monthly_gross=gross,
        inps_employee=inps,
        period_taxable=gross - absence - inps,
        period_irpef=requested_tax,
    )
    deduction = ledger_entry(
        "absence", AccountKind.EMPLOYEE_DEDUCTIONS, absence
    ).model_copy(
        update={"competence_period": ctx.cp, "payment_date": ctx.payment.payment_date}
    )
    posted = post_run(ctx, amounts, (deduction,))
    available = gross - absence - inps
    assert posted.amounts.period_irpef == available
    assert posted.capped.shortfall.irpef == requested_tax - available
    assert [
        entry.amount
        for entry in posted.entries
        if entry.account is AccountKind.ORDINARY_TAX
    ] == [available]


def test_zero_recovery_has_no_postings() -> None:
    """A zero adjustment produces neither a line nor a ledger entry."""
    ctx = build_context(_req(3), bundled_repository(), bundled_policies())
    assert _recovery_adjustment(ctx, Decimal(0)) == ((), ())


def test_credit_with_known_income_has_no_income_issue() -> None:
    """Employment-only facts for the fiscal year make the income known."""
    request = replace(
        _req(3),
        current_year=CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    outcome = run_credits(ctx, _tax(Decimal(1200)), None)
    assert outcome.somma.amount == Decimal(100)
    assert outcome.somma.issues == ()


def test_carried_recovery_posts_one_installment() -> None:
    """A 100 euro earlier-year recovery in ten installments withholds 10."""
    plan = RecoveryPlan(SOMMA_ESENTE_RECOVERY, Decimal(100), Decimal(10), 10, 0)
    opening = PeriodState.zero()
    obligations = EmploymentObligations(recoveries=(RecoveryObligation(2025, plan),))
    opening = replace(opening, cash=replace(opening.cash, obligations=obligations))
    ctx = build_context(
        _req(3, opening=opening), bundled_repository(), bundled_policies()
    )
    result = run_credits(ctx, _tax(None), None)
    assert tuple(item.amount for item in result.carried.items) == (Decimal(-10),)


def test_termination_recovers_full_current_year_somma() -> None:
    """The last payment recovers all 100 euros, not one 10 euro installment."""
    opening = PeriodState.zero()
    plan = RecoveryPlan(SOMMA_ESENTE_RECOVERY, Decimal(100), Decimal(10), 10, 0)
    obligations = EmploymentObligations(recoveries=(RecoveryObligation(2026, plan),))
    opening = replace(
        opening,
        cash=replace(
            opening.cash,
            tax_year=2026,
            somma_esente=SommaEsenteAccount(recognized=Decimal(100)),
            obligations=obligations,
        ),
    )
    request = replace(
        _req(3, opening=opening), run=PayrollRun(RunKind.TERMINATION, 3, 2026)
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    result = run_credits(ctx, _tax(Decimal(0)), None)
    assert result.somma.amount == Decimal(-100)
    assert result.somma.plan is None


def test_already_settled_conguaglio_does_not_count_prior_credit_twice() -> None:
    """A prior employer's 40 euros is taken in only on the first settlement."""
    prior = PriorEmployerIncome(
        EmploymentSpell(date(2026, 1, 1), date(2026, 2, 28), False),
        Decimal(0),
        Decimal(0),
        Decimal(0),
        Decimal(0),
        Decimal(0),
        Decimal(0),
        Decimal(40),
    )
    facts = replace(
        CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1)),
        prior_employers=(prior,),
    )
    request = replace(
        _req(12), current_year=facts, run=PayrollRun(RunKind.TERMINATION, 12, 2026)
    )
    payment = PaymentId(PayrollRun.regular(2026, 11).identifier, date(2026, 11, 27))
    opening = request.opening_state
    opening = replace(
        opening,
        accrual=replace(opening.accrual, competence_runs=(payment.run_id,)),
        cash=replace(
            opening.cash, tax_year=2026, payments=(payment,), conguaglio=payment
        ),
    )
    ctx = build_context(
        replace(request, opening_state=opening),
        bundled_repository(),
        bundled_policies(),
    )
    assert ctx.conguaglio
    result = run_credits(ctx, _tax(Decimal(1200)), None)
    assert result.somma.prior_paid == Decimal(0)


def test_post_run_uses_paid_salary_for_union_dues() -> None:
    """March C3 dues are 1% of the June 2025 minimum, 2158.26."""
    request = replace(_req(3), union_dues_from=date(2026, 1, 1))
    ctx = build_context(request, bundled_repository(), bundled_policies())
    result = post_run(ctx, _amounts(), ())
    assert tuple(
        d.amount for d in result.personal.decisions if d.capability == "union_dues"
    ) == (Decimal("21.58"),)


def test_post_run_uses_inps_base_for_sugar_union_dues() -> None:
    """The sugar subsector pays 0.8% of its INPS base: 0.008 x 1000 = 8."""
    request = replace(
        _req(3, slug="alimentari-federalimentare", level="4"),
        employer=EmployerProfile(headcount=Headcount(50), subsector="saccarifero"),
        union_dues_from=date(2026, 1, 1),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    result = post_run(ctx, _amounts(), (), inps_base=Decimal(1000))
    assert tuple(
        d.amount for d in result.personal.decisions if d.capability == "union_dues"
    ) == (Decimal(8),)


def test_post_run_records_meal_contribution() -> None:
    """Three vouchers cost one third of the 6 euro excess each, or 6 total."""
    request = replace(
        _req(3, slug="universita-aran", level="FUNZIONARIO", category=None),
        meal_voucher_count=3,
        meal_voucher_cost=Decimal(10),
        standard_meal_cost=Decimal(4),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    result = post_run(ctx, _amounts(), ())
    assert tuple(
        d.amount
        for d in result.personal.decisions
        if d.reason_code == "meal_contribution_withheld"
    ) == (Decimal(6),)


@pytest.mark.parametrize(
    ("amount", "account"),
    [
        (Decimal(1), AccountKind.CREDIT_RECOVERY_SHORTFALL),
        (Decimal("0.50"), AccountKind.CREDIT_RECOVERY_SHORTFALL),
        (Decimal(-2), AccountKind.CREDIT_RECOVERIES),
    ],
)
def test_recovery_adjustment_routes_signed_amount(
    amount: Decimal, account: AccountKind
) -> None:
    """A positive shortfall is returned; a negative adjustment is recovered."""
    ctx = build_context(_req(3), bundled_repository(), bundled_policies())
    resolution = ctx.resolver.resolve("tax_credit_item", ctx.policy_context)
    assert resolution is not None
    (item,), (entry,) = _recovery_adjustment(ctx, amount)
    assert (item.quantity, item.amount) == (Decimal(1), amount)
    assert (entry.account, entry.amount) == (account, abs(amount))
    assert (entry.pay_item_kind, entry.policy_decision_id) == (
        "tax_credit_item",
        resolution.policy_id,
    )
