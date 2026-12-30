"""The CCNL sick pay of a day, less what the clause leaves out of it."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.sickness.day.condition.rules import in_probation

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
    from italian_payroll_engine.sickness.day.models import DayTreatment, SickPayRules
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.owed.models import OwedSickPay

__all__ = [
    "hourly_share",
    "is_accessory",
    "kept_share",
    "owed_treatment",
    "pay_share",
    "share_without",
]

_ONE = Decimal(1)
_ZERO = Decimal(0)


def is_accessory(allowance: Allowance, ccnl: SicknessRules) -> bool:
    """Read the allowance classification without guessing from its name.

    Returns:
        Whether the allowance is flagged or its individual code is listed.
    """
    return allowance.accessory_pay or (
        allowance.individual and allowance.code in ccnl.individual_accessory_pay_codes
    )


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


def kept_share(
    episode: SicknessEpisode, owed: OwedSickPay | None, index: int, day: date
) -> Decimal:
    """Return the share of the employer's pay of ``day`` a missed check leaves.

    Returns:
        ``1`` without a missed check and for a day of a hospital stay or of an
        earlier check; else zero on the first days of the illness and the rest
        of the share later.

    Raises:
        MissingRuleError: When the CCNL has no such clause.
    """
    if episode.missed_check_on is None:
        return _ONE
    stays = episode.hospital_stays or ()
    checked = episode.checked_until
    if any(first <= day <= last for first, last in stays) or (
        checked is not None and day <= checked
    ):
        return _ONE
    if owed is not None and owed.missed_check_until_end:
        return _ZERO if day >= episode.missed_check_on else _ONE
    if owed is None or owed.missed_check_days is None:
        msg = "the CCNL states no loss of the sick pay for a missed medical check"
        raise MissingRuleError(msg, as_of=day, feature="sickness")
    if index <= owed.missed_check_days:
        return _ZERO
    return 1 - owed.missed_check_share


def hourly_share(
    episode: SicknessEpisode, rules: SickPayRules | None, index: int, day: date
) -> Decimal:
    """Return the share of the pay by the hour the CCNL owes on ``day``.

    The coefficients of an operaio paid by the hour are apart from the rates
    of :func:`owed_treatment`: in the probation the CCNL pays none (Edilizia
    artigianato art. 27: "all'operaio e all'apprendista non in prova").

    Returns:
        Zero in a probation the CCNL pays after, else :func:`kept_share`.
    """
    if rules is None:
        return kept_share(episode, None, index, day)
    if in_probation(rules, day):
        return _ZERO
    return kept_share(episode, rules.ccnl.owed, index, day)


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
            kept = kept_share(episode, rules.ccnl.owed, index, day)
            insurer = rules.inps.band_rate(index) if rules.inps_cover else _ZERO
            rate = min(rate, insurer) + max(rate - insurer, _ZERO) * kept
            waiting *= kept
        return replace(found, rate=rate, carenza_rate=waiting)

    return owed
