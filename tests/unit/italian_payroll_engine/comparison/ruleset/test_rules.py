"""Dated rules the diff tool walks for the employer funds of a CCNL."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.comparison.ruleset.rules import (
    DatedRule,
    _seniority_rules,
    dated_rules,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.seniority.cohort.apprentice.models import ApprenticeCohort
from italian_payroll_engine.seniority.models import SeniorityIncrements, SeniorityTier
from tests.unit.italian_payroll_engine.builders import TEST_PROV, make_ccnl_dict


def test_fund_rate_and_employee_minimum_are_walked() -> None:
    """ALIFOND yields its employer rate and its employee minimum."""
    rules = {
        rule.path: rule
        for rule in dated_rules(load_ccnl("tabacco-apti"))
        if "employer_funds" in rule.path
    }
    assert set(rules) == {
        "parameters.employer_funds[ALIFOND].rate",
        "parameters.employer_funds[ALIFOND].employee_min_rate",
    }
    minimum = rules["parameters.employer_funds[ALIFOND].employee_min_rate"]
    assert minimum.unit == "%"
    assert minimum.series.value_at(date(2026, 1, 1)) == Decimal("0.0100")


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


def _values(value: str) -> dict[str, Any]:
    return _series(value).model_dump(mode="json")


def _ccnl(work_rules: dict[str, Any] | None) -> CCNL:
    """Return the test CCNL with an allowance and two employer funds.

    Returns:
        Three levels, the third with the allowance ``EDR``; the fund ``AAA``
        with a minimum worker rate, ``BBB`` without.
    """
    data = make_ccnl_dict()
    data["levels"][2]["fixed_allowances"] = [
        {
            "code": "EDR",
            "description": "EDR",
            "monthly": _values("10.33"),
            "provenance": TEST_PROV,
        }
    ]
    data["parameters"]["employer_funds"] = [
        {
            "code": "AAA",
            "description": "Fund with a minimum",
            "rate": _values("0.015"),
            "employee_min_rate": _values("0.005"),
        },
        {"code": "BBB", "description": "Fund", "rate": _values("0.002")},
    ]
    if work_rules is not None:
        data["work_rules"] = work_rules
    return CCNL.model_validate(data)


def _expected(ccnl: CCNL) -> list[DatedRule]:
    """List the rules of :func:`_ccnl` up to the overtime bands.

    Returns:
        Levels with their allowances, the two parameters, the seniority
        amount of level 4, the two funds.
    """
    two, three, four = ccnl.levels
    params = ccnl.parameters
    first, second = params.employer_funds
    assert first.employee_min_rate is not None
    salaries = [
        DatedRule(
            f"levels[{level.code}].base_salary",
            f"Level {level.code} - base salary",
            "EUR/month",
            level.base_salary,
        )
        for level in (two, three, four)
    ]
    return [
        *salaries,
        DatedRule(
            "levels[4].fixed_allowances[EDR].monthly",
            "Allowance EDR - monthly (Level 4)",
            "EUR/month",
            four.fixed_allowances[0].monthly,
        ),
        DatedRule(
            "parameters.hourly_divisor",
            "Parameter - hourly divisor",
            "hours",
            params.hourly_divisor,
        ),
        DatedRule(
            "parameters.additional_months",
            "Parameter - additional months",
            "months",
            params.additional_months,
        ),
        DatedRule(
            "parameters.seniority_increments.amount_by_level[4]",
            "Seniority increment - Level 4",
            "EUR/month",
            params.seniority_increments.amount_by_level["4"],
        ),
        DatedRule(
            "parameters.employer_funds[AAA].rate",
            "Employer fund AAA - rate",
            "%",
            first.rate,
        ),
        DatedRule(
            "parameters.employer_funds[AAA].employee_min_rate",
            "Employer fund AAA - employee minimum rate",
            "%",
            first.employee_min_rate,
        ),
        DatedRule(
            "parameters.employer_funds[BBB].rate",
            "Employer fund BBB - rate",
            "%",
            second.rate,
        ),
    ]


def test_every_rule_is_walked_in_order_with_the_overtime_bands_last() -> None:
    """The path, label and unit of each series, in the documented order."""
    ccnl = _ccnl({
        "time_supplements": {
            "overtime_bands": [
                {
                    "code": "OT",
                    "description": "Overtime",
                    "kind": "percentage",
                    "rate": _values("0.15"),
                    "applies_to_kinds": ["weekday"],
                }
            ]
        }
    })
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    band = ccnl.work_rules.time_supplements.overtime_bands[0]

    assert list(dated_rules(ccnl)) == [
        *_expected(ccnl),
        DatedRule(
            "work_rules.time_supplements.overtime_bands[OT].rate",
            "Overtime/supplement band OT - rate",
            "%",
            band.rate,
        ),
    ]


def test_a_ccnl_without_work_rules_has_no_band() -> None:
    """The walk ends with the employer funds."""
    ccnl = _ccnl(None)

    assert list(dated_rules(ccnl)) == _expected(ccnl)


def test_work_rules_without_time_supplements_have_no_band() -> None:
    """Work rules of another kind add no rule."""
    ccnl = _ccnl({})

    assert ccnl.work_rules is not None
    assert list(dated_rules(ccnl)) == _expected(ccnl)


def test_a_tier_amount_is_numbered_from_one_in_the_label() -> None:
    """The second tier: index 1 in the path, tier 2 for the reader."""
    first, second = _series("10"), _series("12")
    increments = SeniorityIncrements(
        cadence_months=24,
        maximum_count=4,
        amount_by_level={},
        tiers=tuple(
            SeniorityTier(
                cadence_months=24,
                maximum_count=2,
                amount_by_level={"4": amount},
                provenance=RuleProvenance.model_validate(TEST_PROV),
            )
            for amount in (first, second)
        ),
    )

    assert list(_seniority_rules(increments))[1] == DatedRule(
        "parameters.seniority_increments.tiers[1].amount_by_level[4]",
        "Seniority increment - tier 2, Level 4",
        "EUR/month",
        second,
    )


def test_a_category_amount_names_the_category_and_the_level() -> None:
    """An amount of the operai only."""
    amount = _series("8")
    increments = SeniorityIncrements(
        cadence_months=24,
        maximum_count=3,
        amount_by_level={},
        amount_by_level_by_category={WorkerCategory.OPERAIO: {"4": amount}},
    )

    assert list(_seniority_rules(increments)) == [
        DatedRule(
            "parameters.seniority_increments.amount_by_level_by_category[operaio][4]",
            "Seniority increment - operaio, Level 4",
            "EUR/month",
            amount,
        )
    ]
