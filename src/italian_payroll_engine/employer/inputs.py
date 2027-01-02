"""Employer domain types: headcount value object and employer profile."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelElement,
)
from italian_payroll_engine.contribution.inail.types import InailCoverage
from italian_payroll_engine.contribution.zone.models import AgriculturalZone
from italian_payroll_engine.employer.headcount.models import Headcount
from italian_payroll_engine.employer.validators import normalised_fields
from italian_payroll_engine.fund.health.stated.inputs import FundRate
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.types import FrozenDict
from italian_payroll_engine.validators import require_int
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    SecondLevelRate,
)

__all__ = [
    "AgriculturalZone",
    "EmployerActivity",
    "EmployerProfile",
    "Headcount",
    "InailCoverage",
    "TaxSector",
]

_FEATURE = "employer"


@dataclass(frozen=True, slots=True)
class EmployerProfile:
    """The employer of the worker being paid.

    The only employer model of the payroll pipeline.  The INPS
    classification of the employer follows from the CCNL, unless the CCNL
    is applied by employers of more than one INPS sector: then the
    employer states its sector.

    Attributes:
        headcount: Employer headcount, used to select the INPS contribution
            tier.  Required: no size is assumed.
        licensed_beds: Beds of the worker's licensed establishment, when its
            contractual entry profile is priced by bed band. None is unknown.
        activity: Activity of the employer, for the regimes that exclude
            some activities.  ``None`` means not known: the night, holiday
            and shift substitute tax (L. 199/2025 art. 1 c. 11) excludes the
            activities of c. 18, so its eligibility is then ``unknown``.
            Construction and stone-working employers may also owe activity-
            dependent CIGO (D.Lgs. 148/2015 art. 13 c. 1), independently of
            their INPS sector. Artisan stone working only in a workshop
            structurally and organizationally separate from extraction is
            excluded by art. 10(o); choose the separate-workshop activity.
            Industrial stone working remains covered by art. 10(n). Only
            agreements covering these activities require this fact to
            determine their CIGO contribution.
        public_life_insurance: Whether a public employer enrols its staff in
            the Assicurazione Sociale Vita (ex ENPDEP): every "ente dotato di
            personalità giuridica di diritto pubblico" except the State, the
            Province, the Comuni and the enti di assistenza e beneficenza
            (INPS circ. 104/2014).  ``None`` takes the value the CCNL fixes;
            when it fixes none, a run of the public administrations has a
            ``missing_fact`` blocker.
        fis_reduction: Whether an employer of the fondo di integrazione
            salariale with on average up to five employees has its rate cut
            by 40% for not having applied for the assegno di integrazione
            salariale in the last twenty-four months (D.Lgs. 148/2015 art. 29
            c. 8-bis).  ``None`` means not known: a run of such an employer
            has a ``missing_fact`` blocker and is charged the full rate.
        cuaf_exemption: Whether an employer whose sector exempts it from the
            CUAF pays its workers a family treatment not lower than the
            assegno per il nucleo familiare (land reclamation consortia,
            INPS circ. 104/2023 point 2.c).  ``None`` means not known: the
            run is charged the CUAF and has a ``missing_fact`` blocker.
        cigs_indotto: Whether a craft firm with more than fifteen employees
            works in the indotto of a firm with the prevailing management
            influence, owing the CIGS contribution (D.Lgs. 148/2015 art. 20
            c. 1 lett. b, art. 23 c. 1).  ``None`` means not known: a run of
            such an employer has a ``missing_fact`` issue and is charged
            without it.
        provincial_pay_element: Whether a provincial pay element of the CCNL
            (a terzo elemento provinciale) is in force where the worker
            works, replacing the national element the CCNL pays only in its
            absence (Commercio Art. 215).  ``None`` means not known: a level
            with such a national element leaves it out and has a
            ``missing_fact`` blocker.
        second_level_premium: Whether the employer has company or
            territorial bargaining with economic content (a premio per
            obiettivi, di risultato) that replaces the element the CCNL owes
            in its absence (Unionalimentari: elemento di garanzia
            retributiva; metalmeccanici: elemento perequativo).  ``None``
            means not known: a level with such an element leaves it out and
            has a ``missing_fact`` blocker.
        subsector: Sub-sector of the CCNL the employer belongs to, by the
            code its time-supplement bands name (Alimentari art. 31:
            ``"vini_liquori"``, ``"conserve_vegetali"``...) or its funds do
            (Logistica: ``"artigianato"``), or the sezione speciale whose una
            tantum it pays (Autostrade: ``"sezione_1"`` to ``"sezione_5"``;
            the rest of the pay is that of sezione 1).
            ``None`` means not known: on a
            CCNL whose bands differ by sub-sector the overtime is priced
            with its first table and the run has a ``missing_fact`` blocker;
            the funds are those of the main sector; an una tantum with a
            table for each sub-sector is not paid, with the same blocker.
        agricultural_zone: Zone of the land of an agricultural employer,
            which cuts its INPS contributions by 68% in a zona svantaggiata
            and 75% in a zona particolarmente svantaggiata (INPS circ.
            43/2026 par. 7).  ``None`` means not known: an agricultural run
            is charged the full rates and has a ``missing_fact`` blocker.
        building_reduction: Whether the INPS admitted the building firm to the
            yearly cut of the contributions other than the pension ones on
            its full-time operai (D.L. 244/1995 art. 29 c. 2, form Rid-Edil,
            code 7N; INPS circ. 131/2026).  State ``False`` for a worker whose
            hours a solidarity contract reduces.  ``None`` means not known:
            the employer cost takes no cut, with a notice.
        inps_sector: INPS sector of the classification of the employer (art.
            49 L. 88/1989), by the activity it carries out: a CCNL applied
            by employers of more than one sector (Logistica: an autotrasporto
            firm is industria, a spedizioniere terziario) lists them in
            ``CCNLMeta.inps_sectors``.  ``None`` takes the sector of the
            CCNL; when it lists more than one, the run has a
            ``missing_fact`` blocker.  A firm INPS puts in the industria or
            in the terziario states it under any CCNL of the industria, the
            terziario or the artigianato that lists no sectors; every other
            sector the CCNL does not list raises.
        sickness_window_counting: Whether the employer counts the comporto
            over the window its CCNL offers as an alternative (ABI Art. 66
            c. 2: the 48 months before the last day of absence) instead of
            each illness; raises on a CCNL that offers none.
        solidarity_fund_covered: Whether this employer is within the scope
            of the agreement's solidarity fund. ``None`` means unknown;
            funds requiring employer-specific eligibility are withheld and
            reported as a missing fact.
        extra_legem_fund_member: Whether the employer belongs to a cassa
            extra legem that pays the sickness integration of its operai
            (Cooperative agricole art. 12 c)): ``True`` the cassa pays it,
            outside the payroll; ``False`` the employer pays it.  ``None``
            means unknown: a sick day the integration covers is paid without
            it, with a ``missing_fact`` blocker.  Where the CCNL has the
            employer pay unless the provincial contract says otherwise
            (operai florovivaisti art. 62, sickness and injury) ``None``
            is ``False``, and so is a firm in arrears with the cassa.
        contractual_funds: Codes of the health and bilateral funds of the
            CCNL the employer pays (``parameters.health_funds``, e.g.
            ``"fondo_est"``); a fund of the CCNL not named owes the worker its
            elemento distinto instead.  ``None`` means not known: a run on a
            CCNL with such funds posts neither and has a ``missing_fact``
            blocker; an empty set states that the employer pays none.
        funds_joined_on: Day the firm first joined each fund that charges a fee
            for it, by fund code (Fondo Est in Commercio: 30 EUR for each worker
            in force that month).  A fund not named gives a non-blocking notice
            in the month of a hiring, and no fee.
        fund_rates: Rate of each fund the CCNL prints none of, by fund code
            (:class:`FundRate`), as the agreement the employer applies sets it
            (Commercio art. 259, ``"ascom_covelco"``).  A fund named in
            ``contractual_funds`` without its rate is not posted, with a notice.
        patron_saint_day: Local patron saint holiday as ``MM-DD``. ``None``
            means not stated; a clause that covers it then does not apply
            to that day, and one that pays it on a Sunday gives a notice.
        legacy_section_applicable: Whether the employer belongs to a legacy
            section of the CCNL carried forward from a previous agreement.
            ``None`` means unknown; a rule restricted to that section is
            withheld with a ``missing_fact`` blocker, and an element it pays
            at another amount (Logistica EDR 2011 and holidays on a day off,
            arts. 60 and 71, and the pay of a day, arts. 61 and 73) is paid
            as outside it, with the same blocker.
        permit_carryover: How the employer settles the permits not taken
            within their year, on a CCNL that leaves the choice
            (``LeaveRules.permit_deadline``, Commercio Art. 158): ``True``
            carries them to the deadline of the next year, ``False`` pays
            them with the December pay.  ``None`` means not known: the runs
            of December and of the deadline pay nothing and have a
            ``missing_fact`` blocker.
        flexibility_programme_month: Month (1-12) the yearly programme of
            flexible hours starts (Studi art. 92); ``None``: calendar year.
        bank_service_lapsed_hours: Bank hours whose rest was prevented by service
            by the agreement's deadline; zero states none, ``None`` unknown.
        bank_overtime_hourly_amount: Full overtime amount in EUR per hour
            owed on the service-prevented hours; ``None`` unknown.
        inail_rate: The INAIL rate applied to the employer's position, per
            mille, from the INAIL basi di calcolo of the year (art. 29 DPR
            1124/1965): the run accrues the premium on its contribution
            base.  :attr:`InailCoverage.NOT_APPLICABLE` states that the
            employer owes no premium on the worker: none is accrued and the
            employer cost is complete without it. :attr:`InailCoverage.STATE_MANAGED`
            identifies State management, which has no payroll premium and no
            daily INAIL indemnity for temporary injury. ``None`` means not
            stated: the rate the sector sets by law for the worker's
            category applies (the operai agricoli); without one no premium
            is accrued and the run has a ``missing_fact`` ``inail_rate``
            blocker on the employer cost only.
        second_level_rates: The supplements of the employer's agreement
            (:class:`SecondLevelRate`), in place of the CCNL bands of a work.
        seasonal_rate: The share of the pay, from 0 to 1, the territorial agreement adds
            for the staff hired for the season, on a CCNL that leaves it to that
            agreement (Turismo art. 209: ``Decimal("0.08")``). ``Decimal(0)`` states
            that no agreement sets one, or that its amount is a
            :class:`SecondLevelElement`, as when it also counts a provincial element.
            ``None`` means not known: a seasonal worker is paid none, with a
            ``missing_fact`` blocker in a seasonal business and a notice in one open all
            year. Where the CCNL prints its own bands (Pubblici esercizi art. 95) a
            higher rate replaces them.
        platform_presented_on: The day the unions presented the company or
            territorial platform for a second-level agreement, on a CCNL that
            pays a guarantee element some months later when no agreement was
            made (Industria turistica art. 24: with the pay of the seventh
            month). ``None``: none was presented, and the element is not owed.
        options: The employer's choice of each option its CCNL offers
            (``parameters.employer_options``), by option code (Logistica
            art. 60 c. 7: ``{"patron_permits": "permits"}``).  An option
            not named takes the default of the CCNL; one without a default
            gives a ``missing_fact`` blocker on the runs that read it.  A
            code or choice the CCNL does not offer raises.
        territorial_shares: The share, from 0 to 1, of a provincial element
            of the table of the work province the employer owes, by element
            code, where a condition of the CCNL
            (``parameters.territorial_conditions``) does not hold in full:
            ``{"evr": Decimal("0.65")}`` after a territorial verification
            with one negative indicator (Edilizia ANCE Art. 38, Roma),
            ``{"mensa": Decimal(0)}`` with a company canteen.  Zero leaves
            the element out.  An element not named is owed in full; a
            conditioned one then carries a non-blocking notice.  A fund rate
            takes no share.

    Raises:
        InvalidInputError: When ``headcount`` is not a :class:`Headcount`,
            ``activity`` is not an :class:`EmployerActivity` value,
            ``agricultural_zone`` not an :class:`AgriculturalZone` value,
            ``inps_sector`` not a :class:`TaxSector` value or
            ``public_life_insurance``, ``fis_reduction``, ``building_reduction``,
            ``provincial_pay_element``, ``second_level_premium``,
            ``permit_carryover``, ``legacy_section_applicable``,
            ``solidarity_fund_covered``, ``extra_legem_fund_member`` or
            ``sickness_window_counting`` is not a bool, ``subsector`` is
            not a non-blank string, ``inail_rate`` is neither a non-negative
            ``Decimal`` nor an :class:`InailCoverage` value,
            ``seasonal_rate`` is not a ``Decimal`` from 0 to 1,
            ``platform_presented_on`` is not a ``date``, ``options``
            is not a mapping of strings, ``funds_joined_on`` not one of fund
            codes to dates, or ``territorial_shares`` is not a
            mapping of element codes to ``Decimal`` shares from 0 to 1.
    """

    headcount: Headcount
    activity: EmployerActivity | None = None
    public_life_insurance: bool | None = None
    fis_reduction: bool | None = None
    cuaf_exemption: bool | None = None
    cigs_indotto: bool | None = None
    provincial_pay_element: bool | None = None
    second_level_premium: bool | None = None
    subsector: str | None = None
    agricultural_zone: AgriculturalZone | None = None
    building_reduction: bool | None = None
    inps_sector: TaxSector | None = None
    contractual_funds: frozenset[str] | None = None
    funds_joined_on: Mapping[str, date] = field(default_factory=FrozenDict[str, date])
    fund_rates: Mapping[str, FundRate] = field(
        default_factory=FrozenDict[str, FundRate]
    )
    solidarity_fund_covered: bool | None = None
    extra_legem_fund_member: bool | None = None
    sickness_window_counting: bool = False
    permit_carryover: bool | None = None
    patron_saint_day: str | None = None
    flexibility_programme_month: int | None = None
    bank_service_lapsed_hours: Decimal | None = None
    bank_overtime_hourly_amount: Decimal | None = None
    legacy_section_applicable: bool | None = None
    second_level_elements: tuple[SecondLevelElement, ...] = ()
    inail_rate: Decimal | InailCoverage | None = None
    second_level_rates: tuple[SecondLevelRate, ...] = ()
    seasonal_rate: Decimal | None = None
    platform_presented_on: date | None = None
    options: Mapping[str, str] = field(default_factory=FrozenDict[str, str])
    territorial_shares: Mapping[str, Decimal] = field(
        default_factory=FrozenDict[str, Decimal]
    )

    licensed_beds: int | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_int(
            self.licensed_beds,
            "EmployerProfile.licensed_beds",
            minimum=1,
            optional=True,
            feature=_FEATURE,
        )
        for name, value in normalised_fields(self).items():
            object.__setattr__(self, name, value)
