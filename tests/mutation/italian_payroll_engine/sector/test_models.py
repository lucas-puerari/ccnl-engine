"""The checks on the rules of a fiscal year."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.sector.models import YearRules

_STANDARD = load_year_rules(2026, TaxSector.INDUSTRIA, 50)
_DOMESTIC = load_year_rules(2026, TaxSector.LAVORO_DOMESTICO, 1)


def _rules(**changes: object) -> YearRules:
    fields = {name: getattr(_STANDARD, name) for name in YearRules.model_fields}
    return YearRules.model_validate(fields | changes)


def _brackets(*limits: int | None) -> tuple[object, ...]:
    bracket = _STANDARD.irpef_brackets[0]
    return tuple(
        replace(bracket, up_to=None if up is None else Decimal(up)) for up in limits
    )


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (
            {"apprentice": None},
            (
                "'inps' and 'apprentice' must both be present (standard model) or "
                "both absent; found one without the other"
            ),
        ),
        (
            {"inps": None, "apprentice": None},
            (
                "YearRules must contain either 'inps' + 'apprentice' (standard "
                "model) or 'domestic_contributions' (domestic model)"
            ),
        ),
        (
            {"domestic_contributions": _DOMESTIC.domestic_contributions},
            (
                "YearRules must not mix standard model ('inps'+'apprentice') with "
                "'domestic_contributions': mutually exclusive"
            ),
        ),
        ({"irpef_brackets": ()}, "irpef_brackets must not be empty"),
        (
            {"irpef_brackets": _brackets(100, None, None)},
            (
                "only the last irpef_bracket may have up_to=None (bracket 1 is "
                "not the last)"
            ),
        ),
        (
            {"irpef_brackets": _brackets(100, 50, None)},
            (
                "irpef_brackets must have strictly ascending up_to: bracket 0 "
                "up_to=100 >= bracket 1 up_to=50"
            ),
        ),
        (
            {"irpef_brackets": _brackets(100, 200, 300)},
            "last irpef_bracket must be unbounded (up_to=None), got up_to=300",
        ),
    ],
)
def test_inconsistent_year_rules_are_refused_with_the_reason(
    changes: dict[str, object], message: str
) -> None:
    """The one error of the model says what does not fit."""
    with pytest.raises(ValidationError) as refused:
        _rules(**changes)

    assert [e["msg"] for e in refused.value.errors()] == [f"Value error, {message}"]
