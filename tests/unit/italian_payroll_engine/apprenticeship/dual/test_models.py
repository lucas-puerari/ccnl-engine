"""Dual apprenticeship model boundaries."""

from decimal import Decimal

from italian_payroll_engine.apprenticeship.dual.models import DualPeriod, DualTrack
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


def test_equal_entry_floor_returns_the_original_period() -> None:
    """The period is copied only when the prior rate is higher."""
    source = RuleProvenance(status=ProvenanceStatus.MISSING)
    period = DualPeriod(work_rate=Decimal("0.70"))
    track = DualTrack(
        name="track",
        programme=ApprenticeshipProgramme.THIRD_LEVEL,
        destination_levels=("1",),
        periods=(period,),
        company_training_rate=Decimal("0.10"),
        company_training_on="reference",
        provenance=source,
        entry_floor=source,
    )
    assert track.floored(period, Decimal("0.70")) is period
