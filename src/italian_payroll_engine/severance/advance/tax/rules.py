"""The separate tax of an advance on the TFR (art. 19 c. 4 TUIR).

"Sulle anticipazioni e sugli acconti [...] si applica l'aliquota determinata [...]
a norma dei commi 1, 2 e 2-bis, considerando l'importo accantonato, aumentato
dalle anticipazioni e degli acconti complessivamente erogati e al netto delle
rivalutazioni già assoggettate ad imposta sostitutiva", "salvo conguaglio all'atto
della liquidazione definitiva".  Agenzia delle Entrate circ. 29/E of 20 March 2001,
par. 1.1.4-1.1.5: the rate applies to the advance less the revaluations it holds,
no deduction is due on an advance ("non competono detrazioni d'imposta, mentre si
scomputano le ritenute già operate su precedenti anticipazioni").

The rate is the average rate on the TFR accrued up to the month of the run.  An
employment with no whole month of service yet counts one: no source says how to
divide by none, and the rate is then the lowest one that a month gives.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.severance.advance.rules import total
from italian_payroll_engine.severance.settlement.fund.services import _rules_of
from italian_payroll_engine.severance.settlement.gap.models import (
    _ADVANCE_NO_RULES,
    _ADVANCES_OF_YEAR,
    _REVALUATIONS_UNKNOWN,
    _Gap,
)
from italian_payroll_engine.severance.settlement.tax.rules import (
    _rate_gap,
    average_rate,
    months_of_service,
    untaxed,
    with_advances,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
    from italian_payroll_engine.severance.settlement.fund.services import _Fund
    from italian_payroll_engine.severance.settlement.models import TfrSettlementRules

__all__ = ["AccruedTfr", "AdvanceTax", "advance_tax"]

_ZERO = Decimal(0)


@dataclass(frozen=True)
class AccruedTfr:
    """The TFR accrued when a run pays its advances.

    Attributes:
        started_on: First day of the employment.
        fund: The fund at 31 December of the year before.
        quotas: The quotas of the year, the run's own included.
        advances: The advances of the year already paid, in the order paid.
    """

    started_on: date
    fund: _Fund
    quotas: Decimal
    advances: tuple[TfrAdvancePaid, ...] = ()

    @property
    def gross(self) -> Decimal:
        """The TFR accrued before the advances of the year."""
        return self.fund.amount + self.quotas

    @property
    def left(self) -> Decimal:
        """The TFR accrued less the advances of the year."""
        return self.gross - total(self.advances)


@dataclass(frozen=True)
class AdvanceTax:
    """The separate tax of one advance.

    Attributes:
        taxable: The advance less the revaluations it holds, ``None`` when
            not known.
        tax: The IRPEF withheld, ``None`` when not computed.
        gap: Why it is not computed, ``None`` when it is.
        inputs: Normalized inputs of the decision.
    """

    taxable: Decimal | None = None
    tax: Decimal | None = None
    gap: _Gap | None = None
    inputs: dict[str, Decimal | str] = field(default_factory=dict)


def _months(ctx: RunContext, accrued: AccruedTfr, rules: TfrSettlementRules) -> int:
    """Return the months of service up to the run, at least one.

    Returns:
        The months to the last day of the month of the run, or to the end of
        the employment when it comes before.
    """
    year, month = ctx.cp.year, ctx.cp.month
    last = date(year, month, calendar.monthrange(year, month)[1])
    period = ctx.request.employment_period
    ended = None if period is None else period.ended_on
    until = last if ended is None else min(ended, last)
    minimum = rules.service_period.month_minimum_days
    return max(1, months_of_service(accrued.started_on, until, minimum))


def _gap(
    ctx: RunContext, accrued: AccruedTfr, rules: TfrSettlementRules | None
) -> _Gap | None:
    """Return why the tax is not computed, ``None`` when it is.

    Returns:
        The gap of unknown revaluations, of a year without rules, of an
        earlier advance of the year whose tax is not known, of an employment
        started before 2001 or of unknown advances of the years before.
    """
    if accrued.fund.amount and accrued.fund.revaluations is None:
        return _REVALUATIONS_UNKNOWN
    if rules is None:
        return _ADVANCE_NO_RULES
    if untaxed(accrued.advances):
        return _ADVANCES_OF_YEAR
    return _rate_gap(ctx, accrued.fund)


def advance_tax(
    ctx: RunContext, accrued: AccruedTfr, amount: Decimal, *, of_quota: bool
) -> AdvanceTax:
    """Return the separate tax an employer withholds on an advance.

    The tax is the rate on all the advances paid, this one included, less the
    tax withheld on the earlier ones.

    Args:
        ctx: Context of the run.
        accrued: The TFR accrued and the advances paid before this one.
        amount: The advance.
        of_quota: The advance is the quota of the month, which holds no
            revaluation.

    Returns:
        The taxable, the tax and the rate, or the gap.
    """
    rules = _rules_of(ctx, ctx.cp.year)
    gap = _gap(ctx, accrued, rules)
    if gap is not None or rules is None:
        return AdvanceTax(gap=gap)
    fund = with_advances(accrued.fund, accrued.advances)
    revalued = fund.revaluations or _ZERO
    held = _ZERO if of_quota else money(amount * revalued / accrued.gross)
    earlier = accrued.fund.advances_taxable or _ZERO
    whole = accrued.gross - revalued + earlier
    months = _months(ctx, accrued, rules)
    brackets = ctx.contract.year_rules.irpef_brackets
    reference, rate, brackets_year = average_rate(whole, months, brackets, rules)
    taxable, withheld = amount - held, fund.advances_tax or _ZERO
    paid = (fund.advances_taxable or _ZERO) + taxable
    tax = max(_ZERO, money(paid * rate) - withheld)
    inputs: dict[str, Decimal | str] = {
        "taxable": taxable,
        "tfr_taxable": whole,
        "months_of_service": str(months),
        "reference_income": money(reference),
        "average_rate": rate,
        "brackets_year": brackets_year,
        "advances_taxable": paid,
        "advances_tax": withheld,
    }
    return AdvanceTax(taxable, tax, inputs=inputs)
