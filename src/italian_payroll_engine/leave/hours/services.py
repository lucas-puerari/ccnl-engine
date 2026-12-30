"""What the leave of a run is worth at the hours it matured at.

Ferie days retain the working time at accrual. An explicit CCNL clause can
also govern day permits. Hour buckets already accrue scaled quantities and
are paid by the hour: nothing is added to them.

The monthly pay holds the days taken at the hours in force: the difference
is an item of its own, positive after a passage to fewer hours and negative
after one to more.  A balance whose hours are not kept (an import, a state of
an earlier schema) is worth the pay in force.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from itertools import pairwise
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.indemnity import in_tfr
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.leave.hours.rules import days_gap, hours_lots, split_hours
from italian_payroll_engine.leave.settlement.models import LeaveSettlement
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
    from italian_payroll_engine.leave.hours.models import PeriodHours
    from italian_payroll_engine.leave.settlement.models import SettlementTerms
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["day_ratio", "hours_shares", "month_ratio", "taken_difference"]

_KIND = "fixed_allowance_earning"
_ZERO = Decimal(0)
_ONE = Decimal(1)
_TWELVE = Decimal(12)


def day_ratio(request: PeriodCalculationRequest, day: date) -> Decimal:
    """Return the part-time ratio in force on ``day`` of the month of the run.

    Returns:
        The weekly hours of the stretch that holds the day over the full-time
        ones, ``1`` for a full-time worker.
    """
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    for segment in request.month_segments:
        if segment.starts_on <= day:
            hours = segment.weekly_hours
    if hours is None or full is None:
        return _ONE
    return min(Decimal(hours.value) / Decimal(full.value), _ONE) or _ONE


def month_ratio(request: PeriodCalculationRequest) -> Decimal:
    """Return the part-time ratio of the month of the run.

    Returns:
        The mean of the ratio of its calendar days.
    """
    month = request.period_id
    if not request.month_segments:
        return part_time_ratio(request) or _ONE
    day, ratios = date(month.year, month.month, 1), []
    while day.month == month.month:
        ratios.append(day_ratio(request, day))
        day += timedelta(days=1)
    return sum(ratios, _ZERO) / len(ratios)


def hours_shares(
    account: LeaveAccount,
    year: int,
    ratio: Decimal,
    clause: PeriodHours | None,
    *,
    unknown_ferie_share: Decimal = _ONE,
) -> dict[LeaveBucket, Decimal]:
    """Return what a day left of each bucket is worth in days of the pay in force.

    Returns:
        The share of the buckets with a balance whose hours are kept and a
        residual above zero; the days of a balance without them count one.
        Ferie is always eligible; other day buckets require a clause.
    """
    totals: dict[LeaveBucket, tuple[Decimal, Decimal]] = {}
    kept: set[LeaveBucket] = set()
    for balance in account.unsettled():
        ferie = balance.bucket is LeaveBucket.FERIE
        if not ferie and clause is None:
            continue
        left = balance.residual_twelfths
        portions = hours_lots(balance)
        floored = (
            not ferie
            and clause is not None
            and clause.floors(ratio, own_year=balance.year == year)
        )
        fallback = unknown_ferie_share if ferie else _ONE
        gap = sum(
            (
                days * (fallback - _ONE)
                if rate is None
                else days_gap(days, days * rate, ratio, floored=floored)
                for days, rate in portions
            ),
            _ZERO,
        )
        if any(rate is not None for _, rate in portions):
            kept.add(balance.bucket)
        days, gaps = totals.get(balance.bucket, (_ZERO, _ZERO))
        totals[balance.bucket] = (days + left, gaps + gap)
    return {
        bucket: _ONE + gap / days
        for bucket, (days, gap) in totals.items()
        if days > 0 and bucket in kept
    }


def _taken_gap(
    before: LeaveBalance, account: LeaveAccount, ratio: Decimal, *, floored: bool
) -> Decimal:
    after = account.balance(before.bucket, before.year)
    used = after.taken_twelfths - before.taken_twelfths
    taken, _ = split_hours(hours_lots(before), used)
    return sum(
        (
            days_gap(days, days * rate, ratio, floored=floored)
            for days, rate in taken
            if rate is not None
        ),
        _ZERO,
    )


def _taken_gaps(
    accounts: tuple[tuple[LeaveAccount, Decimal], ...],
    terms: SettlementTerms,
    clause: PeriodHours | None,
) -> tuple[Decimal, RuleProvenance | None]:
    """Value the leave taken in event order.

    Returns:
        The full-time day adjustment and any rejected current-rate clause.
    """
    rules = terms.leave.rules
    current_rate = None if rules is None else rules.ferie_current_rate_taken
    year = terms.competence_period.year
    total, conflict = _ZERO, None
    for (before, _), (after, ratio) in pairwise(accounts):
        for balance in before.unsettled():
            ferie = balance.bucket is LeaveBucket.FERIE
            if not ferie and clause is None:
                continue
            current = ferie and ratio < 1 and current_rate is not None
            floored = current or (
                not ferie
                and clause is not None
                and clause.floors(ratio, own_year=balance.year == year)
            )
            gap = _taken_gap(balance, after, ratio, floored=floored)
            if current and gap > 0:
                conflict = current_rate
            total += ratio * gap
    return total, conflict


def taken_difference(
    accounts: tuple[tuple[LeaveAccount, Decimal], ...],
    terms: SettlementTerms,
    clause: PeriodHours | None,
) -> LeaveSettlement | None:
    """Pay the difference of the days taken in the run.

    Args:
        accounts: The account before the first event of the run, with any
            ratio, then after each one, with the ratio in force on its day.
        terms: The pay in force and what its item needs.
        clause: The clause of the CCNL.

    Returns:
        The item of the difference, ``None`` when the days are worth the pay
        in force or the CCNL gives no daily pay.
    """
    rules = terms.leave.rules
    basis = None if rules is None else rules.termination
    if basis is None or basis.ferie_divisor is None:
        return None
    days, conflict = _taken_gaps(accounts, terms, clause)
    full = terms.monthly_pay / (terms.part_time_ratio or _ONE)
    amount = money(days * full / (_TWELVE * basis.ferie_divisor))
    if not amount and not conflict:
        return None
    decision = _hours_decision(terms, clause, days, full, amount)
    issues = (
        ()
        if conflict is None
        else (replace(_CURRENT_RATE_CONFLICT, source=conflict.location),)
    )
    if not amount:
        return LeaveSettlement(
            account=accounts[-1][0], decision=decision, issues=issues
        )
    resolution = _require_resolution(terms.resolver, _KIND, terms.context)
    treatment = _treatment_from_resolution(resolution)
    item_id = f"leave_hours_{terms.tag}"
    item = FixedAllowanceEarning(
        item_id=item_id,
        competence_period=terms.competence_period,
        payment_date=terms.payment_date,
        quantity=Decimal(1),
        amount=amount,
        source="leave taken, at the hours of the months it matured in",
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        terms.competence_period,
        terms.payment_date,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=resolution.policy_id,
    )
    tfr = in_tfr(amount, terms.monthly_pay, terms.outside_tfr)
    return LeaveSettlement(
        account=accounts[-1][0],
        decision=decision,
        items=(item,),
        entries=(entry,),
        issues=issues,
        inps_base=amount if treatment.inps else _ZERO,
        tfr_base=tfr if treatment.tfr else _ZERO,
        irpef_base=amount if treatment.irpef else _ZERO,
    )


def _hours_decision(
    terms: SettlementTerms,
    clause: PeriodHours | None,
    days: Decimal,
    full: Decimal,
    amount: Decimal,
) -> CalculationDecision:
    provenance = None if clause is None else clause.provenance
    return CalculationDecision(
        capability="leave",
        status=CalculationStatus.FINAL,
        reason_code="hours_of_the_period",
        rule=(
            "ferie_accrual_working_time"
            if clause is None
            else f"{terms.leave.ruleset}:work_rules.leave_rules.period_hours"
        ),
        rule_version=terms.leave.version,
        inputs={"full_time_days": days / _TWELVE, "full_time_monthly_pay": full},
        source=None if provenance is None else provenance.location,
        amount=amount,
    )


_CURRENT_RATE_CONFLICT = CalculationIssue(
    code="ferie_current_rate_less_favourable",
    message=(
        "the agreement's current rate would reduce accrued ferie pay; "
        "the accrual rate was retained"
    ),
    status=CalculationStatus.PROVISIONAL,
    cause=IssueCause.CONDITION,
    capability="leave",
    blocks=False,
)
