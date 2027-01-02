"""Rate of the part-time supplementary hours past a share of the agreed time.

Federmeccanica (CCNL 5 February 2021, p. 58): 10% until the supplementary
hours exceed 50% of the agreed annual part-time hours, 20% on the excess;
Logistica Confetra art. 56: 18% up to 30% of the agreed annual hours, 40% on
the excess.  Panificazione artigianato art. 37: 10% up to 85% of the full-time
week, 20% past it, the hours already worked in the week being
``OvertimeEvent.weekly_hours_before``.  The supplementary hours worked earlier
in the year and the agreed annual hours are facts of the timesheet
(``OvertimeEvent.supplementary_hours_before`` and ``agreed_annual_hours``);
without them only the base band applies and the run has a missing-fact
issue.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.overtime.week.rules import (
    earlier_hours_unknown,
    extra_hours_before,
)
from italian_payroll_engine.working_time.types import OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.facade import OvertimeEvent
    from italian_payroll_engine.working_time.overtime.day.rules import DayEvents

__all__ = [
    "SUPPLEMENTARY_UNKNOWN",
    "SUPPLEMENTARY_VARIANT",
    "DailyShare",
    "ExcessRate",
    "SupplementaryExcess",
    "excess_rate",
    "missing_fact",
    "with_daily_share",
]

#: Variant of the CCNL limitation the missing facts were recorded under.
SUPPLEMENTARY_VARIANT = "part_time_supplementary_rate"
#: Issue of supplementary hours whose share of the year is not known.
SUPPLEMENTARY_UNKNOWN = "overtime_supplementary_share_unknown"
_ZERO = Decimal(0)


class DailyShare(BaseModel):
    """The yearly share of a part time of so many hours a day.

    Attributes:
        up_to: Hours a day of the longest part time it is for, ``None`` for a
            longer one.
        share: Share of the agreed annual part-time hours.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    up_to: Decimal | None = Field(gt=0)
    share: Decimal = Field(gt=0, le=1)


class SupplementaryExcess(BaseModel):
    """The rate of the supplementary hours past a share of the annual hours.

    Attributes:
        share: Share of the agreed annual part-time hours past which the
            supplementary hours of the year take ``rate``; ``None`` with
            ``daily_shares``.
        daily_shares: The share by the hours of the working day, the shortest
            first and the last of no limit (Chimica art. 3 D 10: half up to four
            hours a day, 10% past six).
        rate: Premium of each supplementary hour past the share, in place
            of the base band, from its decorrenza.
        provenance: Source of the clause.
        monthly: Apply the share to agreed monthly rather than annual hours.
        weekly: Apply the share to agreed weekly hours and count the event's week.
        annual_when_stated: In a monthly rule, accept annual hours without
            monthly hours for an approved schedule active only in some months.
        full_time_week: Hours of the full-time week the share is of, when the
            limit is on every hour of the week (Panificazione artigianato art.
            37: "85% dell'orario a tempo pieno settimanale"); ``None`` for a
            limit on the supplementary hours of the year or the month.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: Decimal | None = Field(default=None, gt=0, le=1)
    daily_shares: tuple[DailyShare, ...] = ()
    rate: TimeSeries
    provenance: RuleProvenance
    monthly: bool = False
    annual_when_stated: bool = False
    weekly: bool = False
    full_time_week: Decimal | None = Field(default=None, gt=0)

    def agreed_hours(self, event: OvertimeEvent) -> Decimal | None:
        """Select the monthly or annual threshold period from the event.

        Returns:
            The agreed hours for that period, or ``None`` if not stated; the
            full-time week of a weekly limit.
        """
        if self.full_time_week is not None:
            return self.full_time_week
        if not self.monthly:
            return event.agreed_annual_hours
        if self.annual_when_stated and event.agreed_monthly_hours is None:
            return event.agreed_annual_hours
        return event.agreed_monthly_hours

    def hours_before(self, event: OvertimeEvent) -> Decimal | None:
        """Select the earlier hours of the event the limit counts.

        Returns:
            Every hour of the week for a weekly limit, else the supplementary
            hours of the period; ``None`` if not stated.
        """
        if self.full_time_week is not None:
            return event.weekly_hours_before
        return event.supplementary_hours_before

    @property
    def hours_before_fact(self) -> str:
        """Name the input of the earlier hours the limit counts."""
        if self.full_time_week is not None:
            return "weekly_hours_before"
        return "supplementary_hours_before"

    @property
    def agreed_hours_fact(self) -> str:
        """Name the agreed hours input for the period of the limit."""
        return "agreed_monthly_hours" if self.monthly else "agreed_annual_hours"

    @model_validator(mode="after")
    def _one_measure(self) -> Self:
        if self.weekly and (
            self.monthly or self.annual_when_stated or self.full_time_week is not None
        ):
            msg = "a weekly supplementary share cannot also use another measure"
            raise ValueError(msg)
        if (self.share is None) != bool(self.daily_shares):
            msg = "supplementary_excess needs a share or daily_shares, not both"
            raise ValueError(msg)
        limits = [s.up_to for s in self.daily_shares]
        stated = [x for x in limits if x is not None]
        if self.full_time_week is not None and (self.monthly or limits):
            msg = "a share of the full-time week is not monthly nor by the day"
            raise ValueError(msg)
        if limits and (limits[-1] is not None or stated != sorted(set(stated))):
            msg = "daily_shares go up by hours, and the last has no limit"
            raise ValueError(msg)
        if len(stated) + 1 < len(limits):
            msg = "one of the daily_shares alone has no limit"
            raise ValueError(msg)
        return self

    def share_of(self, daily: Decimal | None) -> Decimal:
        """Return the yearly share of a part time of ``daily`` hours a day.

        Returns:
            The share; that of the longest day when ``daily`` is not known.
        """
        if self.share is not None:
            return self.share
        found = (
            s.share
            for s in self.daily_shares
            if s.up_to is None or (daily is not None and daily <= s.up_to)
        )
        return next(found)


def with_daily_share(ccnl: CCNL, daily: Decimal | None) -> CCNL:
    """Return ``ccnl`` with the yearly share of a day of ``daily`` hours.

    Returns:
        ``ccnl`` itself when its share does not follow the hours of the day.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    rule = None if supplements is None else supplements.supplementary_excess
    if rules is None or supplements is None or rule is None or not rule.daily_shares:
        return ccnl
    own = rule.model_copy(update={"share": rule.share_of(daily), "daily_shares": ()})
    supplements = supplements.model_copy(update={"supplementary_excess": own})
    work = rules.model_copy(update={"time_supplements": supplements})
    return ccnl.model_copy(update={"work_rules": work})


