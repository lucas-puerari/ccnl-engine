"""Validation of the stated promotion history."""

from datetime import date
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion


@pytest.mark.parametrize(
    ("overrides", "field", "remediation"),
    [
        ({"effective_on": "2026-01-01"}, "SeniorityPromotion.effective_on", None),
        ({"from_level": " "}, "SeniorityPromotion.from_level", None),
        ({"earlier": "not a promotion"}, "SeniorityPromotion.earlier", None),
        (
            {"earlier": SeniorityPromotion(date(2026, 1, 1), "5")},
            "SeniorityPromotion.earlier",
            "State the promotions from the last to the first.",
        ),
    ],
)
def test_invalid_promotion_fields_are_rejected(
    overrides: dict[str, Any], field: str, remediation: str | None
) -> None:
    """Invalid fields identify the field and the employment-facts feature."""
    values: dict[str, Any] = {"effective_on": date(2026, 1, 1), "from_level": "4"}
    values.update(overrides)
    with pytest.raises(InvalidInputError) as refused:
        SeniorityPromotion(**values)

    assert refused.value.field == field
    assert refused.value.feature == "employment_facts"
    if remediation is not None:
        assert refused.value.remediation == remediation
