"""Put the pay of a work-time event in or out of the TFR base.

Art. 2120 c. 2 c.c.: "Salvo diversa previsione dei contratti collettivi la
retribuzione annua, ai fini del comma precedente, comprende tutte le somme
[...] corrisposte in dipendenza del rapporto di lavoro, a titolo non
occasionale".  The CCNL comes first, by the band and then by its rule
(:class:`~italian_payroll_engine.working_time.tfr.models.SupplementTfrRule`); where it
is
silent, the pay is in when it is regular.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.facade import OvertimeEvent, ShiftWorkEvent
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.tfr.models import SupplementTfr
from italian_payroll_engine.working_time.types import OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.event.facade import HolidayWorkEvent, NightShiftEvent
    from italian_payroll_engine.working_time.tfr.models import SupplementTfrRule

__all__ = [
    "SUPPLEMENT_REGULARITY_UNSTATED",
    "SUPPLEMENT_TFR_NOT_READ",
    "TfrShare",
    "ordinary_pay",
    "tfr_notices",
    "tfr_share",
]

#: Notice of the supplements of a CCNL whose TFR clause is not read.
SUPPLEMENT_TFR_NOT_READ = "supplement_tfr_not_read"
#: Notice of the supplements left out because no event calls them regular.
SUPPLEMENT_REGULARITY_UNSTATED = "supplement_regularity_unstated"
_ZERO = Decimal(0)

#: Hours within the normal week, whose pay is not that of overtime.
_WITHIN_NORMAL_HOURS = frozenset({
    OvertimeKind.SUPPLEMENTARY,
    OvertimeKind.SUPPLEMENTARY_NIGHT,
    OvertimeKind.ELASTIC_PLACEMENT,
    OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE,
    OvertimeKind.ELASTIC_INCREASE,
    OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE,
    OvertimeKind.MULTIWEEK,
    OvertimeKind.MULTIWEEK_SATURDAY,
    OvertimeKind.MULTIWEEK_SUDDEN,
    OvertimeKind.MULTIWEEK_SUDDEN_SATURDAY,
    OvertimeKind.MOVED_HOURS,
    OvertimeKind.UNION_MEETING,
    OvertimeKind.TRAINING,
})

type _PaidEvent = OvertimeEvent | NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent


@dataclass(frozen=True)
class TfrShare:
    """The pay of work-time events, by its place in the TFR base.

    Attributes:
        included: The pay in the base.
        not_read: The pay left out because the clause of the CCNL is not read.
        unstated: The pay left out because the event does not say whether it
            is regular, where the law asks it.
    """

    included: Decimal = _ZERO
    not_read: Decimal = _ZERO
    unstated: Decimal = _ZERO

    def __add__(self, other: TfrShare) -> TfrShare:
        """Return the sum of the two shares.

        Returns:
            Each amount summed.
        """
        return TfrShare(
            self.included + other.included,
            self.not_read + other.not_read,
            self.unstated + other.unstated,
        )


def _regular(event: _PaidEvent) -> bool | None:
    """Return whether the work of ``event`` is not occasional.

    Returns:
        What the event states; without it, ``True`` for a shift, which a rota
        makes regular, and ``None`` for the other work.
    """
    if isinstance(event, OvertimeEvent):
        return event.non_occasional
    if event.regular is None and isinstance(event, ShiftWorkEvent):
        return True
    return event.regular


def _has_own_rate(ccnl: CCNL, event: _PaidEvent) -> bool:
    """Return whether the TFR of ``event`` is a rate on its hours.

    Returns:
        ``True`` for the overtime of a fixed-term worker of the operai
        agricoli (art. 58: 10% when "svolto a titolo non occasionale",
        :func:`~italian_payroll_engine.compensation.fixed_term.rules.overtime_tfr`).
    """
    rule = ccnl.parameters.fixed_term_pay
    return (
        isinstance(event, OvertimeEvent)
        and rule is not None
        and rule.overtime_tfr_rate is not None
        and ccnl.parameters.hourly_pay == rule.hourly_pay
    )


def _plain_deferred_supplementary(ccnl: CCNL | None, event: _PaidEvent) -> bool:
    """Whether the agreement includes elected plain supplementary pay in TFR.

    Returns:
        ``True`` only for a plain supplementary event with a deferred clause.
    """
    rules = None if ccnl is None else ccnl.work_rules
    return (
        rules is not None
        and rules.deferred_supplementary_work is not None
        and isinstance(event, OvertimeEvent)
        and event.kind in {OvertimeKind.SUPPLEMENTARY, OvertimeKind.SUPPLEMENTARY_NIGHT}
        and event.multiplier == Decimal("1.00")
    )


def _classified_share(
    event: _PaidEvent, amount: Decimal, found: SupplementTfr
) -> TfrShare:
    """Classify an amount under the agreement's explicit TFR treatment.

    Returns:
        The amount included, excluded or left out pending regularity.
    """
    if found is SupplementTfr.EXCLUDED:
        return TfrShare()
    regular = found is SupplementTfr.INCLUDED or _regular(event)
    if regular is None:
        return TfrShare(unstated=amount)
    return TfrShare(included=amount) if regular else TfrShare()


def ordinary_pay(paid: OvertimeEvent) -> Decimal:
    """Return what the hours of ``paid`` earn without their premium.

    Args:
        paid: The event with its rate and multiplier.

    Returns:
        The hours at the plain rate; zero when the event pays the premium alone,
        for hours moved or put in the bank.
    """
    rate, multiplier = paid.hourly_rate, paid.multiplier
    if rate is None or multiplier is None or multiplier < 1:
        return _ZERO
    return money(paid.hours * rate)


def _in_two_parts(
    rule: SupplementTfrRule | None, event: _PaidEvent, amount: Decimal, hour: Decimal
) -> TfrShare | None:
    """Classify the ordinary hour and its premium apart, when the CCNL does.

    Returns:
        The two shares summed; ``None`` for the overtime, and for a CCNL or an
        event without an ordinary part of its own.
    """
    beyond = isinstance(event, OvertimeEvent) and event.kind not in _WITHIN_NORMAL_HOURS
    if rule is None or rule.ordinary_hours is None or beyond or not hour:
        return None
    return _classified_share(event, hour, rule.ordinary_hours) + _classified_share(
        event, amount - hour, rule.premiums
    )


def tfr_share(
    ccnl: CCNL | None,
    event: _PaidEvent,
    amount: Decimal,
    own: SupplementTfr | None,
    hour: Decimal = _ZERO,
) -> TfrShare:
    """Return the place of ``amount`` in the TFR base.

    Args:
        ccnl: The CCNL of the run.
        event: The event ``amount`` pays.
        amount: Its pay, the hours paid apart included.
        own: The value of the band that sets it, when it has one.
        hour: The part of ``amount`` that is the ordinary pay of its hours.

    Returns:
        The amount in the base, or left out and why; nothing when the CCNL
        keeps it out or the event is occasional.
    """
    rules = None if ccnl is None else ccnl.work_rules
    if _plain_deferred_supplementary(ccnl, event):
        return TfrShare(included=amount)
    rule = None if rules is None else rules.supplement_tfr
    parts = None if own is not None else _in_two_parts(rule, event, amount, hour)
    if parts is not None:
        return parts
    found = own
    if found is None and rule is not None:
        beyond = (
            isinstance(event, OvertimeEvent) and event.kind not in _WITHIN_NORMAL_HOURS
        )
        found = rule.overtime if beyond else rule.premiums
    if found is None:
        if ccnl is None or _has_own_rate(ccnl, event):
            return TfrShare()
        return TfrShare(not_read=amount)
    return _classified_share(event, amount, found)


def tfr_notices(share: TfrShare) -> tuple[CalculationIssue, ...]:
    """Return the notices of the pay a run leaves out of the TFR base.

    Returns:
        At most one notice for the clause not read and one for the
        regularity not stated; neither blocks the result.
    """
    unread = (
        f"overtime and premiums of {share.not_read} are out of the TFR base: the "
        "TFR clause of the CCNL on them is not read; where it is silent, art. "
        "2120 c. 2 c.c. puts in those not occasional"
    )
    unstated = (
        f"overtime and premiums of {share.unstated} are out of the TFR base as "
        "occasional: art. 2120 c. 2 c.c. puts in regular work, permanent nights "
        "for one; state NightShiftEvent.regular, HolidayWorkEvent.regular or "
        "OvertimeEvent.non_occasional"
    )
    return tuple(
        CalculationIssue(
            code,
            message,
            CalculationStatus.FINAL,
            capability="tfr",
            cause=IssueCause.CONDITION,
            blocks=False,
        )
        for amount, code, message in (
            (share.not_read, SUPPLEMENT_TFR_NOT_READ, unread),
            (share.unstated, SUPPLEMENT_REGULARITY_UNSTATED, unstated),
        )
        if amount
    )
