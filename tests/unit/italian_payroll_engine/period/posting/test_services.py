"""Direct checks of period posting adjustments."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.account.models import (
    TaxYtd,
    WithholdingShortfall,
)
from italian_payroll_engine.balance.cash.models import TaxCashState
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
from italian_payroll_engine.irpef.declaration.inputs import (
    PriorYearTaxFacts,
    ShortfallDeferralRequest,
)
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome
from italian_payroll_engine.irpef.results import TaxComputation, TaxLineItem
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.posting.services import (
    _no_credits,
    _recovery_adjustment,
    post_run,
    run_credits,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from italian_payroll_engine.tax_credit.account.models import SommaEsenteAccount
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Kind,
    Form730Line,
    Form730Settlement,
)
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req
from tests.unit.italian_payroll_engine.builders import run_context
from tests.unit.italian_payroll_engine.ledger.test_services_cases import _amounts
from tests.unit.italian_payroll_engine.reconciliation.builders import ledger_entry
from tests.unit.italian_payroll_engine.withholding.deferral.builders import (
    opening_with_deferral,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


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


@pytest.mark.parametrize(
    "cash",
    [
        pytest.param(TaxCashState(tax=TaxYtd(irpef=Decimal(1))), id="withheld-irpef"),
        pytest.param(TaxCashState(tax=TaxYtd(surtax=Decimal(1))), id="withheld-surtax"),
        pytest.param(
            TaxCashState(shortfall=WithholdingShortfall(irpef=Decimal(1))),
            id="unpaid-withholding",
        ),
        pytest.param(
            TaxCashState(
                obligations=EmploymentObligations(
                    recoveries=(
                        RecoveryObligation(
                            2025,
                            RecoveryPlan(
                                SOMMA_ESENTE_RECOVERY, Decimal(100), Decimal(10), 10, 0
                            ),
                        ),
                    ),
                ),
            ),
            id="carried-recovery",
        ),
        pytest.param(
            TaxCashState(
                obligations=EmploymentObligations(
                    surtax=(
                        SurtaxObligation.open(
                            SurtaxComponent.REGIONAL_BALANCE, 2025, "IT-25", Decimal(11)
                        ),
                    ),
                ),
            ),
            id="carried-surtax",
        ),
        pytest.param(opening_with_deferral("10").cash, id="deferred-irpef"),
    ],
)
def test_non_agent_rejects_opening_tax_with_structured_feature(
    cash: TaxCashState,
) -> None:
    """An employer outside withholding cannot inherit tax or credit balances."""
    ctx = run_context(
        "lavoro-domestico-convivente",
        "A",
        opening_state=PeriodState(cash=cash),
        weekly_hours=WeeklyHours(Decimal(40)),
        contributable_hours=ContributableHours(Decimal(100)),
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


@pytest.mark.parametrize(
    ("kind", "issue_codes"),
    [
        (RunKind.REGULAR, ()),
        (RunKind.TERMINATION, ("withholding_shortfall_unrecovered",)),
    ],
)
def test_withholding_cap_rebuilds_the_tax_posting_on_the_cash_left(
    kind: RunKind, issue_codes: tuple[str, ...]
) -> None:
    """EUR 2,158.26 less EUR 2,100 unpaid leave and EUR 5.50 INPS leaves 52.76."""
    ctx = run_context(run=PayrollRun(kind, 3, 2026))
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
    assert tuple(issue.code for issue in posted.capped.issues) == issue_codes
    salary_id = f"base_salary_2026-03-{kind.value}"
    assert [item.amount for item in posted.pay_items if item.item_id == salary_id] == [
        gross
    ]
    assert [
        entry.pay_item_id
        for entry in posted.entries
        if entry.account is AccountKind.CASH_EARNINGS
    ] == [salary_id]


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
    assert tuple(item.item_id for item in outcome.somma.items) == (
        "somma_esente_2026-03-regular",
    )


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
    assert tuple(item.item_id for item in result.carried.items) == (
        "somma_esente_recovery_2025_2026-03-regular",
    )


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


@pytest.mark.parametrize(
    ("settled", "prior_paid"), [(False, Decimal(40)), (True, Decimal(0))]
)
def test_already_settled_conguaglio_does_not_count_prior_credit_twice(
    settled: bool, prior_paid: Decimal
) -> None:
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
        _req(12),
        current_year=facts,
        run=PayrollRun(RunKind.TERMINATION, 12, 2026),
        planned_payments=(),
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
        replace(request, opening_state=opening) if settled else request,
        bundled_repository(),
        bundled_policies(),
    )
    assert ctx.conguaglio
    result = run_credits(ctx, _tax(Decimal(1200)), None)
    assert result.somma.prior_paid == prior_paid
    assert result.somma.amount == Decimal(1200) - prior_paid


@pytest.mark.parametrize(
    ("irpef", "withheld", "issue_codes"),
    [
        (Decimal(0), Decimal("21.58"), ()),
        (Decimal("2150.26"), Decimal(8), ("union_dues_residual",)),
    ],
)
def test_post_run_uses_paid_salary_for_union_dues(
    irpef: Decimal, withheld: Decimal, issue_codes: tuple[str, ...]
) -> None:
    """March C3 dues are 1% of 2158.26, limited to pay left after IRPEF."""
    request = replace(_req(3), union_dues_from=date(2026, 1, 1))
    ctx = build_context(request, bundled_repository(), bundled_policies())
    result = post_run(ctx, replace(_amounts(), period_irpef=irpef), ())
    assert tuple(
        d.amount for d in result.personal.decisions if d.capability == "union_dues"
    ) == (Decimal("21.58"),)
    (dues,) = result.personal.items
    assert dues.amount == withheld
    assert dues in result.pay_items
    assert tuple(issue.code for issue in result.personal.issues) == issue_codes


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


def _unpaid_leave(ctx: RunContext, amount: str) -> LedgerEntry:
    """Build the absence deduction already posted before withholding.

    Returns:
        The deduction for this run.
    """
    return LedgerEntry(
        entry_id=f"unpaid_leave_{ctx.run_id}",
        pay_item_id=f"unpaid_leave_{ctx.run_id}",
        pay_item_kind="absence_deduction",
        competence_period=ctx.cp,
        payment_date=ctx.request.payment_date,
        account=AccountKind.EMPLOYEE_DEDUCTIONS,
        amount=Decimal(amount),
    )


def test_post_run_collects_a_carried_recovery_shortfall() -> None:
    """The available pay covers the 10 euro credit recovery left last month."""
    cash = TaxCashState(
        tax_year=2026, shortfall=WithholdingShortfall(credit_recovery=Decimal(10))
    )
    ctx = run_context(opening_state=PeriodState(cash=cash))

    result = post_run(ctx, _amounts(), ())

    item_id = "credit_recovery_shortfall_2026-03-regular"
    assert [item.amount for item in result.pay_items if item.item_id == item_id] == [
        Decimal(-10)
    ]
    assert [
        (entry.pay_item_id, entry.amount)
        for entry in result.entries
        if entry.account is AccountKind.CREDIT_RECOVERIES
    ] == [(item_id, Decimal(10))]
    assert result.capped.shortfall.credit_recovery == 0


def test_post_run_carries_new_deferral_to_next_year() -> None:
    """December C3 pay of 2211.43 less 2201.43 leaves 10 toward IRPEF of 40."""
    signed = date(2026, 12, 10)
    ctx = run_context(
        month=12,
        planned_payments=(),
        prior_year=PriorYearTaxFacts(
            shortfall_deferral=ShortfallDeferralRequest(signed)
        ),
    )
    expected = DeferredShortfall(2026, signed, date(2026, 12, 1), Decimal(30))

    result = post_run(
        ctx,
        replace(_amounts(), period_irpef=Decimal(40)),
        (_unpaid_leave(ctx, "2201.43"),),
    )

    assert result.deferred.remaining == (expected,)
    assert result.capped.shortfall.irpef == 0
    assert result.deferred.entries == ()


def test_post_run_withholds_deferred_irpef_from_remaining_cash() -> None:
    """March leaves 2158.26 - 2148.11 = 10.15: 10 principal and 3 x 0.5% interest."""
    ctx = run_context(opening_state=opening_with_deferral("20"))
    expected = (
        ("deferred_irpef_2025_2026-03-regular", Decimal(10)),
        ("deferred_irpef_2025_interest_2026-03-regular", Decimal("0.15")),
    )

    result = post_run(ctx, _amounts(), (_unpaid_leave(ctx, "2148.11"),))

    assert (
        tuple((item.item_id, item.amount) for item in result.deferred.items) == expected
    )
    assert (
        tuple(
            (item.item_id, item.amount)
            for item in result.pay_items
            if item.item_id.startswith("deferred_irpef_")
        )
        == expected
    )
    assert (
        tuple(
            (entry.pay_item_id, entry.amount)
            for entry in result.entries
            if entry.remittance_code == "1066"
        )
        == expected
    )
    (remaining,) = result.deferred.remaining
    assert remaining.irpef == Decimal(10)


def test_post_run_limits_form730_debt_to_remaining_cash() -> None:
    """The July pay leaves 2211.43 - 2201.43 = 10 toward the 30 euro 730 debt."""
    statement = Form730Settlement(
        date(2026, 6, 20), (Form730Line(Form730Kind.IRPEF_BALANCE, Decimal(30)),)
    )
    ctx = run_context(month=7, tax_returns=(statement,))
    expected = ("form730_irpef_balance_principal_2026-07-regular", Decimal(10))

    result = post_run(ctx, _amounts(), (_unpaid_leave(ctx, "2201.43"),))

    (item,) = result.form730.items
    assert (item.item_id, item.amount) == expected
    assert item in result.pay_items
    (remaining,) = result.form730.carried
    assert (remaining.month, remaining.amount) == (8, Decimal(20))


def test_post_run_recovers_payroll_debt_after_personal_withholding() -> None:
    """Of 10 euros left, a fifth (2) goes to the lender and 8 to payroll debt."""
    start = date(2026, 3, 1)
    assignment = PersonalWithholding(
        "loan",
        PersonalWithholdingKind.SALARY_ASSIGNMENT,
        start,
        start,
        Decimal(50),
        Decimal(8),
    )
    opening = PeriodState(
        cash=TaxCashState(obligations=EmploymentObligations(net_pay_debt=Decimal(12)))
    )
    ctx = run_context(opening_state=opening, personal_withholdings=(assignment,))

    result = post_run(ctx, _amounts(), (_unpaid_leave(ctx, "2148.26"),))

    (item,) = result.personal.items
    assert item.amount == Decimal(2)
    assert item in result.pay_items
    assert [
        entry.amount
        for entry in result.entries
        if entry.account is AccountKind.NET_PAY_DEBT_RECOVERY
    ] == [Decimal(8)]
    assert result.net_pay_debt.carried == Decimal(4)


@pytest.mark.parametrize(
    ("deduction", "withheld", "remaining"),
    [
        (None, Decimal(10), Decimal(90)),
        (Decimal(0), Decimal(10), Decimal(90)),
        (Decimal(20), Decimal(28), Decimal(72)),
    ],
)
def test_conguaglio_offsets_somma_recovery_with_ulteriore_detrazione(
    deduction: Decimal | None, withheld: Decimal, remaining: Decimal
) -> None:
    """Of 100 overpaid, offset 20 if due and take the first tenth of the rest."""
    ctx = run_context(
        month=12,
        planned_payments=(),
        opening_state=PeriodState(
            cash=TaxCashState(
                tax_year=2026, somma_esente=SommaEsenteAccount(recognized=Decimal(100))
            ),
        ),
    )

    result = run_credits(ctx, _tax(Decimal(0)), deduction)

    assert result.somma.amount == -withheld
    assert result.somma.plan is not None
    assert result.somma.plan.residual == remaining
