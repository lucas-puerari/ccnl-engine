"""A cadence change applies to the plain service of a flat ladder only."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.models import SeniorityIncrements

_RULES = load_ccnl(
    "turismo-confesercenti"
).parameters.seniority_increments_by_subsector["pubblici_esercizi"]
_AMOUNTS = _RULES.model_dump(mode="json")["amount_by_level"]


def _with(**fields: object) -> SeniorityIncrements:
    return SeniorityIncrements.model_validate({
        **_RULES.model_dump(mode="json"),
        **fields,
    })


def test_the_rule_validates_with_the_change() -> None:
    """The pubblici esercizi rule round-trips with its change."""
    assert _with().cadence_change == _RULES.cadence_change


@pytest.mark.parametrize(
    ("fields", "named"),
    [
        ({"first_cadence_months": 60}, "first_cadence_months"),
        ({"first_cadence_months_by_level": {"4": 60}}, "first_cadence_months_by_level"),
        (
            {"first_cadence_months_by_category": {"impiegato": 60}},
            "first_cadence_months_by_category",
        ),
        (
            {"counted_from_age": {"age": 18, "hired_from": "2010-01-01"}},
            "counted_from_age",
        ),
        (
            {"freezes": [{"valid_from": "2013-01-01", "valid_until": "2014-08-01"}]},
            "freezes",
        ),
        ({"apprenticeship_credit_share": "0"}, "apprenticeship_credit_share"),
        (
            {
                "amount_by_level": {},
                "tiers": [
                    {
                        "cadence_months": 48,
                        "maximum_count": 6,
                        "amount_by_level": _AMOUNTS,
                    }
                ],
            },
            "tiers",
        ),
    ],
)
def test_a_field_that_moves_the_months_is_refused(
    fields: dict[str, object], named: str
) -> None:
    """Each field that moves the first increment or the months is named."""
    with pytest.raises(
        ValidationError, match=rf"cadence_change is not supported with {named} \[type"
    ):
        _with(**fields)


def test_the_refusal_names_every_field() -> None:
    """Two fields are named in the order of the rule."""
    with pytest.raises(
        ValidationError,
        match="not supported with first_cadence_months, freezes",
    ):
        _with(
            first_cadence_months=60,
            freezes=[{"valid_from": date(2013, 1, 1), "valid_until": date(2014, 8, 1)}],
        )


def test_the_fields_are_free_without_a_change() -> None:
    """Without a change the same fields validate."""
    rule = _with(cadence_change=None, apprenticeship_credit_share=Decimal("0.5"))
    assert rule.apprenticeship_credit_share == Decimal("0.5")


@pytest.mark.parametrize("months", [0, -36])
def test_the_previous_cadence_is_positive(months: int) -> None:
    """A cadence of no months is refused."""
    change = _RULES.model_dump(mode="json")["cadence_change"]
    with pytest.raises(ValidationError, match="greater than 0"):
        _with(cadence_change={**change, "previous_cadence_months": months})
