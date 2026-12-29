"""Sum paid at the end of an employment too short for the contribution.

Prevedi, accord of 4 July 2025 point 3 and addendum of 15 July 2025: an
employment of up to three months of a worker hired from 1 October 2025
receives "al momento della cessazione [...] un importo lordo".  Impiegati:
the monthly value of table A times the months counted, "con le competenze di
fine rapporto".  Operai: the hourly value of table B times the ordinary hours
worked, "arrotondato all'euro" and paid "al netto delle ritenute di legge"
to the Cassa Edile.  It is pay with contributions and IRPEF that "non ha
incidenza su alcun istituto retributivo, ivi compreso il trattamento di fine
rapporto".
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.hourly.absence.handlers import ACCRUAL_ITEM
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.fund.contractual.deferral.rules import new_hire
from italian_payroll_engine.fund.contractual.models import EARLIER_HOURS_UNKNOWN
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    EmployeeWithholdingItem,
    FixedAllowanceEarning,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.fund.contractual.deferral.rules import NewHire
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["CODE", "EndSum", "end_sum"]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_KIND = "fixed_allowance_earning"
_ACCRUAL_KIND = "employee_withholding_item"
_CAPABILITY = "pension_fund_contribution"
#: Allowance code of the sum on the payslip.
CODE = "IMPORTO_SOSTITUTIVO_PREVEDI"
_HOURS_UNKNOWN = replace(
    EARLIER_HOURS_UNKNOWN,
    code="contractual_fund_end_hours_unknown",
    fact="ordinary_hours_worked",
    message=(
        "the sum paid in place of the contractual fund contribution at the end "
        "of a short employment is per ordinary hour worked: the amounts shown "
        "leave it out; state PeriodFacts.ordinary_hours_worked"
    ),
)
_NO_VALUE = CalculationIssue(
    code="contractual_fund_end_sum_not_computed",
    capability=_CAPABILITY,
    message=(
        "the end of a short employment owes a sum in place of the contractual "
        "fund contribution, and the tables of the accord print no value for "
        "this worker (e.g. an apprentice): the amounts shown leave it out"
    ),
    status=CalculationStatus.INCOMPLETE,
    cause=IssueCause.RULE,
)


@dataclass(frozen=True)
class EndSum:
    """The sum a run pays, with what it adds to the totals."""

    amount: Decimal = _ZERO
    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` with the sum in the INPS and IRPEF bases.

        Returns:
            A copy of ``totals``, the TFR base unchanged.
        """
        return replace(
            totals,
            inps_base=totals.inps_base + self.amount,
            irpef_base=totals.irpef_base + self.amount,
            decisions=totals.decisions + self.decisions,
            issues=totals.issues + self.issues,
        )


def end_sum(ctx: RunContext) -> EndSum:
    """Return the sum the run pays in place of the contribution.

    Returns:
        Nothing for a run that does not close the employment, or one the
        deferral does not cover; an issue when a fact or a value is missing.
    """
    hire = new_hire(ctx)
    if hire is None or not hire.waiting or not ctx.closes_employment:
        return EndSum()
    spec = ctx.contract.ccnl.parameters.contractual_fund_contribution
    hourly = spec is not None and ctx.worker_category in (spec.hourly_categories or ())
    table = hire.rule.end_sum_hourly if hourly else hire.rule.end_sum_monthly
    value = table.get(ctx.contract.level.code)
    if value is None or isinstance(ctx.request.contract_type, Apprentice):
        return EndSum(issues=(_NO_VALUE,))
    if not hourly:
        return _posted(ctx, hire, value, Decimal(hire.months))
    hours, earlier = _hours(ctx)
    if hours is None or earlier is None:
        issue = _HOURS_UNKNOWN if hours is None else EARLIER_HOURS_UNKNOWN
        return EndSum(issues=(issue,))
    return _posted(ctx, hire, value, hours + sum(earlier, _ZERO), to_cassa=True)


def _hours(ctx: RunContext) -> tuple[Decimal | None, tuple[Decimal, ...] | None]:
    """Return the ordinary hours of the month and those of the earlier ones.

    Returns:
        Each ``None`` when not stated; no earlier month for a worker hired
        in the month of the run.
    """
    request, period = ctx.request, ctx.request.employment_period
    month = request.period_id
    own = request.ordinary_hours_worked
    first = period is not None and (
        (period.started_on.year, period.started_on.month) == (month.year, month.month)
    )
    earlier = () if first else request.earlier_ordinary_hours
    return None if own is None else own.value, earlier


def _posted(
    ctx: RunContext,
    hire: NewHire,
    value: Decimal,
    quantity: Decimal,
    *,
    to_cassa: bool = False,
) -> EndSum:
    """Return the earning, with the net withheld for the Cassa Edile.

    The accrual is posted at the gross: the run sets it to the gross less its
    share of the contributions and of the IRPEF once they are known
    (:mod:`~italian_payroll_engine.compensation.hourly.absence.services`).

    Returns:
        The sum of ``quantity`` months or hours; nothing when it is zero.
    """
    amount = money(value * quantity)
    if to_cassa:
        amount = (value * quantity).quantize(_ONE, rounding=ROUND_HALF_UP)
    if amount <= _ZERO:
        return EndSum()
    payment, item_id = ctx.contract.tctx.payment, f"fund_end_sum_{ctx.run_id}"
    items: list[PayItem] = [
        FixedAllowanceEarning(
            item_id=item_id,
            competence_period=ctx.cp,
            payment_date=payment,
            quantity=quantity,
            amount=amount,
            source="Importo sostitutivo del contributo contrattuale Prevedi",
            allowance_code=CODE,
        )
    ]
    entries = [_entry(ctx, item_id, _KIND, AccountKind.CASH_EARNINGS, amount)]
    inputs: dict[str, Decimal | str] = {"value": value, "quantity": quantity}
    if to_cassa:
        accrual_id = f"{item_id}_accrual"
        items.append(
            EmployeeWithholdingItem(
                item_id=accrual_id,
                competence_period=ctx.cp,
                payment_date=payment,
                quantity=_ONE,
                amount=amount,
                source="Importo sostitutivo Prevedi versato alla Cassa Edile",
            )
        )
        account = AccountKind.BILATERAL_FUND_EMPLOYEE
        entries.append(_entry(ctx, accrual_id, _ACCRUAL_KIND, account, amount))
        inputs[ACCRUAL_ITEM] = accrual_id
    rule, version = _ccnl_rule(ctx.contract.ccnl, ctx.contract.tctx.competence.year)
    decision = CalculationDecision(
        capability=_CAPABILITY,
        status=CalculationStatus.FINAL,
        reason_code="contractual_fund_end_sum_paid",
        rule=f"{rule}:contractual_fund_contribution.deferral",
        rule_version=version,
        source=hire.rule.provenance.location,
        inputs=inputs,
        amount=amount,
    )
    return EndSum(amount, tuple(items), tuple(entries), (decision,))


def _entry(
    ctx: RunContext, item_id: str, kind: str, account: AccountKind, amount: Decimal
) -> LedgerEntry:
    policy = _require_resolution(ctx.resolver, kind, ctx.policy_context)
    return _make_entry(
        item_id,
        item_id,
        kind,
        ctx.cp,
        ctx.contract.tctx.payment,
        account,
        amount,
        policy_id=policy.policy_id,
    )
