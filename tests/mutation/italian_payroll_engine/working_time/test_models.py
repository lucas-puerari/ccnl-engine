"""Overtime band collision detection in TimeSupplements."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    TimeSupplements,
    WorkKind,
)
from italian_payroll_engine.working_time.supplement.models import (
    SupplementBand,
    SupplementWork,
)
from tests.unit.italian_payroll_engine.builders import _series


def _time_series(value: str) -> TimeSeries:
    """Build a single-period TimeSeries for the given value.

    Returns:
        A :class:`TimeSeries` valid from 2020-01-01 with no end date.
    """
    return TimeSeries.model_validate(_series(value))


class TestMiscCoverageGaps:
    """Overtime band validation in the working time model."""

    def test_overtime_band_collision_raises(self) -> None:
        """Two unconditional bands for the same WorkKind raise ValueError."""
        band_a = OvertimeBand(
            code="A",
            description="Band A",
            kind=TimeSupplementKind.PERCENTAGE,
            rate=_time_series("0.25"),
            applies_to_kinds=(WorkKind.WEEKDAY,),
        )
        band_b = OvertimeBand(
            code="B",
            description="Band B",
            kind=TimeSupplementKind.PERCENTAGE,
            rate=_time_series("0.30"),
            applies_to_kinds=(WorkKind.WEEKDAY,),
        )
        with pytest.raises(ValueError, match="Ambiguous OvertimeBand collisions"):
            TimeSupplements(
                overtime_bands=(band_a, band_b),
            )

    def test_supplement_band_collision_raises(self) -> None:
        """Two bands of one work and role for the same levels raise ValueError."""
        provenance = RuleProvenance(status=ProvenanceStatus.MISSING)
        bands = tuple(
            SupplementBand(
                code=code,
                description=code,
                work=SupplementWork.NIGHT,
                rate=_time_series("0.15"),
                hours_paid_apart=False,
                provenance=provenance,
            )
            for code in ("A", "B")
        )
        with pytest.raises(ValueError, match="Ambiguous SupplementBand collisions"):
            TimeSupplements(supplement_bands=bands)


def _band(
    code: str, kinds: tuple[WorkKind, ...], subsectors: tuple[str, ...] = ()
) -> OvertimeBand:
    return OvertimeBand(
        code=code,
        description=code,
        kind=TimeSupplementKind.PERCENTAGE,
        rate=_time_series("0.40"),
        applies_to_kinds=kinds,
        subsectors=subsectors,
    )


class TestSubsectorOverride:
    """A band of some sub-sectors takes the place of the general one."""

    def test_a_subsector_band_of_the_same_terms_does_not_collide(self) -> None:
        """Turismo Confesercenti art. 394: the agenzie festivo band."""
        general = _band("G", (WorkKind.HOLIDAY,))
        own = _band("A", (WorkKind.HOLIDAY,), ("agenzie",))
        assert TimeSupplements(overtime_bands=(general, own)).overtime_bands == (
            general,
            own,
        )

    def test_a_subsector_band_of_other_kinds_still_collides(self) -> None:
        """A band covering only part of the general one's kinds is ambiguous."""
        general = _band("G", (WorkKind.HOLIDAY, WorkKind.SUNDAY))
        own = _band("A", (WorkKind.HOLIDAY,), ("agenzie",))
        with pytest.raises(ValueError, match="Ambiguous OvertimeBand collisions"):
            TimeSupplements(overtime_bands=(general, own))

    def test_a_subsector_supplement_band_does_not_collide(self) -> None:
        """Art. 395: the agenzie ordinary festivo beside the general one."""
        provenance = RuleProvenance(status=ProvenanceStatus.MISSING)
        bands = tuple(
            SupplementBand(
                code=code,
                description=code,
                work=SupplementWork.HOLIDAY,
                rate=_time_series(rate),
                hours_paid_apart=True,
                subsectors=subsectors,
                provenance=provenance,
            )
            for code, rate, subsectors in (("G", "0.20", ()), ("A", "0.40", ("x",)))
        )
        assert len(TimeSupplements(supplement_bands=bands).supplement_bands) == 2


def test_a_band_after_a_night_shift_does_not_collide() -> None:
    """Terme rows 6 and 9 share the kind: the night shift tells them apart."""
    general = _band("G", (WorkKind.NIGHT,))
    added = general.model_copy(update={"code": "N", "after_night_shift": Decimal(8)})

    bands = TimeSupplements(overtime_bands=(added, general)).overtime_bands

    assert bands == (added, general)


def test_the_hours_of_that_night_shift_are_positive() -> None:
    """A night shift of no hours is no condition."""
    data = _band("N", (WorkKind.NIGHT,)).model_dump() | {"after_night_shift": 0}

    with pytest.raises(ValueError, match="greater than 0"):
        OvertimeBand.model_validate(data)
