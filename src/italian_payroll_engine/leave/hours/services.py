"""What the leave of a run is worth at the hours it matured at.

Ferie days keep at least the pay in force unless a CCNL clause applies.
Such a clause can also govern day permits. Hour buckets already accrue
scaled quantities and are paid by the hour: nothing is added to them.

The monthly pay holds the days taken at the hours in force. Any difference
is an item of its own. Days with unknown hours use the ordinary valuation.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from itertools import pairwise
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.indemnity.rules import in_tfr
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.full_time.rules import (
    hours_changes,
    part_time_ratio,
)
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
    from italian_payroll_engine.leave.hours.rules import HoursLots
    from italian_payroll_engine.leave.inputs import LeaveTakenEvent
    from italian_payroll_engine.leave.settlement.models import SettlementTerms
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "day_ratio",
    "hours_shares",
    "month_ratio",
    "taken_difference",
    "taken_parts",
]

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


def taken_parts(
    request: PeriodCalculationRequest,
    event: LeaveTakenEvent,
    *,
    week_days: int,
    holidays: frozenset[date],
) -> tuple[tuple[Decimal, Decimal], ...]:
    """Split day leave into quantities at the hours in force when taken.

    Returns:
        Day quantities and their ratios in date order. The stated quantity
        is authoritative; the workweek only places it around hours changes.
    """
    start, left = event.event_date, event.quantity
    ratio = day_ratio(request, start)
    if event.bucket.unit != "days":
        return ((left, ratio),)
    parts = []
    for change, new_ratio in hours_changes(request)[1:]:
        if change <= start:
            continue
        days = (start + timedelta(days=n) for n in range((change - start).days))
        before = sum(day.weekday() < week_days and day not in holidays for day in days)
        if left <= before:
            break
        if before:
            parts.append((Decimal(before), ratio))
        left -= before
        start, ratio = change, new_ratio
    return (*parts, (left, ratio))


def _cashout_gap(
    portions: HoursLots,
    ratio: Decimal,
    *,
    floored: bool,
    unknown: Decimal,
    known: Decimal,
) -> Decimal:
    """Value known and unknown lots against the closing rate.

    Returns:
        The extra closing-rate day equivalents.
    """
    return sum(
        (
            days * (unknown - _ONE)
            if rate is None
            else days * (known - _ONE)
            + known * days_gap(days, days * rate, ratio, floored=floored)
            for days, rate in portions
        ),
        _ZERO,
    )


def hours_shares(
    account: LeaveAccount,
    year: int,
    ratio: Decimal,
    clause: PeriodHours | None,
    *,
    unknown_ferie_share: Decimal = _ONE,
    known_ferie_share: Decimal = _ONE,
    payment_year: int | None = None,
) -> dict[LeaveBucket, Decimal]:
    """Return what a day left of each bucket is worth in days of the pay in force.

    Returns:
        The share of buckets with known hours and a positive residual.
        For ferie, the hours factor multiplies the pay floor of known lots;
        unknown lots keep their own fallback. Other day buckets require a clause.
    """
    totals: dict[LeaveBucket, tuple[Decimal, Decimal]] = {}
    kept: set[LeaveBucket] = set()
    for balance in account.unsettled():
        ferie = balance.bucket is LeaveBucket.FERIE
        if not ferie and clause is None:
            continue
        left = balance.residual_twelfths
        portions = hours_lots(balance)
        scope_year = (payment_year or year) if ferie else year
        floored = clause is None or clause.floors(
            ratio, own_year=balance.year == scope_year
        )
        unknown, known = (
            (unknown_ferie_share, known_ferie_share) if ferie else (_ONE, _ONE)
        )
        gap = _cashout_gap(
            portions, ratio, floored=floored, unknown=unknown, known=known
        )
        if any(rate is not None for _, rate in portions):
            kept.add(balance.bucket)
        days, gaps = totals.get(balance.bucket, (_ZERO, _ZERO))
        totals[balance.bucket] = (days + left, gaps + gap)
    return {
        bucket: _ONE + gap / days
        for bucket, (days, gap) in totals.items()
        if days > 0
        and bucket in kept
        and (bucket is not LeaveBucket.FERIE or gap != 0 or unknown_ferie_share != _ONE)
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
) -> Decimal:
    """Value the leave taken in event order.

    Returns:
        The adjustment in full-time day twelfths.
    """
    total = _ZERO
    for (before, _), (after, ratio) in pairwise(accounts):
        for balance in before.unsettled():
            ferie = balance.bucket is LeaveBucket.FERIE
            if not ferie and clause is None:
                continue
            year = terms.payment_date.year if ferie else terms.competence_period.year
            floored = clause is None or clause.floors(
                ratio, own_year=balance.year == year
            )
            total += ratio * _taken_gap(balance, after, ratio, floored=floored)
    return total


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
    days = _taken_gaps(accounts, terms, clause)
    full = terms.full_time_hours_pay
    amount = money(days * full / (_TWELVE * basis.ferie_divisor))
    if not amount:
        return None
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
    tfr = in_tfr(amount, full, terms.full_time_hours_outside_tfr)
    return LeaveSettlement(
        account=accounts[-1][0],
        decision=_hours_decision(terms, clause, days, full, amount),
        items=(item,),
        entries=(entry,),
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
