"""The CCNL cap of a disciplinary fine, on top of the legal four hours.

Commercio caps the fines of the operatori di vendita (protocol arts. 7 and
22) at a share of one day of pay: 10% for an unjustified absence, half a day
for the other fines.  The day is the one an unjustified absence is deducted
at: the monthly pay of the hourly base over the days of the CCNL absence
rule (:mod:`~ccnl_engine.absence.policies`).  The 10% is read on one day of
pay whatever the days of the absence, up to three: the clause refers it to
"la retribuzione giornaliera di fatto", not to the sum withheld, and the
lower cap is the reading more favourable to the worker.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from ccnl_engine.absence.policies import DAILY_DIVISORS, verified_rules

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.personal_withholding.fine.inputs import DisciplinaryFineEvent
    from ccnl_engine.personal_withholding.fine.models import FineCap
    from ccnl_engine.working_time.hourly.policies import HourlyBase, HourlyTerms

__all__ = ["CcnlFineCap", "ccnl_cap", "daily_pay"]


@dataclass(frozen=True, slots=True)
class CcnlFineCap:
    """The CCNL caps that concern one fine.

    Attributes:
        rule: The cap that applies to the fine.
        absence_rule: The cap of a fine for an unjustified absence when the
            event does not say whether it is one, else ``None``.
    """

    rule: FineCap
    absence_rule: FineCap | None = None


def ccnl_cap(event: DisciplinaryFineEvent, terms: HourlyTerms) -> CcnlFineCap | None:
    """Return the CCNL cap of the fine at the worker's level.

    Returns:
        The cap of the reason of the fine, the one of the other fines when
        the reason is not stated; ``None`` when the CCNL caps no fine of the
        level.
    """
    work = None if terms.ccnl is None else terms.ccnl.work_rules
    caps = {
        cap.unjustified_absence: cap
        for cap in (() if work is None else work.fine_caps)
        if terms.level_code in cap.levels
    }
    rule = caps.get(bool(event.unjustified_absence))
    if rule is None:
        return None
    unstated = event.unjustified_absence is None
    return CcnlFineCap(rule, caps.get(True) if unstated else None)


def daily_pay(
    event: DisciplinaryFineEvent, terms: HourlyTerms, base: HourlyBase
) -> Decimal | None:
    """Return one day of the monthly pay of ``base``, unrounded.

    Returns:
        The monthly pay over the days of the CCNL absence rule; ``None``
        for a part-time worker, whose day is not a quota of the full-time
        month, or without a verified daily rule.
    """
    rules = verified_rules(terms, event.event_date)
    if isinstance(rules, str) or terms.part_time:
        return None
    days = DAILY_DIVISORS.get(rules.daily_divisor_method)
    return None if days is None else base.monthly / days
