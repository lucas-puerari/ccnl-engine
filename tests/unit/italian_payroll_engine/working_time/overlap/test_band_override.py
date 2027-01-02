"""Band overlap and the sub-sector band that replaces the general one."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from italian_payroll_engine.working_time.overlap import rules as overlap
from italian_payroll_engine.working_time.overtime.day.rules import DailyCount
from italian_payroll_engine.working_time.supplement.models import (
    SupplementBand,
    SupplementWork,
)
from tests.unit.italian_payroll_engine.builders import _series

OPERAIO = WorkerCategory.OPERAIO
IMPIEGATO = WorkerCategory.IMPIEGATO


@dataclass(frozen=True)
class _Band:
    code: str
    levels: tuple[str, ...] = ()
    subsectors: tuple[str, ...] = ()
    categories: tuple[WorkerCategory, ...] = ()
    rate: str = "0.60"


def _rate(band: _Band) -> str:
    return band.rate


def _code(band: _Band) -> str:
    return band.code


def _overlap(*bands: _Band) -> bool:
    return overlap.bands_overlap(bands, _code)


class TestBandsOverlap:
    """Two bands overlap when they share a level, a sub-sector and a category."""

    def test_bands_naming_nothing_overlap(self) -> None:
        """Bands naming nothing overlap."""
        assert _overlap(_Band("A"), _Band("B")) is True

    def test_shared_values_overlap(self) -> None:
        """Shared values overlap."""
        first = _Band("A", ("1", "2"), ("hotel",), (OPERAIO,))
        second = _Band("B", ("2", "3"), ("hotel", "camping"), (OPERAIO, IMPIEGATO))
        assert _overlap(first, second) is True

    def test_one_band_naming_none_shares_every_value(self) -> None:
        """One band naming none shares every value."""
        first = _Band("A", ("1",), ("hotel",), (OPERAIO,))
        assert _overlap(first, _Band("B")) is True
        assert _overlap(_Band("B"), first) is True

    def test_disjoint_levels_do_not_overlap(self) -> None:
        """Disjoint levels do not overlap."""
        assert _overlap(_Band("A", levels=("1",)), _Band("B", levels=("2",))) is False

    def test_disjoint_subsectors_do_not_overlap(self) -> None:
        """Disjoint subsectors do not overlap."""
        first = _Band("A", subsectors=("hotel",))
        second = _Band("B", subsectors=("camping",))
        assert _overlap(first, second) is False

    def test_disjoint_categories_do_not_overlap(self) -> None:
        """Disjoint categories do not overlap."""
        first = _Band("A", categories=(OPERAIO,))
        second = _Band("B", categories=(IMPIEGATO,))
        assert _overlap(first, second) is False

    def test_a_band_is_not_compared_with_itself(self) -> None:
        """A band is not compared with itself."""
        assert _overlap(_Band("A", levels=("1",))) is False

    def test_every_pair_is_compared(self) -> None:
        """Every pair is compared."""
        first = _Band("A", levels=("1",))
        second = _Band("B", levels=("2",))
        third = _Band("C", levels=("1",))
        assert _overlap(first, second, third) is True
        assert _overlap(second, first, third) is True

    def test_sub_sector_band_on_the_same_terms_replaces_the_general(self) -> None:
        """Sub-sector band on the same terms replaces the general."""
        general = _Band("A", rate="0.60")
        agencies = _Band("A", subsectors=("agenzie",), rate="0.50")
        assert overlap.bands_overlap((general, agencies), _code) is False
        assert overlap.bands_overlap((agencies, general), _code) is False

    def test_sub_sector_band_on_other_terms_overlaps(self) -> None:
        """Sub-sector band on other terms overlaps."""
        general = _Band("A")
        agencies = _Band("B", subsectors=("agenzie",))
        assert overlap.bands_overlap((general, agencies), _code) is True
        assert overlap.bands_overlap((agencies, general), _code) is True


class TestOverrides:
    """A band naming sub-sectors replaces the general band on the same terms."""

    def test_sub_sector_band_replaces_the_general(self) -> None:
        """Sub-sector band replaces the general."""
        general = _Band("A", ("1",), (), (OPERAIO,))
        agencies = _Band("A", ("1", "2"), ("agenzie",), (OPERAIO,))
        assert overlap.overrides(agencies, general, _code) is True
        assert overlap.overrides(general, agencies, _code) is False

    def test_band_naming_no_sub_sector_replaces_nothing(self) -> None:
        """Band naming no sub-sector replaces nothing."""
        assert overlap.overrides(_Band("A"), _Band("A"), _code) is False

    def test_band_naming_sub_sectors_is_not_replaced(self) -> None:
        """Band naming sub-sectors is not replaced."""
        agencies = _Band("A", subsectors=("agenzie",))
        hotels = _Band("A", subsectors=("hotel",))
        assert overlap.overrides(agencies, hotels, _code) is False

    def test_disjoint_levels_are_not_replaced(self) -> None:
        """Disjoint levels are not replaced."""
        agencies = _Band("A", levels=("1",), subsectors=("agenzie",))
        assert overlap.overrides(agencies, _Band("A", levels=("2",)), _code) is False

    def test_disjoint_categories_are_not_replaced(self) -> None:
        """Disjoint categories are not replaced."""
        agencies = _Band("A", subsectors=("agenzie",), categories=(OPERAIO,))
        general = _Band("A", categories=(IMPIEGATO,))
        assert overlap.overrides(agencies, general, _code) is False

    def test_other_terms_are_not_replaced(self) -> None:
        """Other terms are not replaced."""
        agencies = _Band("A", subsectors=("agenzie",), rate="0.50")
        assert overlap.overrides(agencies, _Band("A"), _rate) is False
        assert overlap.overrides(agencies, _Band("B"), _code) is False


class TestRemaining:
    """A run keeps the sub-sector band and drops the general one it replaces."""

    def test_general_band_replaced_is_dropped(self) -> None:
        """General band replaced is dropped."""
        general = _Band("A")
        agencies = _Band("A", subsectors=("agenzie",), rate="0.50")
        other = _Band("B")
        result = overlap.remaining((general, agencies, other), _code)
        assert result == (agencies, other)

    def test_bands_without_replacement_are_kept_in_order(self) -> None:
        """Bands without replacement are kept in order."""
        bands = (_Band("B"), _Band("A"), _Band("C", subsectors=("agenzie",)))
        assert overlap.remaining(bands, _code) == bands

    def test_no_bands(self) -> None:
        """A run with no bands keeps none."""
        assert overlap.remaining((), _code) == ()


def _provenance() -> RuleProvenance:
    return RuleProvenance(status=ProvenanceStatus.MISSING)


class TestTerms:
    """The terms two bands share for one to replace the other."""

    def test_overtime_terms(self) -> None:
        """Kinds, thresholds, context, role and columns, not rate or scope."""
        band = OvertimeBand(
            code="N",
            description="night",
            kind=TimeSupplementKind.PERCENTAGE,
            rate=TimeSeries.model_validate(_series("0.60")),
            hour_threshold_per_day=8,
            daily_count=DailyCount.WORKED,
            hour_threshold_per_week=Decimal(40),
            applies_to_kinds=(WorkKind.NIGHT, WorkKind.HOLIDAY),
            required_context_kinds=(WorkKind.WEEKDAY,),
            levels=("1",),
            subsectors=("agenzie",),
            role="driver",
            shift_workers=True,
            after_night_shift=Decimal(8),
            occasional=False,
        )
        assert overlap.overtime_terms(band) == (
            frozenset({WorkKind.NIGHT, WorkKind.HOLIDAY}),
            8,
            DailyCount.WORKED,
            Decimal(40),
            frozenset({WorkKind.WEEKDAY}),
            "driver",
            True,
            Decimal(8),
            False,
        )

    def test_supplement_terms(self) -> None:
        """Work, role, service, shift exclusion and addition, not rate or scope."""
        band = SupplementBand(
            code="N",
            description="night",
            work=SupplementWork.NIGHT,
            rate=TimeSeries.model_validate(_series("2.00")),
            fixed_per_hour=True,
            hours_paid_apart=False,
            service="closed",
            role="driver",
            subsectors=("agenzie",),
            excludes_periodic_shift=True,
            added=True,
            provenance=_provenance(),
        )
        assert overlap.supplement_terms(band) == (
            SupplementWork.NIGHT,
            "driver",
            "closed",
            True,
            True,
        )

    def test_a_band_with_a_rate_for_the_shifts_covers_everyone(self) -> None:
        """Ceramica art. 43: 35% on a Sunday, 10% in a shift in rotation."""
        band = SupplementBand(
            code="S",
            description="sunday",
            work=SupplementWork.SUNDAY,
            rate=TimeSeries.model_validate(_series("0.35")),
            hours_paid_apart=False,
            excludes_periodic_shift=True,
            periodic_shift_rate=Decimal("0.10"),
            provenance=_provenance(),
        )
        plain = band.model_copy(
            update={"excludes_periodic_shift": False, "periodic_shift_rate": None}
        )
        alone = band.model_copy(update={"periodic_shift_rate": None})
        assert overlap.supplement_terms(band) == overlap.supplement_terms(plain)
        assert overlap.supplement_terms(alone) != overlap.supplement_terms(plain)
