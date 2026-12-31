"""Months of service, the average rate and the tax gaps of a TFR settlement."""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationStatus,
)
from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.employment.inputs import FixedTerm
from italian_payroll_engine.irpef.rules import _exact_marginal_tax
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Sequence

    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
    from italian_payroll_engine.severance.settlement.fund.services import _Fund
    from italian_payroll_engine.severance.settlement.models import TfrSettlementRules
    from italian_payroll_engine.types import Bracket

from italian_payroll_engine.severance.settlement.gap.models import (
    _ADVANCES,
    _ADVANCES_OF_YEAR,
    _ADVANCES_UNKNOWN,
    _BEFORE_2001,
    _NO_RULES,
    _REVALUATIONS_UNKNOWN,
    _Gap,
)

#: Capability of the TFR settlement, as the events name it.
CAPABILITY = "termination_tfr"
_KIND = "tfr_settlement_item"
_ZERO = Decimal(0)
_ONE = Decimal(1)
_MONTHS = 12
_AT_INPS = frozenset({PublicEndOfService.TFS, PublicEndOfService.TFR_INPS})
#: First day of the TFR taxed under D.Lgs. 47/2000 (art. 11 c. 1).
_NEW_RULES_FROM = date(2001, 1, 1)
_FINAL = CalculationStatus.FINAL
_INCOMPLETE = CalculationStatus.INCOMPLETE


def months_of_service(started_on: date, ended_on: date, minimum_days: int) -> int:
    """Return the months of service from ``started_on`` to ``ended_on``.

    Each calendar month of the employment counts as one when the worker
    is employed every day of it or at least ``minimum_days`` days of it
    (art. 2120 c. 1 c.c.).

    Returns:
        The months, zero when ``ended_on`` precedes ``started_on``.
    """
    months = 0
    year, month = started_on.year, started_on.month
    while (year, month) <= (ended_on.year, ended_on.month):
        last = calendar.monthrange(year, month)[1]
        first_day = max(started_on, date(year, month, 1))
        last_day = min(ended_on, date(year, month, last))
        days = (last_day - first_day).days + 1
        if days == last or days >= minimum_days:
            months += 1
        year, month = (year + 1, 1) if month == _MONTHS else (year, month + 1)
    return months


def _tax_gap(
    ctx: RunContext,
    fund: _Fund,
    months: int | None,
    event: TerminationTFREvent,
    advances: tuple[TfrAdvancePaid, ...],
) -> _Gap | None:
    """Return why the tax is not computed, ``None`` when it is.

    Returns:
        The gap of ``advances`` of the year whose tax is not known, of
        unknown revaluations, of a year without rules, of unknown or paid
        advances; a caller rate needs only the first two.
    """
    if untaxed(advances):
        return _ADVANCES_OF_YEAR
    if fund.amount and fund.revaluations is None:
        return _REVALUATIONS_UNKNOWN
    if event.separate_tax_rate is not None:
        return None
    if months is None:
        return _NO_RULES
    return _rate_gap(ctx, fund)


def _rate_gap(ctx: RunContext, fund: _Fund) -> _Gap | None:
    """Return why the engine does not compute the rate, ``None`` when it does.

    Returns:
        The gap of an employment started before 2001 or of unknown or paid
        advances.
    """
    period = ctx.request.employment_period
    if period is not None and period.started_on < _NEW_RULES_FROM:
        return _BEFORE_2001
    if fund.advances is None:
        return _ADVANCES_UNKNOWN
    stated = fund.advances_taxable is not None and fund.advances_tax is not None
    return _ADVANCES if fund.advances and not stated else None


def untaxed(advances: tuple[TfrAdvancePaid, ...]) -> bool:
    """Whether the taxable or the tax of one of ``advances`` is not known.

    Returns:
        ``True`` when the conguaglio cannot count them all.
    """
    return any(a.taxable is None or a.tax is None for a in advances)


def with_advances(fund: _Fund, advances: tuple[TfrAdvancePaid, ...]) -> _Fund:
    """Return ``fund`` with the tax facts of the advances of the year.

    Returns:
        The fund with their taxable and tax added to those stated.
    """
    taxable = sum((a.taxable or _ZERO for a in advances), _ZERO)
    tax = sum((a.tax or _ZERO for a in advances), _ZERO)
    return replace(
        fund,
        advances_taxable=(fund.advances_taxable or _ZERO) + taxable,
        advances_tax=(fund.advances_tax or _ZERO) + tax,
    )


