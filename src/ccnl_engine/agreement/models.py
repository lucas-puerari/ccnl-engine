"""CCNL root model."""

from __future__ import annotations

from itertools import chain, product
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.agreement.coverage.models import CCNLCoverage, CCNLWorkRules
from ccnl_engine.agreement.coverage.rules import assert_series_coverage
from ccnl_engine.agreement.metadata.models import CCNLMeta, CCNLVerification
from ccnl_engine.agreement.validators import (
    _assert_level_provenance,
    _assert_unique,
    _check_category_level_codes,
    _check_flat_level_codes,
    _check_passages,
    _check_salary_ordering_at_date,
    _check_tier_level_codes,
    _collect_transition_dates,
)
from ccnl_engine.apprenticeship.dual.models import DualTrack
from ccnl_engine.apprenticeship.ladder import category_ladders, ladder_level
from ccnl_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
    ApprenticeshipTrack,
    ApprenticeshipUnderClassification,
)
from ccnl_engine.compensation.entry.models import EntryPay
from ccnl_engine.compensation.entry.term.models import FixedTermEntryPay
from ccnl_engine.compensation.ladder.rules import level_below, levels_for, pay_ladders
from ccnl_engine.compensation.models import CCNLParameters, Level
from ccnl_engine.limitation.models import ModelLimitation
from ccnl_engine.provenance.ruleset.models import RulesetIdentity
from ccnl_engine.seniority.models import SeniorityIncrements


