"""Whole fund outcomes, including the bases and the provenance of each posting."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.decision.models import CalculationStatus, IssueCause
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.fund.health.event.rules import UNNAMED_FUND
from ccnl_engine.fund.health.models import ContractualFund, FundAmount
from ccnl_engine.fund.health.services import contractual_funds
from ccnl_engine.inputs import NoPensionFund
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.pay_item.models import (
    EmployeeWithholdingItem,
    EmployerContributionItem,
    FixedAllowanceEarning,
    WelfareItem,
)
from ccnl_engine.period.context.request.services import build_context
from ccnl_engine.period.repositories import BundledKnowledgeRepository
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import bundled_policies
from ccnl_engine.provenance.ruleset.models import RulesetIdentity, SourceType
from ccnl_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from ccnl_engine.provenance.source.rule.models import ProvenanceStatus, RuleProvenance
from ccnl_engine.run.models import PayrollRun
from ccnl_engine.run.types import PeriodId
from ccnl_engine.variable_pay.inputs import BilateralFundEvent

if TYPE_CHECKING:
    from ccnl_engine.agreement.models import CCNL
    from ccnl_engine.period.context.services import RunContext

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


def test_paid_and_element_post_every_field() -> None:
    """The fund clause charges 10 + 1 solidarity + 2 withheld, or pays 16.

    The worker's 2 EUR reduces taxable income; the alternative 16 EUR is
    taxable and in the INPS base, but not TFR unless the clause says so.
    """
    for paid, expected, bases, elements, reason, total in (
        (
            True,
            ("er", "solidarity", "emp"),
            (Decimal(0), Decimal(0), Decimal(-2)),
            Decimal(0),
            "fund_paid",
            Decimal(13),
        ),
        (
            False,
            ("element",),
            (Decimal(16), Decimal(0), Decimal(16)),
            Decimal(16),
            "alternative_element_paid",
            Decimal(16),
        ),
    ):
        ctx = _context(stated=frozenset({BASE.code}) if paid else frozenset())
        outcome = contractual_funds(ctx)
        settlement = outcome.settlement
        assert outcome.elements == elements
        assert isinstance(outcome.elements, Decimal)
        assert (
            settlement.inps_base,
            settlement.tfr_base,
            settlement.irpef_base,
        ) == bases
        assert not outcome.issues
        assert isinstance(settlement.tfr_base, Decimal)
        assert isinstance(settlement.irpef_base, Decimal)
        assert [i.item_id for i in settlement.items] == (
            [f"health_test_{ctx.run_id}_{suffix}" for suffix in expected]
            if paid
            else [f"health_test_element_{ctx.run_id}"]
        )
        assert [i.amount for i in settlement.items] == (
            [Decimal(10), Decimal(1), Decimal(2)] if paid else [Decimal(16)]
        )
        assert [type(i) for i in settlement.items] == (
            [
                EmployerContributionItem,
                EmployerContributionItem,
                EmployeeWithholdingItem,
            ]
            if paid
            else [FixedAllowanceEarning]
        )
        for item, entry in zip(settlement.items, settlement.entries, strict=True):
            assert (item.quantity, item.source, item.payment_date) == (
                Decimal(1),
                BASE.description
                if paid
                else "elemento distinto in place of Health contribution",
                DAY,
            )
            assert (entry.pay_item_id, entry.amount, entry.payment_date) == (
                item.item_id,
                item.amount,
                DAY,
            )
        assert [e.pay_item_kind for e in settlement.entries] == (
            [
                "employer_contribution_item",
                "employer_contribution_item",
                "employee_withholding_item",
            ]
            if paid
            else ["fixed_allowance_earning"]
        )
        assert [e.account for e in settlement.entries] == (
            [
                AccountKind.BILATERAL_FUND_EMPLOYER,
                AccountKind.EMPLOYER_CONTRIBUTIONS,
                AccountKind.BILATERAL_FUND_EMPLOYEE,
            ]
            if paid
            else [AccountKind.CASH_EARNINGS]
        )
        if not paid:
            element_item = settlement.items[0]
            assert isinstance(element_item, FixedAllowanceEarning)
            assert element_item.allowance_code == "health_test_element"
        (decision,) = outcome.decisions
        ruleset = ctx.contract.ccnl.ruleset
        assert (
            decision.capability,
            decision.status,
            decision.reason_code,
            decision.inputs,
            decision.source,
            decision.amount,
        ) == (
            "contractual_funds",
            CalculationStatus.FINAL,
            reason,
            {"fund": BASE.code},
            SOURCE,
            total,
        )
        assert (decision.rule, decision.rule_version) == (
            (ruleset.id, ruleset.version)
            if ruleset is not None
            else ("ccnl/turismo-federalberghi", "2026")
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
