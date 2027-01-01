"""Each invariant of the seniority rules rejects its own case.

The checks of :mod:`italian_payroll_engine.seniority.validators` run when the rules
load: every one names the field at fault.
"""

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.seniority.models import SeniorityIncrements

_SERIES = {
    "periods": [{"valid_from": date(2026, 1, 1), "valid_until": None, "value": "10"}]
}


def _flat(**fields: object) -> dict[str, object]:
    return {
        "cadence_months": 24,
        "maximum_count": 4,
        "amount_by_level": {"1": _SERIES},
        **fields,
    }


def _tiered(**fields: object) -> dict[str, object]:
    return {
        "cadence_months": 24,
        "maximum_count": 2,
        "amount_by_level": {},
        "tiers": [
            {
                "cadence_months": 24,
                "maximum_count": 1,
                "amount_by_level": {"1": _SERIES},
            },
            {
                "cadence_months": 48,
                "maximum_count": 1,
                "amount_by_level": {"1": _SERIES},
            },
        ],
        **fields,
    }


@pytest.mark.parametrize(
    ("data", "message"),
    [
        (_tiered(amount_by_level={"1": _SERIES}), "mutually exclusive"),
        (_tiered(maximum_count=3), r"maximum_count \(3\) must equal the sum .* \(2\)"),
        (
            _tiered(first_cadence_months=24),
            "not allowed in tiered mode: first_cadence_months \\[",
        ),
        (
            _tiered(first_cadence_months_by_level={"1": 24}),
            r"not allowed in tiered mode: first_cadence_months_by_level \[",
        ),
        (
            _tiered(first_cadence_months_by_category={"operaio": 24}),
            r"not allowed in tiered mode: first_cadence_months_by_category \[",
        ),
        (
            _tiered(maximum_count_by_category={"operaio": 1}),
            r"not allowed in tiered mode: maximum_count_by_category \[",
        ),
        (
            _tiered(maximum_count_by_level={"1": 1}),
            "not allowed in tiered mode: maximum_count_by_level \\[",
        ),
        (
            _tiered(amount_by_level_by_role={"r": {"1": _SERIES}}),
            "not allowed in tiered mode: amount_by_level_by_role \\[",
        ),
        (_flat(maximum_count=1, amount_by_level={}), "neither amount_by_level"),
        (_flat(first_cadence_months=12), r"first_cadence_months \(12\) must be >= "),
        (
            _flat(first_cadence_months_by_level={"1": 12}),
            r"first_cadence_months_by_level\['1'\] \(12\)",
        ),
        (
            _flat(first_cadence_months_by_category={"operaio": 12}),
            r"first_cadence_months_by_category\['operaio'\] \(12\)",
        ),
        (
            _flat(maximum_count_by_level={"1": -1}),
            r"maximum_count_by_level\['1'\] must be >= 0, got -1",
        ),
        (
            _flat(maximum_count_by_category={"operaio": -1}),
            r"maximum_count_by_category\['operaio'\] must be >= 0, got -1",
        ),
    ],
)
def test_each_invariant_names_its_field(data: dict[str, object], message: str) -> None:
    """The message names the field and the values at fault."""
    with pytest.raises(ValidationError, match=message):
        SeniorityIncrements.model_validate(data)


def test_valid_rules_load() -> None:
    """A flat ladder at the bounds and a matching tiered one are accepted."""
    flat = SeniorityIncrements.model_validate(
        _flat(
            first_cadence_months=24,
            first_cadence_months_by_level={"1": 24},
            first_cadence_months_by_category={"operaio": 24},
            maximum_count_by_level={"1": 0},
            maximum_count_by_category={"operaio": 0},
        )
    )
    assert flat.maximum_count_by_level["1"] == 0
    assert SeniorityIncrements.model_validate(_tiered()).maximum_count == 2
    assert SeniorityIncrements.model_validate(
        _flat(maximum_count=0, amount_by_level={})
    )


def test_a_track_term_is_at_least_one_month() -> None:
    """term_months of 0 is rejected."""
    with pytest.raises(ValidationError, match="term_months"):
        ApprenticeshipUnderClassification.model_validate({
            "name": "t",
            "destination_levels": ["2"],
            "periods": [{"months_from": 0, "months_until": None, "levels_below": 1}],
            "term_months": 0,
        })
