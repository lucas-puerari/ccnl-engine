"""The share of the daily pay a worker receives on an indemnified sick day."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.sickness.cumulation.rules import CcnlDay
    from ccnl_engine.sickness.integration.models import SicknessRules

__all__ = ["rate_below_inps", "worker_rate"]

_ZERO = Decimal(0)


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
        The INPS share topped up to the CCNL target (or plus the employer
        share, or a share of the gap, as the CCNL says), at least the INPS
        share plus the hospital share; the INPS share alone on a day INPS
        pays when the CCNL pays only the days it does not.
    """
    share = sick.employer_share
    worker = max(ccnl.rate, rate) if share is None else rate + share * paid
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
