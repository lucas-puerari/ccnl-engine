"""What a run pays of its month and why: the part, its reason and its notices."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus, IssueCause

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.capability.rule.services import Rule
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.compensation.proration.hourly import HourlyBasis
    from ccnl_engine.compensation.proration.rules import MonthProration
    from ccnl_engine.provenance.source.models import SourceLocation

__all__ = [
    "FULL_MONTH",
    "HOURS_UNKNOWN",
    "MONTH_NOT_WORKED",
    "PAID_BY_THE_HOUR",
    "POSTED_BY_ANOTHER_RUN",
    "PRORATED",
    "RULE_MISSING",
    "RunProration",
]

#: Reason of a ``base_salary`` decision paid in daily quotas.
PRORATED = "pay_chain_prorated"
#: Reason of a ``base_salary`` decision without a partial-month rule.
RULE_MISSING = "partial_month_rule_missing"
#: Reason of a ``base_salary`` decision of a run that posts no monthly pay.
POSTED_BY_ANOTHER_RUN = "monthly_pay_posted_by_another_run"
#: Reason of a ``base_salary`` decision paid on the ordinary hours worked.
PAID_BY_THE_HOUR = "pay_chain_paid_by_the_hour"
#: Reason of a ``base_salary`` decision paid by the hour without the hours.
HOURS_UNKNOWN = "hourly_pay_hours_unknown"
#: Reason of a ``base_salary`` decision of a month a vertical part time
#: does not work.
MONTH_NOT_WORKED = "vertical_part_time_month_not_worked"
_NONE = "none"
_HOURS_ISSUE = CalculationIssue(
    code=HOURS_UNKNOWN,
    capability="base_salary",
    message=(
        "the CCNL pays the worker by the ordinary hour worked, which the run "
        "does not state: the pay of the month is undetermined, the amounts "
        "shown leave it out; state PeriodFacts.ordinary_hours_worked, with the "
        "hours of each service (ContributableHours.services) where the CCNL "
        "pays a minimum per service"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="ordinary_hours_worked",
)
_ELEMENTS_NOTICE = CalculationIssue(
    code="hourly_rate_elements_unknown",
    capability="base_salary",
    message=(
        "the worker is paid by the national hourly rate of the CCNL, which "
        "applies where no territorial agreement or better condition sets "
        "another; the run pays the national rate: state the hourly amount "
        "they add as PeriodFacts.hourly_pay_elements, zero for none"
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="hourly_pay_elements",
    blocks=False,
)


@dataclass(frozen=True)
class RunProration:
    """Whether a run pays part of its month, and with which CCNL rule.

    Attributes:
        span: First and last employed day of a partly employed month whose
            regular run this is; ``None`` for any other run.
        proration: Payable days and divisor of ``span``, ``None`` when the
            CCNL defines no partial-month rule.
        rules: Rules the proration read, with their provenance.
        source: Location of the absence rule of the CCNL, if recorded.
        posted_by: Run that posts the monthly pay of the month instead of
            this one (``corrected_run`` for an adjustment), ``None`` when
            this run posts it.
        hourly: Hours of a worker paid by the hour, which replace the
            days of ``span``; ``None`` for a worker paid by the month.
        idle: The run would post the monthly pay of a month the vertical
            part time of the worker does not work: it posts nothing.
        paid_until: Day the pay of an exit during the probation runs to,
            past the last day of ``span``; ``None`` for any other run.
        notice: What the run should know of the probation of an early exit.
    """

    span: tuple[date, date] | None
    proration: MonthProration | None = None
    rules: tuple[Rule, ...] = ()
    source: SourceLocation | None = None
    posted_by: str | None = None
    hourly: HourlyBasis | None = None
    idle: bool = False
    paid_until: date | None = None
    notice: CalculationIssue | None = None

    @property
    def posts_pay(self) -> bool:
        """Whether the run posts a monthly pay: no other run, a worked month."""
        return self.posted_by is None and not self.idle

    @property
    def partial(self) -> bool:
        """Whether the run pays part of its month."""
        return self.span is not None

    @property
    def missing(self) -> bool:
        """Whether the pay of the run is undetermined.

        A run paid by the hour misses the hours; any other partial run the
        CCNL rule to prorate with.
        """
        if self.hourly is not None:
            return self.hourly.hours is None
        return self.partial and self.proration is None

    @property
    def reason(self) -> str | None:
        """Reason of the ``base_salary`` decision, ``None`` for a full month."""
        if self.posted_by is not None:
            return POSTED_BY_ANOTHER_RUN
        if self.idle:
            return MONTH_NOT_WORKED
        if self.hourly is not None:
            return HOURS_UNKNOWN if self.missing else PAID_BY_THE_HOUR
        if not self.partial:
            return None
        return RULE_MISSING if self.missing else PRORATED

    def apply(self, chain: MonthlyPayChain) -> MonthlyPayChain:
        """Return the part of ``chain`` the run pays.

        Returns:
            ``chain`` for a full month or a span worth a monthly pay, the
            prorated chain for a shorter span, a zero chain without a rule
            or when another run posts the monthly pay or the month is not
            worked; the chain of the hours worked of a worker paid by the
            hour.
        """
        if not self.posts_pay:
            return chain.scaled(Decimal(0))
        if self.hourly is not None:
            return self.hourly.apply(chain)
        if not self.partial:
            return chain
        proration = self.proration
        if proration is None:
            return chain.scaled(Decimal(0))
        if proration.full:
            return chain
        return chain.prorated(proration.units, proration.divisor)

    def inputs(self) -> dict[str, Decimal | str]:
        """Return the decision inputs of a partial run.

        Returns:
            The employed span, the method, payable days and divisor; the run
            that posts the monthly pay instead; that the month is not
            worked; the hours and divisor of a run paid by the hour; empty
            for a full month.
        """
        if self.posted_by is not None:
            return {"monthly_pay_posted_by": self.posted_by}
        if self.idle:
            return {"month_worked": "false"}
        hourly = self.hourly
        if hourly is not None:
            hours = _NONE if hourly.hours is None else hourly.hours
            inputs = {"ordinary_hours_worked": hours, "hourly_divisor": hourly.divisor}
            if hourly.holiday_hours is not None:
                inputs["paid_holiday_hours"] = hourly.holiday_hours
            return inputs
        if self.span is None:
            return {}
        first, last = self.span
        proration = self.proration
        until = self.paid_until
        probation = {} if until is None else {"paid_until": until.isoformat()}
        return {
            **probation,
            "employed_from": first.isoformat(),
            "employed_until": last.isoformat(),
            "divisor_method": _NONE if proration is None else proration.method.value,
            "payable_days": _NONE if proration is None else str(proration.days),
            "divisor": _NONE if proration is None else proration.divisor,
        }

    def issue(self) -> CalculationIssue | None:
        """Return the issue of a partial run without a CCNL rule.

        Returns:
            An incomplete issue, the :attr:`notice` or ``None``; the
            ``missing_fact`` issue of a run paid by the hour without the hours.
        """
        if self.hourly is not None:
            if self.missing:
                return _HOURS_ISSUE
            return _ELEMENTS_NOTICE if self.hourly.elements_unknown else None
        if not self.missing or self.span is None:
            return self.notice
        first, last = self.span
        return CalculationIssue(
            code=RULE_MISSING,
            capability="base_salary",
            message=(
                f"employment covers only {first.isoformat()} to "
                f"{last.isoformat()} of the month and the CCNL data define no "
                "daily quota to prorate the monthly pay: the pay of the month "
                "is undetermined, the amounts shown leave it out"
            ),
            status=CalculationStatus.INCOMPLETE,
            cause=IssueCause.RULE,
        )


#: Proration of a run that pays its whole month.
FULL_MONTH = RunProration(span=None)
