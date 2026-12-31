"""What a run says of the pay of a worker paid by the hour."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.proration.duties.models import LevelPay
from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.decision.models import CalculationStatus

_DIVISOR = Decimal(173)


def test_the_hours_not_stated_are_an_incomplete_missing_fact() -> None:
    """No hours: the reason, the inputs and the issue."""
    basis = HourlyBasis(None, _DIVISOR, elements_unknown=True)
    issue = basis.issue()

    assert (basis.missing, basis.nothing_due, basis.by_hours) == (True, False, True)
    assert basis.reason == "hourly_pay_hours_unknown"
    assert basis.inputs() == {
        "ordinary_hours_worked": "none",
        "hourly_divisor": _DIVISOR,
    }
    assert issue is not None
    assert (issue.code, issue.capability) == (basis.reason, "base_salary")
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "ordinary_hours_worked"
    assert issue.message == (
        "the CCNL pays the worker by the ordinary hour worked, which the run does "
        "not state: the pay of the month is undetermined, the amounts shown leave "
        "it out; state PeriodFacts.ordinary_hours_worked, with the hours of each "
        "service (ContributableHours.services) where the CCNL pays a minimum per "
        "service"
    )


def test_the_hours_stated_are_named_with_the_holidays() -> None:
    """The holiday hours only when the caller states the holidays."""
    basis = HourlyBasis(Decimal(160), _DIVISOR, Decimal(8))

    assert basis.reason == "pay_chain_paid_by_the_hour"
    assert basis.inputs() == {
        "ordinary_hours_worked": Decimal(160),
        "hourly_divisor": _DIVISOR,
        "paid_holiday_hours": Decimal(8),
    }
    assert basis.issue() is None
    assert basis.missing is False


def test_level_hours_are_traced_and_selected_rate_keeps_seniority_metadata() -> None:
    """The selected rate pays EUR 12 x 20 = EUR 240; hours at D stay traceable."""
    chain = MonthlyPayChain(
        Decimal(1730),
        Decimal(50),
        (),
        limitations=("example",),
        seniority_excluded_from=frozenset({14}),
    )
    duty = LevelPay("D", Decimal(3), chain, _DIVISOR)
    basis = HourlyBasis(Decimal(20), _DIVISOR, rate=Decimal(12), levels=(duty,))
    assert basis.inputs()["hours_at_level_D"] == Decimal(3)
    applied = basis.apply(chain)
    assert (applied.base, applied.seniority) == (Decimal(240), Decimal(0))
    assert (applied.limitations, applied.seniority_excluded_from) == (
        ("example",),
        frozenset({14}),
    )


def test_the_elements_of_a_rate_not_stated_are_a_notice() -> None:
    """It does not block."""
    issue = HourlyBasis(Decimal(160), _DIVISOR, elements_unknown=True).issue()

    assert issue is not None
    assert issue.code == "hourly_rate_elements_unknown"
    assert (issue.status, issue.fact) == (
        CalculationStatus.PROVISIONAL,
        "hourly_pay_elements",
    )
    assert issue.capability == "base_salary"
    assert not issue.blocks
    assert issue.message == (
        "the worker is paid by the national hourly rate of the CCNL, which applies "
        "where no territorial agreement or better condition sets another; the run "
        "pays the national rate: state the hourly amount they add as "
        "PeriodFacts.hourly_pay_elements, zero for none"
    )
