"""Credits, withholding cap and base posting of one run."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.board.price.services import withhold_board
from italian_payroll_engine.compensation.meal.contribution.services import (
    contribution_decision,
    contribution_due,
    withhold_meal_contribution,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.prior.rules import taken_in_now
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.services import (
    _build_pay_items,
    _project_ledger,
)
from italian_payroll_engine.pay_item.facade import TaxCreditItem
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
)
from italian_payroll_engine.personal_withholding.damage.services import (
    post_with_damages,
)
from italian_payroll_engine.personal_withholding.fine.services import withhold_fine
from italian_payroll_engine.personal_withholding.foreign.services import (
    foreign_salary_decision,
)
from italian_payroll_engine.personal_withholding.net.services import withhold_in_turn
from italian_payroll_engine.personal_withholding.services import (
    PersonalWithholdingPostings,
)
from italian_payroll_engine.personal_withholding.union.services import post_union_dues
from italian_payroll_engine.tax_credit.recovery.services import (
    CarriedRecoveries,
    post_carried_recoveries,
)
from italian_payroll_engine.tax_credit.somma_esente.services import (
    SommaEsenteOutcome,
    SommaEsentePosting,
    resolve_somma_esente,
)
from italian_payroll_engine.termination.notice.debt.services import withhold_worker_debt
from italian_payroll_engine.withholding.assistance.services import (
    Form730Postings,
    settle_form730,
)
from italian_payroll_engine.withholding.cap.debt.services import (
    NetPayDebt,
    settle_net_pay_debt,
)
from italian_payroll_engine.withholding.cap.services import cap_withholding, run_net
from italian_payroll_engine.withholding.deferral.services import (
    DeferredPostings,
    defer_shortfall,
    post_deferred,
)
from italian_payroll_engine.withholding.rules import (
    WithholdingTopic,
    withholding_rule,
)

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _PeriodAmounts
    from italian_payroll_engine.irpef.results import TaxComputation
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.withholding.cap.services import CappedWithholding


@dataclass(frozen=True)
class RunCredits:
    """Somma esente and recoveries carried from an earlier tax year."""

    somma: SommaEsenteOutcome
    carried: CarriedRecoveries


@dataclass(frozen=True)
class RunPostings:
    """Base pay items and ledger of the run after the withholding cap.

    ``amounts`` are those after the cap; ``entries`` hold every ledger entry, the
    base ones first, then the deferred IRPEF and the personal withholdings.
    """

    amounts: _PeriodAmounts
    pay_items: tuple[PayItem, ...]
    entries: tuple[LedgerEntry, ...]
    capped: CappedWithholding
    deferred: DeferredPostings = field(default_factory=DeferredPostings)
    personal: PersonalWithholdingPostings = field(
        default_factory=PersonalWithholdingPostings
    )
    form730: Form730Postings = field(default_factory=Form730Postings)
    net_pay_debt: NetPayDebt = field(default_factory=NetPayDebt)


def _no_credits(ctx: RunContext) -> RunCredits:
    """Return the credits of an employer that is not a withholding agent.

    Such an employer recognizes no credit and withholds no tax, so an opening
    state with one of them to recover or to withhold cannot come from its payslips.

    Returns:
        Neither a somma esente nor a carried recovery.

    Raises:
        InvalidInputError: When the opening state carries a recovery,
            surtax to withhold, a withholding shortfall or IRPEF or surtax
            withheld.
    """
    opening = ctx.opening
    ytd = opening.cash
    obligations = opening.cash.obligations
    carried = (
        obligations.recoveries or obligations.surtax or obligations.deferred_shortfall
    )
    if carried or ytd.shortfall.total or ytd.tax.irpef or ytd.tax.surtax:
        law = withholding_rule(WithholdingTopic.AGENTS, ctx.fiscal_year)
        msg = (
            f"the employer is not a withholding agent ({law.citation}): the "
            "opening state cannot carry credit recoveries, surtax to "
            "withhold, a withholding shortfall or tax withheld"
        )
        raise InvalidInputError(msg, feature="withholding_agent")
    return RunCredits(SommaEsenteOutcome(), CarriedRecoveries())


def run_credits(
    ctx: RunContext, tax_computation: TaxComputation, deduction: Decimal | None
) -> RunCredits:
    """Settle the somma esente and post the recoveries carried into the year.

    ``deduction`` is the balance of the ulteriore detrazione the run settles.

    Returns:
        The somma esente outcome and the carried recoveries of the run;
        none for an employer that is not a withholding agent.
    """
    if not ctx.withholding_agent:
        return _no_credits(ctx)
    request, contract = ctx.request, ctx.contract
    run = ctx.installment_run
    somma = resolve_somma_esente(
        tax_computation,
        contract.year_rules,
        ctx.opening,
        ctx.withholding,
        ctx.fiscal_year,
        SommaEsentePosting(
            ctx.resolver,
            ctx.policy_context,
            ctx.cp,
            request.payment_date,
            ctx.run_id,
            run,
        ),
        request.current_year,
        taken_in_now(
            request.current_year,
            conguaglio=ctx.conguaglio,
            settled=ctx.opening.cash.conguaglio is not None,
        ).somma_esente,
        deduction or Decimal(0),
    )
    carried = post_carried_recoveries(
        ctx.opening.cash.obligations,
        ctx.fiscal_year,
        ctx.resolver,
        ctx.policy_context,
        ctx.cp,
        request.payment_date,
        ctx.run_id,
        run,
    )
    return RunCredits(somma, carried)


def _base_ledger(ctx: RunContext, amounts: _PeriodAmounts) -> tuple[LedgerEntry, ...]:
    request = ctx.request
    return _project_ledger(
        amounts,
        ctx.chain,
        request.period_id,
        request.payment_date,
        ctx.resolver,
        ctx.policy_context,
        run_tag=ctx.run_id,
    )


def _recovery_adjustment(
    ctx: RunContext, amount: Decimal
) -> tuple[tuple[PayItem, ...], tuple[LedgerEntry, ...]]:
    """Return the ``credit_recovery_shortfall`` line of ``amount``.

    A positive ``amount`` is a recovery of the run the pay does not cover:
    it is given back on ``CREDIT_RECOVERY_SHORTFALL``.  A negative one is a
    recovery carried in and withheld now, posted to ``CREDIT_RECOVERIES``.
    Neither is coded: the shortfall is not tracked by recovered credit.

    Returns:
        Empty tuples for a zero amount; otherwise one signed tax credit
        item and its non-negative entry.
    """
    if amount == Decimal(0):
        return (), ()
    item_id = f"credit_recovery_shortfall_{ctx.run_id}"
    payment_date = ctx.request.payment_date
    policy_id = _require_resolution(
        ctx.resolver, "tax_credit_item", ctx.policy_context
    ).policy_id
    item = TaxCreditItem(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment_date,
        quantity=Decimal(1),
        amount=amount,
    )
    entry = _make_entry(
        item_id,
        item_id,
        "tax_credit_item",
        ctx.cp,
        payment_date,
        (
            AccountKind.CREDIT_RECOVERY_SHORTFALL
            if amount > 0
            else AccountKind.CREDIT_RECOVERIES
        ),
        abs(amount),
        policy_id=policy_id,
    )
    return (item,), (entry,)


def post_run(
    ctx: RunContext,
    amounts: _PeriodAmounts,
    other_entries: tuple[LedgerEntry, ...],
    worker_debt: Decimal = Decimal(0),
    board: Decimal = Decimal(0),
    fine: Decimal = Decimal(0),
    *,
    inps_base: Decimal = Decimal(0),
) -> RunPostings:
    """Cap the withholding to the pay left and post the base lines of the run.

    The base ledger is projected once, and again when the cap lowered the
    IRPEF or surtax of the run.  A credit recovery the pay cannot cover is
    given back by one ``credit_recovery_shortfall`` line.  On a written
    request the IRPEF shortfall of the conguaglio is deferred to the next
    year, and the IRPEF an earlier conguaglio deferred is withheld from the
    pay left after every other line.  The personal withholdings come last,
    on the net pay of the run, and after them the notice indemnity a
    resigning worker owes (``worker_debt``), the price of the board the
    worker took (``board``), the disciplinary fines (``fine``) and the
    union dues of a signed delegation. The payroll debt adjustment follows
    them, so it only uses the net that these withholdings leave.

    Returns:
        The capped amounts, the base pay items and every ledger entry.
    """
    request, opening = ctx.request, ctx.opening
    ledger_entries = _base_ledger(ctx, amounts)
    capped = cap_withholding(
        amounts,
        ledger_entries + other_entries,
        opening.cash.shortfall,
        last_slot=ctx.conguaglio,
        rules=ctx.contract.year_rules,
    )
    capped, opened = defer_shortfall(ctx, capped)
    if capped.amounts is not amounts:
        amounts = capped.amounts
        ledger_entries = _base_ledger(ctx, amounts)
    pay_items = _build_pay_items(
        amounts, ctx.chain, request.period_id, request.payment_date, run_tag=ctx.run_id
    )
    items, entries = _recovery_adjustment(ctx, capped.recovery_adjustment)
    all_entries = ledger_entries + other_entries + entries
    deferred = post_deferred(ctx, run_net(all_entries), opened)
    all_entries += deferred.entries
    form730 = settle_form730(ctx, run_net(all_entries))
    all_entries += form730.entries
    personal = post_with_damages(ctx, all_entries)
    taken_items, taken_entries, taken_issues = withhold_in_turn(
        ctx,
        all_entries + personal.entries,
        (
            (withhold_worker_debt, worker_debt),
            (withhold_board, board),
            (withhold_fine, fine),
            (withhold_meal_contribution, contribution_due(ctx)),
        ),
    )
    union_items, union_entries, union_issues, union_decisions = post_union_dues(
        ctx,
        pay_items,
        all_entries + personal.entries + taken_entries,
        inps_base=inps_base,
    )
    personal = replace(
        personal,
        items=personal.items + taken_items + union_items,
        entries=personal.entries + taken_entries + union_entries,
        issues=personal.issues + taken_issues + union_issues,
        decisions=personal.decisions
        + union_decisions
        + foreign_salary_decision(ctx)
        + contribution_decision(ctx, taken_entries),
    )
    all_entries += personal.entries
    net_pay_debt = settle_net_pay_debt(ctx, all_entries)
    return RunPostings(
        amounts,
        pay_items + items + deferred.items + form730.items + personal.items,
        all_entries + net_pay_debt.entries,
        capped,
        deferred,
        personal,
        form730,
        net_pay_debt,
    )