def separate_tax(
    run: tuple[RunContext, TfrSettlementRules | None, int | None],
    fund: _Fund,
    taxable: Decimal,
    caller: Decimal | None,
    inputs: dict[str, Decimal | str],
) -> Decimal:
    """Return the separate tax of the TFR paid, recording how in ``inputs``.

    The rate is the average rate of the TFR of the whole employment: the
    taxable paid plus the taxable of the advances (art. 19 c. 4 TUIR:
    "considerando l'importo accantonato, aumentato delle anticipazioni");
    the tax of that whole, less the deduction of a short fixed term, less
    the tax already withheld on the advances ("salvo conguaglio all'atto
    della liquidazione definitiva"), is the tax of the payout.  A caller
    rate is applied to the taxable paid alone.

    Returns:
        The tax; below zero, the refund of the tax withheld on the advances
        above the tax of the whole TFR.
    """
    ctx, rules, months = run
    if caller is not None or rules is None:
        return max(_ZERO, money(max(taxable, _ZERO) * (caller or _ZERO)))
    months = present(months)  # the months come with the rules
    advanced, withheld = fund.advances_taxable or _ZERO, fund.advances_tax or _ZERO
    base = taxable + advanced
    brackets = ctx.contract.year_rules.irpef_brackets
    reference, rate, brackets_year = average_rate(base, months, brackets, rules)
    deduction = fixed_term_deduction(ctx, rules, months)
    cessation = cessation_deduction(rules, reference)
    inputs["reference_income"] = money(reference)
    inputs["average_rate"] = rate
    inputs["brackets_year"] = brackets_year
    inputs["fixed_term_deduction"] = deduction
    inputs["cessation_deduction"] = cessation
    if advanced or withheld:
        inputs["advances_taxable"] = advanced
        inputs["advances_tax"] = withheld
    whole = max(_ZERO, money(max(base, _ZERO) * rate) - deduction - cessation)
    return whole - withheld


def fixed_term_deduction(
    ctx: RunContext, rules: TfrSettlementRules, months: int
) -> Decimal:
    """Return the deduction of art. 19 c. 1-ter TUIR from the TFR tax.

    Returns:
        ``per_year`` times the months of service over 12 of a fixed term of
        at most ``max_months``, times the weekly over the full-time hours of
        a part time, to the cent; zero for any other employment.
    """
    deduction, request = rules.fixed_term_deduction, ctx.request
    if not isinstance(request.contract_type, FixedTerm):
        return _ZERO
    if months > deduction.max_months:
        return _ZERO
    weekly, full = request.weekly_hours, request.full_time_weekly_hours
    share = _ONE
    if weekly is not None and full is not None and weekly.value < full.value:
        share = Decimal(weekly.value) / Decimal(full.value)
    return money(deduction.per_year * months / _MONTHS * share)


def cessation_deduction(rules: TfrSettlementRules, reference: Decimal) -> Decimal:
    """Return the deduction of D.M. 20 March 2008 on the tax of the TFR.

    Returns:
        The deduction of :class:`~italian_payroll_engine.severance.settlement.models.\
TfrCessationDeduction` at the reference income, to the cent; zero
        without the rule of the year or a reference income.
    """
    rule = rules.cessation_deduction
    if rule is None or reference <= _ZERO:
        return _ZERO
    if reference <= rule.lower:
        return money(rule.full)
    if reference <= rule.middle:
        share = _trunc4((rule.middle - reference) / (rule.middle - rule.lower))
        return money(rule.floor + rule.span * share)
    if reference <= rule.upper:
        return money(
            rule.floor * _trunc4((rule.upper - reference) / (rule.upper - rule.middle))
        )
    return _ZERO


def _trunc4(ratio: Decimal) -> Decimal:
    """Return a positive share taken to four decimals (D.M. 20 March 2008 c. 2).

    Returns:
        ``ratio`` truncated toward zero to four decimal places.
    """
    return ratio.quantize(Decimal("0.0001"), rounding=ROUND_DOWN)


def average_rate(
    taxable: Decimal,
    months: int,
    brackets: Sequence[Bracket],
    rules: TfrSettlementRules,
) -> tuple[Decimal, Decimal, str]:
    """Return reference income, unrounded average rate and chosen scale year.

    Returns:
        The reference income (taxable over years of service times the
        multiplier), the lower gross tax divided by it and the scale year.
        Keep the current scale on a tie or when no rate is due.
    """
    year = str(rules.year)
    if taxable <= _ZERO or months <= 0:
        return _ZERO, _ZERO, year
    years = Decimal(months) / _MONTHS
    reference = taxable * rules.reference_income.multiplier / years
    tax = _exact_marginal_tax(reference, brackets)
    safeguard = rules.safeguard_scale
    if safeguard is not None:
        historical = _exact_marginal_tax(reference, safeguard.brackets)
        if historical < tax:
            return reference, historical / reference, str(safeguard.as_of.year)
    return reference, tax / reference, year
