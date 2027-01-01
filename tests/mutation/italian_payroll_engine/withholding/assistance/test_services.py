"""The payslips of a year settle the 730-4 statement of the worker.

Chimica D1 from January 2026; the statement is received on 20 June: the
July pay settles it first.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    PeriodResult,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    CompetencePeriod,
    EmployeeWithholdingItem,
    TaxRefundItem,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Installment,
    Form730Kind,
    Form730Line,
    Form730Settlement,
)
from italian_payroll_engine.withholding.assistance.services import settle_form730

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2026, 1, 1)
_ENGINE = PayrollEngine.bundled()
_K = Form730Kind


def _year(*statements: Form730Settlement) -> dict[int, PeriodResult]:
    year = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="chimica-farmaceutica-federchimica",
                level_code="D1",
                contract_type=Permanent(),
                category=WorkerCategory.IMPIEGATO,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                sector=EmploymentSector.PRIVATE,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=True,
                tax_returns=statements,
            ),
            employer=EmployerProfile(
                headcount=Headcount(60), provincial_pay_element=False
            ),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(30000)),
            default_facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="F205",
                family_composition=FamilyComposition(),
            ),
        )
    )
    return {
        r.period_id.month: r
        for r in year.period_results
        if r.run is not None and r.run.run_kind is RunKind.REGULAR
    }


def _form730(result: PeriodResult) -> list[tuple[str, str | None, Decimal]]:
    return sorted(
        (e.account.value, e.remittance_code, e.amount)
        for e in result.ledger_entries
        if e.entry_id.startswith("form730_")
    )


def _statement(installments: int = 1, **amounts: str) -> Form730Settlement:
    lines = tuple(Form730Line(_K(k), Decimal(v)) for k, v in amounts.items())
    return Form730Settlement(date(2026, 6, 20), lines, installments)


def test_july_refunds_and_withholds_on_the_codes_of_the_730() -> None:
    """A 300.00 IRPEF refund (1631) and an 80.00 regional debt (3803)."""
    plain = _year()
    months = _year(_statement(irpef_balance="-300.00", regional_surtax="80.00"))

    assert _form730(months[7]) == [
        (AccountKind.CREDITS.value, "1631", Decimal("300.00")),
        (AccountKind.SURTAX.value, "3803", Decimal("80.00")),
    ]
    assert months[7].period_net - plain[7].period_net == Decimal("220.00")
    assert not _form730(months[6])
    assert not _form730(months[8])
    (decision,) = (
        d for d in months[7].decisions if d.capability == "fiscal_adjustment"
    )
    assert decision.amount == Decimal("-220.00")


def test_refund_is_available_for_another_tax_return_debt() -> None:
    """The refund increases the pay available for withholding the debt."""
    plain = _year()
    months = _year(_statement(irpef_balance="-300.00", regional_surtax="99999.00"))

    regional = sum(
        (amount for _, code, amount in _form730(months[7]) if code == "3803"),
        Decimal(0),
    )
    assert regional == plain[7].period_net + Decimal("300.00")
    (decision,) = (
        d for d in months[7].decisions if d.capability == "fiscal_adjustment"
    )
    assert decision.status is CalculationStatus.FINAL
    assert decision.inputs["refunded"] == "300.00"
    assert not any(i.code == "form730_debt_unrecovered" for i in months[7].issues)


def test_multiple_debts_share_the_available_pay() -> None:
    """A second debt cannot reuse pay already withheld for the first."""
    plain = _year()
    months = _year(_statement(irpef_balance="100.00", regional_surtax="99999.00"))

    withheld = sum((amount for _, _, amount in _form730(months[7])), Decimal(0))
    assert withheld == plain[7].period_net
    assert months[7].period_net == Decimal(0)


def test_installments_and_the_second_acconto_in_november() -> None:
    """300.00 balance in 3 (4731 with 1630 interest), 400.00 acconto in November."""
    months = _year(_statement(3, irpef_balance="300.00", irpef_second_advance="400.00"))

    assert _form730(months[7]) == [
        (AccountKind.ORDINARY_TAX.value, "4731", Decimal(100))
    ]
    assert _form730(months[8]) == [
        (AccountKind.ORDINARY_TAX.value, "1630", Decimal("0.33")),
        (AccountKind.ORDINARY_TAX.value, "4731", Decimal(100)),
    ]
    assert _form730(months[11]) == [
        (AccountKind.ORDINARY_TAX.value, "4730", Decimal("400.00"))
    ]


def test_a_debt_the_pay_cannot_cover_moves_to_the_next_pay() -> None:
    """A balance above the July pay: the rest in August with 0.4% interest."""
    months = _year(_statement(irpef_balance="99999.00"))

    july = sum((a for _, _, a in _form730(months[7])), Decimal(0))
    assert Decimal(0) < july < Decimal("99999.00")
    assert months[7].closing_state.cash.obligations.form730
    (carried,) = months[7].closing_state.cash.obligations.form730
    assert carried.month == 8
    assert carried.interest == (carried.amount * Decimal("0.004")).quantize(
        Decimal("0.01")
    )
    december = months[12]
    assert {i.code for i in december.issues} >= {"form730_debt_unrecovered"}
    assert not december.closing_state.cash.obligations.form730


def _settlement_context(*installments: Form730Installment) -> RunContext:
    """Build a July run with carried installments and identifiable policies.

    Returns:
        A context containing the inputs used by settlement.
    """
    resolver = SimpleNamespace(
        resolve=lambda kind, context: SimpleNamespace(policy_id=f"policy-{kind}")
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=RunKind.REGULAR,
            run_id="july",
            cp=CompetencePeriod(year=2026, month=7),
            resolver=resolver,
            policy_context=None,
            request=SimpleNamespace(
                period_id=SimpleNamespace(year=2026, month=7),
                payment_date=date(2026, 7, 31),
                tax_returns=(),
            ),
            opening=SimpleNamespace(
                cash=SimpleNamespace(obligations=SimpleNamespace(form730=installments))
            ),
        ),
    )


def _installment(amount: str, interest: str = "0") -> Form730Installment:
    """Make a July IRPEF installment.

    Returns:
        The specified principal and interest.
    """
    return Form730Installment(
        _K.IRPEF_BALANCE, 2026, 7, Decimal(amount), Decimal(interest)
    )


def test_debt_line_has_withholding_type_and_principal_identifier() -> None:
    """A debt produces a principal withholding with its resolved policy."""
    result = settle_form730(_settlement_context(_installment("10")), Decimal(10))
    (item,) = result.items
    (entry,) = result.entries
    assert isinstance(item, EmployeeWithholdingItem)
    assert entry.entry_id == "form730_irpef_balance_principal_july"
    assert entry.policy_decision_id == "policy-employee_withholding_item"


def test_refund_line_has_refund_identifier_and_policy() -> None:
    """A refund uses the refund item kind and its resolved policy."""
    result = settle_form730(_settlement_context(_installment("-10")), Decimal(0))
    (item,) = result.items
    (entry,) = result.entries
    assert isinstance(item, TaxRefundItem)
    assert entry.entry_id == "form730_irpef_balance_refund_july"
    assert entry.pay_item_kind == "tax_refund_item"
    assert entry.policy_decision_id == "policy-tax_refund_item"


def test_zero_principal_still_settles_interest() -> None:
    """An installment with zero principal can still have interest due."""
    result = settle_form730(_settlement_context(_installment("0", "2")), Decimal(2))
    assert len(result.entries) == 1
    assert result.entries[0].amount == Decimal(2)
    assert result.entries[0].remittance_code == "1630"


def test_unpaid_interest_is_included_in_the_carried_residual() -> None:
    """Two euros of interest and ten of principal less one paid leave eleven."""
    result = settle_form730(_settlement_context(_installment("10", "2")), Decimal(1))
    (carried,) = result.carried
    assert carried.amount == Decimal(11)
    assert carried.interest == Decimal("0.04")


def test_exactly_paid_installment_is_not_carried() -> None:
    """A zero residual does not create another installment."""
    result = settle_form730(_settlement_context(_installment("10")), Decimal(10))
    assert result.carried == ()


def test_settlement_decision_identifies_the_rule_and_year() -> None:
    """The decision records the DM 164/1999 article and the run year."""
    result = settle_form730(_settlement_context(_installment("10")), Decimal(10))
    (decision,) = result.decisions
    assert decision.rule == "dm-164-1999-art19"
    assert decision.rule_version == "2026"
