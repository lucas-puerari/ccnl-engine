"""Allowance models for contractual and individual remuneration."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.allowance.duration.rules import DutyIncrease
from italian_payroll_engine.compensation.allowance.term.models import AppointmentLimit
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

#: Elements of a service lodging an allowance can stand for.
type LodgingElement = Literal[
    "housing",
    "energy",
    "heating",
    "heating_substitute",
    "probation_housing",
    "room_substitute",
    "energy_substitute",
    "heating_refund",
]
#: The lodging elements provided in kind, valued for the TFR only.
IN_KIND: frozenset[str] = frozenset({"housing", "energy", "heating"})


class Allowance(BaseModel):
    """A named fixed monthly allowance attached to a CCNL level.

    ``role`` restricts the allowance to workers holding that role (``None`` means every
    worker at the level); ``eligible_categories`` optionally restricts it to the
    stated worker categories (empty means any category); ``also_roles`` requires
    holding every one of the additional roles too. A non-empty ``alternative_roles``
    is a second way to qualify: every one of that set is required instead.
    ``excluded_roles`` applies to both routes and limits the allowance to those
    holding none of the excluded roles (Area Sanità art. 14: the posizione
    of an incarico, 65% when the rapporto is not exclusive). ``months_per_year``
    overrides the contract-wide ``additional_months`` for this allowance only, and
    ``role_months_per_year`` for a worker holding one of its roles (the IAR of the
    Alimentaristi V.P. stays out of the fourteenth). Both are at least 12: the regular
    run pays an allowance every month, so a yearly amount is stored as its twelfth
    (Contoterzismo art. 20 bis: "potrà essere liquidata mese per mese"). The relevance
    flags exclude the allowance from the TFR base (with the end-of-service base of a
    public employee and the fund bases on it) or the apprenticeship-percentage base.
    ``contribution_relevant`` false is rejected: the engine does not take an allowance
    out of the INPS base. ``apprenticeship_pct_relevant=False`` means the allowance is
    paid at full value even for percentage-based apprentices (e.g. the EDR, which
    Italian CCNL commonly leave out of the elements the apprenticeship percentage
    applies to). The default ``True`` reduces the allowance by the percentage together
    with the base salary; a CCNL that lists the reduced elements exempts every allowance
    it does not list.

    ``percentage_rate`` calculates a role supplement on the worker's own base pay plus
    ``percentage_base_allowances``, up to twice it (Edilizia ANCE Art. 20 C: 180% in
    compressed-air caissons beyond 22 metres). By default individual elements are
    included; ``percentage_include_individual=False`` excludes them when the clause
    enumerates only the contractual elements. ``percentage_include_seniority=True``
    includes accrued seniority increases when the clause uses the worker's monthly
    remuneration as its base. ``percentage_leaves_out`` is the monthly amount taken off
    that base (Confapi art. 7 XI a: the minimo "al netto dell'ex indennità di
    contingenza"). ``floor_level`` is the level a separate integration compares to.

    ``absorbed_by_absorbable_only`` restricts that reduction to the absorbable
    elements: an assegno ad personam non assorbibile keeps it whole (Lavoro
    domestico art. 34 cc. 3-5: "assorbibile da eventuali superminimi
    individuali di miglior favore", the payslip stating the treatment "ad
    personam non assorbibile").
    ``absorbed_by_individual_excess`` reduces the allowance by the worker's paid
    individual elements, down to zero, leaving those elements whole (ANASTE
    art. 70 c. 2: the nurse allowance absorbed "fino a concorrenza").
    ``absorbed_share`` caps that reduction at a share of the allowance
    (Comunicazione artigianato art. 71: "con assorbimento del superminimo
    individuale fino a concorrenza del 50% di tale importo").
    ``absorbing_codes`` restricts that reduction to the individual elements
    of these codes (Area Sanità art. 17 c. 4: the guarantee tops up the
    retribuzione di posizione, so only its parte variabile absorbs it).
    ``individual=True`` marks an element of the worker, not of the CCNL
    (:class:`~italian_payroll_engine.compensation.individual.inputs.IndividualElement`):
    the hourly base counts it as the CCNL says
    (:class:`~italian_payroll_engine.working_time.supplement.models.IndividualElementsRule`).
    ``territorial=True`` marks an element of a territorial agreement
    (``EmployerProfile.second_level_elements``): an hourly percentage on the
    provincial wage counts it (``HourlyPercentage.include_territorial``).
    ``hourly_percentage_bases`` names specific hourly percentages that count
    this allowance even when it is not part of the general territorial base.
    ``company=True`` marks an element of a company agreement there: an
    hourly percentage on the salario integrativo counts it
    (``HourlyPercentage.include_company``).

    ``in_service_on`` limits the allowance to the workers in service on
    that day (Logistica Confetra art. 60 c. 8: the EDR of the workers "in
    servizio alla data del 26 gennaio 2011"): it is paid only when the
    employment started on or before it, and not when the start is unknown.
    ``service_months_threshold`` includes the allowance only when the
    recognised seniority (``Employment.seniority``) is known and at least
    this many months on the run; unknown, the run names the missing fact.
    ``service_months_until`` closes the band (the RPD of the AFAM docenti).
    ``career_service`` gates on ``SeniorityFact.career_months`` when stated
    (Farmacie Tabella C: the years in level 1 and Area Q).
    ``level_service`` gates on completed months since
    ``Employment.level_started_on``; an unknown date never qualifies.

    ``uncommon_role`` marks a role few workers of the level hold: without the
    roles a run leaves it out with a notice, and is not blocked for the others.
    ``role_group`` names the allowances every worker of the level has one of,
    chosen by the role (Funzioni Centrali: the indennità di amministrazione of
    the body): a notice stays until a role of the group is stated, whatever
    the other roles. Without ``uncommon_role`` unstated roles still block the run
    (Area Sanita: the post every manager holds after the probation).

    ``apprentices=False`` leaves the allowance out of an apprenticeship entirely,
    unlike ``apprenticeship_pct_relevant`` which only controls percentage scaling.
    ``permanent_only`` leaves the allowance out of a fixed-term contract
    (Servizi postali art. 34 c. 3: "ai lavoratori a tempo indeterminato").
    ``part_time_proportionable=False`` marks allowances paid at their full
    contractual value whatever the part-time fraction (fixed welfare
    contributions, presence-based indennità the CCNL do not reduce).
    ``hourly`` is a per-paid-hour rate for a role allowance; its monthly
    component is zero and the rate is paid on the stated hours of the month,
    ``month_hours_cap`` of them at most (EVR of the edili, art. 38: 173).

    ``replaced_by`` names what replaces a national element paid only in its
    absence: ``provincial_element`` (Commercio Art. 215, terzo elemento),
    decided by ``EmployerProfile.provincial_pay_element``;
    ``second_level_premium`` (Unionalimentari, elemento di garanzia
    retributiva), decided by ``EmployerProfile.second_level_premium``.
    ``paid_when_unstated`` pays it when the employer does not state the
    fact, with a notice (Chimica elemento perequativo: an employer option
    without a contractual default, paid by default under the maintainer's
    general criterion of 2026-12-06); without it the run leaves it out.

    ``option`` pays the allowance only when the employer's choice of that
    option of the CCNL (``EmployerProfile.options``, else its default) is
    one of ``option_choices`` (Autoferrotranvieri trattamento integrativo:
    40 EUR with the company agreement, 20 without).

    ``legacy_section`` keeps the allowance to the employers of the legacy
    section of the CCNL (``True``, Logistica art. 71 c. 6) or to the others
    (``False``, art. 60 c. 8), as
    ``EmployerProfile.legacy_section_applicable`` states; ``None`` pays both.

    ``indemnity_relevant=False`` leaves the allowance out of the monthly pay
    the indemnity of the leave left at the termination and the notice
    indemnity are measured on (Autoferrotranvieri EDR 2024: "comprensivo
    dell'incidenza su tutti gli istituti diretti, indiretti e differiti").
    ``absence_relevant=False`` leaves the allowance out of the daily quota of
    an absence or a sickness (Logistica EDR 2021: 'non avrà incidenza su alcun
    istituto contrattuale'): it is neither deducted nor topped up.
    ``owed_without_pay=True`` keeps such an allowance due in a month wholly
    without pay too, where every other element is lost (Assaeroporti EDR:
    "non legati alla presenza, per 12 mensilità annue").
    ``in_kind=True``: a benefit in kind (board and lodging, domestico art. 36),
    unpaid on a regular run but in the TFR base, paid in cash in extra months.
    ``lodging`` marks an element of a service lodging
    (:mod:`~italian_payroll_engine.employment.lodging.services` keeps it by
    the lodging):
    the conventional TFR value of an element in kind (Portieri art. 134 c. 3:
    ``housing``, ``energy``, ``heating``), in the TFR base only and never
    paid in an extra month, or a cash substitute (``heating_substitute``,
    ``probation_housing``, ``room_substitute``).
    ``in_global_pay=True``: its value enters the bases the CCNL measures on
    the "retribuzione globale di fatto" (domestico, chiarimento a verbale 5:
    "ivi incluse le indennità di vitto e alloggio"), the hourly base of the
    time supplements, the daily quota of a holiday on a Sunday, the notice
    indemnity and the ferie left at the end of the employment.
    ``tfr_relevant_from`` dates the TFR relevance (Federalimentare art. 73);
    ``tfr_excluded_categories`` denies it (EDR of the building crafts' operai).
    ``extra_months_in_tfr``: ``tfr_relevant`` false, but not in the extra months.
    ``below_weekly_hours`` pays the allowance only to a worker whose stated
    ``Employment.weekly_hours`` is below it (Portieri art. 122 c. 2: B5 under
    8 weekly hours); a worker without stated hours works full time.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    duty_increase: DutyIncrease | None = None
    monthly: TimeSeries
    hourly: TimeSeries | None = None
    month_hours_cap: int | None = Field(None, ge=1)
    role: str | None = None
    also_roles: tuple[str, ...] = ()
    alternative_roles: tuple[str, ...] = ()
    excluded_roles: tuple[str, ...] = ()
    uncommon_role: bool = False
    role_group: str | None = None
    percentage_rate: Decimal | None = Field(default=None, ge=0, le=2)
    percentage_base_allowances: tuple[str, ...] = ()
    percentage_include_individual: bool = True
    percentage_include_seniority: bool = False
    percentage_leaves_out: Decimal | None = Field(default=None, gt=0)
    floor_level: str | None = None
    months_per_year: int | None = Field(default=None, ge=12)
    role_months_per_year: dict[str, Annotated[int, Field(ge=12)]] = Field(
        default_factory=dict
    )
    tfr_relevant: bool = True
    tfr_relevant_from: date | None = None
    tfr_excluded_categories: tuple[WorkerCategory, ...] = ()
    eligible_categories: tuple[WorkerCategory, ...] = ()
    extra_months_in_tfr: bool = False
    contribution_relevant: bool = True
    apprenticeship_pct_relevant: bool = True
    apprentices: bool = True
    absence_relevant: bool = True
    accessory_pay: bool = False
    reinstatement_relevant: bool = False
    owed_without_pay: bool = False
    indemnity_relevant: bool = True
    part_time_proportionable: bool = True
    in_kind: bool = False
    in_global_pay: bool = False
    lodging: LodgingElement | None = None
    replaced_by: Literal["provincial_element", "second_level_premium"] | None = None
    paid_when_unstated: bool = False
    option: str | None = None
    option_choices: tuple[str, ...] = ()
    service_months_threshold: int | None = Field(default=None, ge=0)
    service_months_until: int | None = Field(default=None, ge=1)
    career_service: bool = False
    level_service: bool = False
    in_service_on: date | None = None
    legacy_section: bool | None = None
    permanent_only: bool = False
    fixed_term_role: str | None = None
    fixed_term_roles: tuple[str, ...] = ()
    fixed_term_limit: AppointmentLimit | None = None
    below_weekly_hours: Decimal | None = Field(default=None, gt=0)
    individual: bool = False
    territorial: bool = False
    hourly_percentage_bases: tuple[str, ...] = ()
    company: bool = False
    absorbed_by_individual_excess: bool = False
    absorbed_by_absorbable_only: bool = False
    absorbed_share: Decimal | None = Field(default=None, gt=0, lt=1)
    absorbing_codes: tuple[str, ...] = ()
    calendar_thirtieths: bool = False
    payment_notices_by_role: dict[str, str] = Field(default_factory=dict)
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check_contribution_relevant(self) -> Self:
        narrowed = (
            self.absorbed_by_absorbable_only
            or self.absorbing_codes
            or self.absorbed_share is not None
        )
        if narrowed and not self.absorbed_by_individual_excess:
            msg = f"allowance {self.code}: a narrowed absorption needs absorption"
            raise ValueError(msg)
        if self.percentage_rate is None and (
            self.percentage_base_allowances
            or self.floor_level is not None
            or self.percentage_leaves_out is not None
        ):
            msg = f"allowance {self.code}: percentage base needs a rate"
            raise ValueError(msg)
        if self.hourly is not None and any(
            period.value != 0 for period in self.monthly.periods
        ):
            msg = f"allowance {self.code}: hourly rate requires a zero monthly amount"
            raise ValueError(msg)
        if self.paid_when_unstated and self.replaced_by is None:
            msg = f"allowance {self.code}: paid_when_unstated needs replaced_by"
            raise ValueError(msg)
        if self.in_global_pay and not self.in_kind:
            msg = f"allowance {self.code}: in_global_pay is for a benefit in kind"
            raise ValueError(msg)
        if self.lodging is not None and self.in_kind != (self.lodging in IN_KIND):
            msg = f"allowance {self.code}: lodging {self.lodging} in kind mismatch"
            raise ValueError(msg)
        if not self.contribution_relevant:
            msg = (
                f"allowance {self.code}: contribution_relevant false is not "
                "supported, the INPS base would keep it"
            )
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_owed_without_pay(self) -> Self:
        if self.owed_without_pay and self.absence_relevant:
            msg = f"allowance {self.code}: owed_without_pay needs no absence_relevant"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_role_group(self) -> Self:
        if self.role_group is not None and not self.role:
            msg = f"allowance {self.code}: role_group needs a role"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_option(self) -> Self:
        if (self.option is None) != (not self.option_choices):
            msg = f"allowance {self.code}: option and option_choices go together"
            raise ValueError(msg)
        return self

    def in_extra_month(self) -> Self:
        """Return the allowance as an extra month pays it.

        Returns:
            Paid in cash, and in the TFR base with ``extra_months_in_tfr``.
        """
        tfr = self.tfr_relevant or self.extra_months_in_tfr
        return self.model_copy(update={"in_kind": False, "tfr_relevant": tfr})

    @property
    def role_gated(self) -> bool:
        """Whether the allowance depends on the roles of the worker."""
        return bool(self.role or self.also_roles or self.excluded_roles)

    def held_by(self, roles: frozenset[str]) -> bool:
        """Return whether a worker holding ``roles`` takes the allowance.

        Returns:
            ``True`` when the worker meets the main or alternative set of
            roles and holds none of ``excluded_roles``.
        """
        wanted = {*([self.role] if self.role else []), *self.also_roles}
        alternative = set(self.alternative_roles)
        qualified = wanted <= roles or (bool(alternative) and alternative <= roles)
        return qualified and not roles.intersection(self.excluded_roles)

    @property
    def apprenticeship_pct_declared(self) -> bool:
        """Whether the data states ``apprenticeship_pct_relevant``.

        ``False`` when the flag holds its default: whether the CCNL reduces
        the allowance for percentage apprentices was not sourced.
        """
        return "apprenticeship_pct_relevant" in self.model_fields_set
