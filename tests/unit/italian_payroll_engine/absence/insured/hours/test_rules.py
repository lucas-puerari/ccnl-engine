"""The pay of the hours of a leave, each at the hourly base of its day."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.hours.rules import hours_pay
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_REASON = "no hourly divisor"


def _cash(codes: dict[str, Decimal]) -> SimpleNamespace:
    # Without a chain there is no code to leave out of the base.
    assert codes == {}
    return SimpleNamespace(rate=Decimal(12))


def test_each_hour_asks_the_base_of_its_day_for_its_capability() -> None:
    """3 + 2.5 hours at 12.00 within the span; those around it are left out.

    The hour of the global pay, 15.00, holds 3.00 of benefits in kind.
    """
    asked: list[tuple[date, str, str]] = []

    lodging = Allowance.model_validate({
        "code": "LODGING",
        "description": "Lodging",
        "monthly": {
            "periods": [
                {"valid_from": "2026-01-01", "valid_until": None, "value": "300"}
            ]
        },
        "in_kind": True,
        "in_global_pay": True,
    })
    chain = MonthlyPayChain(Decimal(1200), Decimal(0), ((lodging, Decimal(300)),))

    def base(day: date, field: str, capability: str) -> HourlyBase:
        asked.append((day, field, capability))
        return HourlyBase(
            Decimal(15),
            Decimal(1500),
            Decimal(100),
            HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
            (("base", Decimal(1200)), ("LODGING", Decimal(300))),
        )

    hourly = cast("HourlyTerms", SimpleNamespace(base=base, chain=chain))
    items = (
        LeaveHours(date(2026, 2, 27), Decimal(1)),
        LeaveHours(date(2026, 3, 2), Decimal(3)),
        LeaveHours(date(2026, 3, 3), Decimal("2.5")),
        LeaveHours(date(2026, 4, 1), Decimal(1)),
    )
    span = (date(2026, 3, 1), date(2026, 3, 31))

    assert hours_pay(items, span, hourly, "nursing_rest", "code") == Decimal(66)
    assert asked == [
        (date(2026, 3, 2), "the hourly base of LeaveHours.hours", "nursing_rest"),
        (date(2026, 3, 3), "the hourly base of LeaveHours.hours", "nursing_rest"),
    ]


def test_a_whole_hour_asks_the_base_of_every_monthly_element() -> None:
    """The leave of a public employer: no element left out, 3 hours at 12.00."""
    asked: list[tuple[object, ...]] = []

    def base(*args: object, **named: object) -> SimpleNamespace:
        asked.append((*args, named))
        return SimpleNamespace(rate=Decimal(15), without=_cash)

    hourly = cast("HourlyTerms", SimpleNamespace(base=base, chain=None))
    day = date(2026, 3, 2)
    items = (LeaveHours(day, Decimal(3)),)

    paid = hours_pay(items, (day, day), hourly, "nursing_rest", "code", whole=True)

    assert paid == Decimal(36)
    assert asked == [
        (
            day,
            "the hourly base of LeaveHours.hours",
            "nursing_rest",
            HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
            {"excluded": ()},
        )
    ]


def test_a_base_that_cannot_be_derived_is_an_incomplete_issue() -> None:
    """The issue has the code and the capability of the leave, and the reason."""

    def base(*_: object) -> SimpleNamespace:
        raise MissingRuleError(_REASON, as_of=date(2026, 3, 2))

    hourly = cast("HourlyTerms", SimpleNamespace(base=base, chain=None))
    day = date(2026, 3, 2)
    items = (LeaveHours(day, Decimal(3)),)

    found = hours_pay(items, (day, day), hourly, "nursing_rest", "code")

    assert found == CalculationIssue(
        code="code",
        message=f"the hours post nothing: {_REASON}",
        status=CalculationStatus.INCOMPLETE,
        capability="nursing_rest",
        cause=IssueCause.RULE,
    )
