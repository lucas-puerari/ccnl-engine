"""Default cases of fixed-term, pension fund and multi-episode sickness facts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.events import (
    BoardTakenEvent,
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    PollingDutyEvent,
    SicknessEpisode,
    StandbyEvent,
    StandbyKind,
    TerminationTFREvent,
    WeatherStopDay,
    WeatherStopEvent,
)
from italian_payroll_engine.inputs import (
    CommissionFacts,
    ContributableHours,
    EmploymentPeriod,
    EmploymentSector,
    FixedTerm,
    InpsBaseYtd,
    NaspiExclusion,
    NoPensionFund,
    OpeningBalances,
    PensionFundEnrolment,
    PeriodState,
    Permanent,
    PublicEndOfService,
    TaxSector,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.integration.italian_payroll_engine.default.event.builders import (
    coop_sickness_cases,
)
from tests.integration.italian_payroll_engine.withholding.builders import paid_before
from tests.knowledge.italian_payroll_engine.period.builders import CONCIA_D2
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from italian_payroll_engine.event.types import WorkEvent


__all__ = ["fixed_term_cases"]

#: A first fixed-term contract with no exclusion of L. 92/2012 art. 2 c. 29.
_FIXED_TERM = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)


def fixed_term_cases[C](
    pair: Callable[[Employment, Employment, str], C],
) -> Mapping[str, tuple[C, ...]]:
    """Return the cases of the fixed-term facts, built with ``pair``.

    Returns:
        The cases keyed ``Type.field``.
    """
    stated = replace(CONCIA_D2, contract_type=_FIXED_TERM)
    return {
        "FixedTerm.renewals": (
            pair(
                stated,
                replace(
                    CONCIA_D2,
                    contract_type=FixedTerm(naspi_exclusion=NaspiExclusion.NONE),
                ),
                "renewals",
            ),
        ),
        "FixedTerm.naspi_exclusion": (
            pair(
                stated,
                replace(CONCIA_D2, contract_type=FixedTerm(renewals=0)),
                "naspi_exclusion",
            ),
        ),
    }


__all__ = ["pension_cases"]


def _cometa(young_member: bool | None) -> Employment:
    enrolment = PensionFundEnrolment(
        "COMETA", Decimal("0.012"), tfr_to_fund=True, young_member=young_member
    )
    return replace(
        CONCIA_D2,
        category=None,
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        pension_fund=enrolment,
    )


def _fonte_commercio(enrolled_on: date | None) -> Employment:
    enrolment = PensionFundEnrolment(
        "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=enrolled_on
    )
    return replace(
        CONCIA_D2,
        category=None,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        pension_fund=enrolment,
    )


def _fonte_dmo(support_contract: bool | None) -> Employment:
    enrolment = PensionFundEnrolment(
        "FONTE",
        Decimal("0.0055"),
        tfr_to_fund=True,
        support_contract=support_contract,
    )
    return replace(
        CONCIA_D2,
        category=None,
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        pension_fund=enrolment,
    )


def _byblos(erc_amount: Decimal | None) -> Employment:
    return replace(
        CONCIA_D2,
        category=None,
        ccnl_id="grafica-editoria-aieg",
        level_code="C1",
        seniority=new_hire(),
        employment_period=EmploymentPeriod(date(2019, 1, 1)),
        pension_fund=PensionFundEnrolment("BYBLOS", Decimal("0.01"), tfr_to_fund=True),
        erc_amount=erc_amount,
    )


def _previambiente(
    january: Callable[[Employment], PeriodInput], base: Decimal | None
) -> PeriodInput:
    """Return the March run: the CCNL tables start on 1 February 2026.

    Returns:
        The request of the March regular run.
    """
    enrolment = PensionFundEnrolment(
        "PREVIAMBIENTE", Decimal("0.013"), tfr_to_fund=True, conventional_base=base
    )
    employment = replace(
        CONCIA_D2,
        category=None,
        ccnl_id="igiene-ambientale-utilitalia",
        level_code="Q",
        pension_fund=enrolment,
    )
    request = january(employment)
    return replace(
        request, run=PayrollRun.regular(2026, 3), payment_date=date(2026, 3, 27)
    )


def _public(regime: PublicEndOfService | None) -> Employment:
    return replace(
        CONCIA_D2,
        category=None,
        ccnl_id="funzioni-centrali-aran",
        level_code="FUNZIONARI",
        sector=EmploymentSector.PUBLIC,
        employment_period=None,
        public_end_of_service=regime,
    )


def _public_employer(
    january: Callable[[Employment], PeriodInput], insured: bool | None
) -> PeriodInput:
    request = january(_public(PublicEndOfService.TFS))
    employer = replace(request.employer, public_life_insurance=insured)
    return replace(request, employer=employer)


def _rail_fund_employer(
    january: Callable[[Employment], PeriodInput], covered: bool | None
) -> PeriodInput:
    """Build a rail month with a stated or unknown fund coverage fact.

    Returns:
        A permanent rail worker's request for the given employer coverage.
    """
    rail = replace(
        CONCIA_D2,
        category=None,
        ccnl_id="trasporto-ferroviario-agens",
        level_code="D1",
    )
    request = january(rail)
    return replace(
        request,
        employer=replace(request.employer, solidarity_fund_covered=covered),
    )


def _small_terziario(
    january: Callable[[Employment], PeriodInput], reduced: bool | None
) -> PeriodInput:
    terziario = replace(
        CONCIA_D2,
        category=None,
        ccnl_id="commercio-confcommercio",
        level_code="5",
    )
    request = january(terziario)
    employer = replace(request.employer, headcount=Headcount(5), fis_reduction=reduced)
    return replace(request, employer=employer)


def _craft_firm(
    january: Callable[[Employment], PeriodInput], indotto: bool | None
) -> PeriodInput:
    """Return a run of a metalworking craft firm of 20 employees.

    Returns:
        The January run, the indotto given.
    """
    craft = replace(CONCIA_D2, ccnl_id="metalmeccanico-artigianato", level_code="3")
    request = january(craft)
    employer = replace(request.employer, headcount=Headcount(20), cigs_indotto=indotto)
    return replace(request, employer=employer)


def _consortium(
    january: Callable[[Employment], PeriodInput], exempt: bool | None
) -> PeriodInput:
    """Return a run of a land reclamation consortium, its CUAF exemption given.

    Returns:
        The January run of an operaio of level D100.
    """
    consortium = replace(
        CONCIA_D2, ccnl_id="consorzi-di-bonifica-snebi", level_code="D100"
    )
    request = january(consortium)
    employer = replace(request.employer, cuaf_exemption=exempt)
    return replace(request, employer=employer)


def _commercio_employer(
    january: Callable[[Employment], PeriodInput], in_force: bool | None
) -> PeriodInput:
    """Return a Commercio run whose level pays the terzo elemento nazionale.

    Returns:
        The January request with ``provincial_pay_element`` set to ``in_force``.
    """
    commercio = replace(
        CONCIA_D2,
        category=None,
        ccnl_id="commercio-confcommercio",
        level_code="4",
    )
    request = january(commercio)
    employer = replace(request.employer, provincial_pay_element=in_force)
    return replace(request, employer=employer)


def _unionalimentari_employer(
    january: Callable[[Employment], PeriodInput], premium: bool | None
) -> PeriodInput:
    """Return an Unionalimentari run whose level pays the EGR.

    Returns:
        The January request with ``second_level_premium`` set to ``premium``.
    """
    alimentari = replace(
        CONCIA_D2,
        category=None,
        ccnl_id="alimentari-pmi-unionalimentari",
        level_code="4",
    )
    request = january(alimentari)
    employer = replace(request.employer, second_level_premium=premium)
    return replace(request, employer=employer)


def _alimentari_employer(
    january: Callable[[Employment], PeriodInput], subsector: str | None
) -> PeriodInput:
    """Return an Alimentari run with overtime priced by the sub-sector bands.

    Returns:
        The January request with ``subsector`` stated or not.
    """
    alimentari = replace(
        CONCIA_D2,
        category=WorkerCategory.OPERAIO,
        ccnl_id="alimentari-federalimentare",
        level_code="4",
    )
    request = january(alimentari)
    employer = replace(request.employer, subsector=subsector)
    overtime = OvertimeEvent(
        event_date=date(2026, 1, 14), hours=Decimal(2), hourly_rate=Decimal(12)
    )
    facts = replace(request.facts, events=(overtime,))
    return replace(request, employer=employer, facts=facts)


def _logistica_employer(
    january: Callable[[Employment], PeriodInput], sector: TaxSector | None
) -> PeriodInput:
    """Return a Logistica run, a CCNL whose employers are in several INPS sectors.

    Returns:
        The January request with ``inps_sector`` set to ``sector``.
    """
    logistica = replace(
        CONCIA_D2,
        ccnl_id="logistica-trasporto-confetra",
        level_code="3S",
    )
    request = january(logistica)
    employer = replace(request.employer, inps_sector=sector)
    return replace(request, employer=employer)


def _operaio(
    january: Callable[[Employment], PeriodInput], hours: Decimal | None
) -> PeriodInput:
    employment = replace(
        CONCIA_D2,
        ccnl_id="edilizia-ance",
        level_code="2",
        category=WorkerCategory.OPERAIO,
        pension_fund=NoPensionFund(),
    )
    request = january(employment)
    worked = None if hours is None else ContributableHours(hours)
    return replace(
        request,
        facts=replace(
            request.facts,
            ordinary_hours_worked=worked,
            paid_holiday_days=PaidHolidayDays(0),
        ),
    )


def _extra(
    january: Callable[[Employment], PeriodInput], services: tuple[Decimal, ...]
) -> PeriodInput:
    """Build a Turismo extra paid by the national hourly rate.

    Returns:
        A January request of five hours, split by service or not.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="turismo-federalberghi",
        level_code="5",
        roles=frozenset({"extra"}),
        pension_fund=NoPensionFund(),
    )
    request = january(employment)
    worked = ContributableHours(Decimal(5), services=services)
    return replace(
        request,
        facts=replace(
            request.facts, ordinary_hours_worked=worked, hourly_pay_elements=Decimal(0)
        ),
    )


