"""The month of a worker paid by the service percentage."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.compensation.service_percentage.policies import (
    PAID_BY_PERCENTAGE,
    PERCENTAGE_UNKNOWN,
    PercentageBasis,
    percentage_basis,
    service_percentage,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import PaidHolidayDays, WeeklyHours

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_FIPE = load_ccnl("pubblici-esercizi-fipe-angem")
_JUNE = date(2026, 6, 1)
_WAITER = frozenset({"percentualista"})
_ALLOWANCE = Allowance.model_validate({
    "code": "EXTRA",
    "description": "An allowance",
    "monthly": {
        "periods": [{"valid_from": "2000-01-01", "valid_until": None, "value": "10"}]
    },
})
_TABLE = MonthlyPayChain(
    base=Decimal(2600),
    seniority=Decimal(50),
    allowances=((_ALLOWANCE, Decimal(10)),),
    limitations=("known",),
    seniority_excluded_from=frozenset({14}),
)


def _half(chain: MonthlyPayChain) -> MonthlyPayChain:
    return chain.scaled(Decimal("0.5"))


def _basis(**changes: object) -> PercentageBasis:
    basis = PercentageBasis(
        hours=None,
        divisor=Decimal(172),
        received=Decimal(1000),
        daily_divisor=Decimal(26),
        month=_half,
    )
    return replace(basis, **changes)  # type: ignore[arg-type]


def _request(
    received: str | None = "1000",
    *events: WorkEvent,
    roles: frozenset[str] | None = _WAITER,
    holidays: int | None = None,
    weekly: int | None = None,
) -> PeriodCalculationRequest:
    fake = SimpleNamespace(
        roles=roles,
        level_code="4",
        service_percentage_pay=None if received is None else Decimal(received),
        events=events,
        paid_holiday_days=None if holidays is None else PaidHolidayDays(holidays),
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    return cast("PeriodCalculationRequest", fake)


def test_the_percentage_takes_the_place_of_the_base_alone() -> None:
    """The other elements are those of the month on the table pay."""
    paid = _basis().apply(_TABLE)

    assert paid == MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal("25.00"),
        allowances=((_ALLOWANCE, Decimal("5.00")),),
        limitations=("known",),
        seniority_excluded_from=frozenset({14}),
    )


@pytest.mark.parametrize(
    ("days", "hours", "expected"),
    [(2, 0, "1200.00"), (0, 4, "1060.47"), (2, 4, "1260.47")],
    ids=["days", "hours", "both"],
)
def test_the_time_away_is_paid_on_the_whole_base(
    days: int, hours: int, expected: str
) -> None:
    """2,600 / 26 = 100.00 a day and 2,600 x 4 / 172 = 60.47, on no scatti."""
    basis = _basis(days=Decimal(days), off_hours=Decimal(hours))

    assert basis.apply(_TABLE).base == Decimal(expected)


@pytest.mark.parametrize(
    ("changes", "missing", "nothing"),
    [
        ({}, False, False),
        ({"received": None}, True, False),
        ({"received": Decimal(0)}, False, True),
        ({"received": Decimal(0), "days": Decimal(1)}, False, False),
        ({"received": Decimal(0), "off_hours": Decimal(1)}, False, False),
    ],
    ids=["received", "unknown", "absent", "days", "hours"],
)
def test_a_month_wholly_absent_pays_nothing(
    changes: dict[str, object], *, missing: bool, nothing: bool
) -> None:
    """Zero is a stated amount, apart from an unknown one."""
    basis = _basis(**changes)
    paid = basis.apply(_TABLE)

    assert (basis.missing, basis.nothing_due) == (missing, nothing)
    assert (paid.seniority == 0) is (missing or nothing)
    assert (basis.issue() is not None) is missing
    assert basis.by_hours is False


def test_the_amount_not_stated_is_an_incomplete_missing_fact() -> None:
    """The issue names the fact and how to state a month wholly absent."""
    basis = _basis(received=None)
    issue = basis.issue()

    assert issue is not None
    assert PERCENTAGE_UNKNOWN == "service_percentage_pay_unknown"
    assert (issue.code, issue.capability) == (PERCENTAGE_UNKNOWN, "base_salary")
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "service_percentage_pay"
    assert issue.message == (
        "the worker is paid by the service percentage, whose amount the run does "
        "not state: the pay of the month is undetermined, the amounts shown leave "
        "it out; state PeriodFacts.service_percentage_pay, zero for a month "
        "wholly absent"
    )


def test_the_decision_names_what_was_paid() -> None:
    """The reason and the inputs, with and without the amount."""
    known = _basis(days=Decimal(2), off_hours=Decimal(4))

    assert PAID_BY_PERCENTAGE == "pay_chain_paid_by_service_percentage"
    assert known.reason == PAID_BY_PERCENTAGE
    assert known.inputs() == {
        "service_percentage_pay": Decimal(1000),
        "days_on_table_pay": Decimal(2),
        "daily_divisor": Decimal(26),
        "hours_on_table_pay": Decimal(4),
        "hourly_divisor": Decimal(172),
    }
    unknown = _basis(received=None)
    assert unknown.reason == PERCENTAGE_UNKNOWN
    assert unknown.inputs()["service_percentage_pay"] == "none"


def test_the_defaults_of_a_basis() -> None:
    """Without days, hours or an amount: unknown, nothing on the table."""
    basis = PercentageBasis(hours=None, divisor=Decimal(172))

    assert basis.received is None
    assert (basis.days, basis.off_hours) == (Decimal(0), Decimal(0))
    assert basis.daily_divisor == 1
    assert isinstance(basis, HourlyBasis)


def test_the_basis_counts_the_leave_and_the_holidays() -> None:
    """Three days of ferie, two of permission and a holiday; four hours."""
    day = date(2026, 6, 10)
    basis = percentage_basis(
        _request(
            "1500",
            LeaveTakenEvent(day, LeaveBucket.FERIE, Decimal(3)),
            LeaveTakenEvent(day, LeaveBucket.GIORNATE_PERMESSO, Decimal(2)),
            LeaveTakenEvent(day, LeaveBucket.ROL, Decimal(4)),
            holidays=1,
            weekly=20,
        ),
        _FIPE,
        _JUNE,
        _half,
    )

    assert basis == PercentageBasis(
        hours=None,
        divisor=Decimal(86),
        received=Decimal(1500),
        days=Decimal(6),
        daily_divisor=Decimal(26),
        off_hours=Decimal(4),
        month=_half,
    )


def test_a_basis_without_leave_or_holidays() -> None:
    """Holidays not stated count none: their own issue says so."""
    basis = percentage_basis(_request(None), _FIPE, _JUNE, _half)

    assert basis is not None
    assert basis.received is None
    assert (basis.days, basis.off_hours) == (Decimal(0), Decimal(0))


def test_the_amount_of_another_worker_is_refused() -> None:
    """The role is what makes it the pay of the month."""
    assert percentage_basis(_request(None, roles=None), _FIPE, _JUNE, _half) is None
    with pytest.raises(InvalidInputError) as caught:
        percentage_basis(_request(roles=frozenset()), _FIPE, _JUNE, _half)

    assert caught.value.field == "PeriodFacts.service_percentage_pay"
    assert caught.value.feature == "base_salary"
    assert str(caught.value) == (
        "PeriodFacts.service_percentage_pay is stated for a worker "
        "pubblici-esercizi-fipe-angem does not pay by the service percentage: the "
        "role in Employment.roles is missing or not of the CCNL"
    )


def test_an_absence_would_be_deducted_twice() -> None:
    """The amount received holds the time worked alone."""
    absence = AbsenceEvent(date(2026, 6, 10), Decimal(8))
    with pytest.raises(InvalidInputError) as caught:
        percentage_basis(_request("1000", absence), _FIPE, _JUNE, _half)

    assert caught.value.field == "PeriodFacts.events[0]"
    assert str(caught.value) == (
        "the CCNL pays the worker for the time worked: the absent hours are "
        "already excluded from PeriodFacts.service_percentage_pay, an "
        "AbsenceEvent would deduct them a second time"
    )


@pytest.mark.parametrize(
    ("roles", "paid"),
    [
        (_WAITER, True),
        (frozenset({"percentualista_locale_notturno"}), True),
        (frozenset({"percentualista", "extra"}), False),
        (frozenset({"extra"}), False),
        (None, False),
    ],
    ids=["waiter", "night-venue", "extra-waiter", "extra", "unstated"],
)
def test_the_roles_paid_by_the_percentage(
    roles: frozenset[str] | None, *, paid: bool
) -> None:
    """Art. 164 c. 2: an extra has the fixed pay of the extra."""
    spec = service_percentage(_FIPE, roles, "4")

    assert (spec is not None) is paid
    assert service_percentage(load_ccnl("turismo-federalberghi"), roles, "4") is None
