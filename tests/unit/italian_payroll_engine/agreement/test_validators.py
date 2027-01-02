"""Diagnostics for agreement cross-field validation."""

from typing import Any

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.models import CCNL
from italian_payroll_engine.employment.category.models import WorkerCategory
from tests.unit.italian_payroll_engine.builders import TEST_PROV, make_ccnl_dict


def _error(data: dict[str, Any]) -> str:
    with pytest.raises(ValidationError) as exc:
        CCNL.model_validate(data)
    return str(exc.value.errors()[0]["ctx"]["error"])


@pytest.mark.parametrize("gap", [False, True], ids=["adjacent", "across-gap"])
def test_salary_ordering_diagnostic(gap: bool) -> None:
    """The ordering check compares levels with known salaries even across a gap."""
    data = make_ccnl_dict()
    data["levels"][0]["base_salary"]["periods"][0]["value"] = "1200.00"
    if gap:
        data["levels"][1]["base_salary"]["periods"] = [
            {"valid_from": "2020-01-01", "valid_until": None, "gap_kind": "missing"}
        ]
    else:
        data["levels"][1]["base_salary"]["periods"][0]["value"] = "1000.00"
    level = 4 if gap else 3
    assert _error(data) == (
        "salary ordering violated on 2020-01-01: "
        f"level '{level}' (order={level}) earns 1000.00 < level '2' earns 1200.00"
    )


def test_level_provenance_diagnostic() -> None:
    """The error identifies the level missing provenance."""
    data = make_ccnl_dict()
    del data["levels"][2]["provenance"]
    assert _error(data) == "level '4': provenance is required"


@pytest.mark.parametrize("gap", [False, True], ids=["initial", "after-gap"])
def test_salary_period_provenance_diagnostic(gap: bool) -> None:
    """A gap needs no source but does not exempt the following salary period."""
    data = make_ccnl_dict()
    periods = data["levels"][2]["base_salary"]["periods"]
    del periods[0]["provenance"]
    if gap:
        periods[0]["valid_from"] = "2021-01-01"
        periods.insert(
            0,
            {
                "valid_from": "2020-01-01",
                "valid_until": "2021-01-01",
                "gap_kind": "missing",
            },
        )
    assert _error(data) == (
        f"level '4': base_salary.periods[{int(gap)}].provenance is required"
    )


def test_allowance_provenance_diagnostic() -> None:
    """The error identifies the allowance missing provenance."""
    data = make_ccnl_dict()
    data["levels"][2]["fixed_allowances"] = [
        {
            "code": "x",
            "description": "x",
            "months_per_year": 12,
            "monthly": {
                "periods": [
                    {"valid_from": "2020-01-01", "valid_until": None, "value": "1"}
                ]
            },
        }
    ]
    assert _error(data) == "level '4': allowance 'x'.provenance is required"


@pytest.mark.parametrize("cohort", [False, True], ids=["general", "in-service"])
def test_flat_level_reference_diagnostic(cohort: bool) -> None:
    """Both general and cohort seniority caps must refer to existing levels."""
    data = make_ccnl_dict()
    seniority = data["parameters"]["seniority_increments"]
    if cohort:
        seniority["in_service_cohort"] = {
            "in_service_on": "2020-01-01",
            "maximum_count": 2,
            "maximum_count_by_level": {"9": 1},
        }
        assert _error(data).endswith(
            "references level code '9' which does not exist in levels"
        )
    else:
        seniority["maximum_count_by_level"] = {"9": 1}
        assert _error(data) == (
            "seniority_increments.maximum_count_by_level references level "
            "code '9' which does not exist in levels"
        )


def test_passage_to_higher_level_is_valid() -> None:
    """A passage may point to a level higher in the salary ladder."""
    data = make_ccnl_dict()
    data["levels"][0]["passages"] = [
        {"to": "3", "after_months": 18, "provenance": TEST_PROV}
    ]
    agreement = CCNL.model_validate(data)
    assert agreement.level_by_code("2").passages[0].to == "3"


def test_category_level_reference_diagnostic() -> None:
    """The error identifies the category and unknown seniority level."""
    data = make_ccnl_dict()
    data["parameters"]["seniority_increments"]["amount_by_level_by_category"] = {
        "operaio": {
            "9": {
                "periods": [
                    {"valid_from": "2020-01-01", "valid_until": None, "value": "1"}
                ]
            }
        }
    }
    assert _error(data) == (
        f"seniority_increments.amount_by_level_by_category[{WorkerCategory.OPERAIO!r}] "
        "references level code '9' which does not exist in levels"
    )


def test_tier_level_reference_diagnostic() -> None:
    """The error identifies the tier and unknown seniority level."""
    data = make_ccnl_dict()
    data["parameters"]["seniority_increments"] = {
        "cadence_months": 24,
        "maximum_count": 1,
        "amount_by_level": {},
        "provenance": TEST_PROV,
        "tiers": [
            {
                "cadence_months": 24,
                "maximum_count": 1,
                "amount_by_level": {
                    "9": {
                        "periods": [
                            {
                                "valid_from": "2020-01-01",
                                "valid_until": None,
                                "value": "1",
                            }
                        ]
                    }
                },
            }
        ],
    }
    assert _error(data) == (
        "seniority_increments.tiers[0].amount_by_level references level "
        "code '9' which does not exist in levels"
    )


def test_duplicate_level_codes_diagnostic() -> None:
    """The uniqueness error identifies the repeated codes."""
    data = make_ccnl_dict()
    data["levels"] = list(reversed(data["levels"]))
    data["levels"][1]["code"] = "4"
    assert _error(data) == "level code values must be unique, got: ['4', '4', '2']"
