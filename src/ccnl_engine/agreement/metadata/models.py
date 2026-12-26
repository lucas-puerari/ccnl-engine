"""CCNLVerification, CCNLValidity, and CCNLMeta models."""

from __future__ import annotations

import datetime as dt
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.agreement.family.loaders import load_family_catalog
from ccnl_engine.agreement.family.models import FamilyAssignment
from ccnl_engine.agreement.metadata.review.models import CCNLReview
from ccnl_engine.agreement.types import PublicPensionFund, TaxSector
from ccnl_engine.provenance.ruleset.models import (
    RulesetReadiness,
    VerificationStatus,
)
from ccnl_engine.provenance.source.extraction.models import ExtractionTrace
from ccnl_engine.provenance.source.models import SourceDocument
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.regime.models import EmployerActivity


class CCNLVerification(BaseModel):
    """Review confidence and traceability for a CCNL data file.

    Measures *how trustworthy* the values are, orthogonal to field completeness.
    See :class:`CCNLCoverage` for implementation-completeness flags.

    Attributes:
        confidence: Editorial confidence in the data values — ``verified``,
            ``unverified``, or ``needs_review``.
        readiness: Production readiness of the ruleset as a whole —
            ``exploratory``, ``reviewed``, or ``production``. Separate from
            ``confidence``: a ruleset can be ``confidence=verified`` for its
            key values but still ``readiness=exploratory`` if it lacks an
            owner, reference cases, or an update-policy entry. Defaults to
            ``exploratory`` for all unclassified rulesets.
        verified_cases: Number of ``verified`` reference cases of the CCNL
            checked against a payslip or an official worked example; the
            schema gate keeps it equal to the cases.
        generated_cases: Number of those checked against a payslip another
            payroll program generated on fictitious data, for a CCNL with
            no real one; kept equal to the cases too.
        reviews: Review log, oldest first. An entry is appended for each
            review and never rewritten.
        owner: Identifier of the person accountable for keeping the
            ruleset current; required for ``production`` by the CI
            evidence gate.
        review_due: ISO date by which the next review is due (the update
            SLA); required for ``production`` by the CI evidence gate.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    confidence: VerificationStatus = VerificationStatus.UNVERIFIED
    readiness: RulesetReadiness = RulesetReadiness.EXPLORATORY
    verified_cases: int = 0
    generated_cases: int = 0
    reviews: tuple[CCNLReview, ...] = ()
    owner: str | None = None
    review_due: dt.date | None = None

    @property
    def last_reviewed(self) -> dt.date | None:
        """Day of the latest review, ``None`` when the log is empty."""
        return self.reviews[-1].date if self.reviews else None

    @model_validator(mode="after")
    def _check_log(self) -> Self:
        ids = [review.id for review in self.reviews]
        if len(set(ids)) != len(ids):
            msg = f"verification.reviews ids must be unique: {ids}"
            raise ValueError(msg)
        dates = [review.date for review in self.reviews]
        if dates != sorted(dates):
            msg = "verification.reviews must be ordered oldest first"
            raise ValueError(msg)
        return self


class OtherSubsector(BaseModel):
    """Sub-sectors an older text of the CCNL held and another CCNL governs now.

    Attributes:
        subsectors: Codes refused as ``EmployerProfile.subsector``.
        ccnl_id: The CCNL of the bundle that governs them now.
        provenance: The parties and the scope that leave them out.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    subsectors: tuple[str, ...] = Field(min_length=1)
    ccnl_id: str = Field(min_length=1)
    provenance: RuleProvenance


class MainSubsector(BaseModel):
    """The sub-sector of an employer that states none, with others set apart.

    Attributes:
        code: Its code, accepted as ``EmployerProfile.subsector``; a run that
            states none is priced as this one, with a notice.
        apart: What each other sub-sector has rules of its own for, by its code.
        provenance: The clauses that set them apart.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(min_length=1)
    apart: dict[str, str] = Field(min_length=1)
    provenance: RuleProvenance


class InsuredGroupLevels(BaseModel):
    """The groups of workers INPS sets apart in the sector, by level.

    Attributes:
        by_level: Group of the INPS rates (``inps.insured_groups`` of the
            year) by level code; a level not listed pays the sector rates.
        provenance: The clause or the INPS rule that places the levels.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    by_level: dict[str, str] = Field(min_length=1)
    provenance: RuleProvenance


