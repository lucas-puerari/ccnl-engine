"""The CCNL sick pay of a day, less what the clause leaves out of it."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRuleError

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.sickness.cumulation.rules import CcnlDay
    from ccnl_engine.sickness.day.models import DayTreatment, SickPayRules
    from ccnl_engine.sickness.models import SicknessEpisode
    from ccnl_engine.sickness.owed.models import OwedSickPay

__all__ = ["owed_treatment", "pay_share", "share_kept", "share_without"]

_ONE = Decimal(1)
_ZERO = Decimal(0)


def pay_share(chain: MonthlyPayChain | None, owed: OwedSickPay | None) -> Decimal:
    """Return the share of the monthly pay the sick pay is measured on.

    Returns:
        :func:`share_without` the elements ``owed`` excludes, ``1`` without it.
    """
    if chain is None or owed is None:
        return _ONE
    return share_without(chain, owed.excluded)


def share_without(chain: MonthlyPayChain, excluded: tuple[str, ...]) -> Decimal:
    """Return the share of the monthly pay without the ``excluded`` elements.

    Returns:
        The rest over the pay an absence deducts, ``1`` without one of them.
    """
    monthly = chain.base + chain.seniority + chain.absence_total
    left_out = sum(
        (
            value
            for allowance, value in chain.allowances
            if allowance.code in excluded
            and allowance.absence_relevant
            and not allowance.in_kind
        ),
        _ZERO,
    )
    return 1 - left_out / monthly if monthly else _ONE


def share_kept(
    episode: SicknessEpisode, rules: SickPayRules, index: int, day: date
) -> Decimal:
    """Return the share of the employer's pay of ``day`` a missed check leaves.

    Returns:
        ``1`` without a missed check, for a day of a hospital stay or of an
        earlier check; else zero
        on the first days of the illness and the rest of the share later.

    Raises:
        MissingRuleError: When the CCNL has no such clause.
    """
    if episode.missed_check_on is None:
        return _ONE
    owed = rules.ccnl.owed
    stays = episode.hospital_stays or ()
    checked = episode.checked_until
    if any(first <= day <= last for first, last in stays) or (
        checked is not None and day <= checked
    ):
        return _ONE
    if owed is None or owed.missed_check_days is None:
        msg = "the CCNL states no loss of the sick pay for a missed medical check"
        raise MissingRuleError(msg, as_of=day, feature="sickness")
    if index <= owed.missed_check_days:
        return _ZERO
    return 1 - owed.missed_check_share


def owed_treatment(
    treatment: DayTreatment, episode: SicknessEpisode, rules: SickPayRules
) -> DayTreatment:
    """Return ``treatment`` on the elements it counts, less a missed check.

    The rates are lowered to :attr:`SickPayRules.pay_share`, after the days
    that count every element (``excluded_after_days``); a missed check takes
    the employer's part alone, the indemnity of INPS is not of the CCNL.

    Returns:
        The treatment of a day by its index and date.
    """
    missed = episode.missed_check_on is not None
    if not missed and rules.pay_share == _ONE:
        return treatment
    clause = rules.ccnl.owed
    whole_days = 0 if clause is None else clause.excluded_after_days

    def owed(index: int, day: date) -> CcnlDay:
        found = treatment(index, day)
        share = rules.pay_share if index > whole_days else _ONE
        rate = found.rate * share
        waiting = found.carenza_rate * share
        if missed:
            kept = share_kept(episode, rules, index, day)
            insurer = rules.inps.band_rate(index) if rules.inps_cover else _ZERO
            rate = min(rate, insurer) + max(rate - insurer, _ZERO) * kept
            waiting *= kept
        return replace(found, rate=rate, carenza_rate=waiting)

    return owed
