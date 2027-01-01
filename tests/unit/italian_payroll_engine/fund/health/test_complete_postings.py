"""Whole fund outcomes, including the bases and the provenance of each posting."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement
from italian_payroll_engine.fund.health.default.policies import BY_DEFAULT
from italian_payroll_engine.fund.health.event.rules import UNNAMED_FUND
from italian_payroll_engine.fund.health.models import ContractualFund, FundAmount
from italian_payroll_engine.fund.health.services import (
    _covers,
    _element,
    contractual_funds,
)
from italian_payroll_engine.fund.health.suspension.rules import SUSPENDED
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    WeeklyHours,
    WorkPattern,
)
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
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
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
    category: WorkerCategory | None = None,
    employment_period: EmploymentPeriod | None = None,
    weekly_hours: WeeklyHours | None = None,
    work_pattern: WorkPattern | None = None,
    settlements: tuple[ExtraMonthAccrual, ...] | None = None,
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
        category=category,
        employment_period=employment_period,
        weekly_hours=weekly_hours,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=work_pattern,
        extra_month_settlements=settlements,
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


def test_regular_only_fund_cannot_post_on_an_earlier_adjustment() -> None:
    """An annual regular-only contribution cannot be triggered by an adjustment."""
    annual = BASE.model_copy(update={"regular_only": True})
    adjustment = _context(run=PayrollRun.adjustment(2026, 6))
    assert _covers(adjustment, BASE)
    assert not _covers(adjustment, annual)
    assert _covers(_context(), annual)


@pytest.mark.parametrize(
    ("probation_until", "covered"),
    [(date(2026, 5, 31), True), (date(2026, 6, 30), False)],
    ids=["probation-ended", "still-in-probation"],
)
def test_fund_covers_its_level_and_category_after_probation(
    probation_until: date, covered: bool
) -> None:
    """The level-four operaio is covered from the day after the prova."""
    fund = BASE.model_copy(
        update={
            "levels": frozenset({"4"}),
            "categories": frozenset({WorkerCategory.OPERAIO}),
            "excludes_probation": True,
        }
    )
    ctx = _context(
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), probation_until=probation_until
        ),
    )
    assert _covers(ctx, fund) is covered


@pytest.mark.parametrize(
    ("months", "extra", "separate_thirteenth", "covered"),
    [
        (frozenset({1, 6}), False, False, True),
        (frozenset({1, 7}), False, False, False),
        (frozenset({1, 6}), True, False, False),
        (frozenset({6}), True, True, True),
    ],
    ids=[
        "half-due",
        "not-due",
        "regular-instalment-not-due-on-extra",
        "due-on-thirteenth",
    ],
)
def test_yearly_fund_covers_only_runs_charged(
    months: frozenset[int], extra: bool, separate_thirteenth: bool, covered: bool
) -> None:
    """A positive instalment covers the regular run unless reserved for the 13th."""
    fund = BASE.model_copy(
        update={
            "charged_in_months": months,
            "charged_on_thirteenth": separate_thirteenth,
            "extra_months": separate_thirteenth,
            "employer": FundAmount(annual=_series("120")),
        }
    )
    run = PayrollRun.thirteenth(2026, 6) if extra else PayrollRun.regular(2026, 6)
    assert _covers(_context(run=run), fund) is covered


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


@pytest.mark.parametrize(
    ("hours", "extra_payments", "due"),
    [(40, 0, "16"), (20, 1, "8.67")],
    ids=["full-month", "half-time-with-extra-twelfth"],
)
def test_alternative_element_posts_every_field(
    hours: int, extra_payments: int, due: str
) -> None:
    """The taxable element is €16, or €16 * 20/40 * 13/12 rounded to cents.

    It is not in the TFR base unless the clause says so.
    """
    amount = Decimal(due)
    fund = BASE.model_copy(update={"alternative_extra_payments": extra_payments})
    ctx = _context((fund,), weekly_hours=WeeklyHours(Decimal(hours)))
    outcome = contractual_funds(ctx)
    settlement = outcome.settlement
    assert outcome.elements == amount
    assert (settlement.inps_base, settlement.tfr_base, settlement.irpef_base) == (
        amount,
        Decimal(0),
        amount,
    )
    (item,) = settlement.items
    assert isinstance(item, FixedAllowanceEarning)
    assert (item.item_id, item.amount, item.allowance_code) == (
        f"health_test_element_{ctx.run_id}",
        amount,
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
        amount,
    )


@pytest.mark.parametrize(
    ("months", "employer", "solidarity", "employee", "total"),
    [
        (frozenset(), 20, 2, 4, 26),
        (frozenset({1, 6}), 70, 7, 14, 91),
    ],
    ids=["monthly-twelfths", "two-annual-instalments"],
)
def test_annual_shares_follow_the_instalment_calendar(
    months: frozenset[int], employer: int, solidarity: int, employee: int, total: int
) -> None:
    """June adds 120/12 and 24/12, or 120/2 and 24/2, to €10 and €2.

    The employer pays 10% solidarity; the decision cites the CCNL and year.
    """
    annual = BASE.model_copy(
        update={
            "charged_in_months": months,
            "employer": FundAmount(monthly=_series("10"), annual=_series("120")),
            "employee": FundAmount(monthly=_series("2"), annual=_series("24")),
        }
    )
    outcome = contractual_funds(_context((annual,), stated=frozenset({BASE.code})))
    assert [i.amount for i in outcome.settlement.items] == [
        Decimal(employer),
        Decimal(solidarity),
        Decimal(employee),
    ]
    (decision,) = outcome.decisions
    assert (decision.rule, decision.rule_version, decision.amount) == (
        "ccnl/turismo-federalberghi",
        "2026",
        Decimal(total),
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


@pytest.mark.parametrize(
    ("shares_on_extra", "element_on_extra", "amounts", "covered"),
    [
        (False, False, [], False),
        (False, True, [], True),
        (True, False, [10, 1, 2], True),
    ],
    ids=["monthly-only", "only-element-on-thirteenth", "shares-on-thirteenth"],
)
def test_extra_run_posts_only_shares_owed_on_it(
    shares_on_extra: bool, element_on_extra: bool, amounts: list[int], covered: bool
) -> None:
    """The €10 + €1 + €2 shares need their own clause for the thirteenth."""
    fund = BASE.model_copy(
        update={
            "extra_months": shares_on_extra,
            "alternative_extra_months": element_on_extra,
        }
    )
    ctx = _context(
        (fund,), stated=frozenset({fund.code}), run=PayrollRun.thirteenth(2026, 6)
    )
    outcome = contractual_funds(ctx)
    assert [i.amount for i in outcome.settlement.items] == list(map(Decimal, amounts))
    assert bool(outcome.decisions) is covered
    assert not outcome.issues


@pytest.mark.parametrize(
    "unpaid_leave", [False, True], ids=["paid-month", "unpaid-leave"]
)
def test_unpaid_leave_suspends_the_shares_of_a_marked_fund(unpaid_leave: bool) -> None:
    """A marked fund charges €10 + €1 + €2 only outside unpaid leave.

    Unpaid leave does not suspend a contribution by default: only a clause
    expressly marked as suspended makes it vanish.
    """
    held = BASE.model_copy(update={"suspended_in_unpaid_leave": True})
    ctx = _context((held,), stated=frozenset({held.code}))
    outcome = contractual_funds(ctx, unpaid_leave=unpaid_leave)
    assert [i.amount for i in outcome.settlement.items] == (
        [] if unpaid_leave else [Decimal(10), Decimal(1), Decimal(2)]
    )
    assert [i.code for i in outcome.issues] == ([SUSPENDED] if unpaid_leave else [])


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


def test_idle_month_posts_no_alternative_element() -> None:
    """An element paid whole still does not accrue in an idle vertical month."""
    fund = BASE.model_copy(update={"alternative_scaled": False})
    ctx = _context((fund,), work_pattern=WorkPattern(months=frozenset({5})))
    assert ctx.proration.idle
    assert _element(ctx, fund) == ExtraMonthSettlement()


def test_named_group_member_replaces_the_first_option() -> None:
    """Naming the second option posts its €7 share, not the first's element."""
    first = BASE.model_copy(update={"group": "group_test"})
    second = first.model_copy(
        update={
            "code": "second_option",
            "employer": FundAmount(monthly=_series("7")),
            "employee": None,
            "solidarity_rate": Decimal(0),
        }
    )
    outcome = contractual_funds(
        _context((first, second), stated=frozenset({second.code}))
    )
    (decision,) = outcome.decisions
    assert (decision.inputs, decision.amount) == ({"fund": second.code}, Decimal(7))
    assert [i.amount for i in outcome.settlement.items] == [Decimal(7)]


