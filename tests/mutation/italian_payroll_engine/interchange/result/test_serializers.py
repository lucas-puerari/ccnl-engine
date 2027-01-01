"""Derived result values include both properties and method results."""

from datetime import date

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.interchange.result.serializers import _value
from tests.knowledge.italian_payroll_engine.period.builders import regular_run


def test_value_returns_a_non_callable_property() -> None:
    """The January run's payment date is returned rather than called."""
    expected = date(2026, 1, 28)
    result = PayrollEngine.bundled().calculate_period(regular_run(1))
    assert _value(result, "payment_date") == expected


def test_value_calls_a_result_method() -> None:
    """Payslip lines are returned as a tuple, not as a bound method."""
    result = PayrollEngine.bundled().calculate_period(regular_run(1))
    assert isinstance(_value(result, "payslip_lines"), tuple)