class CCNLValidity(BaseModel):
    """Contractual validity window of the modelled agreement."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: dt.date
    valid_until: dt.date | None = None


class CCNLMeta(BaseModel):
    """Identifying metadata for a CCNL.

    Attributes:
        ccnl_id: Unique slug for the contract
            (e.g. ``"metalmeccanico-federmeccanica"``). Used as
            ``AnnualEstimate.ccnl_id``.
        name: Full name of the collective agreement.
        cnel_code: CNEL registry code for the agreement.
        sector: Human-readable industry sector (e.g. ``"Industria metalmeccanica"``).
        family: Contract family of the CCNL, an id of the central catalog
            with the reason of the assignment.  Descriptive only: no rule
            and no contribution regime depends on it.
        tax_sector: INPS sector classification used to select the contribution-rate
            file. Pass this to ``load_year_rules``.
        signatories: List of employer associations and unions that signed the agreement.
        sources: Primary source references (official gazette, CNEL,
            association websites) as :class:`SourceDocument` objects.
        extraction: Metadata about how the data file was produced.
        agreement_date: Date of the most recent renewal agreement, ISO 8601 string.
            ``None`` if not yet modelled.
        validity: Contractual validity window. ``None`` if not specified.
        in_force_from: First day any worker is paid under this CCNL, for one
            that created its category (the sequenza of the university
            tecnologi, 25 February 2026); ``None`` for a CCNL older than the
            supported years.  No pay table is owed before it.
        workers_estimate: Approximate number of workers covered by this agreement,
            as a human-readable string (e.g. ``"~800k"``). Based on CNEL and INPS
            estimates. Empty string when unknown.
        public_pension_fund: Pension fund of INPS Gestione Dipendenti
            Pubblici the workers enrol in, which sets their INPS rates;
            ``None`` outside the public administrations.
        public_life_insurance: Whether the employers of the CCNL enrol their
            staff in the Assicurazione Sociale Vita, when the CCNL decides
            it (the State does not); ``None`` when its employers differ.
        inps_sectors: INPS sectors the employers applying the CCNL are
            classified in by the activity they carry out (art. 49 L.
            88/1989), when more than one; ``tax_sector`` is among them and
            ``EmployerProfile.inps_sector`` chooses.  ``None``: every
            employer is in ``tax_sector``.
        inps_sector_default: Whether an employer that states no sector takes
            ``tax_sector``, the core activity of the CCNL, with a notice that
            does not block the run (Igiene ambientale: the collection of
            waste, industria); ``False`` leaves a ``missing_fact`` blocker.
        cigo_activity_default: Activity of an employer that states none, with a
            notice (Edilizia artigianato: construction); ``None`` for no default.
        insured_groups: The levels whose workers INPS charges other rates
            than those of the sector (the porters and the office staff of
            the owners of buildings); ``None`` when none does.
        territorial_family: Family of the provincial tables of the CCNL
            (``knowledge/territorial/<family>/``), selected by
            ``PeriodFacts.work_province``; ``None`` when the CCNL has none.
        territorial_coverage: Where the family has tables:
            ``every_province`` (a Cassa Edile in each province: a province
            without a table is a gap of the bundle) or ``listed_provinces``
            (a regional agreement of some regions only: a province no table
            covers owes no element, and an unstated province leaves the run
            provisional).
        cigo_activities: Activities covered by the ordinary wage integration
            contribution in addition to, or instead of, the generic sector
            rate. An empty set leaves the sector rates unchanged.
        cigo_provenance: Source of the statutory activity-dependent CIGO
            contribution for the listed activities.
        other_subsectors: Sub-sectors that have left the CCNL for another
            one; a run that states one of them is refused with its name.
        main_subsector: The sub-sector of a run that states none.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ccnl_id: str
    name: str
    cnel_code: str
    sector: str
    family: FamilyAssignment
    tax_sector: TaxSector
    signatories: tuple[str, ...]
    sources: tuple[SourceDocument, ...]
    extraction: ExtractionTrace
    agreement_date: str | None = None
    validity: CCNLValidity | None = None
    in_force_from: dt.date | None = None
    workers_estimate: str = ""
    public_pension_fund: PublicPensionFund | None = None
    public_life_insurance: bool | None = None
    inps_sectors: frozenset[TaxSector] | None = Field(None, min_length=2)
    inps_sector_default: bool = False
    insured_groups: InsuredGroupLevels | None = None
    territorial_family: str | None = Field(None, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    territorial_coverage: Literal["every_province", "listed_provinces"] = (
        "every_province"
    )
    cigo_activities: frozenset[EmployerActivity] = frozenset()
    cigo_provenance: RuleProvenance | None = None
    cigo_activity_default: EmployerActivity | None = None
    other_subsectors: tuple[OtherSubsector, ...] = ()
    main_subsector: MainSubsector | None = None

    def insured_group(self, level_code: str) -> str | None:
        """Return the INPS group of the workers of ``level_code``.

        Returns:
            Its id, ``None`` for a level that pays the rates of the sector.
        """
        groups = self.insured_groups
        return None if groups is None else groups.by_level.get(level_code)

    @property
    def withholding_agent(self) -> bool:
        """Whether the employers of this CCNL withhold IRPEF (sostituto d'imposta).

        The withholding agents are listed by art. 23 c. 1 D.P.R. 600/1973
        (in force until 31 December 2026) and, from 1 January 2027, by
        art. 33 c. 1 of the testo unico of D.Lgs. 33/2025 (art. 243 as
        amended by D.L. 200/2025 art. 4): entities, companies, partnerships,
        individuals running a business or a profession, and the condominium.
        A household employer (datore di lavoro domestico) is a private
        individual outside that list, so a domestic worker declares the
        income personally.  Derived from :attr:`tax_sector` so that no data
        file can contradict it.
        """
        return self.tax_sector is not TaxSector.LAVORO_DOMESTICO

    @model_validator(mode="after")
    def _check_family(self) -> CCNLMeta:
        known = load_family_catalog().by_id
        unknown = [family for family in self.family.ids if family not in known]
        if unknown:
            msg = (
                f"meta.family names families {unknown} that the catalog "
                f"agreement/family/catalog.json does not hold"
            )
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_public_fund(self) -> CCNLMeta:
        public = self.tax_sector is TaxSector.PUBBLICA_AMMINISTRAZIONE
        stated = (self.public_pension_fund, self.public_life_insurance)
        if any(value is not None for value in stated) and not public:
            msg = "public funds are for the public administrations only"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_territorial_coverage(self) -> CCNLMeta:
        listed = self.territorial_coverage == "listed_provinces"
        if listed and self.territorial_family is None:
            msg = "territorial_coverage listed_provinces needs a territorial_family"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_inps_sectors(self) -> CCNLMeta:
        sectors = self.inps_sectors
        if sectors is not None and self.tax_sector not in sectors:
            msg = f"inps_sectors must include the tax_sector {self.tax_sector}"
            raise ValueError(msg)
        return self
