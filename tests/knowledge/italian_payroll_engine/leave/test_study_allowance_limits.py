"""Study permits must specify one, and only one, hours limit."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.leave.study.models import StudyPermitAllowance
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


@pytest.mark.parametrize(
    "limits", [{}, {"hours": Decimal(40), "per_event_hours": Decimal(8)}]
)
def test_exactly_one_study_hours_limit(limits: dict[str, Decimal]) -> None:
    """Neither zero nor two limits define a valid allowance."""
    with pytest.raises(
        ValidationError, match="a study allowance needs exactly one hours limit"
    ):
        StudyPermitAllowance(
            years=1,
            part_time_proportional=False,
            provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
            hours=limits.get("hours"),
            per_event_hours=limits.get("per_event_hours"),
        )
