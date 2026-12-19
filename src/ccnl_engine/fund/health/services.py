"""The contractual funds of a run: the shares, or the element instead.

For every fund of the CCNL that covers the worker (:class:`~ccnl_engine.
fund.health.models.ContractualFund`): a fund owed with no alternative is
paid; for a fund with an elemento distinto, or one way of a group, the
employer states whether it pays it (``EmployerProfile.contractual_funds``).
A fund paid posts the employer share as a cost, with the INPS solidarity
contribution, and withholds the worker share (with the months a fixed term
bears whole at its end), out of the IRPEF base for a health fund, the INPS
base taking the ``inps_base_share`` of both less the worker share (rounded
once on the total of the funds); a fund not paid owes its elemento
distinto, an earning in the INPS and IRPEF bases (and the TFR base when the
CCNL says so).  Shares are per capita (one in percent follows the minimo);
the element is pay, following the minimo unless owed in full.  Unstated
choices are a missing fact: the owed funds are posted, the others are not.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from ccnl_engine.extra_month.settlement.services import ExtraMonthSettlement
from ccnl_engine.fund.health.default import (
    CAPABILITY,
    FACT,
    by_default,
    fund_notices,
    unknown_issue,
)
from ccnl_engine.fund.health.enrolment.rules import enrolment_fee
from ccnl_engine.fund.health.fixed_term.rules import idle_months
from ccnl_engine.fund.health.rules import (
    cassa_edile_inps_delta,
    excluded,
    fund_rate_base,
    with_opt_ins,
    yearly_share,
)
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.pay_item.models import (
    EmployeeWithholdingItem,
    EmployerContributionItem,
    FixedAllowanceEarning,
    WelfareItem,
)
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.pay_item.services import _make_entry
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.fund.health.models import ContractualFund, FundAmount
    from ccnl_engine.period.context.services import RunContext

__all__ = ["CAPABILITY", "FACT", "FundOutcome", "contractual_funds"]

_ZERO = Decimal(0)
_ONE_TWELFTH = Decimal(1) / 12
_EXTRA_KINDS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


@dataclass(frozen=True)
class FundOutcome:
    """What the contractual funds add to a run.

    Attributes:
        settlement: Items, ledger entries and bases of the run.
        decisions: One decision per fund that covers the worker.
        issues: The missing fact, when the funds are not stated.
        elements: Amount of the elementi distinti paid in place of a fund.
    """

    settlement: ExtraMonthSettlement = field(default_factory=ExtraMonthSettlement)
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()
    elements: Decimal = _ZERO


def contractual_funds(ctx: RunContext) -> FundOutcome:
    """Return the shares or the elements of the funds of the run.

    Returns:
        The outcome; empty when no fund of the CCNL covers the worker on
        this run.
    """
    covered = tuple(
        f for f in ctx.contract.ccnl.parameters.health_funds if _covers(ctx, f)
    )
    if not covered:
        return FundOutcome()
    stated = ctx.request.employer.contractual_funds
    funds = by_default(_one_per_group(covered, stated), stated)
    chosen = tuple(f for f in funds if _a_choice(f))
    if stated is None and chosen:
        owed = tuple(f for f in funds if not _a_choice(f))
        posted = _post(ctx, owed, frozenset(f.code for f in owed))
        outcome = FundOutcome(
            elements=posted.elements,
            settlement=posted.settlement,
            decisions=posted.decisions
            + tuple(_decision(ctx, f, "required_fact_missing", None) for f in chosen),
            issues=(unknown_issue(chosen),),
        )
    else:
        paid = frozenset(stated or ()) | frozenset(
            f.code for f in funds if not _a_choice(f)
        )
        outcome = with_opt_ins(ctx, funds, paid, _post)
    notice = fund_notices(ctx, funds, stated)
    return replace(outcome, issues=(*outcome.issues, *notice))


def _a_choice(fund: ContractualFund) -> bool:
    """Whether the employer chooses between ``fund`` and something else.

    A fund with an elemento distinto, its own or another fund's, or one way
    of a group, is a choice; a fund owed with no alternative is paid.

    Returns:
        True when the fund needs ``EmployerProfile.contractual_funds``.
    """
    return (
        fund.alternative is not None
        or fund.alternative_in is not None
        or fund.group is not None
    )


def _post(
    ctx: RunContext, funds: tuple[ContractualFund, ...], paid: frozenset[str]
) -> FundOutcome:
    """Post the shares of the funds paid and the elements of the others.

    Returns:
        The settlement and one decision per fund.
    """
    parts = [_paid(ctx, f) if f.code in paid else _element(ctx, f) for f in funds]
    elements = (p for f, p in zip(funds, parts, strict=True) if f.code not in paid)
    return FundOutcome(
        elements=sum((i.amount for p in elements for i in p.items), _ZERO),
        settlement=ExtraMonthSettlement(
            items=tuple(i for p in parts for i in p.items),
            entries=tuple(e for p in parts for e in p.entries),
            inps_base=money(sum((p.inps_base for p in parts), _ZERO)),
            tfr_base=sum((p.tfr_base for p in parts), _ZERO),
            irpef_base=sum((p.irpef_base for p in parts), _ZERO),
        ),
        decisions=tuple(
            _decision(
                ctx,
                f,
                "fund_paid" if f.code in paid else "alternative_element_paid",
                p,
            )
            for f, p in zip(funds, parts, strict=True)
        ),
    )


def _one_per_group(
    funds: tuple[ContractualFund, ...], stated: frozenset[str] | None
) -> tuple[ContractualFund, ...]:
    """Keep one way of each group of alternative funds.

    Returns:
        The ungrouped funds and, of each group, the funds the employer
        names, or its first fund when it names none (or states nothing).
    """
    named = stated or frozenset()
    kept: list[ContractualFund] = []
    for fund in funds:
        if fund.group is None:
            kept.append(fund)
            continue
        members = [f for f in funds if f.group == fund.group]
        chosen = [f for f in members if f.code in named] or members[:1]
        if fund in chosen:
            kept.append(fund)
    return tuple(kept)


def _covers(ctx: RunContext, fund: ContractualFund) -> bool:
    """Whether ``fund`` covers the worker on this run.

    Returns:
        True when the category, level and contract are covered and the fund
        or its element is due on the kind of run.
    """
    if fund.categories is not None and ctx.worker_category not in fund.categories:
        return False
    if fund.levels is not None and ctx.contract.level.code not in fund.levels:
        return False
    if excluded(fund, ctx):
        return False
    extra = ctx.run_kind in _EXTRA_KINDS
    share = yearly_share(fund, ctx)
    if share is not None:
        return not extra and share > 0
    return not extra or fund.extra_months or fund.alternative_extra_months


def _monthly(
    ctx: RunContext,
    fund: ContractualFund,
    amount: FundAmount | None,
    *,
    scaled: bool = False,
    share: Decimal | None = None,
) -> Decimal:
    """Return ``amount`` on the minimo of the run.

    Returns:
        The fixed amount, scaled like the minimo when ``scaled``, plus the
        rate of the minimo and the ``rate_allowances`` (or of the whole pay:
        ``rate_base``), to the cent; zero for no amount.
    """
    if amount is None:
        return _ZERO
    day, paid = ctx.contract.tctx.competence, ctx.chain.base
    rate_base = fund_rate_base(ctx, fund, ratei=amount is not fund.alternative)
    full = ctx.contract.level.base_salary.value_at(day)
    fixed = _ZERO if amount.monthly is None else amount.monthly.value_at(day)
    if amount.annual is not None:
        fixed += amount.annual.value_at(day) * (share or _ONE_TWELFTH)
    rate = _ZERO if amount.rate is None else amount.rate.value_at(day)
    if scaled:
        fixed = fixed * paid / full
    return money(fixed + rate * rate_base)


def _paid(ctx: RunContext, fund: ContractualFund) -> ExtraMonthSettlement:
    if ctx.run_kind in _EXTRA_KINDS and not fund.extra_months:
        return ExtraMonthSettlement()
    share = yearly_share(fund, ctx)
    reduced = _reduced(ctx, fund)
    employer_share = fund.reduced_employer if reduced else None
    employee_share = fund.reduced_employee if reduced else None
    employer = _monthly(ctx, fund, employer_share or fund.employer, share=share)
    employer += enrolment_fee(fund, ctx)
    employee = _monthly(ctx, fund, employee_share or fund.employee, share=share)
    if ctx.proration.idle:  # owed for the month, no pay to withhold the share
        employee = _ZERO
    if months := idle_months(fund, ctx):  # a fixed term bears the months left whole
        employee += months * (employer + _monthly(ctx, fund, fund.employee))
    solidarity = money(employer * fund.solidarity_rate)
    if fund.welfare:
        return _welfare(ctx, fund, employer)
    cp, payment = ctx.cp, ctx.contract.tctx.payment
    base = f"{fund.code}_{ctx.run_id}"
    items: list[EmployerContributionItem | EmployeeWithholdingItem] = []
    entries = []
    for suffix, amount, account, item_type, kind in (
        (
            "er",
            employer,
            AccountKind.BILATERAL_FUND_EMPLOYER,
            EmployerContributionItem,
            "employer_contribution_item",
        ),
        (
            "solidarity",
            solidarity,
            AccountKind.EMPLOYER_CONTRIBUTIONS,
            EmployerContributionItem,
            "employer_contribution_item",
        ),
        (
            "emp",
            employee,
            AccountKind.BILATERAL_FUND_EMPLOYEE,
            EmployeeWithholdingItem,
            "employee_withholding_item",
        ),
    ):
        if not amount:
            continue
        item_id = f"{base}_{suffix}"
        items.append(
            item_type(
                item_id=item_id,
                competence_period=cp,
                payment_date=payment,
                quantity=Decimal(1),
                amount=amount,
                source=fund.description,
            )
        )
        entries.append(
            _make_entry(item_id, item_id, kind, cp, payment, account, amount)
        )
    return ExtraMonthSettlement(
        items=tuple(items),
        entries=tuple(entries),
        inps_base=cassa_edile_inps_delta(employer, employee, fund.inps_base_share),
        irpef_base=-employee if fund.employee_deductible else _ZERO,
    )


def _reduced(ctx: RunContext, fund: ContractualFund) -> bool:
    """Return whether the reduced shares of short part time apply.

    Returns:
        True when the fund sets ``reduced_up_to_weekly_hours`` and the
        worker works at most that many hours a week.
    """
    limit, hours = fund.reduced_up_to_weekly_hours, ctx.request.weekly_hours
    return limit is not None and hours is not None and Decimal(hours.value) <= limit


def _welfare(
    ctx: RunContext, fund: ContractualFund, amount: Decimal
) -> ExtraMonthSettlement:
    """Post a welfare benefit the employer makes available to the worker.

    Returns:
        A welfare item and its non-cash benefit entry, an employer cost
        outside the pay and its bases.
    """
    item_id = f"{fund.code}_{ctx.run_id}_welfare"
    cp, payment = ctx.cp, ctx.contract.tctx.payment
    item = WelfareItem(
        item_id=item_id,
        competence_period=cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=amount,
        source=fund.description,
    )
    entry = _make_entry(
        item_id,
        item_id,
        "welfare_item",
        cp,
        payment,
        AccountKind.NON_CASH_BENEFITS,
        amount,
    )
    return ExtraMonthSettlement(items=(item,), entries=(entry,))


def _element(ctx: RunContext, fund: ContractualFund) -> ExtraMonthSettlement:
    share = fund.element_share(extra_run=ctx.run_kind in _EXTRA_KINDS)
    if fund.alternative is None or not share:
        return ExtraMonthSettlement()
    monthly = _monthly(ctx, fund, fund.alternative, scaled=fund.alternative_scaled)
    amount = money(monthly * share)
    item_id = f"{fund.code}_element_{ctx.run_id}"
    cp, payment = ctx.cp, ctx.contract.tctx.payment
    item = FixedAllowanceEarning(
        item_id=item_id,
        competence_period=cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=amount,
        source=f"elemento distinto in place of {fund.description}",
        allowance_code=f"{fund.code}_element",
    )
    entry = _make_entry(
        item_id,
        item_id,
        "fixed_allowance_earning",
        cp,
        payment,
        AccountKind.CASH_EARNINGS,
        amount,
    )
    return ExtraMonthSettlement(
        items=(item,),
        entries=(entry,),
        inps_base=amount,
        tfr_base=amount if fund.alternative_tfr else _ZERO,
        irpef_base=amount,
    )


def _decision(
    ctx: RunContext,
    fund: ContractualFund,
    reason: str,
    part: ExtraMonthSettlement | None,
) -> CalculationDecision:
    ccnl = ctx.contract.ccnl
    ruleset = ccnl.ruleset
    amount = None if part is None else sum((e.amount for e in part.entries), _ZERO)
    location = fund.provenance.location
    return CalculationDecision(
        capability=CAPABILITY,
        status=CalculationStatus.FINAL
        if part is not None
        else CalculationStatus.INCOMPLETE,
        reason_code=reason,
        rule=f"ccnl/{ccnl.meta.ccnl_id}" if ruleset is None else ruleset.id,
        rule_version=str(ctx.contract.tctx.competence.year)
        if ruleset is None
        else ruleset.version,
        inputs={"fund": fund.code},
        source=location,
        amount=amount,
    )