@pytest.mark.parametrize(
    ("stated", "amounts", "issues"),
    [
        (None, [10], [BY_DEFAULT]),
        (frozenset(), [], []),
        (frozenset({BASE.code}), [10], []),
    ],
    ids=["unstated", "expressly-omitted", "expressly-named"],
)
def test_explicit_statement_overrides_the_default_fund(
    stated: frozenset[str] | None, amounts: list[int], issues: list[str]
) -> None:
    """The €10 default share posts unless omitted, and only the default is noticed."""
    fund = BASE.model_copy(
        update={
            "default_paid": True,
            "alternative": None,
            "employee": None,
            "solidarity_rate": Decimal(0),
        }
    )
    outcome = contractual_funds(_context((fund,), stated=stated))
    assert [i.amount for i in outcome.settlement.items] == list(map(Decimal, amounts))
    assert [i.code for i in outcome.issues] == issues


def test_decision_adds_the_element_in_pay_to_the_paid_fund_shares() -> None:
    """The paid fund records €10 + €1 + €2 in postings, plus the €16 in pay.

    The same element covers the separately omitted fund and is not posted twice.
    """
    holder = BASE.model_copy(update={"alternative_in_pay": True})
    dependent = BASE.model_copy(
        update={
            "code": "dependent_test",
            "alternative": None,
            "alternative_in": holder.code,
        }
    )
    ctx = _context((holder, dependent), stated=frozenset({holder.code}))
    outcome = contractual_funds(ctx)
    assert outcome.elements == Decimal(0)
    assert [i.amount for i in outcome.settlement.items] == [
        Decimal(10),
        Decimal(1),
        Decimal(2),
    ]
    assert [(d.inputs, d.amount) for d in outcome.decisions] == [
        ({"fund": holder.code}, Decimal(29)),
        ({"fund": dependent.code}, Decimal(0)),
    ]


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
    (issue,) = outcome.issues
    assert (issue.code, issue.fact, issue.status) == (
        "contractual_funds_unknown",
        "contractual_funds",
        CalculationStatus.INCOMPLETE,
    )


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
