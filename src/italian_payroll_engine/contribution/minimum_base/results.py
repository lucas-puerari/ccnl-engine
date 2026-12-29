"""Result of the minimum INPS base of a run: the reason and the base.

The rule is in :mod:`~italian_payroll_engine.contribution.minimum_base.models`, its
reading in :mod:`~italian_payroll_engine.contribution.minimum_base.rules`.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.provenance.source.models import SourceLocation

__all__ = ["UNDETERMINED", "MinimumBase", "MinimumBaseReason"]


class MinimumBaseReason(StrEnum):
    """How the minimum entered the INPS base of a run.

    Attributes:
        ABOVE_MINIMUM: The base reaches the minimum: it is kept.
        RAISED_TO_MINIMUM: The base was raised to the minimum.
        APPRENTICE: Art. 7 c. 5 excludes apprentices.
        CATEGORY_UNKNOWN: A category of the sector has a lower daily
            minimum and the worker's is not known.
        BENEFIT_PAID: INPS or INAIL pays a benefit in the month: the pay
            has no minimum (INPS circ. 6/2026 par. 1).
        PARTIAL_MONTH: The run pays a part-timer part of its month: the
            hours of the span have two counts.
        ABSENCE_IN_MONTH: An absence does not say which whole days it takes,
            or its days are paid in part.
        WEEK_PARTLY_ABSENT: Three or four days of absence in a week of five.
        DAYS_PAID_BY_NOBODY: Some days of a sickness or a leave have neither
            a benefit nor a pay.
        PAID_BY_THE_HOUR: The days of a worker paid by the hour are not known.
        EXTRA_MONTH: The run pays an extra month, or the ratei and the leave
            of the end of the employment, apart from the pay of its month:
            its own pay is contributed, without a minimum.
        PAY_ADDED_TO_MONTH: The run adds pay to a month posted by another
            run (an adjustment, a termination).
        MONTHLY_DAYS_UNSOURCED: The sector has no sourced monthly day count.
        PRESENCE_DAYS_UNKNOWN: A worker of a category paid by the day,
            paid by the hour, states no days of presence.
        HOURLY_MINIMUM_UNSOURCED: No hourly minimum is published for the
            full-time weekly hours of the part-time worker.
        ABOVE_PAY: The contributions of the worker on the minimum are more
            than the pay of the run.
        MONTH_NOT_WORKED: The run would post the pay of a month the
            vertical part time does not work: no hour is paid, so the
            hourly minimum of D.Lgs. 81/2015 art. 11 c. 1 gives none.
        INDEMNIFIED_MONTH: Every employed day of the month is a maternity
            leave or a work-injury inability an insurer indemnifies: the
            days are credited with figurative contributions and the
            employer pays no day the daily minimum is counted on.
    """

    ABOVE_MINIMUM = "above_minimum"
    RAISED_TO_MINIMUM = "raised_to_minimum"
    APPRENTICE = "apprentice_excluded"
    CATEGORY_UNKNOWN = "category_unknown"
    BENEFIT_PAID = "insurer_benefit_paid"
    PARTIAL_MONTH = "partial_month"
    ABSENCE_IN_MONTH = "absence_in_month"
    WEEK_PARTLY_ABSENT = "week_partly_absent"
    WEEK_DAYS_UNKNOWN = "week_days_unknown"
    DAYS_PAID_BY_NOBODY = "days_paid_by_nobody"
    PAID_BY_THE_HOUR = "paid_by_the_hour"
    MONTH_PAY_UNKNOWN = "month_pay_unknown"
    EXTRA_MONTH = "extra_month"
    PAY_ADDED_TO_MONTH = "pay_added_to_month"
    MONTHLY_DAYS_UNSOURCED = "monthly_days_unsourced"
    HOURLY_MINIMUM_UNSOURCED = "hourly_minimum_unsourced"
    PRESENCE_DAYS_UNKNOWN = "presence_days_unknown"
    ABOVE_PAY = "contributions_above_pay"
    MONTH_NOT_WORKED = "month_not_worked"
    INDEMNIFIED_MONTH = "indemnified_month"


#: Reasons whose minimum the bundle cannot determine.
UNDETERMINED = frozenset({
    MinimumBaseReason.CATEGORY_UNKNOWN,
    MinimumBaseReason.PARTIAL_MONTH,
    MinimumBaseReason.ABSENCE_IN_MONTH,
    MinimumBaseReason.WEEK_PARTLY_ABSENT,
    MinimumBaseReason.WEEK_DAYS_UNKNOWN,
    MinimumBaseReason.DAYS_PAID_BY_NOBODY,
    MinimumBaseReason.PAID_BY_THE_HOUR,
    MinimumBaseReason.MONTH_PAY_UNKNOWN,
    MinimumBaseReason.PAY_ADDED_TO_MONTH,
    MinimumBaseReason.MONTHLY_DAYS_UNSOURCED,
    MinimumBaseReason.HOURLY_MINIMUM_UNSOURCED,
    MinimumBaseReason.PRESENCE_DAYS_UNKNOWN,
    MinimumBaseReason.ABOVE_PAY,
})


@dataclass(frozen=True)
class MinimumBase:
    """The minimum the INPS base of a run is compared with.

    Attributes:
        actual: INPS base of the run before the minimum.
        bound: Highest minimum the month of the run can have.
        reason: How the minimum entered the base.
        minimum: Minimum of the month with :attr:`end_pay` on top, ``None``
            when not determined or not needed (the pay reaches
            :attr:`bound`, or the worker is excluded).
        source: Location of the rule the minimum is read from.
        compared: Pay of the month the minimum is compared with.
        end_pay: Part of ``actual`` paid beside the month, not compared.
        days: Days of a month not paid in full whose base is raised to the
            minimum counted on them, ``None`` for any other base and for a
            part time.
        hours: The same in hours, for a part time.
        counts: The most and the fewest days the minimum may be counted on
            and the base each gives, when they give two.
        above_pay: The base and the contributions of the worker on it, when
            they are refused as more than the pay.
    """

    actual: Decimal
    bound: Decimal
    reason: MinimumBaseReason
    minimum: Decimal | None = None
    source: SourceLocation | None = None
    compared: Decimal | None = None
    end_pay: Decimal = Decimal(0)
    days: int | None = None
    hours: Decimal | None = None
    counts: tuple[tuple[int, Decimal], ...] = ()
    above_pay: tuple[Decimal, Decimal] | None = None

    @property
    def undetermined(self) -> bool:
        """Whether the base may be below a minimum the bundle cannot fix."""
        return self.reason in UNDETERMINED

    @property
    def base(self) -> Decimal:
        """INPS base of the run: the actual base raised to the minimum."""
        return self.raise_to_minimum(self.actual)

    def raise_to_minimum(self, amount: Decimal) -> Decimal:
        """Return ``amount`` raised to the minimum, when one is determined.

        Returns:
            The larger of ``amount`` and :attr:`minimum`; ``amount`` when the
            minimum is not determined.
        """
        return amount if self.minimum is None else max(amount, self.minimum)

    def within_pay(self, employee: Decimal) -> MinimumBase:
        """Return the minimum, refused when the pay cannot bear it.

        Args:
            employee: Contributions of the worker on :attr:`base`.

        Returns:
            The same minimum, or one not determined when it raises the base
            to contributions above the actual pay: the days counted as paid
            do not fit what is paid for them.
        """
        raised = self.reason is MinimumBaseReason.RAISED_TO_MINIMUM
        if not raised or employee <= self.actual:
            return self
        return replace(
            self,
            reason=MinimumBaseReason.ABOVE_PAY,
            minimum=None,
            days=None,
            hours=None,
            above_pay=(self.base, employee),
        )
