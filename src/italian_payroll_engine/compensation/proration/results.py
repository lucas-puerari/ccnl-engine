"""What a run pays of its month and why: the part, its reason and its notices."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
    from italian_payroll_engine.compensation.proration.rules import MonthProration
    from italian_payroll_engine.provenance.source.models import SourceLocation

__all__ = [
    "FULL_MONTH",
    "MONTH_NOT_WORKED",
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
#: Reason of a ``base_salary`` decision of a month a vertical part time
#: does not work.
MONTH_NOT_WORKED = "vertical_part_time_month_not_worked"
_NONE = "none"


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
        employed: Payable days of ``span`` alone, for the allowances in
            ``employed_codes`` when the pay runs past it.
        employed_codes: Codes of the allowances paid for the days employed
            alone (``ProbationExitPay.employed_days_only``).
        duty_pay: Premium for actual hours at a higher level on monthly pay.
        idle: The run would post the monthly pay of a month the vertical
            part time of the worker does not work: it posts nothing.
        paid_until: Day the pay of an exit during the probation runs to,
            past the last day of ``span``; ``None`` for any other run.
        notice: A missing fact that could affect the monthly pay.
        schedule_covered: The span earns the monthly pay because it misses no
            scheduled working day, regardless of its daily quotas.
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
    schedule_covered: bool = False
    employed: MonthProration | None = None
    employed_codes: tuple[str, ...] = ()
    duty_pay: tuple[Allowance, Decimal] | None = None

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
            return self.hourly.missing
        return self.partial and self.proration is None

    @property
    def reason(self) -> str | None:
        """Reason of the ``base_salary`` decision, ``None`` for a full month."""
        if self.posted_by is not None:
            return POSTED_BY_ANOTHER_RUN
        if self.idle:
            return MONTH_NOT_WORKED
        if self.hourly is not None:
            return self.hourly.reason
        if not self.partial or self.schedule_covered:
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
        if self.span is None:
            return chain
        first, last = self.span
        paid = self._partial_month(chain)
        if not any(a.calendar_thirtieths for a, _ in chain.allowances):
            return paid
        days = Decimal((last - first).days + 1)
        return replace(
            paid,
            allowances=tuple(
                (
                    allowance,
                    money(monthly * days / 30)
                    if allowance.calendar_thirtieths
                    else value,
                )
                for (allowance, monthly), (_, value) in zip(
                    chain.allowances, paid.allowances, strict=True
                )
            ),
        )

    def _partial_month(self, chain: MonthlyPayChain) -> MonthlyPayChain:
        """Apply the ordinary partial-pay rule before allowance overrides.

        Returns:
            The ordinary partial-month salary and allowances.
        """
        if self.schedule_covered:
            return chain
        proration = self.proration
        if proration is None:
            return chain.scaled(Decimal(0))
        paid = (
            chain
            if proration.full
            else chain.prorated(proration.units, proration.divisor)
        )
        return self._employed_days(chain, paid)

    def _employed_days(
        self, chain: MonthlyPayChain, paid: MonthlyPayChain
    ) -> MonthlyPayChain:
        """Pay the allowances a probation clause leaves out on the days employed.

        Returns:
            ``paid`` with the allowances of :attr:`employed_codes` at their
            share of the days of the span.
        """
        employed = self.employed
        if employed is None or employed.full:
            return paid
        served = chain.prorated(employed.units, employed.divisor).allowances
        return replace(
            paid,
            allowances=tuple(
                days if days[0].code in self.employed_codes else whole
                for whole, days in zip(paid.allowances, served, strict=True)
            ),
        )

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
        if self.hourly is not None:
            return self.hourly.inputs()
        if self.span is None:
            return {}
        first, last = self.span
        until = self.paid_until
        probation = {} if until is None else {"paid_until": until.isoformat()}
        if self.schedule_covered:
            return {
                **probation,
                "employed_from": first.isoformat(),
                "employed_until": last.isoformat(),
                "scheduled_working_days_covered": "true",
            }
        proration = self.proration
        off = None if proration is None else proration.absent_hours
        return {
            **probation,
            **({} if off is None else {"hours_deducted": off}),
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
            return self.hourly.issue()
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
