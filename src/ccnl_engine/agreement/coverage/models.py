"""Coverage of a CCNL: coverage notes, work rules and rule series in time.

A run reads the base salary of its level, then the other series of the
level and of the CCNL, on the competence date: each covers the dates of its
pay table, from the first base salary value of the level (of any level, for
a CCNL-wide series), a range with no value declared as a gap period
(:class:`~ccnl_engine.agreement.validity.rules.SalaryGapKind`).  The hourly
divisor is not required: only a domestic CCNL reads it, with no gap.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.absence.insured.injury_models import InjuryRules
from ccnl_engine.absence.insured.models import InsuredAbsenceRules
from ccnl_engine.absence.insured.parental.hourly.models import ParentalHourlyClause
from ccnl_engine.absence.models import AbsenceRules
from ccnl_engine.agreement.coverage.basis import CapabilityBasis
from ccnl_engine.agreement.types import NoteKind
from ccnl_engine.compensation.board.price.models import BoardPrices
from ccnl_engine.compensation.legacy_holiday.models import LegacyHolidayPayment
from ccnl_engine.compensation.sunday_holiday.models import SundayHolidayPay
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.leave.models import LeaveRules
from ccnl_engine.limitation.models import (
    ModelLimitation,
    MonetaryImpact,
    NoteLimitation,
)
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.sickness.integration.models import SicknessRules
from ccnl_engine.termination.notice.models import NoticeRules
from ccnl_engine.variable_pay.commission.models import (
    CommissionGuarantee,
    CommissionLevels,
)
from ccnl_engine.working_time.availability.models import IntermittentAvailability
from ccnl_engine.working_time.models import TimeSupplements
from ccnl_engine.working_time.standby.models import StandbyRules
from ccnl_engine.working_time.subsector.models import SubsectorRules
from ccnl_engine.working_time.travel.models import CcnlTravelAllowance

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from datetime import date

    from ccnl_engine.agreement.validity.rules import TimeSeries
    from ccnl_engine.compensation.models import CCNLParameters, Level
    from ccnl_engine.seniority.models import SeniorityIncrements


class CoverageNote(BaseModel):
    """A structured note attached to a CCNL coverage block.

    ``capability`` names the capability of the registry the note limits for
    this CCNL.  A ``missing`` note documents data the engine supports but
    the file lacks, so it must name the capability it leaves partial; the
    capability coverage of the CCNL derives from it.

    A ``simplification`` note states its ``monetary_impact``.  When it can
    move an amount (``yes`` or ``unknown``) it must name its capability and
    declare the :class:`~ccnl_engine.limitation.models.NoteLimitation`
    the engine records on the runs it concerns: no monetary simplification
    stays free text. ``provenance`` records the checked source and extraction
    for a coverage-note interpretation.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: NoteKind
    text: str
    capability: str | None = None
    monetary_impact: MonetaryImpact | None = None
    limitation: NoteLimitation | None = None
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _missing_names_capability(self) -> Self:
        if self.kind is NoteKind.MISSING and not self.capability:
            msg = "a 'missing' coverage note must name the capability it limits"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _simplification_is_typed(self) -> Self:
        simplification = self.kind is NoteKind.SIMPLIFICATION
        if simplification != (self.monetary_impact is not None):
            msg = "exactly the 'simplification' notes state a monetary_impact"
            raise ValueError(msg)
        if self.limitation is not None and not simplification:
            msg = "only a 'simplification' note declares a limitation"
            raise ValueError(msg)
        monetary = simplification and self.monetary_impact is not MonetaryImpact.NO
        if monetary and (self.limitation is None or not self.capability):
            msg = (
                "a simplification with monetary impact "
                f"{self.monetary_impact} must name its capability and "
                f"declare a limitation: {self.text[:60]!r}"
            )
            raise ValueError(msg)
        if self.limitation is not None and not self.capability:
            msg = "a note that declares a limitation must name its capability"
            raise ValueError(msg)
        return self

    def model_limitation(self, ccnl_id: str, source: str) -> ModelLimitation | None:
        """Return the limitation the note declares for the CCNL *ccnl_id*.

        Returns:
            The limitation, ``None`` when the note declares none.
        """
        spec = self.limitation
        if spec is None or self.capability is None or self.monetary_impact is None:
            return None
        return ModelLimitation(
            id=f"{ccnl_id}/{spec.variant}",
            capability=self.capability,
            variant=spec.variant,
            summary=self.text,
            monetary_impact=self.monetary_impact,
            status=spec.status,
            rulesets=(ccnl_id,),
            applies_when=spec.applies_when,
            totals=spec.totals,
            source=source,
            remediation=spec.remediation,
            searched=spec.searched,
            covers=tuple(f"agreement/{ccnl_id}.json#{path}" for path in spec.covers),
            awaited=spec.awaited,
        )