class CCNL(BaseModel):
    """Root model for a CCNL data file.

    Attributes:
        schema_version: Data file format version (semver string).
        ruleset: Identity and provenance of this contract ruleset
            (id, version, validity, source hash, verification status).
        meta: Identifying metadata — name, sector, INPS classification, sources.
        parameters: Contract-wide parameters (hourly divisor, additional months,
            seniority-increment rules, employer funds).
        levels: Ordered list of classification levels from lowest to highest pay.
        apprenticeship: Apprenticeship tracks modelled for this CCNL. Empty
            when apprenticeship is out of scope or not yet modelled.
        dual_apprenticeship: Pay of the first- and third-level apprentices
            (D.Lgs. 81/2015 artt. 43 and 45); empty when not modelled.
        coverage: Notes on what the data file models; capability coverage
            derives from the capability registry and these notes.
        verification: Who checked the values, and the review log.
        work_rules: Work-rules data (overtime, leave, sickness, absence). ``None``
            when no work rules are modelled for this CCNL.
        entry_pay: The entry pay a permanent hire may take
            (``Permanent.entry_pay``), ``None`` when the CCNL has none.
        fixed_term_entry_pay: The same of a fixed term (``FixedTerm.entry_pay``).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal["0.6"]
    ruleset: RulesetIdentity | None = None
    meta: CCNLMeta
    parameters: CCNLParameters
    levels: tuple[Level, ...]
    apprenticeship: tuple[ApprenticeshipTrack, ...] = Field(
        default=(),
        description=(
            "Apprenticeship tracks for this CCNL. Empty when not modelled "
            "(out of scope or data unavailable)."
        ),
    )
    dual_apprenticeship: tuple[DualTrack, ...] = ()
    coverage: CCNLCoverage
    verification: CCNLVerification = Field(default_factory=CCNLVerification)
    work_rules: CCNLWorkRules | None = None
    entry_pay: EntryPay | None = None
    fixed_term_entry_pay: FixedTermEntryPay | None = None

    @model_validator(mode="after")
    def _validate_cross_fields(self) -> Self:
        self._assert_unique_orders()
        self._assert_unique_codes()
        self._assert_level_transitions()
        _check_passages(list(self.levels))
        self._assert_seniority_level_codes()
        self._assert_salary_order_non_decreasing()
        self._assert_apprenticeship_tracks()
        self._assert_dual_levels()
        self._assert_provenance_complete()
        self._assert_limitation_levels()
        self._assert_divergence_limitations()
        self._assert_hourly_allowances()
        self._assert_home_work_supplements()
        assert_series_coverage(self.levels, self.parameters)
        return self

    @property
    def limitations(self) -> tuple[ModelLimitation, ...]:
        """Limitations the simplification notes declare, in note order."""
        source = f"ccnl/{self.meta.ccnl_id}:coverage.notes"
        found = (
            n.model_limitation(self.meta.ccnl_id, source) for n in self.coverage.notes
        )
        return tuple(limitation for limitation in found if limitation is not None)

    def level_by_code(self, level_code: str) -> Level:
        """Return the level with the given code, or raise ``ValueError``.

        Returns:
            The Level matching the given code.

        Raises:
            ValueError: If no level with the given code exists.
        """
        for lv in self.levels:
            if lv.code == level_code:
                return lv
        msg = f"level_code {level_code!r} not found in CCNL {self.meta.ccnl_id!r}"
        raise ValueError(msg)

    def apprenticeship_tracks_for(self, level_code: str) -> list[ApprenticeshipTrack]:
        """Return every apprenticeship track whose destinations include a level.

        Returns:
            List of ApprenticeshipTrack objects that cover the given level code.
        """
        return [t for t in self.apprenticeship if level_code in t.destination_levels]

    def apprenticeship_track_named(self, name: str) -> ApprenticeshipTrack:
        """Return the apprenticeship track with the given name or raise ``ValueError``.

        Returns:
            The ApprenticeshipTrack with the given name.

        Raises:
            ValueError: If no track with the given name exists.
        """
        for track in self.apprenticeship:
            if track.name == name:
                return track
        msg = f"no apprenticeship track named {name!r} in CCNL {self.meta.ccnl_id!r}"
        raise ValueError(msg)

    def _assert_unique_orders(self) -> None:
        _assert_unique("order", [lv.order for lv in self.levels])

    def _assert_unique_codes(self) -> None:
        _assert_unique("code", [lv.code for lv in self.levels])

    def _assert_level_transitions(self) -> None:
        """Reject dangling or backwards entry-level transitions.

        Raises:
            ValueError: If one has no target or its target is not above it.
        """
        levels = {level.code: level for level in self.levels}
        for level in self.levels:
            target = levels.get(level.transition_to) if level.transition_to else None
            if level.transition_to is None:
                if any((
                    level.transition_by,
                    level.transition_after_months,
                    level.transition_hire_bands,
                    level.transition_apprentice_months,
                    level.transition_service_months,
                    level.transition_category_months,
                )):
                    msg = f"level {level.code} has a transition without a target"
                    raise ValueError(msg)
            elif target is None or target.order <= level.order:
                msg = f"level {level.code} has an invalid transition target"
                raise ValueError(msg)

    def _assert_seniority_level_codes(self) -> None:
        existing = {lv.code for lv in self.levels}
        si: SeniorityIncrements = self.parameters.seniority_increments
        _check_flat_level_codes(existing, si)
        _check_category_level_codes(existing, si)
        _check_tier_level_codes(existing, si)

    def _assert_salary_order_non_decreasing(self) -> None:
        for ladder in pay_ladders(self.levels).values():
            for check_date in sorted(_collect_transition_dates(ladder)):
                _check_salary_ordering_at_date(ladder, check_date)

    def _assert_dual_levels(self) -> None:
        codes = {level.code for level in self.levels}
        for track in self.dual_apprenticeship:
            named = {*track.destination_levels, track.reference_level} - {None}
            if not named <= codes:
                msg = f"dual track {track.name!r} names unknown levels {named - codes}"
                raise ValueError(msg)

    def _assert_apprenticeship_tracks(self) -> None:
        names = [track.name for track in self.apprenticeship]
        if len(names) != len(set(names)):
            msg = f"apprenticeship track names must be unique, got: {names}"
            raise ValueError(msg)
        cohorts = () if self.work_rules is None else self.work_rules.hire_cohorts
        kept = (track for cohort in cohorts for track in cohort.apprenticeship)
        for track in chain(self.apprenticeship, kept):
            self._assert_single_track(track)

    def _assert_single_track(self, track: ApprenticeshipTrack) -> None:
        for code in track.destination_levels:
            try:
                dest = self.level_by_code(code)
            except ValueError:
                msg = (
                    f"apprenticeship track {track.name!r} references "
                    f"destination level {code!r} which does not exist"
                )
                raise ValueError(msg) from None
            if isinstance(track, ApprenticeshipUnderClassification):
                self._assert_offsets_resolve(track, dest)
        if (
            isinstance(track, ApprenticeshipPercentage)
            and track.reference_level is not None
        ):
            try:
                self.level_by_code(track.reference_level)
            except ValueError:
                msg = (
                    f"apprenticeship track {track.name!r} references "
                    f"reference_level {track.reference_level!r} which does not "
                    f"exist"
                )
                raise ValueError(msg) from None

    def _assert_offsets_resolve(
        self, track: ApprenticeshipUnderClassification, dest: Level
    ) -> None:
        # Each sub-sector of the destination has its own ladder.
        for subsector in dest.subsectors or (None,):
            ladders = category_ladders(track, levels_for(self.levels, subsector), dest)
            for ladder, period in product(ladders, track.periods):
                try:
                    if track.ladder:
                        self.level_by_code(
                            ladder_level(track, dest.code, period.levels_below)
                        )
                    else:
                        level_below(ladder, dest, period.levels_below)
                except ValueError as exc:
                    msg = f"apprenticeship track {track.name!r}: {exc}"
                    raise ValueError(msg) from None

    def _assert_limitation_levels(self) -> None:
        existing = {lv.code for lv in self.levels}
        for note in self.coverage.notes:
            spec = note.limitation
            if spec is None or spec.applies_when.levels is None:
                continue
            unknown = sorted(spec.applies_when.levels - existing)
            if unknown:
                msg = f"limitation {spec.variant!r} names unknown levels {unknown}"
                raise ValueError(msg)

    def _assert_divergence_limitations(self) -> None:
        declared = {n.limitation.variant for n in self.coverage.notes if n.limitation}
        for review in self.verification.reviews:
            for divergence in review.divergences:
                variant = divergence.limitation
                if variant is not None and variant not in declared:
                    msg = (
                        f"divergence of review {review.id!r} names the "
                        f"undeclared limitation {variant!r}"
                    )
                    raise ValueError(msg)

    def _assert_hourly_allowances(self) -> None:
        if self.parameters.hourly_pay is not None:
            self.parameters.hourly_pay.check_names(
                {lv.code for lv in self.levels},
                {a.code for lv in self.levels for a in lv.fixed_allowances},
            )

    def _assert_home_work_supplements(self) -> None:
        """Reject home-work supplement codes without a matching band.

        Raises:
            ValueError: A code names no supplement band.
        """
        home = self.parameters.home_work
        if home is None:
            return
        supplements = (
            None if self.work_rules is None else self.work_rules.time_supplements
        )
        bands = () if supplements is None else supplements.supplement_bands
        codes = {band.code for band in bands}
        for code in (home.night_code, home.holiday_code):
            if code is not None and code not in codes:
                msg = f"home_work supplement code {code!r} has no supplement band"
                raise ValueError(msg)

    def _assert_provenance_complete(self) -> None:
        """Verify that every rule in a schema-0.5 file carries provenance.

        Raises:
            ValueError: If any level, salary period, allowance monthly period,
                additional-months period or seniority_increments is missing a
                ``provenance`` entry.
        """
        si = self.parameters.seniority_increments
        if si.provenance is None:
            msg = "seniority_increments.provenance is required"
            raise ValueError(msg)
        for i, period in enumerate(self.parameters.additional_months.periods):
            if not period.is_gap and period.provenance is None:
                msg = f"additional_months.periods[{i}].provenance is required"
                raise ValueError(msg)
        for level in self.levels:
            _assert_level_provenance(level)
