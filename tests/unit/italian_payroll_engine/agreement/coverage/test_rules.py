"""Coverage starts and the series read by a payroll run."""

from datetime import date
from typing import Any

import pytest

from italian_payroll_engine.agreement.coverage.rules import (
    _pay_table_start,
    assert_series_coverage,
    required_series,
)
from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.compensation.models import CCNLParameters
from tests.unit.italian_payroll_engine.agreement.coverage.test_models import (
    _allowance,
    _declared,
    _late,
)
from tests.unit.italian_payroll_engine.builders import TEST_PROV, make_ccnl_dict

START = date(2020, 1, 1)


def _contract() -> CCNL:
    """Build a contract with every kind of required series.

    Returns:
        A validated contract whose series cover its pay tables.
    """
    data = make_ccnl_dict()
    series = _declared()
    data["levels"][2]["base_salary"]["periods"][0]["valid_from"] = "2020-06-01"
    data["levels"][2]["fixed_allowances"] = [_allowance(series)]
    inc = data["parameters"]["seniority_increments"]
    inc.update(
        apprentice_amount=series,
        apprentice_cohort={"in_service_on": "2020-01-01", "amount": series},
        amount_by_level_by_category={"operaio": {"4": series}},
    )
    data["parameters"]["hourly_pay"] = {
        "provenance": TEST_PROV,
        "every_worker": True,
        "percentages": [
            {
                "code": "P",
                "description": "P",
                "settlement": "cassa_edile",
                "rate": _declared_rate(),
                "net_rate": _declared_rate(),
                "provenance": TEST_PROV,
            }
        ],
    }
    return CCNL.model_validate(data)


def _declared_rate() -> dict[str, Any]:
    """Return a rate covering the pay table.

    Returns:
        A single rate period.
    """
    return {
        "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "0.1"}]
    }


def test_required_series_dates_and_membership() -> None:
    """Global rules start at the earliest table, level rules at their own."""
    ccnl = _contract()
    found = {
        path: start for path, start, _ in required_series(ccnl.levels, ccnl.parameters)
    }
    assert found == {
        "parameters.additional_months": START,
        "parameters.seniority_increments.apprentice_amount": START,
        "parameters.seniority_increments.apprentice_cohort.amount": START,
        "parameters.hourly_pay.percentages[P].rate": START,
        "parameters.hourly_pay.percentages[P].net_rate": START,
        "levels[4].fixed_allowances[EDR].monthly": date(2020, 6, 1),
        "parameters.seniority_increments.amount_by_level[4]": date(2020, 6, 1),
        "parameters.seniority_increments.amount_by_level_by_category[operaio][4]": date(
            2020, 6, 1
        ),
    }


def test_tier_series_uses_its_level_start() -> None:
    """A tier's amount is required from its level's pay-table start."""
    data = make_ccnl_dict()
    inc = data["parameters"]["seniority_increments"]
    inc.update(
        amount_by_level={},
        maximum_count=2,
        tiers=[
            {
                "cadence_months": 24,
                "maximum_count": 2,
                "amount_by_level": {"4": _declared()},
                "provenance": TEST_PROV,
            }
        ],
    )
    ccnl = CCNL.model_validate(data)
    found = {
        path: start for path, start, _ in required_series(ccnl.levels, ccnl.parameters)
    }
    assert found == {
        "parameters.additional_months": START,
        "parameters.seniority_increments.tiers[0].amount_by_level[4]": START,
    }


def test_start_ignores_initial_gap() -> None:
    """The pay table starts at its first value, not its first gap."""
    data = make_ccnl_dict()
    data["levels"][0]["base_salary"] = _declared()
    data["levels"][0]["base_salary"]["periods"][1]["provenance"] = TEST_PROV
    ccnl = CCNL.model_validate(data)
    assert _pay_table_start(ccnl.levels[0]) == date(2021, 1, 1)


def test_no_salary_values_has_no_required_series() -> None:
    """An all-gap pay table has no first value and requires no series."""
    data = make_ccnl_dict()
    for level in data["levels"]:
        level["base_salary"] = {
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "gap_kind": "unknown"}
            ]
        }
    ccnl = CCNL.model_validate(data)
    assert _pay_table_start(ccnl.levels[0]) is None
    assert list(required_series(ccnl.levels, ccnl.parameters)) == []


def test_no_hourly_rules() -> None:
    """A contract without hourly pay still requires its global series."""
    ccnl = CCNL.model_validate(make_ccnl_dict())
    assert next(required_series(ccnl.levels, ccnl.parameters))[1] == START
    assert len(list(required_series(ccnl.levels, ccnl.parameters))) == 2


def test_equal_start_is_covered() -> None:
    """A series starting exactly with its pay table is accepted."""
    ccnl = CCNL.model_validate(make_ccnl_dict())
    assert_series_coverage(ccnl.levels, ccnl.parameters)


def test_late_additional_months_is_rejected() -> None:
    """A global series cannot begin after the earliest pay table."""
    data = make_ccnl_dict()
    data["parameters"]["additional_months"] = _late("13")
    params = CCNLParameters.model_validate(data["parameters"])
    ccnl = CCNL.model_validate(make_ccnl_dict())
    with pytest.raises(ValueError, match="additional_months starts on 2021-01-01"):
        assert_series_coverage(ccnl.levels, params)
