"""Tests for the seniority portion of the dated-rule walker."""

from datetime import date

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.comparison.ruleset.rules import DatedRule, _seniority_rules
from italian_payroll_engine.seniority.cohort.apprentice.models import ApprenticeCohort
from italian_payroll_engine.seniority.models import SeniorityIncrements
from tests.unit.italian_payroll_engine.builders import TEST_PROV


def _series(value: str) -> TimeSeries:
    return TimeSeries.model_validate({
        "periods": [
            {
                "valid_from": "2020-01-01",
                "valid_until": None,
                "value": value,
                "provenance": TEST_PROV,
            }
        ]
    })


def test_level_amount_rule_preserves_series_and_metadata() -> None:
    """The level amount has its own series and monthly currency unit."""
    series = _series("10")
    increments = SeniorityIncrements(
        cadence_months=24, maximum_count=3, amount_by_level={"4": series}
    )
    assert list(_seniority_rules(increments)) == [
        DatedRule(
            "parameters.seniority_increments.amount_by_level[4]",
            "Seniority increment - Level 4",
            "EUR/month",
            series,
        )
    ]


def test_role_amount_rule_preserves_series_and_metadata() -> None:
    """A role override is reported with its role, level and monthly unit."""
    base = _series("10")
    role = _series("12")
    increments = SeniorityIncrements(
        cadence_months=24,
        maximum_count=3,
        amount_by_level={"4": base},
        amount_by_level_by_role={"driver": {"4": role}},
    )
    rules = list(_seniority_rules(increments))
    assert rules[1] == DatedRule(
        "parameters.seniority_increments.amount_by_level_by_role[driver][4]",
        "Seniority increment - Role driver, Level 4",
        "EUR/month",
        role,
    )


def test_apprentice_amount_rule_is_present_when_defined() -> None:
    """A defined apprentice increment is reported in euros per month."""
    amount = _series("5")
    increments = SeniorityIncrements(
        cadence_months=24,
        maximum_count=3,
        amount_by_level={"4": _series("10")},
        apprentice_amount=amount,
    )
    assert list(_seniority_rules(increments))[1:] == [
        DatedRule(
            "parameters.seniority_increments.apprentice_amount",
            "Seniority increment - apprentice amount",
            "EUR/month",
            amount,
        )
    ]


def test_apprentice_amount_rule_is_absent_when_undefined() -> None:
    """No apprentice rule is emitted when its amount is absent."""
    increments = SeniorityIncrements(
        cadence_months=24, maximum_count=3, amount_by_level={"4": _series("10")}
    )
    assert len(list(_seniority_rules(increments))) == 1


def test_apprentice_cohort_rule_uses_monthly_currency_unit() -> None:
    """The earlier apprentice cohort has a separate monthly amount rule."""
    amount = _series("6")
    increments = SeniorityIncrements(
        cadence_months=24,
        maximum_count=3,
        amount_by_level={"4": _series("10")},
        apprentice_cohort=ApprenticeCohort(
            in_service_on=date(2024, 7, 16), amount=amount
        ),
    )
    assert list(_seniority_rules(increments))[1:] == [
        DatedRule(
            "parameters.seniority_increments.apprentice_cohort.amount",
            "Seniority increment - apprentice cohort amount",
            "EUR/month",
            amount,
        )
    ]