def _airport_presence(
    january: Callable[[Employment], PeriodInput],
    roles: frozenset[str],
    work_days: int,
    site_days: int | None,
) -> PeriodInput:
    """Build a sourced airport daily-allowance case with stated roles.

    Returns:
        A January request with independent work and site attendance counts.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="trasporto-aereo-assaeroporti",
        level_code="9",
        category=WorkerCategory.OPERAIO,
        roles=roles,
    )
    request = january(employment)
    return replace(
        request,
        facts=replace(
            request.facts, presence_days=work_days, site_presence_days=site_days
        ),
    )


def pension_cases[C](
    pair: Callable[[Employment, Employment, str], C],
    january: Callable[[Employment], PeriodInput],
    case: Callable[[PeriodInput, PeriodInput, str], C],
) -> Mapping[str, tuple[C, ...]]:
    """Return the cases of the enrolment and hours facts.

    Returns:
        The cases keyed ``Type.field``.
    """
    plain = _airport_presence(january, frozenset(), 20, None)
    airport = _airport_presence(january, frozenset({"airport_within_20km"}), 20, 20)
    operaio = _operaio(january, Decimal(160))
    eligible = january(
        replace(
            CONCIA_D2,
            ccnl_id="anas",
            level_code="B1",
            category=WorkerCategory.IMPIEGATO,
            roles=frozenset({"risk_duty"}),
        )
    )
    return {
        "PeriodFacts.allowance_eligible_days": (
            case(
                replace(
                    eligible, facts=replace(eligible.facts, allowance_eligible_days=8)
                ),
                eligible,
                "allowance_eligible_days",
            ),
        ),
        "PeriodFacts.presence_days": (
            case(
                plain,
                replace(plain, facts=replace(plain.facts, presence_days=None)),
                "presence_days",
            ),
        ),
        "PeriodFacts.site_presence_days": (
            case(
                airport,
                replace(airport, facts=replace(airport.facts, site_presence_days=None)),
                "site_presence_days",
            ),
        ),
        "PeriodFacts.paid_holiday_days": (
            case(
                operaio,
                replace(operaio, facts=replace(operaio.facts, paid_holiday_days=None)),
                "paid_holiday_days",
            ),
        ),
        "PeriodFacts.ordinary_hours_worked": (
            case(
                _operaio(january, Decimal(160)),
                _operaio(january, None),
                "ordinary_hours_worked",
            ),
        ),
        "ContributableHours.services": (
            case(
                _extra(january, (Decimal(5),)),
                _extra(january, ()),
                "ordinary_hours_worked",
            ),
        ),
        "Employment.erc_amount": (
            pair(_byblos(Decimal("412.50")), _byblos(None), "erc_amount"),
            pair(_byblos(Decimal(0)), _byblos(None), "erc_amount"),
        ),
        "PensionFundEnrolment.conventional_base": (
            case(
                _previambiente(january, Decimal("2077.84")),
                _previambiente(january, None),
                "conventional_base",
            ),
        ),
        "Employment.public_end_of_service": (
            pair(
                _public(PublicEndOfService.TFS), _public(None), "public_end_of_service"
            ),
        ),
        "EmployerProfile.cigs_indotto": (
            case(
                _craft_firm(january, True), _craft_firm(january, None), "cigs_indotto"
            ),
            case(
                _craft_firm(january, False), _craft_firm(january, None), "cigs_indotto"
            ),
        ),
        "EmployerProfile.solidarity_fund_covered": (
            case(
                _rail_fund_employer(january, True),
                _rail_fund_employer(january, None),
                "solidarity_fund_covered",
            ),
            case(
                _rail_fund_employer(january, False),
                _rail_fund_employer(january, None),
                "solidarity_fund_covered",
            ),
        ),
        "EmployerProfile.cuaf_exemption": (
            case(
                _consortium(january, True),
                _consortium(january, None),
                "cuaf_exemption",
            ),
            case(
                _consortium(january, False),
                _consortium(january, None),
                "cuaf_exemption",
            ),
        ),
        "EmployerProfile.fis_reduction": (
            case(
                _small_terziario(january, True),
                _small_terziario(january, None),
                "fis_reduction",
            ),
            case(
                _small_terziario(january, False),
                _small_terziario(january, None),
                "fis_reduction",
            ),
        ),
        "EmployerProfile.public_life_insurance": (
            case(
                _public_employer(january, True),
                _public_employer(january, None),
                "public_life_insurance",
            ),
            case(
                _public_employer(january, False),
                _public_employer(january, None),
                "public_life_insurance",
            ),
        ),
        "PensionFundEnrolment.young_member": (
            pair(_cometa(True), _cometa(None), "young_member"),
            pair(_cometa(False), _cometa(None), "young_member"),
        ),
        "PensionFundEnrolment.support_contract": (
            pair(_fonte_dmo(True), _fonte_dmo(None), "support_contract"),
            pair(_fonte_dmo(False), _fonte_dmo(None), "support_contract"),
        ),
        "PensionFundEnrolment.enrolled_on": (
            pair(
                _fonte_commercio(date(2026, 1, 1)),
                _fonte_commercio(None),
                "enrolled_on",
            ),
            pair(
                _fonte_commercio(date(2025, 6, 1)),
                _fonte_commercio(None),
                "enrolled_on",
            ),
        ),
    }


def employer_cases[C](
    january: Callable[[Employment], PeriodInput],
    case: Callable[[PeriodInput, PeriodInput, str], C],
) -> Mapping[str, tuple[C, ...]]:
    """Return the cases of the employer facts a CCNL level reads.

    Returns:
        The cases keyed ``Type.field``.
    """
    return {
        "EmployerProfile.provincial_pay_element": tuple(
            case(
                _commercio_employer(january, stated),
                _commercio_employer(january, None),
                "provincial_pay_element",
            )
            for stated in (False, True)
        ),
        "EmployerProfile.second_level_premium": tuple(
            case(
                _unionalimentari_employer(january, stated),
                _unionalimentari_employer(january, None),
                "second_level_premium",
            )
            for stated in (False, True)
        ),
        "EmployerProfile.subsector": tuple(
            case(
                _alimentari_employer(january, stated),
                _alimentari_employer(january, None),
                "subsector",
            )
            for stated in ("carni", "vini_liquori")
        ),
        "EmployerProfile.inps_sector": tuple(
            case(
                _logistica_employer(january, sector),
                _logistica_employer(january, None),
                "inps_sector",
            )
            for sector in (TaxSector.INDUSTRIA, TaxSector.TERZIARIO)
        ),
    }


__all__ = ["sickness_cases"]

_EMPLOYMENT = Employment(
    contract_type=Permanent(),
    ccnl_id="metalmeccanico-federmeccanica",
    level_code="C3",
    category=WorkerCategory.OPERAIO,
    seniority=new_hire(2025),
)


def _march(opening: PeriodState, *episodes: SicknessEpisode) -> PeriodInput:
    return PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=_EMPLOYMENT,
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=episodes),
        opening_state=opening,
    )


def _short_absences(fourth_exempt: bool | None) -> PeriodInput:
    """Return four two-day absences of March 2026, the fourth's exemption given.

    Returns:
        The March run; the fourth absence of at most five days is reduced
        unless exempt.
    """
    episodes = tuple(
        SicknessEpisode(
            f"S{day}",
            date(2026, 3, day),
            date(2026, 3, day + 1),
            short_absence_exempt=False if day < 23 else fourth_exempt,
        )
        for day in (2, 9, 16, 23)
    )
    return _march(PeriodState.zero(), *episodes)


def _sickness_import(known_from: date | None) -> PeriodInput:
    """Return March 2026 after an import of January and February.

    The worker was hired before 2026: without ``known_from`` the sickness
    of the three previous years is unknown.

    Returns:
        The March run with a twelve-day episode.
    """
    opening = PayrollEngine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            payments=paid_before(PayrollRun.regular(2026, 3)),
            sickness_known_from=known_from,
            inps_bases=(InpsBaseYtd(2026, other_employers=Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
        )
    )
    episode = SicknessEpisode("M", date(2026, 3, 2), date(2026, 3, 13))
    return _march(opening, episode)


def _long_sickness(stays: tuple[tuple[date, date], ...] | None) -> PeriodInput:
    """Return March 2026 of an episode past the 122 full-pay days of C3.

    The episode starts on 1 November 2025: from 3 March the days are paid
    at 80%, which a hospital stay could change.

    Returns:
        The March run, the stays given.
    """
    episode = SicknessEpisode(
        "LONG", date(2025, 11, 1), date(2026, 3, 20), hospital_stays=stays
    )
    return _march(PeriodState.zero(), episode)


def _airport_convalescence(
    convalescence: tuple[tuple[date, date], ...] | None,
) -> PeriodInput:
    """Return March 2026 of an Assaeroporti episode with a stay ending early.

    Returns:
        The March run of a level 9 worker, the convalescence given.
    """
    episode = SicknessEpisode(
        "CONV",
        date(2026, 3, 2),
        date(2026, 3, 20),
        hospital_stays=((date(2026, 3, 2), date(2026, 3, 5)),),
        convalescence=convalescence,
    )
    run = _march(PeriodState.zero(), episode)
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="trasporto-aereo-assaeroporti",
        level_code="9",
        category=WorkerCategory.OPERAIO,
    )
    return replace(run, employment=employment)


def _logistica_long(*, serious: bool | None) -> PeriodInput:
    """Return March 2026 of a Logistica episode past its 90 full-pay days.

    Returns:
        The March run of a level 3 worker sick since 1 November 2025.
    """
    episode = SicknessEpisode(
        "LOG", date(2025, 11, 1), date(2026, 3, 20), serious_illness=serious
    )
    run = _march(PeriodState.zero(), episode)
    employment = replace(
        _EMPLOYMENT, ccnl_id="logistica-trasporto-confetra", level_code="3"
    )
    return replace(run, employment=employment)


def _cinema_sickness(contributions: int | None) -> PeriodInput:
    """Return a ten-day episode of a film production impiegato.

    Returns:
        The March run, the daily contributions given.
    """
    episode = SicknessEpisode(
        "CIN", date(2026, 3, 2), date(2026, 3, 11), daily_contributions=contributions
    )
    run = _march(PeriodState.zero(), episode)
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="cinema-audiovisivi-industria",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
    )
    return replace(run, employment=employment)


def _fixed_term_sickness(worked: int | None) -> PeriodInput:
    """Return a five-day episode of a fixed-term worker, its days of work given.

    Returns:
        The March run; with 200 days of work before it the limit of D.L.
        463/1983 art. 5 leaves every day paid.
    """
    episode = SicknessEpisode(
        "FT", date(2026, 3, 9), date(2026, 3, 13), prior_worked_days=worked
    )
    run = _march(PeriodState.zero(), episode)
    employment = replace(
        _EMPLOYMENT,
        contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE),
    )
    return replace(run, employment=employment)


def _inps_base_sickness(base: InpsSicknessBase | None) -> PeriodInput:
    """Return a five-day episode of an operaio, the pay of February given.

    Returns:
        The March run; the INPS share needs the pay of the month before.
    """
    episode = SicknessEpisode("IB", date(2026, 3, 9), date(2026, 3, 13), inps_base=base)
    return _march(PeriodState.zero(), episode)


def _maternity(base: InpsSicknessBase | None) -> PeriodInput:
    """Return a March maternity leave of an impiegata, the February pay given.

    Returns:
        The March run; the indemnity needs the pay of the month before.
    """
    leave = MaternityLeaveEvent(
        date(2026, 3, 2), date(2026, 3, 31), maternity_base_pay=base
    )
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, category=WorkerCategory.IMPIEGATO)
    return replace(run, employment=employment, facts=PeriodFacts(events=(leave,)))


def _paternity(base: InpsSicknessBase | None) -> PeriodInput:
    """Return ten days of paternity leave in March of an impiegato.

    Returns:
        The March run; the indemnity needs the pay of the month before.
    """
    days = tuple(date(2026, 3, d) for d in (2, 3, 4, 5, 6, 9, 10, 11, 12, 13))
    leave = PaternityLeaveEvent(days, paternity_base_pay=base)
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, category=WorkerCategory.IMPIEGATO)
    return replace(run, employment=employment, facts=PeriodFacts(events=(leave,)))


def _violence(base: InpsSicknessBase | None) -> PeriodInput:
    """Return a week of gender-violence leave in March of an impiegata.

    Returns:
        The March run; the indemnity needs the pay of the month before.
    """
    days = tuple(date(2026, 3, d) for d in (2, 3, 4, 5, 6))
    leave = GenderViolenceLeaveEvent(days, violence_base_pay=base)
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, category=WorkerCategory.IMPIEGATO)
    return replace(run, employment=employment, facts=PeriodFacts(events=(leave,)))


def _medical_permit(base: InpsSicknessBase | None) -> PeriodInput:
    """Return four hours of medical permit in March of an impiegata.

    Returns:
        The March run; the indemnity needs the pay of the month before.
    """
    permit = DisabilityPermitEvent(
        (),
        (LeaveHours(date(2026, 3, 3), Decimal(4)),),
        kind=InsuredPermitKind.MEDICAL,
        permit_base_pay=base,
    )
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, category=WorkerCategory.IMPIEGATO)
    return replace(run, employment=employment, facts=PeriodFacts(events=(permit,)))


def _recall(military_pay: Decimal | None) -> PeriodInput:
    """Return March, the third month of a Commercio operaio's recall.

    Returns:
        The March run; past the two months at the whole pay the advanced
        indemnity needs the military treatment.
    """
    recall = MilitaryRecallEvent(date(2026, 1, 2), date(2026, 3, 31), military_pay)
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, ccnl_id="commercio-confcommercio", level_code="4")
    return replace(run, employment=employment, facts=PeriodFacts(events=(recall,)))


def _weather_stop(on_site: Decimal | None) -> PeriodInput:
    """Return a day of rain in March of an operaio of a building site.

    Returns:
        The March run; the rest of the pay the employer owes for the day
        needs the hours on the site.
    """
    stop = WeatherStopEvent((WeatherStopDay(date(2026, 3, 3), Decimal(8), on_site),))
    run = _march(PeriodState.zero())
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="edilizia-ance",
        level_code="3",
        category=WorkerCategory.OPERAIO,
    )
    facts = PeriodFacts(
        events=(stop,), ordinary_hours_worked=ContributableHours(Decimal(168))
    )
    return replace(run, employment=employment, facts=facts)


_FEBRUARY_PAY = InpsSicknessBase(Decimal("2158.26"), Decimal(0))
_MATERNITY_END = date(2023, 1, 1)


def _parental(base: InpsSicknessBase | None, ended: date | None) -> PeriodInput:
    """Return two weeks of parental leave in March of an impiegato.

    The child was born on 1 October 2022: only a maternity leave ended in
    2023 gives a month at 80%.

    Returns:
        The March run; the indemnity needs the pay of the month before and
        the end of the maternity leave.
    """
    leave = ParentalLeaveEvent(
        date(2026, 3, 2),
        date(2026, 3, 15),
        date(2022, 10, 1),
        ParentalLeaveTaken(0, 0, 0),
        ended,
        parental_base_pay=base,
    )
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, category=WorkerCategory.IMPIEGATO)
    return replace(run, employment=employment, facts=PeriodFacts(events=(leave,)))


def _parental_topup(prior: int | None) -> PeriodInput:
    """Return a parental run under a CCNL with an eligible day cap.

    Returns:
        The run with stated or unknown prior supplementation.
    """
    run = _parental(_FEBRUARY_PAY, _MATERNITY_END)
    leave = run.facts.events[0]
    assert isinstance(leave, ParentalLeaveEvent)
    employment = replace(run.employment, ccnl_id="autorimesse-ic35", level_code="C4")
    return replace(
        run,
        employment=employment,
        facts=PeriodFacts(events=(replace(leave, topped_up_days_before=prior),)),
    )


def _hourly_parental(
    base: InpsSicknessBase | None,
    ended: date | None,
    agreement: bool | None = False,
) -> PeriodInput:
    """Return two days of parental leave by the hour in March of an impiegato.

    The same child as :func:`_parental`, an average day of 8 hours, no
    company or territorial agreement unless ``agreement`` says otherwise.

    Returns:
        The March run; the indemnity needs the pay of the month before and
        the end of the maternity leave.
    """
    leave = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, d), Decimal(4)) for d in (2, 3, 4, 5)),
        date(2022, 10, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        protection_ended_on=ended,
        parental_base_pay=base,
        local_hourly_agreement=agreement,
    )
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, category=WorkerCategory.IMPIEGATO)
    return replace(run, employment=employment, facts=PeriodFacts(events=(leave,)))


def _hourly_topup(prior: Decimal | None) -> PeriodInput:
    """Return an hourly leave with a stated or unknown collective top-up history.

    Returns:
        A March run under a collective supplement, with the prior equivalent
        days supplied by the caller when known.
    """
    run = _hourly_parental(_FEBRUARY_PAY, _MATERNITY_END)
    leave = run.facts.events[0]
    assert isinstance(leave, HourlyParentalLeaveEvent)
    employment = replace(run.employment, ccnl_id="autorimesse-ic35", level_code="C4")
    return replace(
        run,
        employment=employment,
        facts=PeriodFacts(events=(replace(leave, topped_up_days_before=prior),)),
    )


def _notice(
    cause: TerminationCause | None,
    just: bool | None,
    withheld: bool | None = None,
) -> PeriodInput:
    """Return the March run of a C3 whose employment ends on 31 March.

    The act is received on 20 March; who owes the notice depends on how the
    employment ends and on its just cause.

    Returns:
        The March run with the notice not given.
    """
    period = EmploymentPeriod(date(2025, 1, 1), date(2026, 3, 31), cause, just)
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, employment_period=period)
    act = NoticeIndemnityEvent(date(2026, 3, 20), withheld_from_worker=withheld)
    return replace(run, employment=employment, facts=PeriodFacts(events=(act,)))


def _late_tfr(rate: str | None) -> PeriodInput:
    """Return the March run of a Commercio level 4 paying the TFR in June.

    Returns:
        The run, with the official rate of the interest given.
    """
    run = _march(PeriodState.zero())
    period = EmploymentPeriod(date(2025, 1, 1), date(2026, 3, 31))
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        category=None,
        roles=frozenset(),
        employment_period=period,
    )
    paid = TerminationTFREvent(
        date(2026, 3, 31),
        amount=Decimal(1500),
        separate_tax_rate=Decimal("0.23"),
        official_rate=None if rate is None else Decimal(rate),
    )
    return replace(
        run,
        payment_date=date(2026, 6, 14),
        employment=employment,
        facts=PeriodFacts(events=(paid,)),
    )


def _live_in(charged: bool | None) -> PeriodInput:
    """Return the March run of a Commercio level 4 lodged by the employer.

    Returns:
        The March run with the lodging of the month, its charge given.
    """
    run = _march(PeriodState.zero())
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        category=None,
        roles=frozenset(),
    )
    board = BoardTakenEvent(
        date(2026, 3, 1), live_in="lodging", live_in_charged=charged
    )
    return replace(run, employment=employment, facts=PeriodFacts(events=(board,)))


_FERIE = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(3))
_STUDY = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.ROL, Decimal(8))
_DISMISSED = NoticeIndemnityEvent(date(2026, 3, 31))
_OVERTIME = OvertimeEvent(date(2026, 3, 10), Decimal(10))


def _operatore(facts: PeriodFacts) -> PeriodInput:
    """Return the March run of a Commercio operatore di vendita, level OV1.

    A diaria left out adds a notice, no blocker; no commissions unless stated.

    Returns:
        The March run with ``facts``.
    """
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="commercio-confcommercio",
        level_code="OV1",
        category=None,
        roles=frozenset(),
    )
    if facts.commission is None:
        facts = replace(
            facts, commission=CommissionFacts(twelve_month_average=Decimal(0))
        )
    return replace(_march(PeriodState.zero()), employment=employment, facts=facts)


def _by_commission(
    field: str, *events: WorkEvent, stated: bool, kind: RunKind = RunKind.REGULAR
) -> PeriodInput:
    """Return a run of a Commercio level 4 paid by commission.

    Returns:
        The March run with ``events``, or the extra month ``kind``, every
        average stated but ``field`` when ``stated`` is false.
    """
    names = ("twelve_month_average", "year_average", "leave_amount", "notice_average")
    amounts = dict.fromkeys((*names, "half_year_average"), Decimal(800))
    if not stated:
        del amounts[field]
    run = _march(PeriodState.zero())
    ended = any(isinstance(e, NoticeIndemnityEvent) for e in events)
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        category=None,
        roles=frozenset(),
        employment_period=EmploymentPeriod(
            date(2018, 1, 1), date(2026, 3, 31), ended_by=TerminationCause.DISMISSAL
        )
        if ended
        else _EMPLOYMENT.employment_period,
    )
    run = replace(
        run,
        employment=employment,
        facts=PeriodFacts(events=events, commission=CommissionFacts(**amounts)),
    )
    if kind is RunKind.THIRTEENTH:
        december = PayrollRun.thirteenth(2026, 12)
        return replace(run, run=december, payment_date=date(2026, 12, 20))
    return run


def _called(travel_hours: Decimal | None) -> PeriodInput:
    """Return the June run of a worker called on a day of standby.

    Returns:
        The run, the hours of travel of the call given.
    """
    day = StandbyEvent(
        date(2026, 6, 9), StandbyKind.WORKED_DAY, Decimal(1), 1, travel_hours
    )
    return replace(
        _march(PeriodState.zero()),
        run=PayrollRun.regular(2026, 6),
        payment_date=date(2026, 6, 26),
        facts=PeriodFacts(events=(day,)),
    )


def _fined(absence: bool | None) -> PeriodInput:
    """Return the March run of an operatore fined 20.00.

    Returns:
        The run, the reason of the fine given.
    """
    fine = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(20), absence)
    return _operatore(PeriodFacts(events=(fine,)))


def _fined_absence(days: int | None) -> PeriodInput:
    """Return the March run of a hotel worker fined for an unjustified absence.

    Returns:
        The run, the days of the absence given.
    """
    fine = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(5), True, days)
    employment = replace(_EMPLOYMENT, ccnl_id="turismo-federalberghi", level_code="4")
    return replace(
        _march(PeriodState.zero()),
        employment=employment,
        facts=PeriodFacts(events=(fine,)),
    )


def _diaria_ferie(average: Decimal | None) -> PeriodInput:
    """Return the March run of an operatore with three days of ferie.

    Returns:
        The run, the average diaria given.
    """
    ferie = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(3))
    return _operatore(PeriodFacts(events=(ferie,), agreed_diaria_average=average))


def _diaria_days(days: Decimal | None) -> PeriodInput:
    """Return the March run of an operatore with an average diaria.

    Returns:
        The run, the days without the diaria that no event states given.
    """
    facts = PeriodFacts(agreed_diaria_average=Decimal(1000), agreed_diaria_days=days)
    return _operatore(facts)


def _shift_months(months: int | None) -> PeriodInput:
    """Return the tredicesima of a Chimica D1 on the 3x7.

    Returns:
        The December run, the months on shifts given.
    """
    run = _operatore(PeriodFacts())
    return replace(
        run,
        facts=PeriodFacts(thirteenth_shift_months=months),
        run=PayrollRun.thirteenth(2026, 12),
        payment_date=date(2026, 12, 18),
        employment=replace(
            run.employment,
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code="D1",
            roles=frozenset({"turno_3x7"}),
        ),
    )


def _ferie_share(share: Decimal | None) -> PeriodInput:
    """Return the March run of a night worker of the textile crafts on ferie.

    Returns:
        The run, the part of the year at night given.
    """
    ferie = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(5))
    run = _operatore(PeriodFacts())
    return replace(
        run,
        facts=PeriodFacts(events=(ferie,), ferie_shift_share=share),
        employment=replace(
            run.employment,
            ccnl_id="tessile-moda-artigianato-confartigianato",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            roles=frozenset({"lavoro_notturno"}),
        ),
    )


def _june_shift_months(months: int | None) -> PeriodInput:
    """Return the quattordicesima of a D of the Lubrificanti on the 3x7.

    Returns:
        The June run, the months on shifts given.
    """
    run = _shift_months(None)
    return replace(
        run,
        run=PayrollRun.fourteenth(2026, 6),
        payment_date=date(2026, 6, 30),
        facts=PeriodFacts(fourteenth_shift_months=months),
        employment=replace(run.employment, level_code="D"),
        employer=replace(run.employer, subsector="lubrificanti"),
    )


def _piecework_average(average: Decimal | None) -> PeriodInput:
    """Return the March run of a pieceworker of Federmeccanica, two days ill.

    Returns:
        The run, the average hourly profit given.
    """
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"cottimista"}),
    )
    illness = SicknessEpisode("E1", date(2026, 3, 9), date(2026, 3, 10))
    return replace(
        _march(PeriodState.zero()),
        employment=employment,
        facts=PeriodFacts(events=(illness,), piecework_hourly_average=average),
    )


def _shift_average(average: Decimal | None) -> PeriodInput:
    """Return the tredicesima of an Unimatica level 5 on ten shifts a week.

    Returns:
        The December run, the average of the shift premiums given.
    """
    return replace(
        _march(PeriodState.zero()),
        run=PayrollRun.thirteenth(2026, 12),
        payment_date=date(2026, 12, 18),
        employment=replace(
            _EMPLOYMENT,
            ccnl_id="informatica-pmi-unimatica",
            level_code="5",
            category=WorkerCategory.OPERAIO,
            roles=frozenset(),
            weekly_shifts=10,
        ),
        facts=PeriodFacts(shift_premium_average=average),
    )


def _presence_average(average: Decimal | None) -> PeriodInput:
    """Return the tredicesima of an ASSIV guard on night road patrols.

    Returns:
        The December run, the average of the daily allowances given.
    """
    run = _shift_average(None)
    guard = replace(
        run.employment,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        roles=frozenset({"gpg_night_road"}),
        weekly_shifts=None,
    )
    facts = PeriodFacts(thirteenth_presence_average=average)
    return replace(run, employment=guard, facts=facts)


def _supplementary_average(average: Decimal | None) -> PeriodInput:
    """Return an ASSIV run with elected plain supplementary hours.

    Returns:
        The run with a stated deferred average, or without it.
    """
    run = _presence_average(None)
    hour = OvertimeEvent(
        date(2026, 12, 8),
        Decimal(1),
        kind=OvertimeKind.SUPPLEMENTARY,
        multiplier=Decimal("1.00"),
    )
    return replace(
        run,
        facts=PeriodFacts(events=(hour,), supplementary_average=average),
    )


def _ferie_allowance(total: Decimal | None) -> PeriodInput:
    """Return a local authority run of March 2027 with five days of ferie.

    Returns:
        The run with the allowances of 2026 given, or without them.
    """
    run = _shift_average(None)
    clerk = replace(
        run.employment,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset(),
        weekly_shifts=None,
    )
    ferie = LeaveTakenEvent(date(2027, 3, 8), LeaveBucket.FERIE, Decimal(5))
    return replace(
        run,
        run=PayrollRun.regular(2027, 3),
        payment_date=date(2027, 3, 27),
        employment=clerk,
        facts=PeriodFacts(events=(ferie,), prior_year_work_allowances=total),
    )


def _polling_duty(rest: bool | None) -> PeriodInput:
    """Return the March run of a Commercio level 4 at a polling station.

    Returns:
        The March run with a Sunday of electoral duty, paid, rested or
        neither stated.
    """
    run = _live_in(None)
    duty = PollingDutyEvent((date(2026, 3, 22),), compensatory_rest=rest)
    return replace(run, facts=PeriodFacts(events=(duty,)))


def _bank_dismissal(ground: DismissalGround | None) -> PeriodInput:
    """Return the March run of an ABI 3A1 dismissed on 31 March.

    ABI sets the notice of a dismissal by its ground (allegato 6).

    Returns:
        The March run with the notice not given.
    """
    period = EmploymentPeriod(
        date(2025, 1, 1),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
        False,
        dismissal_ground=ground,
    )
    run = _march(PeriodState.zero())
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="bancari-abi",
        level_code="3A1",
        category=WorkerCategory.IMPIEGATO,
        employment_period=period,
    )
    events = (NoticeIndemnityEvent(date(2026, 3, 20)),)
    return replace(run, employment=employment, facts=PeriodFacts(events=events))


def _bank_resignation(retirement: bool | None) -> PeriodInput:
    """Use a certified just-cause resignation to exercise art. 88(4-5).

    Returns:
        The ABI notice run with the given certification, or without it.
    """
    run = _bank_dismissal(None)
    ended = date(2026, 3, 31)
    period = EmploymentPeriod(
        date(2025, 1, 1), ended, TerminationCause.RESIGNATION, True
    )
    event = NoticeIndemnityEvent(ended, retirement_conditions_met=retirement)
    return replace(
        run,
        employment=replace(run.employment, employment_period=period),
        facts=PeriodFacts(events=(event,)),
    )


def _ced_resignation(hours: Decimal | None) -> PeriodInput:
    """Return the March run of a CED level 3 resigning on 31 March.

    CED lengthens a resignation notice after training (art. 194).

    Returns:
        The March run with the notice not given.
    """
    period = EmploymentPeriod(
        date(2025, 1, 1),
        date(2026, 3, 31),
        TerminationCause.RESIGNATION,
        False,
        training_hours=hours,
    )
    run = _march(PeriodState.zero())
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="ced-assoced",
        level_code="3",
        category=WorkerCategory.IMPIEGATO,
        employment_period=period,
    )
    events = (NoticeIndemnityEvent(date(2026, 3, 31)),)
    return replace(run, employment=employment, facts=PeriodFacts(events=events))


def _loyalty_dismissal(disciplinary: bool | None) -> PeriodInput:
    """Return a vested clerical loyalty award in an October closing run.

    Returns:
        The termination run with or without its disciplinary-dismissal fact.
    """
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="edilizia-artigianato-cna",
        level_code="7",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            date(2000, 4, 15),
            date(2026, 10, 14),
            TerminationCause.DISMISSAL,
            disciplinary_dismissal=disciplinary,
        ),
    )
    return replace(
        _march(PeriodState.zero()),
        run=PayrollRun(RunKind.TERMINATION, 10, 2026),
        payment_date=date(2026, 10, 27),
        employment=employment,
    )


def _sugar_incapacity(incapacity: bool | None) -> PeriodInput:
    """Return a sugar operaio dismissed after 24 whole years, in March.

    Returns:
        The termination run with or without its permanent-incapacity fact.
    """
    employment = replace(
        _EMPLOYMENT,
        ccnl_id="alimentari-federalimentare",
        level_code="6",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2001, 4, 15),
            date(2026, 3, 31),
            TerminationCause.DISMISSAL,
            permanent_incapacity=incapacity,
        ),
    )
    run = _march(PeriodState.zero())
    return replace(
        run,
        run=PayrollRun(RunKind.TERMINATION, 3, 2026),
        employer=replace(run.employer, subsector="saccarifero"),
        employment=employment,
    )


def _extraordinary(last_pay: Decimal | None) -> PeriodInput:
    """Return two weeks of extraordinary leave in March of an impiegato.

    Returns:
        The March run; the indemnity needs the last pay before the leave.
    """
    leave = ExtraordinaryLeaveEvent(date(2026, 3, 2), date(2026, 3, 15), last_pay)
    run = _march(PeriodState.zero())
    employment = replace(_EMPLOYMENT, category=WorkerCategory.IMPIEGATO)
    return replace(run, employment=employment, facts=PeriodFacts(events=(leave,)))


def _florovivaisti_sickness(
    recognized: bool | None, wage: Decimal | None
) -> PeriodInput:
    """Return a five-day permanent-worker episode requiring both supplement facts.

    Returns:
        The March run with a hypothetical contractual daily wage as of
        February 1, or without that wage.
    """
    episode = SicknessEpisode(
        "sick",
        date(2026, 3, 2),
        date(2026, 3, 6),
        inps_recognized=recognized,
        contractual_daily_wage_by_year=None if wage is None else {2026: wage},
    )
    run = _march(PeriodState.zero(), episode)
    return replace(
        run,
        employment=replace(
            _EMPLOYMENT,
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area1",
        ),
        employer=replace(run.employer, subsector="florovivaisti"),
    )


def _coop_fund_sickness(member: bool | None) -> PeriodInput:
    """Return a five-day episode of a cooperative agricola operaio.

    Returns:
        The March run of an employer that states, or does not, whether a
        cassa extra legem pays the integration of art. 63.
    """
    episode = SicknessEpisode(
        "sick",
        date(2026, 3, 2),
        date(2026, 3, 6),
        inps_recognized=True,
        contractual_daily_wage_by_year={2026: Decimal(80)},
    )
    run = _march(PeriodState.zero(), episode)
    return replace(
        run,
        employment=replace(
            _EMPLOYMENT, ccnl_id="cooperative-consorzi-agricoli", level_code="5"
        ),
        employer=replace(run.employer, extra_legem_fund_member=member),
    )


def sickness_cases[C](
    case: Callable[..., C],
) -> Mapping[str, tuple[C, ...]]:
    """Return the cases of the sickness facts, built with ``case``.

    Returns:
        The cases keyed ``Type.field``.
    """
    return {
        "SicknessEpisode.inps_recognized": (
            case(
                _florovivaisti_sickness(True, Decimal(80)),
                _florovivaisti_sickness(None, Decimal(80)),
                "inps_recognized",
            ),
        ),
        **coop_sickness_cases(case, _coop_fund_sickness),
        "SicknessEpisode.contractual_daily_wage_by_year": (
            case(
                _florovivaisti_sickness(True, Decimal(80)),
                _florovivaisti_sickness(True, None),
                "contractual_daily_wage_by_year",
            ),
        ),
        "SicknessEpisode.short_absence_exempt": (
            case(
                _short_absences(False),
                _short_absences(None),
                "short_absence_exempt",
            ),
        ),
        "SicknessEpisode.hospital_stays": (
            case(
                _long_sickness(()),
                _long_sickness(None),
                "hospital_stays",
            ),
        ),
        "SicknessEpisode.convalescence": (
            case(
                _airport_convalescence(()),
                _airport_convalescence(None),
                "convalescence",
            ),
        ),
        "SicknessEpisode.daily_contributions": (
            case(_cinema_sickness(120), _cinema_sickness(None), "daily_contributions"),
        ),
        "SicknessEpisode.serious_illness": (
            case(
                _logistica_long(serious=False),
                _logistica_long(serious=None),
                "serious_illness",
            ),
        ),
        "SicknessEpisode.inps_base": (
            case(
                _inps_base_sickness(
                    InpsSicknessBase(Decimal("2158.26"), Decimal(0), paid_days=24)
                ),
                _inps_base_sickness(None),
                "inps_base",
            ),
        ),
        "InpsSicknessBase.paid_days": (
            case(
                _inps_base_sickness(
                    InpsSicknessBase(Decimal("2158.26"), Decimal(0), paid_days=24)
                ),
                _inps_base_sickness(InpsSicknessBase(Decimal("2158.26"), Decimal(0))),
                "inps_base",
            ),
        ),
        "MaternityLeaveEvent.maternity_base_pay": (
            case(
                _maternity(InpsSicknessBase(Decimal("2158.26"), Decimal(0))),
                _maternity(None),
                "maternity_base_pay",
            ),
        ),
        "DisabilityPermitEvent.permit_base_pay": (
            case(
                _medical_permit(InpsSicknessBase(Decimal("2158.26"), Decimal(0))),
                _medical_permit(None),
                "permit_base_pay",
            ),
        ),
        "PaternityLeaveEvent.paternity_base_pay": (
            case(
                _paternity(InpsSicknessBase(Decimal("2158.26"), Decimal(0))),
                _paternity(None),
                "paternity_base_pay",
            ),
        ),
        "GenderViolenceLeaveEvent.violence_base_pay": (
            case(
                _violence(InpsSicknessBase(Decimal("2158.26"), Decimal(0))),
                _violence(None),
                "violence_base_pay",
            ),
        ),
        "MilitaryRecallEvent.military_pay": (
            case(_recall(Decimal(1000)), _recall(None), "military_pay"),
        ),
        "WeatherStopDay.on_site": (
            case(_weather_stop(Decimal(0)), _weather_stop(None), "on_site"),
        ),
        "ParentalLeaveEvent.parental_base_pay": (
            case(
                _parental(_FEBRUARY_PAY, _MATERNITY_END),
                _parental(None, _MATERNITY_END),
                "parental_base_pay",
            ),
        ),
        "ParentalLeaveEvent.topped_up_days_before": (
            case(
                _parental_topup(0),
                _parental_topup(None),
                "topped_up_days_before",
            ),
        ),
        "ParentalLeaveEvent.protection_ended_on": (
            case(
                _parental(_FEBRUARY_PAY, _MATERNITY_END),
                _parental(_FEBRUARY_PAY, None),
                "protection_ended_on",
            ),
        ),
        "HourlyParentalLeaveEvent.parental_base_pay": (
            case(
                _hourly_parental(_FEBRUARY_PAY, _MATERNITY_END),
                _hourly_parental(None, _MATERNITY_END),
                "parental_base_pay",
            ),
        ),
        "HourlyParentalLeaveEvent.topped_up_days_before": (
            case(
                _hourly_topup(Decimal(0)),
                _hourly_topup(None),
                "topped_up_days_before",
            ),
        ),
        "HourlyParentalLeaveEvent.protection_ended_on": (
            case(
                _hourly_parental(_FEBRUARY_PAY, _MATERNITY_END),
                _hourly_parental(_FEBRUARY_PAY, None),
                "protection_ended_on",
            ),
        ),
        "HourlyParentalLeaveEvent.local_hourly_agreement": (
            case(
                _hourly_parental(_FEBRUARY_PAY, _MATERNITY_END),
                _hourly_parental(_FEBRUARY_PAY, _MATERNITY_END, None),
                "local_hourly_agreement",
            ),
        ),
        "EmploymentPeriod.ended_by": (
            case(
                _notice(TerminationCause.DISMISSAL, False),
                _notice(None, None),
                "ended_by",
            ),
        ),
        "TerminationTFREvent.official_rate": (
            case(_late_tfr("0.02"), _late_tfr(None)),
        ),
        "NoticeIndemnityEvent.withheld_from_worker": (
            case(
                _notice(TerminationCause.RESIGNATION, False, True),
                _notice(TerminationCause.RESIGNATION, False, None),
                "withheld_from_worker",
            ),
        ),
        "NoticeIndemnityEvent.retirement_conditions_met": (
            case(
                _bank_resignation(False),
                _bank_resignation(None),
            ),
        ),
        "StandbyEvent.travel_hours": (
            case(_called(Decimal(1)), _called(None), "travel_hours"),
        ),
        "DisciplinaryFineEvent.unjustified_absence": (
            case(_fined(True), _fined(None)),
        ),
        "CommissionFacts.twelve_month_average": (
            case(
                _by_commission("twelve_month_average", _STUDY, stated=True),
                _by_commission("twelve_month_average", _STUDY, stated=False),
                "twelve_month_average",
            ),
        ),
        "CommissionFacts.year_average": (
            case(
                _by_commission("year_average", stated=True, kind=RunKind.THIRTEENTH),
                _by_commission("year_average", stated=False, kind=RunKind.THIRTEENTH),
                "year_average",
            ),
        ),
        "CommissionFacts.leave_amount": (
            case(
                _by_commission("leave_amount", _FERIE, stated=True),
                _by_commission("leave_amount", _FERIE, stated=False),
                "leave_amount",
            ),
        ),
        "CommissionFacts.notice_average": (
            case(
                _by_commission("notice_average", _DISMISSED, stated=True),
                _by_commission("notice_average", _DISMISSED, stated=False),
                "notice_average",
            ),
        ),
        "CommissionFacts.half_year_average": (
            case(
                _by_commission("half_year_average", _OVERTIME, stated=True),
                _by_commission("half_year_average", _OVERTIME, stated=False),
                "half_year_average",
            ),
        ),
        "DisciplinaryFineEvent.absence_days": (
            case(_fined_absence(2), _fined_absence(None)),
        ),
        "PeriodFacts.agreed_diaria_average": (
            case(_diaria_ferie(Decimal(1000)), _diaria_ferie(None)),
        ),
        "PeriodFacts.piecework_hourly_average": (
            case(_piecework_average(Decimal("1.50")), _piecework_average(None)),
        ),
        "PeriodFacts.agreed_diaria_days": (
            case(_diaria_days(Decimal(2)), _diaria_days(None)),
        ),
        "PeriodFacts.shift_premium_average": (
            case(
                _shift_average(Decimal("191.36")),
                _shift_average(None),
                "shift_premium_average",
            ),
        ),
        "PeriodFacts.supplementary_average": (
            case(_supplementary_average(Decimal("8.49")), _supplementary_average(None)),
        ),
        "PeriodFacts.prior_year_work_allowances": (
            case(_ferie_allowance(Decimal(1200)), _ferie_allowance(None)),
        ),
        "PeriodFacts.thirteenth_presence_average": (
            case(
                _presence_average(Decimal("56.10")),
                _presence_average(None),
                "thirteenth_presence_average",
            ),
        ),
        "PeriodFacts.thirteenth_shift_months": (
            case(_shift_months(6), _shift_months(None)),
        ),
        "PeriodFacts.ferie_shift_share": (
            case(_ferie_share(Decimal("0.5")), _ferie_share(None)),
        ),
        "PeriodFacts.fourteenth_shift_months": (
            case(_june_shift_months(6), _june_shift_months(None)),
        ),
        "BoardTakenEvent.live_in_charged": tuple(
            case(_live_in(charged), _live_in(None), "live_in_charged")
            for charged in (False, True)
        ),
        "PollingDutyEvent.compensatory_rest": tuple(
            case(_polling_duty(rest), _polling_duty(None), "compensatory_rest")
            for rest in (False, True)
        ),
        "EmploymentPeriod.just_cause": (
            case(
                _notice(TerminationCause.DISMISSAL, False),
                _notice(TerminationCause.DISMISSAL, None),
                "just_cause",
            ),
        ),
        "EmploymentPeriod.disciplinary_dismissal": (
            case(
                _loyalty_dismissal(False),
                _loyalty_dismissal(None),
                "disciplinary_dismissal",
            ),
        ),
        "EmploymentPeriod.dismissal_ground": (
            case(
                _bank_dismissal(DismissalGround.JUSTIFIED_REASON),
                _bank_dismissal(None),
                "dismissal_ground",
            ),
        ),
        "EmploymentPeriod.training_hours": (
            case(
                _ced_resignation(Decimal(0)),
                _ced_resignation(None),
                "training_hours",
            ),
        ),
        "EmploymentPeriod.permanent_incapacity": (
            case(
                _sugar_incapacity(True),
                _sugar_incapacity(None),
                "permanent_incapacity",
            ),
        ),
        "ExtraordinaryLeaveEvent.last_fixed_pay": (
            case(
                _extraordinary(Decimal("2158.26")),
                _extraordinary(None),
                "last_fixed_pay",
            ),
        ),
        "SicknessEpisode.prior_worked_days": (
            case(
                _fixed_term_sickness(200),
                _fixed_term_sickness(None),
                "prior_worked_days",
            ),
        ),
        "OpeningBalances.sickness_known_from": (
            case(
                _sickness_import(date(2023, 1, 1)),
                _sickness_import(None),
                "sickness_known_from",
            ),
        ),
    }