@dataclass(frozen=True)
class ExcessRate:
    """The supplementary hours of an event past the share.

    Attributes:
        hours: Hours of the event past the share.
        threshold: Hours of the year, month or week at which the share ends.
        rate: Premium of those hours.
        unknown: Whether a fact the split needs is missing.
    """

    hours: Decimal = _ZERO
    threshold: Decimal = _ZERO
    rate: Decimal = _ZERO
    unknown: bool = False


def excess_rate(
    event: OvertimeEvent,
    rule: SupplementaryExcess | None,
    *,
    day: DayEvents | None = None,
    agreed_weekly: Decimal | None = None,
) -> ExcessRate | None:
    """Return the hours of ``event`` past the share of ``rule``.

    Returns:
        ``None`` for an event that is not supplementary work or a CCNL
        without the clause in force on its day; otherwise the excess,
        ``unknown`` when the earlier hours or the agreed hours are missing.
    """
    if rule is None or event.kind not in {
        OvertimeKind.SUPPLEMENTARY,
        OvertimeKind.SUPPLEMENTARY_NIGHT,
    }:
        return None
    period = rule.rate.period_at(event.event_date)
    if period is None or period.is_gap:
        return None
    rate = rule.rate.value_at(event.event_date)
    if rule.weekly:
        before = (
            None
            if day is None or earlier_hours_unknown(event, day)
            else extra_hours_before(event, day)
        )
        agreed = agreed_weekly
    else:
        before = rule.hours_before(event)
        agreed = rule.agreed_hours(event)
    if before is None or agreed is None:
        return ExcessRate(rate=rate, unknown=True)
    threshold = agreed * present(rule.share)
    past = max(before + event.hours - max(before, threshold), _ZERO)
    return ExcessRate(hours=past, threshold=threshold, rate=rate)


def missing_fact(
    code: str, fact: str, *, owner: str = "OvertimeEvent"
) -> CalculationIssue:
    """Return the issue of a fact the overtime rule of the year needs.

    Returns:
        An incomplete missing-fact issue of the overtime.
    """
    return CalculationIssue(
        code=code,
        message=(
            f"state {owner}.{fact}: the CCNL supplementary rate depends on "
            "it, and without it the base band is paid"
        ),
        status=CalculationStatus.INCOMPLETE,
        capability="overtime",
        fact=fact,
        cause=IssueCause.FACT,
    )
