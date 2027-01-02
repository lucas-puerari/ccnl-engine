"""What an unpaid absence takes off the TFR base.

The deduction leaves the base, but for the elements the CCNL keeps out of
it, which were never there; a benefit in kind the absence does not mature
leaves it too, though it is no cash the run deducts.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.criminal.rules import (
    lost_outside_tfr,
    named,
    named_suspension_quota,
)
from italian_payroll_engine.absence.named.rules import service_lost, tfr_goes_on
from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.absence.unit.rules import DAILY_DIVISORS
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.severance.public.base.rules import (
    tfr_only_codes,
    tfr_only_pay,
)
from italian_payroll_engine.working_time.hourly.components.rules import (
    SENIORITY,
    in_kind,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["tfr_beside_deduction", "tfr_only_deducted"]


def tfr_only_deducted(
    event: AbsenceEvent, priced: AbsenceEvent, terms: HourlyTerms
) -> Decimal:
    """Return TFR-only allowances removed by an ordinary absence.

    An indemnity replaces the allowance entirely for the suspended dates.
    A standard deduction removes only the allowance share of its quota.
    An explicit caller rate does not identify any allowance component.

    Returns:
        Only the allowance removed, or zero when none is identified.
    """
    ccnl, chain = terms.ccnl, terms.pay_chain
    if ccnl is None or chain is None or tfr_goes_on(ccnl, event):
        return Decimal(0)
    only = tfr_only_pay(chain, ccnl.meta)
    if not only or event.hourly_rate is not None:
        return Decimal(0)
    if named(event, terms):
        share, _ = named_suspension_quota(event, terms)
        return min(
            only, money(tfr_only_pay(terms.month_chain or chain, ccnl.meta) * share)
        )
    if terms.deduction is not None and terms.deduction.whole_month:
        return only
    base = resolve_absence(event, terms).base
    codes = tfr_only_codes(ccnl.meta) & {
        a.code for a, _ in chain.allowances if a.tfr_relevant
    }
    included = sum((v for code, v in base.components if code in codes), Decimal(0))
    deduction = priced.hours * (priced.hourly_rate or Decimal(0))
    return money(deduction * included / base.monthly) if included else Decimal(0)


def _never_in_tfr(
    event: AbsenceEvent, priced: AbsenceEvent, terms: HourlyTerms
) -> Decimal:
    """Return the part of a deduction at the CCNL quota outside the TFR base.

    Termali: the daily quota holds the EDR, which art. 43 II leaves out of
    the TFR, so the days of absence do not take it off that base.

    Returns:
        The deduction times the share of the elements out of the TFR in the
        base of the quota, or in the allowances the absence alone does not earn;
        0 at the rate of the caller, of unknown elements.
    """
    codes = {
        a.code
        for a, _ in (() if terms.chain is None else terms.chain.allowances)
        if not a.tfr_relevant
    }
    steps = Decimal(0) if terms.chain is None else terms.chain.seniority_outside_tfr
    if event.hourly_rate is not None or not (codes or steps):
        return Decimal(0)
    if named(event, terms):
        return lost_outside_tfr(event, terms)
    base = resolve_absence(event, terms).base
    lost = service_lost(event, terms)
    if lost:
        base = base.without({code for code, _ in base.components} - set(lost))
    shares = dict.fromkeys(codes, Decimal(1)) | {SENIORITY: steps}
    outside = sum(
        (v * shares.get(code, Decimal(0)) for code, v in base.components), Decimal(0)
    )
    if not outside:
        return outside
    deducted = priced.hours * (priced.hourly_rate or Decimal(0))
    return money(deducted * outside / base.monthly)


def tfr_beside_deduction(
    event: AbsenceEvent, priced: AbsenceEvent, terms: HourlyTerms
) -> Decimal:
    """Return what an absence takes off the TFR base beside its deduction.

    Lavoro domestico art. 19 c. 6: "In caso di permesso non retribuito, non è
    dovuta l'indennità sostitutiva del vitto e dell'alloggio"; the TFR of
    art. 41 c. 1 counts that value among the pay received.  An absence of
    hours (``working_days`` not stated) leaves the board and lodging of its
    day where they are.

    Args:
        event: The absence as the caller states it.
        priced: The same absence at the rate it is deducted at.
        terms: The hourly terms of the run.

    Returns:
        The working days at the daily quota of the benefits in kind of the
        global pay, rounded, at most their monthly value; 0 without them,
        without whole days or when the CCNL divides the month otherwise.
        The part of the month (``HourlyTerms.deduction``) when the month
        settles the deduction: its whole value for a month without pay, less
        the pay deducted that the TFR base never had, as for the quotas.
    """
    found = terms.deduction
    if found is not None and found.whole_month:
        return found.in_kind - found.outside_tfr
    outside = _never_in_tfr(event, priced, terms)
    if found is not None and found.amount is not None:
        return found.in_kind - outside
    work = None if terms.ccnl is None else terms.ccnl.work_rules
    rules = None if work is None else work.absence_rules
    divisor = None if rules is None else DAILY_DIVISORS.get(rules.daily_divisor_method)
    if divisor is None or event.working_days is None:
        return -outside
    value = sum(in_kind(terms.pay_chain).values(), Decimal(0))
    return money(value * min(event.working_days / divisor, Decimal(1))) - outside
