"""Employment contract types and the employment relationship."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.collection.validators import frozenset_of
from italian_payroll_engine.compensation.individual.inputs import (
    IndividualElement,
    check_individual_elements,
)
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    MothersExemption,
)
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import (
    WorkerCategory,
    stated_category,
)
from italian_payroll_engine.employment.contract.fields.types import employment_fields
from italian_payroll_engine.employment.contract.types import Contract, Permanent, _role
from italian_payroll_engine.employment.entrusted.inputs import EntrustedWork
from italian_payroll_engine.employment.fact.inputs import (
    FEATURE,
    PublicEndOfService,
    WeeklyHours,
    WorkPattern,
    check_pattern_hours,
    check_within_full_time,
)
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.level_start.validators import check_level_start
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday, check_rest_day
from italian_payroll_engine.employment.rota.inputs import Rota, check_rota
from italian_payroll_engine.employment.sharing.inputs import SharedWeeklyHours
from italian_payroll_engine.employment.week_days.inputs import check_week_days
from italian_payroll_engine.employment.withheld.inputs import WithheldSums
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
)
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.seniority.inputs import SeniorityFact
from italian_payroll_engine.severance.provision.models import TfrFundBalance
from italian_payroll_engine.validators import (
    FieldSpec,
    parse_enum,
    reject,
    require_decimal,
    require_instances,
    require_str,
)

__all__ = ["Apprentice", "Contract", "Employment", "FixedTerm", "Permanent"]

#: A CCNL file name of the bundle: no directory, no other extension.
_CCNL_ID = re.compile(r"[a-z0-9][a-z0-9-]*|[A-Z][A-Z0-9]{3}")
_CODE_SETS = ("roles", "fund_opt_ins", "funds_joined_before", "funds_paid_this_year")


@dataclass(frozen=True)
class Employment(EntrustedWork, WithheldSums):
    """The employment relationship: contract, level and worker facts.

    Facts are validated on construction: a wrong type or an impossible
    combination raises :class:`~italian_payroll_engine.errors.InvalidInputError`.  The
    higher duties, the lodging and the tasks are those of
    :class:`~italian_payroll_engine.employment.entrusted.inputs.EntrustedWork`, the sums
    withheld those of
    :class:`~italian_payroll_engine.employment.withheld.inputs.WithheldSums`.

    Attributes:
        ccnl_id: CCNL slug or CNEL code; ambiguous or unknown ids raise
            :class:`~italian_payroll_engine.errors.UnknownCcnlError` at the run.
        level_code: Contractual level code, e.g. ``"C3"``. For an agreement
            with a sourced entry profile, ``"profile:<code>"`` selects the grade
            for a certified initial job, rather than a worker's later grade.
        contract_type: Permanent, fixed term or apprentice; determines NASpI
            surcharge and the art. 13 TUIR deduction minimum.
        category: Worker category, accepting string values. ``None`` uses the
            level's fixed category; incompatible or ambiguous ones raise.  ``quadro``
            also holds the role ``quadro``, which raises with any other one.
        employment_period: Start and optional end; ``None`` gives a year full ratei.
        level_started_on: Entry date for time-limited levels (Confetra 6J).
        weekly_hours: Contracted weekly hours, required for domestic CCNLs (INPS
            bracket); below ``full_time_weekly_hours`` it scales the pay.
        full_time_weekly_hours: Full-time weekly hours, at least ``weekly_hours``.
        full_time_week_days: Working days of the full-time week, 4 to 6; a CCNL
            that sets the daily pay by the week (Pulizia art. 34: 22 or 26) uses
            it.  ``None`` keeps the CCNL default divisor.
        qualifying_shifts: Whether the worker is in a rotation of 15 or more weekly
            shifts with nights (day worker: ``False``); ``weekly_shifts`` how many,
            for PAR hours from 18 or 21 (Federmeccanica art. 5).
        legacy_pay_element: Whether the worker keeps an element the CCNL left to who was
            in service on a past day (Chimica affini PMI art. 22).
        rota: Rota of a security guard (``5+1``, ``6+1+1``, ``5+2``), for a CCNL that
            sets the ferie by rota (FEDERDAT art. 89); ``None`` the default days.
        work_pattern: How a part time is spread: the hours of each day of the week,
            summing to ``weekly_hours`` (which they state when omitted), and the
            months of the year the worker works: the others pay no monthly pay and
            accrue no extra-month rateo.  ``None``: horizontal or full time all year.
        weekly_rest_day: Day of the week of the weekly rest, Sunday unless stated
            (L. 370/1934 art. 3); a CCNL that pays a holiday falling on the rest day
            pays it on this day.  For rotating rest days, state
            ``PeriodFacts.weekly_rest_days``.
        seniority: Recognised seniority, aged by the engine to each run. ``None``, not
            known: a run whose level pays on it has a blocker and leaves that pay out.
        roles: Role codes for contractual allowances, legacy holiday clauses
            (``former_legal_operaio``, ``former_part_one_2008``) and kept ferie
            (``ferie_trenta_giorni``, Commercio betting agencies), non-blank strings
            in a frozenset; empty: the worker holds no role.  ``None``, not known: a run
            whose level has a role-restricted allowance blocks and leaves it out.
        contribution_history: First enrolment in a mandatory pension scheme and
            contributory option, which decide the IVS massimale.  ``None``, not known: a
            run whose INPS base crosses it has a ``missing_fact`` blocker.
        private_nurse_overtime: Whether this worker is a nurse employed by an
            accredited private health or social-health facility. ``None`` leaves
            overtime ordinarily taxed, with a non-blocking notice when the regime
            could apply at this level. ``True`` applies regardless of level.
        sector: Private or public sector, for the regimes restricted to one.  ``None``,
            not known: those regimes are ``unknown`` and the result provisional; not
            derived from the CCNL (a public employer may apply a private one).
        pension_fund: Enrolment in a complementary pension fund of the CCNL, or
            :class:`~italian_payroll_engine.pension_fund.inputs.NoPensionFund` to state
            that the
            worker is not enrolled: no fund contribution is computed, and on a CCNL that
            has funds the ``pension_fund_contribution`` capability records the reason
            ``not_enrolled``.  ``None`` means not known: on every CCNL but domestic
            work the contributions are undetermined, with a ``missing_fact`` blocker.
        tfr_fund: TFR fund at 31 December of the year before the run, the base of the
            revaluation (art. 2120 c. 4 c.c.). ``None`` means not known: the December
            run has a ``missing_fact`` blocker, unless the employment starts that year.
        tfr_treasury_fund: Whether the TFR not paid to a pension fund is paid to the
            Fondo Tesoreria INPS (L. 296/2006 art. 1 c. 756): the employer is obliged by
            its size and the worker is not excluded (DM 30 gennaio 2007 art. 1 cc. 5-8).
            ``None`` means not known: a run that accrues TFR in the company then has a
            ``missing_fact`` blocker.  Domestic work and the public administrations are
            outside the Fondo: ``True`` is refused, the TFR stays in the company.
        holiday_company_offset: Former-worker holiday pay already paid; zero none.
        una_tantum_reduced_months: Full-time months of an una tantum period lost to
            absences, reduced hours, part time without a flat share; ``None`` unknown.
        una_tantum_advance: Employer-confirmed advance to offset in this run.
        prior_extra_month_amount: Extra monthly pay already received beyond the
            thirteenth at entry, merit bonuses out; zero none, ``None`` unknown.
        erc_amount: Annual Elemento di Raccordo Contrattuale of the CCNL grafici
            editoriali (renewal of 19 January 2021), frozen in December 2020; zero when
            the worker has none.  It is paid with the tredicesima, by its months, and
            sets the Byblos employer rate (1.4% with one, 1.9% without).  ``None``
            (unknown; zero for later hires) blocks an enrolled run, or the tredicesima.
        public_end_of_service: End-of-service regime of a public employee (TFS, TFR at
            INPS or at the employer): the INPS Gestione Dipendenti Pubblici
            contributions and whether the run accrues the TFR.  ``None`` (unknown)
            gives a run on a public-administration CCNL a ``missing_fact`` blocker.
        individual_elements: Pay above the CCNL minimum, each with its code.
        fund_opt_ins: Funds whose optional worker share the worker pays (FASA, FIA
            unless waived, FAST of a fixed term); empty none, ``None`` unknown.
            ``funds_joined_before`` those an earlier employer enrolled it in and
            ``funds_paid_this_year`` paid, or not due, for the year (QuAS, flex);
            ``paid_into_fund_before`` if its TFR or share went to the CCNL's (Prevedi).
        elastic_clause_allowance: Yearly allowance in place of the clause premiums.
        impatriati: Request for the impatriati regime (D.Lgs. 209/2023 art. 5).
        contribution_exemption: The exemption of the employer contributions
            (:mod:`~italian_payroll_engine.contribution.exemption.inputs`);
            ``mothers_exemption``
            that of the worker's own IVS share; ``type_b_*`` L. 381/1991 art. 4.

    Raises:
        InvalidInputError: When a field is not of its type, a role or fund code
            is not a non-blank string, ``weekly_hours`` exceeds
            ``full_time_weekly_hours`` or differs from the weekday hours of
            ``work_pattern``, ``category``, ``sector`` or ``weekly_rest_day`` names
            no known value, the week days are not 5 or 6, the pattern states hours
            on the rest day, or two individual elements or withholdings share a code.
    """

    ccnl_id: str
    level_code: str
    contract_type: Permanent | Apprentice | FixedTerm
    category: WorkerCategory | None = None
    employment_period: EmploymentPeriod | None = None
    level_started_on: date | None = None
    weekly_hours: WeeklyHours | SharedWeeklyHours | None = None
    full_time_weekly_hours: WeeklyHours | None = None
    full_time_week_days: int | None = None
    rota: Rota | None = None
    qualifying_shifts: bool | None = None
    legacy_pay_element: bool | None = None
    weekly_shifts: int | None = None
    work_pattern: WorkPattern | None = None
    weekly_rest_day: Weekday = Weekday.SUNDAY
    seniority: SeniorityFact | None = None
    roles: frozenset[str] | None = None
    contribution_history: ContributionHistory | None = None
    sector: EmploymentSector | None = None
    private_nurse_overtime: bool | None = None
    pension_fund: PensionFundEnrolment | NoPensionFund | None = None
    tfr_fund: TfrFundBalance | None = None
    tfr_treasury_fund: bool | None = None
    erc_amount: Decimal | None = None
    prior_extra_month_amount: Decimal | None = None
    holiday_company_offset: Decimal | None = None
    una_tantum_reduced_months: Decimal | None = None
    una_tantum_advance: Decimal | None = None
    public_end_of_service: PublicEndOfService | None = None
    individual_elements: tuple[IndividualElement, ...] = ()
    contribution_exemption: ContributionExemption | None = None
    mothers_exemption: MothersExemption | None = None
    type_b_disadvantaged: bool | None = None
    type_b_detainee: bool | None = None
    fund_opt_ins: frozenset[str] | None = None
    funds_joined_before: frozenset[str] | None = None
    funds_paid_this_year: frozenset[str] | None = None
    paid_into_fund_before: bool | None = None
    elastic_clause_allowance: Decimal | None = None
    impatriati: ImpatriatiRegime | None = None

    def __post_init__(self) -> None:  # noqa: D105
        if not isinstance(self.ccnl_id, str) or not _CCNL_ID.fullmatch(self.ccnl_id):
            reject(
                "Employment.ccnl_id",
                "a CCNL slug such as 'metalmeccanico-federmeccanica' or a "
                "CNEL code such as 'E042'",
                self.ccnl_id,
                feature=FEATURE,
            )
        require_str(
            self.level_code, "Employment.level_code", feature=FEATURE, non_blank=True
        )
        require_instances("Employment", self._typed_fields(), feature=FEATURE)
        check_level_start(self.level_started_on, self.employment_period)
        for name in _CODE_SETS:
            if (codes := getattr(self, name)) is not None:
                path = f"Employment.{name}"
                codes = frozenset_of(codes, path, _role, feature=FEATURE)
                object.__setattr__(self, name, codes)
        object.__setattr__(self, "category", stated_category(self.category, self.roles))
        for name, kind in (
            ("sector", EmploymentSector),
            ("public_end_of_service", PublicEndOfService),
        ):
            if (value := getattr(self, name)) is not None:
                parsed = parse_enum(value, kind, f"Employment.{name}", feature=FEATURE)
                object.__setattr__(self, name, parsed)
        hours = check_pattern_hours(self.weekly_hours, self.work_pattern)
        object.__setattr__(self, "weekly_hours", hours)
        check_within_full_time(hours, self.full_time_weekly_hours)
        rest = check_rest_day(self.weekly_rest_day, self.work_pattern)
        object.__setattr__(self, "weekly_rest_day", rest)
        check_week_days(self.full_time_week_days)
        object.__setattr__(self, "rota", check_rota(self.rota))
        EntrustedWork.__post_init__(self)
        elements = check_individual_elements(
            self.individual_elements, "Employment.individual_elements"
        )
        object.__setattr__(self, "individual_elements", elements)
        WithheldSums.__post_init__(self)
        for name in (
            "holiday_company_offset",
            "una_tantum_reduced_months",
            "una_tantum_advance",
            "prior_extra_month_amount",
            "erc_amount",
            "elastic_clause_allowance",
            "union_dues_amount",
        ):
            require_decimal(
                getattr(self, name),
                f"Employment.{name}",
                feature=FEATURE,
                minimum=Decimal(0),
                optional=True,
            )

    def check_seniority_in(self, year: int, month: int) -> None:
        """Reject a seniority whose recognised service starts after a month.

        The run of the month ages :attr:`seniority` to it; checking on the
        input rejects a seniority that cannot be aged to the first run
        before any calculation, with
        :class:`~italian_payroll_engine.errors.InvalidInputError`.

        Args:
            year: Year of the competence month of the run.
            month: Competence month of the run, 1-12.
        """
        if self.seniority is not None:
            self.seniority.months_in_month(year, month)

    def _typed_fields(self) -> tuple[FieldSpec, ...]:
        return employment_fields(self, (Permanent, Apprentice, FixedTerm))