class CCNLWorkRules(BaseModel):
    """Container for work rules attached to a CCNL data file.

    ``sickness_rules_by_category``, ``sickness_rules_by_level`` and
    ``apprentice_sickness_rules`` hold the sickness rules of the workers a
    CCNL treats apart (Tabacco art. 34: the impiegati; Commercio, operatori
    di vendita art. 12: levels OV1 and OV2; Alimentari art. 21: the
    apprentices), in place of ``sickness_rules``; ``injury_rules_by_level`` and
    ``leave_rules_by_level`` the injury and leave rules of a level (the same
    protocol, arts. 12 and 6); ``leave_rules_by_category`` the leave rules of
    a category (Pelli art. 94: the impiegati's fifth week).
    ``commission_levels`` names the levels paid partly by commission (their
    extra months hold the commission average), ``commission_guarantee`` their
    monthly minimum (Commercio art. 217); ``intermittent_availability`` the
    lavoro intermittente allowance; ``capability_basis`` the capabilities
    whose amount the CCNL hands to the employer; ``board_prices`` the price
    of the meals and lodging the worker takes.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    time_supplements: TimeSupplements | None = None
    absence_rules: AbsenceRules | None = None
    leave_rules: LeaveRules | None = None
    leave_rules_by_category: Mapping[WorkerCategory, LeaveRules] = Field(
        default_factory=dict
    )
    leave_rules_by_level: Mapping[str, LeaveRules] = Field(default_factory=dict)
    sickness_rules: SicknessRules | None = None
    sickness_rules_by_category: Mapping[WorkerCategory, SicknessRules] = Field(
        default_factory=dict
    )
    sickness_rules_by_level: Mapping[str, SicknessRules] = Field(default_factory=dict)
    injury_rules_by_level: Mapping[str, InjuryRules] = Field(default_factory=dict)
    apprentice_sickness_rules: SicknessRules | None = None
    subsector_rules: dict[str, SubsectorRules] = Field(default_factory=dict)
    insured_absence: InsuredAbsenceRules | None = None
    standby_rules: StandbyRules | None = None
    travel_allowance: CcnlTravelAllowance | None = None
    notice: NoticeRules | None = None
    sunday_holidays: SundayHolidayPay | None = None
    parental_hourly: ParentalHourlyClause | None = None
    legacy_holiday_payment: LegacyHolidayPayment | None = None
    capability_basis: dict[str, CapabilityBasis] = Field(default_factory=dict)
    commission_levels: CommissionLevels | None = None
    commission_guarantee: CommissionGuarantee | None = None
    intermittent_availability: IntermittentAvailability | None = None
    board_prices: BoardPrices | None = None


class CCNLCoverage(BaseModel):
    """Notes on what the engine models for a CCNL data file.

    The coverage of each capability is not declared here: it derives from
    the capability registry of the fiscal year and from the ``missing``
    notes, which lower the capability they name to partial for this CCNL
    (``ccnl_engine.capability.support.services``).  For human-review
    confidence and traceability use :class:`CCNLVerification`.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    notes: tuple[CoverageNote, ...]

    @model_validator(mode="after")
    def _unique_variants(self) -> Self:
        variants = [n.limitation.variant for n in self.notes if n.limitation]
        duplicates = sorted({v for v in variants if variants.count(v) > 1})
        if duplicates:
            msg = f"limitation variants declared twice: {duplicates}"
            raise ValueError(msg)
        return self


__all__ = ["assert_series_coverage", "required_series"]

#: A series a run reads: its location, the date it must cover from, itself.
type RequiredSeries = tuple[str, date, TimeSeries]


def _pay_table_start(level: Level) -> date | None:
    """Return the first date the base salary of ``level`` has a value.

    Returns:
        The start of its first period with a value, ``None`` without one.
    """
    periods = level.base_salary.periods
    return next((p.valid_from for p in periods if not p.is_gap), None)


def required_series(
    levels: Sequence[Level], parameters: CCNLParameters
) -> Iterator[RequiredSeries]:
    """Yield each series a run reads with the date it must cover from.

    Yields:
        The location of the series in the data file, the first date of the
        pay table it applies to, and the series.
    """
    starts = {level.code: _pay_table_start(level) for level in levels}
    known = [day for day in starts.values() if day is not None]
    if not known:
        return
    start = min(known)
    yield "parameters.additional_months", start, parameters.additional_months
    increments = parameters.seniority_increments
    prefix = "parameters.seniority_increments"
    if increments.apprentice_amount is not None:
        yield f"{prefix}.apprentice_amount", start, increments.apprentice_amount
    if increments.apprentice_cohort is not None:
        cohort = increments.apprentice_cohort.amount
        yield f"{prefix}.apprentice_cohort.amount", start, cohort
    hourly = parameters.hourly_pay
    for percentage in () if hourly is None else hourly.percentages:
        path = f"parameters.hourly_pay.percentages[{percentage.code}]"
        yield f"{path}.rate", start, percentage.rate
        if percentage.net_rate is not None:
            yield f"{path}.net_rate", start, percentage.net_rate
    for level in levels:
        level_start = starts[level.code]
        if level_start is not None:
            yield from _level_series(level, level_start, increments)


def _level_series(
    level: Level, start: date, increments: SeniorityIncrements
) -> Iterator[RequiredSeries]:
    """Yield the allowance and seniority series of one level.

    Yields:
        Each series of the level with ``start``, the start of its pay table.
    """
    code, prefix = level.code, "parameters.seniority_increments"
    for allowance in level.fixed_allowances:
        path = f"levels[{code}].fixed_allowances[{allowance.code}].monthly"
        yield path, start, allowance.monthly
    if code in increments.amount_by_level:
        path = f"{prefix}.amount_by_level[{code}]"
        yield path, start, increments.amount_by_level[code]
    for category, amounts in increments.amount_by_level_by_category.items():
        if code in amounts:
            path = f"{prefix}.amount_by_level_by_category[{category}][{code}]"
            yield path, start, amounts[code]
    for i, tier in enumerate(increments.tiers):
        if code in tier.amount_by_level:
            path = f"{prefix}.tiers[{i}].amount_by_level[{code}]"
            yield path, start, tier.amount_by_level[code]


def assert_series_coverage(levels: Sequence[Level], parameters: CCNLParameters) -> None:
    """Reject a series a run reads that starts after its pay table.

    Raises:
        ValueError: If a required series starts after the date it must
            cover from.
    """
    for path, start, series in required_series(levels, parameters):
        first = series.periods[0].valid_from
        if first > start:
            msg = (
                f"{path} starts on {first}, after the pay table it applies to "
                f"({start}): declare the period from {start} with a gap_kind"
            )
            raise ValueError(msg)
