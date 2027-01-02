"""Pay of the days of a maternity leave or a work injury in one month.

The days the worker is away are deducted from the monthly pay at the CCNL
daily quota, as an unpaid absence or a sick day is (they leave the INPS
base; the TFR base keeps them, art. 2120 c. 3 c.c.).  What is paid back:

- maternity: the INPS indemnity, 80% of the pay of the month before over
  thirty plus the daily rateo of the extra months, for every calendar day
  (D.Lgs. 151/2001 artt. 22-23), and the CCNL top-up of the days within its
  limit;
- work injury: the injury day is paid in full and never deducted; the
  three days after it at the CCNL waiting-period rate (60% by law); from
  the fourth day the INAIL indemnity, 60% of the daily base to the
  ninetieth day and 75% after it (D.P.R. 1124/1965 artt. 68, 73, 116-117),
  and the CCNL top-up.

A top-up on the net pay grosses the insurer share, free of contributions, up by
the worker's INPS rate before the employer tops it up.  The pay of the month before
is the monthly pay of the run; a CCNL whose maternity top-up counts some variable pay
adds the monthly amounts of those kinds the leave states (``MaternityVariablePay``).
The pay share of an agreed diaria (:attr:`MonthPay.agreed_share`) enters what
the employer tops up to, not the indemnity.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.maternity.base.rules import (
    maternity_daily_base,
    maternity_offset,
)
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    holiday_top_up,
)
from italian_payroll_engine.absence.insured.maternity.variable.rules import (
    top_up,
    variable_target,
)
from italian_payroll_engine.absence.part_time.week.rules import (
    deduction_bounds,
    limited_top_up,
)
from italian_payroll_engine.compensation.proration.rules import payable_days
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.pay.month.rules import month_quota
from italian_payroll_engine.variable_pay.piecework.average.policies import (
    profit_between,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.absence.insured.inputs import MaternityVariablePay
    from italian_payroll_engine.absence.insured.models import (
        MaternityRates,
        MaternityRules,
    )
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
    from italian_payroll_engine.sickness.term.rules import DailyQuota

__all__ = [
    "InsuredPay",
    "MonthPay",
    "maternity_daily_base",
    "maternity_pay",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_MONTHS = 12


@dataclass(frozen=True)
class MonthPay:
    """The pay the days of a month are measured against.

    Attributes:
        chain: Pay chain of a fully employed month.
        quota: Daily quota of the CCNL the days are deducted with.
        extra_months: Pays beyond the twelve; half for a half quattordicesima.
        employee_rate: The worker's INPS rate, for a net top-up.
        agreed_share: Monthly pay of the CCNL treatment beyond ``chain``: the
            pay share of an agreed diaria, which no day of the absence is paid
            (Commercio, operatori di vendita art. 11).  Neither the deduction
            nor the insurer's base holds it.
        piecework: Average piecework profit of each day away, out of the deduction
            and of the insurer's base; ``piecework_in_tfr``, whether of the TFR's.
        tfr_share: ``agreed_share`` with the commissions and the shift average of the
            TFR alone: what a suspension of art. 2120 c. 3 c.c. adds to its base.
        room: The most a leave the employer does not pay deducts, the other
            absences of the month considered; ``None`` without a limit.
        takes_rest: Whether that leave deducts all of ``room``: no day of the
            month is paid.
    """

    chain: MonthlyPayChain
    quota: DailyQuota
    extra_months: int | Decimal
    employee_rate: Decimal
    agreed_share: Decimal = _ZERO
    tfr_share: Decimal = _ZERO
    piecework: Mapping[date, Decimal] = field(default_factory=dict)
    piecework_in_tfr: bool = True
    room: Decimal | None = None
    takes_rest: bool = False

    @property
    def monthly(self) -> Decimal:
        """Monthly pay: base salary, seniority and cash allowances."""
        chain = self.chain
        return chain.base + chain.seniority + chain.absence_total

    @property
    def tfr_piecework(self) -> Mapping[date, Decimal]:
        """The average piecework of each day the TFR base holds."""
        return self.piecework if self.piecework_in_tfr else {}

    @property
    def outside_tfr(self) -> Decimal:
        """Share of :attr:`monthly` the TFR base never had (Termali: the EDR)."""
        steps = self.chain.seniority * self.chain.seniority_outside_tfr
        never = (
            v
            for a, v in self.chain.allowances
            if a.absence_relevant and not (a.in_kind or a.tfr_relevant)
        )
        out = sum(never, steps)
        return out / self.monthly if out else _ZERO

    def deducted(
        self, first: date, last: date, off: frozenset[date] = frozenset()
    ) -> tuple[Decimal, Decimal]:
        """Return the payable units of ``first``-``last`` and their pay.

        A whole calendar month is the divisor, whatever its working days; the
        units of the days ``off`` among them are then left out.

        Returns:
            ``(units, pay)``: the CCNL payable days (hours for an hourly
            quota), within the divisor, and their pay, rounded once.
        """
        if last < first:
            return _ZERO, _ZERO
        quota, divisor = self.quota, self.quota.divisor
        per_day = quota.daily_hours or _ONE
        days = Decimal(payable_days(quota.method, first, last, quota.rest_day))
        free = sum(payable_days(quota.method, d, d, quota.rest_day) for d in off)
        month_end = calendar.monthrange(last.year, last.month)[1]
        whole = first.day == 1 and last.day == month_end and first.month == last.month
        units = (divisor if whole else min(days * per_day, divisor)) - free * per_day
        part = self.chain.prorated(units, divisor)
        return units, part.base + part.seniority + part.absence_total

    def ordinary(
        self, first: date, last: date, off: frozenset[date] = frozenset()
    ) -> tuple[Decimal, Decimal]:
        """Calculate the ordinary-pay deduction, including equivalent weeks.

        Returns:
            The deductible units and their pay, with the month rounded once.
        """
        quota = self.quota
        if first not in quota.ordinary_days or last < first:
            return self.deducted(first, last, off)
        before, through = deduction_bounds(quota.ordinary_days, first, last, off)
        amount = month_quota(self.chain, through, quota.divisor)
        amount -= month_quota(self.chain, before, quota.divisor)
        return through - before, amount

    def taken(
        self, first: date, last: date, *, equivalent: bool = False
    ) -> tuple[Decimal, Decimal]:
        """Return the units of ``first``-``last`` and what a leave deducts.

        Returns:
            The units and pay :meth:`deducted`, the pay within :attr:`room`.
        """
        count = self.ordinary if equivalent else self.deducted
        units, pay = count(first, last)
        return units, self.bounded(pay)

    def bounded(self, quota: Decimal) -> Decimal:
        """Return the dated deduction within the room, or take it all on closing.

        Returns:
            The deduction, not the basis for the insurer allowance.
        """
        if self.room is None:
            return quota
        return self.room if self.takes_rest else min(quota, self.room)

    def owed(
        self,
        first: date,
        last: date,
        off: frozenset[date] = frozenset(),
        *,
        equivalent: bool = False,
    ) -> Decimal:
        """Return the pay the CCNL treatment of ``first``-``last`` is of.

        Returns:
            The pay :meth:`deducted` with the agreed share of its units and the
            average piecework of its days.
        """
        reported_off = frozenset(day for day in off if first <= day <= last)
        units, pay = self.deducted(first, last, reported_off)
        if equivalent and first in self.quota.ordinary_days:
            _, pay = self.ordinary(first, last, off)
        profit = profit_between(self.piecework, first, last, reported_off)
        return pay + self.agreed_share * units / self.quota.divisor + profit

    def limit_ordinary_top_up(
        self,
        first: date,
        supplement: Decimal,
        target: Decimal,
        offset: Decimal,
        *,
        net_basis: bool,
    ) -> Decimal:
        """Apply the ordinary-pay ceiling to a top-up against equivalent weeks.

        Returns:
            The supplement within the rounded target, or unchanged outside the rule.
        """
        if first not in self.quota.ordinary_days:
            return supplement
        factor = _ONE - self.employee_rate if net_basis else _ONE
        return limited_top_up(supplement, target, offset, factor)

    def grossed(self, insurer: Decimal, *, net_basis: bool) -> Decimal:
        """Return the insurer share as the gross pay it stands for.

        Returns:
            ``insurer`` grossed up by the worker's INPS rate on a net basis,
            itself otherwise.
        """
        if not net_basis:
            return insurer
        return insurer / (_ONE - self.employee_rate)


@dataclass(frozen=True)
class InsuredPay:
    """Amounts of an insured absence in the month.

    Attributes:
        units: CCNL payable units deducted.
        deduction: Pay of those units, deducted.
        indemnity: The insurer share (INPS or INAIL).
        days: Calendar days the insurer pays.
        integration: Employer top-up of the insurer share.
        carenza: Employer pay of the waiting period (injury only).
        carenza_units: Payable units of the waiting period.
        topped_up: Days of the insurer in the bands with a top-up (injury
            only).
        advanced_part: Part of ``indemnity`` the CCNL has advanced, if it names one.
        insurer_ratei: Part of ``indemnity`` withheld with the extra months.
    """

    units: Decimal
    deduction: Decimal
    indemnity: Decimal
    days: int
    integration: Decimal = _ZERO
    carenza: Decimal = _ZERO
    carenza_units: Decimal = _ZERO
    topped_up: frozenset[date] = frozenset()
    advanced_part: Decimal | None = None
    insurer_ratei: Decimal = _ZERO


def _days(first: date, last: date) -> int:
    return max((last - first).days + 1, 0)


def maternity_pay(
    first: date,
    last: date,
    leave_started_on: date,
    pay: MonthPay,
    rates: MaternityRates,
    rules: MaternityRules | None,
    rmgg: Decimal | None = None,
    holidays: frozenset[date] = frozenset(),
    variable_pay: tuple[MaternityVariablePay, ...] = (),
    base_pay: InpsSicknessBase | None = None,
    withheld: Decimal = _ZERO,
) -> InsuredPay:
    """Return the deduction, the INPS indemnity and the top-up of the month.

    Args:
        first: First day of the leave in the month.
        last: Last day of the leave in the month.
        leave_started_on: First day of the leave, for the top-up periods.
        pay: The pay of the month.
        rates: The INPS indemnity.
        rules: The CCNL top-up, ``None`` for none.
        rmgg: Daily base of the month before the leave (art. 23 D.Lgs.
            151/2001); ``None`` takes the monthly pay of the run instead.
        holidays: National holidays of the leave month.
        variable_pay: Normally earned monthly variable amounts by kind.
        base_pay: The stated pay of the month before ``rmgg`` is of.
        withheld: Share of the indemnity the extra months withhold.

    Returns:
        The amounts, each rounded to the cent.
    """
    units, quota = pay.ordinary(first, last)
    deduction = pay.bounded(quota)
    days = _days(first, last)
    monthly = pay.monthly
    usual_units, usual = pay.deducted(first, last)
    owed = pay.owed(first, last) + deduction - usual
    owed += variable_target(variable_pay, rules, usual_units, pay.quota.divisor)
    divisor = Decimal(rates.daily_divisor)
    if rmgg is None:
        daily = monthly / divisor + monthly * pay.extra_months / (_MONTHS * divisor)
    else:
        daily = rmgg
    indemnity = money(rates.indemnity_rate * daily * days)
    integration = _ZERO
    offset = (
        _ZERO
        if rules is None
        else maternity_offset(indemnity, rules, pay, base_pay, rmgg, withheld)
    )
    covered = topped = 0
    end = leave_started_on - timedelta(days=1)
    first_end = None if rules is None else rules.integration_end(leave_started_on)
    if (
        rules is not None
        and rules.integration_rate is not None
        and first_end is not None
    ):
        end = first_end
        covered = topped = _days(first, min(last, end))
        changes = [
            change.valid_from
            for change in rules.integration_rate_changes
            if first < change.valid_from <= min(last, end)
        ]
        starts = [first, *changes]
        ends = [*(day - timedelta(days=1) for day in changes), min(last, end)]
        integration = sum(
            (
                top_up(rate * owed - offset, _days(start, stop), days)
                for start, stop in zip(starts, ends, strict=True)
                if (rate := rules.rate_on(start)) is not None
            ),
            _ZERO,
        )
        if rules.next_integration_rate is not None:
            next_end = rules.next_integration_end(end)
            next_days = _days(max(first, end + timedelta(days=1)), min(last, next_end))
            topped += next_days
            integration += top_up(
                rules.next_integration_rate * owed - offset, next_days, days
            )
        integration = pay.limit_ordinary_top_up(
            first, integration, owed, offset, net_basis=rules.net_basis
        )
    if rules is not None and rules.holiday is not None and days:
        integration += holiday_top_up(
            rules.holiday.rate,
            holidays,
            first,
            last,
            pay,
            rates.indemnity_rate * daily * (_ONE - withheld),
            integration,
            covered,
            end,
            sundays=rules.holiday.includes_sundays,
        )
    ratei = money(indemnity * withheld * topped / days) if topped else _ZERO
    return InsuredPay(
        units, deduction, indemnity, days, integration, insurer_ratei=ratei
    )
