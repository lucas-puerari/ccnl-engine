"""The union dues of one run: the share of the base salary it withholds.

A worker who signed a delegation (``Employment.union_dues_from``) pays, on
each payment the CCNL names
(:class:`~italian_payroll_engine.personal_withholding.union.models.UnionDues`), its
share of the base salary the run pays, valued at the reference date of the
CCNL, or the amount the delegation sets (``Employment.union_dues_amount``),
which comes first: the monthly payslip, and the tredicesima and quattordicesima runs
when the CCNL counts 13 or 14 payments.  A run before the first month of
the delegation, an adjustment run, the extra months a termination settles
and a CCNL that sets no dues withhold nothing.  The run takes the dues
last, after the price of the board, from the net pay the other lines
leave (:mod:`~italian_payroll_engine.personal_withholding.net.services`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import (
    BaseSalaryEarning,
    FixedAllowanceEarning,
    SeniorityEarning,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _sum_ledger
from italian_payroll_engine.personal_withholding.net.services import (
    NetDeduction,
    withhold_from_net,
)
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.personal_withholding.union.models import UnionDues

__all__ = [
    "AMOUNT_UNKNOWN",
    "FEATURE",
    "UnionDuesPostings",
    "post_union_dues",
    "union_dues_due",
]

#: Capability the dues are decided and posted under.
FEATURE = "union_dues"

_ZERO = Decimal(0)
#: Reason of the decision that withholds the dues.
UNION_DUES = "union_dues_withheld"
#: Issue of a delegation whose amount only the caller knows.
AMOUNT_UNKNOWN = "union_dues_amount_unknown"
_DEDUCTION = NetDeduction(
    FEATURE, "union_dues", "union_dues_residual", "the union dues"
)
#: The fewest payments that bear the dues on an extra-month run.
_PAYMENTS_OF: dict[RunKind, int] = {
    RunKind.REGULAR: 12,
    RunKind.TERMINATION: 12,
    RunKind.THIRTEENTH: 13,
    RunKind.FOURTEENTH: 14,
}

_AMOUNT_ISSUE = CalculationIssue(
    code=AMOUNT_UNKNOWN,
    capability=FEATURE,
    message=(
        "a union delegation is in force and the CCNL leaves the amount to the "
        "delegation: nothing is withheld; state Employment.union_dues_amount"
    ),
    status=CalculationStatus.INCOMPLETE,
    cause=IssueCause.FACT,
    fact="union_dues_amount",
)

type UnionDuesPostings = tuple[
    tuple[PayItem, ...],
    tuple[LedgerEntry, ...],
    tuple[CalculationIssue, ...],
    tuple[CalculationDecision, ...],
]


def _table(series: TimeSeries, day: date) -> Decimal:
    """Look up the amount in a pay table.

    Returns:
        The dated table value, or zero when absent.
    """
    period = series.period_at(day)
    return _ZERO if period is None or period.value is None else Decimal(period.value)


def _reference_allowances(ctx: RunContext, dues: UnionDues, day: date) -> Decimal:
    """Look up the allowances covered by the dues.

    Returns:
        Their combined monthly value at the reference date.
    """
    return sum(
        (
            _table(allowance.monthly, day)
            for allowance in ctx.contract.level.fixed_allowances
            if allowance.code in dues.allowances
        ),
        _ZERO,
    )


def _in_force(ctx: RunContext) -> UnionDues | None:
    """Return the dues rule the run applies.

    Returns:
        The rule of the CCNL when a delegation is in force and the payment
        bears the dues; ``None`` otherwise.
    """
    rules = ctx.contract.ccnl.work_rules
    dues = None if rules is None else rules.union_dues
    start, day = ctx.request.union_dues_from, ctx.contract.tctx.competence
    needed = _PAYMENTS_OF.get(ctx.run_kind)
    if dues is None or needed is None or needed > dues.payments:
        return None
    if start is None:
        return None if ctx.request.union_dues_amount is None else dues
    return dues if (day.year, day.month) >= (start.year, start.month) else None


def union_dues_due(
    ctx: RunContext,
    items: Iterable[PayItem],
    *,
    paid_gross: Decimal = _ZERO,
    inps_base: Decimal = _ZERO,
) -> Decimal | None:
    """Return the union dues the run withholds.

    Returns:
        The amount the delegation sets, or the rate of the CCNL times the
        base salary the run pays, valued at the reference date, and the
        allowances the rule names, or times the whole monthly pay, rounded to
        the cent; zero without a delegation in force, a rule of the CCNL or
        a payment that bears the dues; ``None`` when the CCNL leaves the
        amount to the delegation and the request does not state it.
    """
    dues, stated = _in_force(ctx), ctx.request.union_dues_amount
    if dues is None:
        return _ZERO
    if dues.requires_pay and paid_gross <= 0:
        return _ZERO
    if stated is not None and not dues.floor:
        return money(stated)
    calculated = _calculated(ctx, dues, tuple(items), paid_gross, inps_base)
    if calculated is None or stated is None:
        return calculated
    return max(calculated, money(stated))


def _calculated(
    ctx: RunContext,
    dues: UnionDues,
    items: tuple[PayItem, ...],
    paid_gross: Decimal,
    inps_base: Decimal,
) -> Decimal | None:
    """Price the agreement's base.

    Returns:
        Rounded dues, or ``None`` for an unstated delegation-only amount.
    """
    day = ctx.contract.tctx.competence
    if dues.inps_rates:
        sector = ctx.request.employer.subsector or ""
        if sector in dues.inps_rates:
            return money(_table(dues.inps_rates[sector], day) * inps_base)
    if dues.rate is None:
        return None
    rate = _table(dues.rate, day)
    if not rate:
        return _ZERO
    if dues.paid_gross:
        return money(rate * max(_ZERO, paid_gross))
    if dues.whole_pay:
        return money(rate * ctx.monthly_gross)
    return money(rate * _table_base(ctx, dues, items, day))


def _paid_components(
    ctx: RunContext, dues: UnionDues, items: tuple[PayItem, ...]
) -> Decimal:
    """Select fixed components and seniority eligible under the agreement.

    Returns:
        Their combined paid amount.
    """
    codes = frozenset(dues.allowances)
    if dues.excluded_roles and dues.excluded_roles.intersection(
        ctx.request.held_roles or ()
    ):
        codes -= {dues.role_excluded_allowance}
    extras = sum(
        (
            i.amount
            for i in items
            if isinstance(i, FixedAllowanceEarning) and i.allowance_code in codes
        ),
        _ZERO,
    )
    if dues.seniority:
        extras += sum(
            (i.amount for i in items if isinstance(i, SeniorityEarning)), _ZERO
        )
    return extras


def _table_base(
    ctx: RunContext, dues: UnionDues, items: tuple[PayItem, ...], day: date
) -> Decimal:
    """Build the base for a table-based dues rate.

    Returns:
        The paid salary and eligible allowances valued at the rule's date.
    """
    salary = ctx.contract.level.base_salary
    now = _table(salary, day)
    paid = sum((i.amount for i in items if isinstance(i, BaseSalaryEarning)), _ZERO)
    reference = dues.reference.on(day)
    table = (
        dues.level_bases.get(ctx.contract.level.code, salary)
        if dues.level_bases
        else salary
    )
    base = paid * _table(table, reference) / now if now else _ZERO
    if dues.reference_allowances:
        return base + (
            paid * _reference_allowances(ctx, dues, reference) / now if now else _ZERO
        )
    return base + _paid_components(ctx, dues, items)


def post_union_dues(
    ctx: RunContext,
    items: Iterable[PayItem],
    entries: tuple[LedgerEntry, ...],
    *,
    inps_base: Decimal = _ZERO,
) -> UnionDuesPostings:
    """Withhold the union dues of the run from the net pay ``entries`` leave.

    Returns:
        The withholding line, its entry, the issue of what the net does not
        cover and the decision of the dues; all empty when none is due, and
        the issue alone when the amount of the delegation is not stated.
    """
    gross = _sum_ledger(entries, AccountKind.CASH_EARNINGS) - _sum_ledger(
        entries, AccountKind.EMPLOYEE_DEDUCTIONS
    )
    due = union_dues_due(ctx, items, paid_gross=gross, inps_base=inps_base)
    if due is None:
        return (), (), (_AMOUNT_ISSUE,), ()
    if not due:
        return (), (), (), ()
    lines, posted, issues = withhold_from_net(ctx, entries, due, _DEDUCTION)
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=UNION_DUES,
        rule=f"{ctx.contract.ccnl.meta.ccnl_id}:work_rules.union_dues",
        rule_version=str(ctx.contract.tctx.competence.year),
        amount=due,
    )
    return lines, posted, issues, (decision,)
