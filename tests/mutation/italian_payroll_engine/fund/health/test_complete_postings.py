"""Whole fund outcomes, including the bases and the provenance of each posting."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.fund.health.event.rules import UNNAMED_FUND
from italian_payroll_engine.fund.health.models import ContractualFund, FundAmount
from italian_payroll_engine.fund.health.services import (
    _monthly,
    _monthly_share_posted,
    contractual_funds,
)
from italian_payroll_engine.inputs import NoPensionFund, PeriodState
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import (
    EmployeeWithholdingItem,
    EmployerContributionItem,
    FixedAllowanceEarning,
    WelfareItem,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.provenance.ruleset.models import RulesetIdentity, SourceType
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.inputs import BilateralFundEvent

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.fund.health.services import FundOutcome
    from italian_payroll_engine.period.context.services import RunContext

DAY = date(2026, 6, 27)
SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="fund-clause", title="Fund clause", kind=SourceKind.ASSOCIAZIONE
    ),
    quote="Employer 10 and worker 2 monthly; alternative 16 monthly",
)


def _series(value: str) -> TimeSeries:
    """Represent a fixed amount in force during the June 2026 run.

    Returns:
        The dated value.
    """
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(value)
            ),
        )
    )


BASE = ContractualFund(
    code="health_test",
    description="Health contribution",
    employer=FundAmount(monthly=_series("10")),
    employee=FundAmount(monthly=_series("2")),
    employee_deductible=True,
    solidarity_rate=Decimal("0.10"),
    alternative=FundAmount(monthly=_series("16")),
    alternative_extra_months=True,
    provenance=RuleProvenance(status=ProvenanceStatus.DERIVED, location=SOURCE),
)


class FundRepository(BundledKnowledgeRepository):
    """Supply the explicitly stated synthetic clauses to the bundled contract."""

    funds: tuple[ContractualFund, ...] = (BASE,)
    with_ruleset: bool = False

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return Turismo with the synthetic contribution clauses.

        Returns:
            The contract with the supplied funds.
        """
        contract = super().load_ccnl(ccnl_id)
        return contract.model_copy(
            update={
                "parameters": contract.parameters.model_copy(
                    update={"health_funds": self.funds}
                ),
                "ruleset": (
                    RulesetIdentity(
                        id="ccnl/synthetic-fund-clause",
                        version="2026.1",
                        effective_from=date(2026, 1, 1),
                        published_at=date(2026, 1, 1),
                        source="fund-clause",
                        source_type=SourceType.DERIVED,
                        source_hash="0" * 64,
                    )
                    if self.with_ruleset
                    else None
                ),
            }
        )


def _context(
    funds: tuple[ContractualFund, ...] = (BASE,),
    *,
    stated: frozenset[str] | None = frozenset(),
    run: PayrollRun | None = None,
    event: bool = False,
    with_ruleset: bool = False,
) -> RunContext:
    """Build a June 2026 level-four Turismo context for the stated clauses.

    Returns:
        The resolved payroll context.
    """
    repo = FundRepository()
    repo.funds = funds
    repo.with_ruleset = with_ruleset
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=6),
        payment_date=DAY,
        ccnl_id="turismo-federalberghi",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(60), contractual_funds=stated),
        pension_fund=NoPensionFund(),
        run=run or PayrollRun.regular(2026, 6),
        events=(
            BilateralFundEvent(
                event_date=date(2026, 6, 12),
                employee_amount=Decimal(1),
                employer_amount=Decimal(3),
                fund=None,
            ),
        )
        if event
        else (),
    )
    return build_context(request, repo, bundled_policies())


def test_monthly_share_of_a_closed_regular_run() -> None:
    """The €2 fixed share disappears, not an annual €12 / 12 or the €16 element."""
    regular = _context()
    adjustment = _context(run=PayrollRun.adjustment(2026, 6))
    opening = PeriodState.zero()
    closed = replace(
        opening, accrual=opening.accrual.after(PayrollRun.regular(2026, 6).identifier)
    )
    later = replace(
        adjustment, request=replace(adjustment.request, opening_state=closed)
    )
    assert not _monthly_share_posted(regular)
    assert not _monthly_share_posted(adjustment)
    assert _monthly_share_posted(later)
    assert _monthly(adjustment, BASE, BASE.employee) == Decimal(2)
    assert _monthly(later, BASE, BASE.employee) == Decimal(0)
    assert _monthly(later, BASE, BASE.alternative) == Decimal(16)
    assert _monthly(later, BASE, None) == Decimal(0)
    mixed = FundAmount(monthly=_series("2"), annual=_series("12"))
    assert _monthly(later, BASE, mixed) == Decimal(1)


