"""Validation of contribution exemption inputs."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    MothersExemption,
)
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    ("mother", "kwargs", "field", "message"),
    [
        (False, {"measure": "other"}, "ContributionExemption.measure", "measure"),
        (False, {"start": "2026-01-01"}, "ContributionExemption.start", "start"),
        (
            False,
            {"share": Decimal("0.5")},
            "ContributionExemption.share",
            "ContributionExemption.share must be 0.7 or 1; got Decimal('0.5')",
        ),
        (
            False,
            {"measure": "women", "share": Decimal("0.7")},
            "ContributionExemption.share",
            "ContributionExemption.share must be 1; got Decimal('0.7')",
        ),
        (False, {"share": 1}, "ContributionExemption.share", "share"),
        (
            False,
            {"measure": "zes", "territorial": True},
            "ContributionExemption.territorial",
            "ContributionExemption.territorial must be False; got True",
        ),
        (
            False,
            {"made_permanent": True},
            "ContributionExemption.made_permanent",
            "ContributionExemption.made_permanent must be False; got True",
        ),
        (
            False,
            {"territorial": "yes"},
            "ContributionExemption.territorial",
            "territorial",
        ),
        (
            True,
            {"youngest_child_born_on": "2020-01-01"},
            "MothersExemption.youngest_child_born_on",
            "youngest_child_born_on",
        ),
    ],
)
def test_invalid_exemption(
    mother: bool, kwargs: dict[str, object], field: str, message: str
) -> None:
    """Rejected inputs identify both the field and the responsible feature."""
    constructor = MothersExemption if mother else ContributionExemption
    fields: dict[str, object] = (
        kwargs if mother else {"measure": "young", "start": date(2026, 1, 1), **kwargs}
    )
    with pytest.raises(InvalidInputError) as exc:
        constructor(**fields)  # type: ignore[arg-type]
    assert message in str(exc.value)
    assert exc.value.field == field
    assert exc.value.feature == "contribution_exemption"
