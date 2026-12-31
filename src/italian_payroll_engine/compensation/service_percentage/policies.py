"""The month of a worker paid by the service percentage.

The caller states what the worker received
(``PeriodFacts.service_percentage_pay``): it takes the place of the paga base
and of the contingenza.  The days and hours not worked but paid are added on
the table pay of the level (Pubblici esercizi arts. 132 cc. 2-3, 141 and
179): the ferie and the permits of the ``LeaveTakenEvent`` of the run, and a
day for each holiday of ``PeriodFacts.paid_holiday_days``, worked or not.
The scatti and the other monthly elements are paid whole each month, so
those days leave them out.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.inclusive.rules import all_inclusive
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.compensation.proration.hourly.rules import (
    hourly_ratio,
    reject_deducted_absences,
)
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.service_percentage.models import (
        ServicePercentage,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "PAID_BY_PERCENTAGE",
    "PERCENTAGE_FACT",
    "PERCENTAGE_UNKNOWN",
    "PercentageBasis",
    "percentage_basis",
    "service_percentage",
]

#: Public fact the caller states the percentage received with.
PERCENTAGE_FACT = "service_percentage_pay"
#: Reason of a ``base_salary`` decision paid by the percentage.
PAID_BY_PERCENTAGE = "pay_chain_paid_by_service_percentage"
#: Reason of a ``base_salary`` decision without the amount received.
PERCENTAGE_UNKNOWN = "service_percentage_pay_unknown"
_ZERO = Decimal(0)


@dataclass(frozen=True)
class PercentageBasis(HourlyBasis):
    """What a run pays a worker paid by the service percentage.

    Attributes:
        received: The percentage received in the month, ``None`` when not
            stated.
        days: Days paid on the table pay: ferie and holidays.
        daily_divisor: Days of a monthly pay.
        off_hours: Hours paid on the table pay: permits.
        month: What a worker on the table pay is paid of a chain in the
            month, which the scatti and the other elements follow.
    """

    received: Decimal | None = None
    days: Decimal = _ZERO
    daily_divisor: Decimal = Decimal(1)
    off_hours: Decimal = _ZERO
    month: Callable[[MonthlyPayChain], MonthlyPayChain] | None = None

    @property
    def by_hours(self) -> bool:
        """Whether the pay follows the hours worked: the percentage does not."""
        return False

    @property
    def nothing_due(self) -> bool:
        """Whether the month has no percentage and nothing on the table pay."""
        return not (self.missing or self.received or self.days or self.off_hours)

    @property
    def missing(self) -> bool:
        """Whether the amount received is not stated."""
        return self.received is None

    @property
    def reason(self) -> str:
        """Reason of the ``base_salary`` decision."""
        return PERCENTAGE_UNKNOWN if self.missing else PAID_BY_PERCENTAGE

    def inputs(self) -> dict[str, Decimal | str]:
        """Return the decision inputs of the run.

        Returns:
            The percentage received, the days and hours paid on the table
            pay and their divisors.
        """
        return {
            PERCENTAGE_FACT: "none" if self.received is None else self.received,
            "days_on_table_pay": self.days,
            "daily_divisor": self.daily_divisor,
            "hours_on_table_pay": self.off_hours,
            "hourly_divisor": self.divisor,
        }

    def issue(self) -> CalculationIssue | None:
        """Return the issue of a run without the amount received.

        Returns:
            An incomplete missing-fact issue, or ``None``.
        """
        if not self.missing:
            return None
        return CalculationIssue(
            code=PERCENTAGE_UNKNOWN,
            capability="base_salary",
            message=(
                "the worker is paid by the service percentage, whose amount "
                "the run does not state: the pay of the month is "
                "undetermined, the amounts shown leave it out; state "
                "PeriodFacts.service_percentage_pay, zero for a month wholly "
                "absent"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact=PERCENTAGE_FACT,
        )

    def on_table(self, chain: MonthlyPayChain) -> MonthlyPayChain:
        """Return what a worker on the table pay is paid of ``chain``.

        Returns:
            The chain, or its quota in a month employed only in part.
        """
        return present(self.month)(chain)

    def apply(self, chain: MonthlyPayChain) -> MonthlyPayChain:
        """Return what the run pays of ``chain``, the table pay of a month.

        Returns:
            The percentage received with the days and hours on the base of
            the table, and the other elements as paid to a worker on the
            table pay; a zero chain without the amount, or in a month wholly
            absent (:attr:`nothing_due`).
        """
        if self.received is None or self.nothing_due:
            return chain.scaled(_ZERO)
        table = self.on_table(chain)
        days = money(chain.base * self.days / self.daily_divisor)
        hours = money(chain.base * self.off_hours / self.divisor)
        return MonthlyPayChain(
            base=self.received + days + hours,
            seniority=table.seniority,
            allowances=table.allowances,
            limitations=chain.limitations,
            seniority_excluded_from=chain.seniority_excluded_from,
        )


def service_percentage(
    ccnl: CCNL, roles: frozenset[str] | None, level_code: str
) -> ServicePercentage | None:
    """Return the clause a worker is paid by the service percentage with.

    Returns:
        ``parameters.service_percentage`` for a worker with one of its
        roles, unless an all-inclusive hourly rate already pays the worker
        (art. 164 c. 2: the pay of the extra); ``None`` otherwise.
    """
    spec = ccnl.parameters.service_percentage
    if spec is None or not {spec.role, spec.night_role} & (roles or frozenset()):
        return None
    return None if all_inclusive(ccnl, roles, level_code) else spec


def percentage_basis(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    day: date,
    month: Callable[[MonthlyPayChain], MonthlyPayChain],
) -> PercentageBasis | None:
    """Return what the run pays a worker paid by the service percentage.

    Args:
        request: The period request.
        ccnl: The contract of the run.
        day: First day of the month, of the hourly divisor.
        month: What a worker on the table pay is paid of a chain.

    Returns:
        The basis, ``None`` for any other worker.

    Raises:
        InvalidInputError: When the amount is stated for another worker.
    """
    spec = service_percentage(ccnl, request.roles, request.level_code)
    received = request.service_percentage_pay
    if spec is None:
        if received is not None:
            msg = (
                "PeriodFacts.service_percentage_pay is stated for a worker "
                f"{ccnl.meta.ccnl_id} does not pay by the service percentage: "
                "the role in Employment.roles is missing or not of the CCNL"
            )
            raise InvalidInputError(
                msg, field=f"PeriodFacts.{PERCENTAGE_FACT}", feature="base_salary"
            )
        return None
    reject_deducted_absences(request, f"PeriodFacts.{PERCENTAGE_FACT}")
    ratio = hourly_ratio(request.weekly_hours, request.full_time_weekly_hours)
    leave = [e for e in request.events if isinstance(e, LeaveTakenEvent)]
    holidays = request.paid_holiday_days
    return PercentageBasis(
        hours=None,
        divisor=ccnl.parameters.hourly_divisor.value_at(day) * ratio,
        received=received,
        days=sum((e.quantity for e in leave if e.bucket.unit == "days"), _ZERO)
        + (_ZERO if holidays is None else Decimal(holidays.value)),
        daily_divisor=spec.daily_divisor,
        off_hours=sum((e.quantity for e in leave if e.bucket.unit == "hours"), _ZERO),
        month=month,
    )
