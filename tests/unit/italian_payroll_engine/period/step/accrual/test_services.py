"""Allocate current, not carried, withholdings to the Cassa Edile accrual."""

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.compensation.hourly.absence.handlers import ACCRUAL_ITEM
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import ContributableHours, WorkerCategory
from italian_payroll_engine.irpef.results import TaxComputation
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import EmployeeWithholdingItem
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.accrual.services import run_accruals
from italian_payroll_engine.period.step.services import RunAmounts, RunEvents
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.balance.builders import unpaid_months_before


def test_carried_irpef_is_not_charged_to_the_cassa_edile_accrual() -> None:
    """Edilizia artigianato Allegato B point 4: subtract current INPS and IRPEF."""
    old_tax, tax = Decimal(60), Decimal(200)
    opening = unpaid_months_before(2)
    opening = replace(
        opening,
        cash=replace(opening.cash, shortfall=WithholdingShortfall(irpef=old_tax)),
    )
    payday = date(2026, 2, 27)
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 2),
        payment_date=payday,
        ccnl_id="edilizia-artigianato-cna",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(10), cigs_indotto=False),
        opening_state=opening,
        ordinary_hours_worked=ContributableHours(Decimal(0)),
        events=(SicknessEpisode("s", date(2026, 2, 1), date(2026, 2, 28)),),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    # Posted-stage input: EUR 1,000 notional accrual pay, with the CNA gross
    # percentage 18.5%, shown initially at the conventional 14.2% net rate.
    zero = Decimal(0)
    base, gross, conventional = Decimal(1000), Decimal(185), Decimal(142)
    employee = base * Decimal("0.0919")
    taxable = Decimal(2000) - employee
    accrual = CalculationDecision(
        "sickness",
        CalculationStatus.FINAL,
        "hourly_percentage_on_absence",
        "ccnl:accrual",
        "2026",
        inputs={ACCRUAL_ITEM: "accrual"},
        amount=gross,
    )
    item = EmployeeWithholdingItem(
        item_id="accrual",
        competence_period=ctx.cp,
        payment_date=payday,
        quantity=Decimal(1),
        amount=conventional,
    )
    entry = LedgerEntry(
        entry_id="withheld_accrual",
        competence_period=ctx.cp,
        payment_date=payday,
        pay_item_id="accrual",
        pay_item_kind="employee_withholding_item",
        account=AccountKind.BILATERAL_FUND_EMPLOYEE,
        amount=conventional,
        source_item_id="accrual",
    )
    events = RunEvents(
        _EventTotals(
            base, zero, Decimal(2000), zero, zero, zero, zero, decisions=(accrual,)
        ),
        (item,),
        (entry,),
    )
    amounts = _PeriodAmounts(
        monthly_gross=zero,
        inps_employee=employee,
        inps_employer=zero,
        tfr=TfrAccrual(quota=zero),
        period_irpef=tax,
        period_tratt=zero,
        period_surtax=zero,
        period_taxable=taxable,
        period_substitute_tax=zero,
        pdr_eligible=zero,
    )
    run = RunAmounts(
        amounts,
        ContributionBreakdown(employee, zero, ()),
        TaxComputation(tax, zero, tax, ()),
        None,
        None,
        None,
    )
    done = run_accruals(ctx, events, run)
    cents = Decimal("0.01")
    share_inps = (gross * employee / base).quantize(cents, ROUND_HALF_UP)
    share_irpef = ((gross - share_inps) * (tax - old_tax) / taxable).quantize(
        cents, ROUND_HALF_UP
    )
    expected = gross - share_inps - share_irpef
    (decision,) = done.totals.decisions
    assert decision.inputs["employee_contributions"] == share_inps
    assert decision.inputs["irpef"] == share_irpef
    assert decision.inputs["accrual"] == expected
    assert [item.amount for item in done.items] == [expected]
    assert [entry.amount for entry in done.entries] == [expected]
