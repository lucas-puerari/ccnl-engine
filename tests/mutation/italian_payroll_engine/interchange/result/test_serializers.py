"""Derived result values include both properties and method results."""

import json
from datetime import date

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.interchange.result.serializers import (
    _value,
    result_to_json,
)
from italian_payroll_engine.version import __version__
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


def test_the_json_holds_the_versions_the_result_and_the_derived_values() -> None:
    """The envelope of a period: every documented key, dates and text in order."""
    result = PayrollEngine.bundled().calculate_period(regular_run(1))
    text = result_to_json(result)
    payload = json.loads(text)
    assert set(payload) == {"schema_version", "engine_version", "result", "derived"}
    assert payload["schema_version"] == 1
    assert payload["engine_version"] == __version__
    assert payload["result"]["$type"] == "PeriodResult"
    assert payload["result"]["fields"]["payment_date"] == {"$date": "2026-01-28"}
    assert set(payload["derived"]) == {
        "paid_gross",
        "is_payable",
        "is_net_pay_payable",
        "is_employer_cost_complete",
        "blockers",
        "notices",
        "payslip_lines",
        "progressives",
        "remittance_summary",
    }
    assert payload["derived"]["is_payable"] is result.is_payable
    assert len(payload["derived"]["payslip_lines"]["$tuple"]) == len(
        result.payslip_lines()
    )
    assert text == json.dumps(payload, sort_keys=True)
