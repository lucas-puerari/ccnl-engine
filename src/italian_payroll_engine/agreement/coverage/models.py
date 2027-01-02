"""Coverage of a CCNL: coverage notes and work rules.

The series a run reads and the dates they must cover are in
:mod:`~italian_payroll_engine.agreement.coverage.rules`.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.criminal.models import CriminalSuspensionRule
from italian_payroll_engine.absence.insured.injury.models import InjuryRules
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.parental.hourly.models import (
    ParentalHourlyClause,
)
from italian_payroll_engine.absence.models import AbsenceRules
from italian_payroll_engine.agreement.cohort.models import HireCohort
from italian_payroll_engine.agreement.coverage.basis.models import CapabilityBasis
from italian_payroll_engine.agreement.types import NoteKind
from italian_payroll_engine.compensation.board.live_in.models import LiveInBoardShares
from italian_payroll_engine.compensation.board.price.models import BoardPrices
from italian_payroll_engine.compensation.duties.models import (
    HigherDutiesPay,
    ReplacementRetention,
)
from italian_payroll_engine.compensation.legacy_holiday.models import (
    LegacyHolidayPayment,
)
from italian_payroll_engine.compensation.part_time.models import PartTimePay
from italian_payroll_engine.compensation.probation_exit.models import ProbationExitPay
from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.probation.models import (
    FixedTermProbation,
)
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.study.models import StudyPermits
from italian_payroll_engine.limitation.models import (
    ModelLimitation,
    MonetaryImpact,
    NoteLimitation,
)
from italian_payroll_engine.personal_withholding.damage.models import (
    DamageCharge,
    DamageInstalments,
)
from italian_payroll_engine.personal_withholding.fine.absence.models import (
    AbsenceFineCap,
)
from italian_payroll_engine.personal_withholding.fine.models import FineCap
from italian_payroll_engine.personal_withholding.union.models import UnionDues
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.severance.advance.models import TfrAdvanceRule
from italian_payroll_engine.severance.base.models import ListedTfrBase
from italian_payroll_engine.severance.settlement.interest.models import LateTfrInterest
from italian_payroll_engine.sickness.cure.models import ThermalCure
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.notice.models import NoticeSickness
from italian_payroll_engine.termination.notice.models import NoticeRules
from italian_payroll_engine.variable_pay.commission.models import (
    CommissionGuarantee,
    CommissionLevels,
    CommissionPay,
)
from italian_payroll_engine.variable_pay.crew.models import CrewCover
from italian_payroll_engine.variable_pay.piecework.models import PieceworkRules
from italian_payroll_engine.variable_pay.rating.models import RatingPremiumFloor
from italian_payroll_engine.variable_pay.shift_average.models import ShiftAverage
from italian_payroll_engine.working_time.availability.models import (
    IntermittentAvailability,
)
from italian_payroll_engine.working_time.call_back.models import CallBack
from italian_payroll_engine.working_time.models import TimeSupplements
from italian_payroll_engine.working_time.presence.models import PresenceWork
from italian_payroll_engine.working_time.separate.models import SeparateWork
from italian_payroll_engine.working_time.standby.models import StandbyRules
from italian_payroll_engine.working_time.subsector.models import SubsectorRules
from italian_payroll_engine.working_time.tfr.models import SupplementTfrRule
from italian_payroll_engine.working_time.training.models import PaidTraining
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance


class CoverageNote(BaseModel):
    """A structured note attached to a CCNL coverage block.

    ``capability`` names the capability of the registry the note limits for
    this CCNL.  A ``missing`` note documents data the engine supports but
    the file lacks, so it must name the capability it leaves partial; the
    capability coverage of the CCNL derives from it.

    A ``simplification`` note states its ``monetary_impact``.  When it can
    move an amount (``yes`` or ``unknown``) it must name its capability and
    declare the :class:`~italian_payroll_engine.limitation.models.NoteLimitation`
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
            resolved_by=spec.resolved_by,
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
    apprentices), in place of ``sickness_rules``; ``injury_rules_by_category``
    the injury rules of a category (Metalmeccanica artigianato art. 65: the
    impiegati); ``injury_rules_by_level`` and
    ``leave_rules_by_level`` the injury and leave rules of a level (the same
    protocol, arts. 12 and 6); ``injury_rules_by_role`` the injury rules
    of a stated occupation (Tessile SMI, silk finishing specialists);
    ``apprentice_injury_rules`` override the level and category rules for
    apprentices where the agreement gives them a separate clause;
    ``leave_rules_by_category`` the leave rules of a category (Pelli
    art. 94: the impiegati's fifth week);
    ``absence_rules_by_category`` the absence of a category (Comunicazione
    artigianato art. 60: the operai, paid by the hour).
    ``legacy_section_sickness_rules`` replace ``sickness_rules`` for an
    employer of the legacy section (``EmployerProfile.legacy_section_applicable``;
    Logistica art. 77 c. 8: six months of the net pay and six at half), as
    ``legacy_section_absence_rules`` replace ``absence_rules`` (art. 73 c. 5:
    a day is 1/26 of the month).
    ``commission_levels`` names the levels paid partly by commission (their
    extra months hold the commission average), ``commission_pay`` the CCNL
    whose institutes hold it, each on its window, ``commission_guarantee`` the
    monthly minimum (Commercio art. 221); ``intermittent_availability`` the
    lavoro intermittente allowance; ``capability_basis`` the capabilities
    whose amount the CCNL hands to the employer; ``board_prices`` the price
    of the meals and lodging the worker takes, ``live_in_board`` the shares
    of the pay the board of a live-in worker is valued at (Commercio art.
    233); ``fine_caps`` the caps of the disciplinary fines of some levels,
    ``absence_fine_cap`` that of the fine for an unjustified absence by its days;
    ``damage_charge`` what the worker is charged for a damage;
    ``thermal_cure`` the sick pay of a cycle of thermal cures,
    ``notice_sickness`` that of an illness of the notice;
    ``monthly_extra_months`` the clause on the 13th and 14th paid by the month;
    ``union_dues`` the share of the base salary withheld on a signed
    delegation; ``hire_cohorts`` the rules the workers hired by a day keep
    (Commercio, agenzie di scommesse protocol arts. 5, 6 and 9);
    ``paid_training`` the training outside the shift paid out of the working
    time; ``call_back`` the hours a sudden call after the working time adds;
    ``separate_work`` the premiums of the work apart from the normal hours;
    ``death_month_balance`` sources the separate survivors' payment measured by
    the ordinary monthly wages from the day after death through month-end.
    ``probation_exit`` the pay past the last day of an employment ended in
    probation; ``fixed_term_probation`` the longest probation of a fixed term;
    ``study_permits`` the hours of the paid study permits (Commercio
    arts. 169, 174 and 95); ``tfr_advance`` the advance on the TFR a worker
    may ask for (Lavoro domestico art. 41 c. 2); ``monthly_tfr`` the clause that
    pays the TFR of a seasonal fixed term with the month (OTD, Allegato 14);
    ``tfr_base`` the closed list of its base (Servizi ambientali art. 71);
    ``presence_work`` the work asked for in a night of presence (art. 11 c. 2);
    ``piecework`` the profit guaranteed to a worker paid by piecework;
    ``crew_cover`` the pay of an absent member shared by the crew;
    ``regular_shift_premiums`` the clause that puts the average premiums of the
    regular shifts in the normal pay (Unimatica arts. 114 and 115);
    ``shift_premiums_on_leave`` the caller-stated average paid on ferie and ROL;
    ``notice_variable_average`` the yearly award and the daily allowances that the
    notice indemnity alone holds, on their average (Sanità privata art. 72);
    ``shift_averages`` that of the days not worked, by sub-sector (Chimica art. 10);
    ``higher_duties`` the difference owed for the duties of a higher level;
    ``part_time_pay`` what a part time is paid besides its hours (Chimica art. 3 D).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    time_supplements: TimeSupplements | None = None
    agile_claim_exclusions: RuleProvenance | None = None
    absence_rules: AbsenceRules | None = None
    criminal_suspension: CriminalSuspensionRule | None = None
    absence_rules_by_category: Mapping[WorkerCategory, AbsenceRules] = Field(
        default_factory=dict
    )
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
    sickness_rules_by_role: Mapping[str, SicknessRules] = Field(default_factory=dict)
    injury_rules_by_category: Mapping[WorkerCategory, InjuryRules] = Field(
        default_factory=dict
    )
    injury_rules_by_level: Mapping[str, InjuryRules] = Field(default_factory=dict)
    injury_rules_by_role: Mapping[str, InjuryRules] = Field(default_factory=dict)
    fixed_term_injury_rules_by_role: Mapping[str, InjuryRules] = Field(
        default_factory=dict
    )
    apprentice_injury_rules: InjuryRules | None = None
    apprentice_sickness_rules: SicknessRules | None = None
    apprentice_sickness_rules_by_category: Mapping[WorkerCategory, SicknessRules] = (
        Field(default_factory=dict)
    )
    legacy_section_sickness_rules: SicknessRules | None = None
    legacy_section_absence_rules: AbsenceRules | None = None
    subsector_rules: dict[str, SubsectorRules] = Field(default_factory=dict)
    hire_cohorts: tuple[HireCohort, ...] = ()
    insured_absence: InsuredAbsenceRules | None = None
    standby_rules: StandbyRules | None = None
    supplement_tfr: SupplementTfrRule | None = None
    travel_allowance: CcnlTravelAllowance | None = None
    notice: NoticeRules | None = None
    late_tfr_interest: LateTfrInterest | None = None
    sunday_holidays: SundayHolidayPay | None = None
    parental_hourly: ParentalHourlyClause | None = None
    legacy_holiday_payment: LegacyHolidayPayment | None = None
    capability_basis: dict[str, CapabilityBasis] = Field(default_factory=dict)
    commission_levels: CommissionLevels | None = None
    commission_pay: CommissionPay | None = None
    commission_guarantee: CommissionGuarantee | None = None
    intermittent_availability: IntermittentAvailability | None = None
    board_prices: BoardPrices | None = None
    live_in_board: LiveInBoardShares | None = None
    fine_caps: tuple[FineCap, ...] = ()
    absence_fine_cap: AbsenceFineCap | None = None
    damage_charge: DamageCharge | None = None
    damage_instalments: DamageInstalments | None = None
    thermal_cure: ThermalCure | None = None
    notice_sickness: NoticeSickness | None = None
    monthly_extra_months: RuleProvenance | None = None
    union_dues: UnionDues | None = None
    paid_training: PaidTraining | None = None
    call_back: CallBack | None = None
    separate_work: SeparateWork | None = None
    study_permits: StudyPermits | None = None
    probation_exit: ProbationExitPay | None = None
    death_month_balance: RuleProvenance | None = None
    part_time_pay: PartTimePay | None = None
    fixed_term_probation: FixedTermProbation | None = None
    tfr_advance: TfrAdvanceRule | None = None
    monthly_tfr: RuleProvenance | None = None
    tfr_base: ListedTfrBase | None = None
    presence_work: PresenceWork | None = None
    piecework: PieceworkRules | None = None
    rating_premium_floor: RatingPremiumFloor | None = None
    crew_cover: CrewCover | None = None
    regular_shift_premiums: RuleProvenance | None = None
    thirteenth_presence_allowances: RuleProvenance | None = None
    deferred_supplementary_work: RuleProvenance | None = None
    shift_premiums_on_leave: RuleProvenance | None = None
    notice_variable_average: RuleProvenance | None = None
    higher_duties: HigherDutiesPay | None = None
    higher_duties_by_role: dict[str, HigherDutiesPay] = Field(default_factory=dict)
    replacement_retention: ReplacementRetention | None = None
    shift_averages: tuple[ShiftAverage, ...] = ()


class CCNLCoverage(BaseModel):
    """Notes on what the engine models for a CCNL data file.

    The coverage of each capability is not declared here: it derives from
    the capability registry of the fiscal year and from the ``missing``
    notes, which lower the capability they name to partial for this CCNL
    (``italian_payroll_engine.capability.support.services``).  For human-review
    who checked the values, use :class:`CCNLVerification`.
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
