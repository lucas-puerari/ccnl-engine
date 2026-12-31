"""The share of the daily pay a worker receives on an indemnified sick day."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.event.models import YearBandPay

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.integration.models import SicknessRules

__all__ = ["part_lost", "rate_below_inps", "worker_rate"]

_ZERO = Decimal(0)


def training_waiting_rate(rules: SickPayRules, ordinary: Decimal) -> Decimal:
    """Check the elapsed training year separately from programme length.

    Returns:
        The capped waiting rate when the first-year option applies.
    """
    rate = rules.ccnl.first_training_year_waiting_rate
    elapsed = rules.worker.training_months_elapsed
    if rate is not None and elapsed is not None and elapsed < 12:
        return min(ordinary, rate)
    return ordinary


def part_lost(sick: SicknessRules, *, hospital: bool, holiday: bool) -> bool:
    """Return whether the CCNL leaves to the worker what INPS cuts in a stay.

    Returns:
        ``True`` for an integration that follows the indemnity, but on a
        holiday and in a stay the clause pays in full (ANASTE art. 62 c. 7:
        "il trattamento economico complessivo sarà pari al 100%").
    """
    whole = hospital and isinstance(sick.event_pay, YearBandPay)
    return sick.integration_follows_indemnity and not holiday and not whole


def worker_rate(
    ccnl: CcnlDay, sick: SicknessRules, rate: Decimal, paid: bool, stay: Decimal
) -> Decimal:
    """Return the share of the daily pay the worker receives on the day.

    Args:
        ccnl: The CCNL treatment of the day.
        sick: The sickness rules of the CCNL.
        rate: The INPS share of the day, zero when INPS does not pay it.
        paid: Whether INPS pays the day.
        stay: The hospital share of the CCNL on a day of a stay.

    Returns:
        The INPS share plus the employer share, topped up to the CCNL target
        of the day (or by a share of the gap, as the CCNL says), at least the
        INPS share plus the hospital share; the INPS share alone on a day INPS
        pays when the CCNL pays only the days it does not.
    """
    share = sick.employer_share
    worker = max(ccnl.rate, rate + (share or _ZERO) * paid)
    full = sick.full_pay_integration_rate
    if sick.rate_of_integration and ccnl.rate < full:
        worker = rate + ccnl.rate * max(_ZERO, full - rate)
    if ccnl.uncovered_only and paid:
        return rate
    return max(worker, rate + stay)


def rate_below_inps(ccnl: CcnlDay, worker: Decimal, inps: Decimal) -> Decimal | None:
    """Return the CCNL rate of a day whose worker rate is the INPS one.

    A half pay below the INPS indemnity leaves the indemnity to the worker,
    whose rate is then the INPS one; the top-up is still measured on the half
    pay (Autoscuole art. 23 D c. 6: "da parte dell'azienda non si fara luogo ne
    a pagamenti ne a ritenute").

    Args:
        ccnl: The CCNL treatment of the day.
        worker: The worker rate of the day (:func:`worker_rate`).
        inps: The INPS rate the CCNL tops up.

    Returns:
        The CCNL rate, zero when it is for the days INPS does not pay;
        ``None`` when the worker rate is the CCNL one.
    """
    if worker > inps:
        return None
    if ccnl.uncovered_only:
        return _ZERO
    return ccnl.rate if ccnl.rate < inps else None