def _check_records(
    ctx: RunContext, outcome: FundOutcome, source: str, reason: str, total: Decimal
) -> None:
    """Compare what every item, entry and the decision of one outcome record."""
    settlement = outcome.settlement
    assert not outcome.issues
    assert isinstance(outcome.elements, Decimal)
    assert isinstance(settlement.tfr_base, Decimal)
    assert isinstance(settlement.irpef_base, Decimal)
    for item, entry in zip(settlement.items, settlement.entries, strict=True):
        assert (item.quantity, item.source, item.payment_date) == (
            Decimal(1),
            source,
            DAY,
        )
        assert (entry.pay_item_id, entry.amount, entry.payment_date) == (
            item.item_id,
            item.amount,
            DAY,
        )
    (decision,) = outcome.decisions
    assert ctx.contract.ccnl.ruleset is None
    assert (
        decision.capability,
        decision.status,
        decision.reason_code,
        decision.inputs,
        decision.source,
        decision.amount,
        decision.rule,
        decision.rule_version,
    ) == (
        "contractual_funds",
        CalculationStatus.FINAL,
        reason,
        {"fund": BASE.code},
        SOURCE,
        total,
        "ccnl/turismo-federalberghi",
        "2026",
    )


def test_paid_fund_posts_every_field() -> None:
    """The fund clause charges 10 + 1 solidarity and withholds 2, 13 in all.

    The worker's 2 EUR reduces taxable income.
    """
    ctx = _context(stated=frozenset({BASE.code}))
    outcome = contractual_funds(ctx)
    settlement = outcome.settlement
    assert outcome.elements == Decimal(0)
    assert (settlement.inps_base, settlement.tfr_base, settlement.irpef_base) == (
        Decimal(0),
        Decimal(0),
        Decimal(-2),
    )
    assert [(type(i), i.item_id, i.amount) for i in settlement.items] == [
        (EmployerContributionItem, f"health_test_{ctx.run_id}_er", Decimal(10)),
        (EmployerContributionItem, f"health_test_{ctx.run_id}_solidarity", Decimal(1)),
        (EmployeeWithholdingItem, f"health_test_{ctx.run_id}_emp", Decimal(2)),
    ]
    assert [(e.pay_item_kind, e.account) for e in settlement.entries] == [
        ("employer_contribution_item", AccountKind.BILATERAL_FUND_EMPLOYER),
        ("employer_contribution_item", AccountKind.EMPLOYER_CONTRIBUTIONS),
        ("employee_withholding_item", AccountKind.BILATERAL_FUND_EMPLOYEE),
    ]
    _check_records(ctx, outcome, BASE.description, "fund_paid", Decimal(13))


def test_alternative_element_posts_every_field() -> None:
    """Without the fund 16 EUR are paid, taxable and in the INPS base.

    They are not in the TFR base unless the clause says so.
    """
    ctx = _context(stated=frozenset())
    outcome = contractual_funds(ctx)
    settlement = outcome.settlement
    assert outcome.elements == Decimal(16)
    assert (settlement.inps_base, settlement.tfr_base, settlement.irpef_base) == (
        Decimal(16),
        Decimal(0),
        Decimal(16),
    )
    (item,) = settlement.items
    assert isinstance(item, FixedAllowanceEarning)
    assert (item.item_id, item.amount, item.allowance_code) == (
        f"health_test_element_{ctx.run_id}",
        Decimal(16),
        "health_test_element",
    )
    assert [(e.pay_item_kind, e.account) for e in settlement.entries] == [
        ("fixed_allowance_earning", AccountKind.CASH_EARNINGS)
    ]
    _check_records(
        ctx,
        outcome,
        "elemento distinto in place of Health contribution",
        "alternative_element_paid",
        Decimal(16),
    )


def test_absent_ruleset_and_mixed_annual_monthly_share() -> None:
    """The clause's 10 EUR monthly plus 120/12 yearly is 20 EUR in June.

    Without a ruleset identity the decision cites the CCNL and competence year.
    """
    annual = BASE.model_copy(
        update={"employer": FundAmount(monthly=_series("10"), annual=_series("120"))}
    )
    outcome = contractual_funds(_context((annual,), stated=frozenset({BASE.code})))
    assert [i.amount for i in outcome.settlement.items] == [
        Decimal(20),
        Decimal(2),
        Decimal(2),
    ]
    (decision,) = outcome.decisions
    assert (decision.rule, decision.rule_version, decision.amount) == (
        "ccnl/turismo-federalberghi",
        "2026",
        Decimal(24),
    )


def test_named_ruleset_identifies_the_clause() -> None:
    """The synthetic 10 + 1 + 2 EUR fund cites its 2026.1 ruleset identity."""
    outcome = contractual_funds(
        _context(stated=frozenset({BASE.code}), with_ruleset=True)
    )
    (decision,) = outcome.decisions
    assert (decision.rule, decision.rule_version, decision.amount, decision.source) == (
        "ccnl/synthetic-fund-clause",
        "2026.1",
        Decimal(13),
        SOURCE,
    )


def test_extra_run_and_suspended_leave_fund() -> None:
    """A monthly-only 10 EUR contribution is absent on the thirteenth.

    Unpaid leave does not suspend a contribution by default: only a clause
    expressly marked as suspended makes it vanish on that kind of month.
    """
    monthly = BASE.model_copy(
        update={"alternative": None, "alternative_extra_months": False}
    )
    extra = contractual_funds(
        _context(
            (monthly,),
            stated=frozenset({BASE.code}),
            run=PayrollRun.thirteenth(2026, 6),
        )
    )
    assert (extra.settlement.items, extra.decisions, extra.issues) == ((), (), ())
    held = monthly.model_copy(update={"suspended_in_unpaid_leave": True})
    outcome = contractual_funds(_context((held,), stated=frozenset({BASE.code})))
    assert [i.amount for i in outcome.settlement.items] == [
        Decimal(10),
        Decimal(1),
        Decimal(2),
    ]


def test_tfr_and_welfare_postings() -> None:
    """The clause puts 16 EUR into TFR; a 10 EUR welfare benefit is non-cash."""
    alternative = BASE.model_copy(update={"alternative_tfr": True})
    element = contractual_funds(_context((alternative,)))
    assert (
        element.elements,
        element.settlement.inps_base,
        element.settlement.tfr_base,
        element.settlement.irpef_base,
    ) == (Decimal(16), Decimal(16), Decimal(16), Decimal(16))
    welfare = BASE.model_copy(update={"welfare": True, "alternative": None})
    benefit = contractual_funds(_context((welfare,), stated=frozenset({BASE.code})))
    assert (
        benefit.elements,
        benefit.settlement.inps_base,
        benefit.settlement.tfr_base,
        benefit.settlement.irpef_base,
    ) == (Decimal(0), Decimal(0), Decimal(0), Decimal(0))
    (item,) = benefit.settlement.items
    (entry,) = benefit.settlement.entries
    assert (type(item), item.amount, item.quantity, item.source) == (
        WelfareItem,
        Decimal(10),
        Decimal(1),
        BASE.description,
    )
    assert (entry.pay_item_id, entry.pay_item_kind, entry.account, entry.amount) == (
        item.item_id,
        "welfare_item",
        AccountKind.NON_CASH_BENEFITS,
        Decimal(10),
    )
    assert benefit.decisions[0].amount == Decimal(10)


def test_missing_choice_has_decimal_zero_bases() -> None:
    """An unstated 16 EUR alternative posts no cash or taxable amount."""
    outcome = contractual_funds(_context(stated=None))
    assert outcome.settlement.items == ()
    assert outcome.settlement.entries == ()
    assert outcome.elements == Decimal(0)
    assert type(outcome.settlement.tfr_base) is Decimal
    assert type(outcome.settlement.irpef_base) is Decimal
    assert outcome.settlement.tfr_base == Decimal(0)
    assert outcome.settlement.irpef_base == Decimal(0)
    assert outcome.decisions[0].status is CalculationStatus.INCOMPLETE


def test_missing_choice_preserves_owed_shares_and_warns_on_unnamed_event() -> None:
    """The 5 EUR mandatory fund is due despite the 16 EUR optional element."""
    mandatory = BASE.model_copy(
        update={
            "code": "mandatory_test",
            "employer": FundAmount(monthly=_series("5")),
            "employee": None,
            "alternative": None,
            "solidarity_rate": Decimal(0),
        }
    )
    outcome = contractual_funds(_context((mandatory, BASE), stated=None, event=True))
    assert (outcome.elements, [i.amount for i in outcome.settlement.items]) == (
        Decimal(0),
        [Decimal(5)],
    )
    assert (
        outcome.settlement.inps_base,
        outcome.settlement.tfr_base,
        outcome.settlement.irpef_base,
    ) == (Decimal(0), Decimal(0), Decimal(0))
    assert [
        (d.reason_code, d.status, d.amount, d.source) for d in outcome.decisions
    ] == [
        ("fund_paid", CalculationStatus.FINAL, Decimal(5), SOURCE),
        ("required_fact_missing", CalculationStatus.INCOMPLETE, None, SOURCE),
    ]
    assert any(
        i.code == UNNAMED_FUND
        and i.status is CalculationStatus.PROVISIONAL
        and i.cause is IssueCause.CONDITION
        and not i.blocks
        and "mandatory_test" in i.message
        for i in outcome.issues
    )
