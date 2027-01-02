"""Pairs of requests: a defaulted public field stated, and left to its default.

Every ``requires_fact`` field of
:mod:`italian_payroll_engine.default.policies` has a
:class:`DefaultCase` in :data:`DEFAULT_CASES` or a reason not to, as
``test_policies_default_registry_coverage.py`` checks.
Each case is the explicit Concia D2 of 2026
(:mod:`tests.knowledge.italian_payroll_engine.period.builders`)
with one field changed: ``true`` states the fact, ``default`` leaves the field
to its default; ``tests/integration/italian_payroll_engine/api/test_default_facts.py``
runs both.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING, Any, cast

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    TaxYearPlan,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    AbsenceEvent,
    AgriculturalDays,
    ArrearsEvent,
    BonusEvent,
    ExtraordinaryLeaveEvent,
    NightShiftEvent,
    NoticeIndemnityEvent,
    PeriodId,
    SicknessEpisode,
    TerminationTFREvent,
)
from italian_payroll_engine.inputs import (
    AnnualAttendance,
    Apprentice,
    ContributableHours,
    CurrentYearTaxFacts,
    Dependent,
    DependentRelationship,
    EarnedIncrements,
    EmploymentPeriod,
    FamilyComposition,
    FixedTerm,
    HomeWorkFacts,
    InpsBaseYtd,
    NaspiCase,
    NaspiExclusion,
    NoPensionFund,
    OpeningBalances,
    PensionFundEnrolment,
    PeriodState,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    ServiceLodging,
    TerminationCause,
    TfrFundBalance,
    TfrQuotaYtd,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from tests.integration.italian_payroll_engine.default.event.builders import (
    absence_cases,
    child_sickness_cases,
    exam_day_cases,
    monthly_supplementary_cases,
)
from tests.integration.italian_payroll_engine.default.event.comparators import (
    comparator_cases,
)
from tests.integration.italian_payroll_engine.default.fact.builders import (
    employer_cases,
    fixed_term_cases,
    pension_cases,
    sickness_cases,
)
from tests.integration.italian_payroll_engine.family.builders import (
    declared_dependent,
)
from tests.knowledge.italian_payroll_engine.balance.builders import (
    fresh_tax_year,
)
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    EMPLOYER,
    FACTS,
    competence_year,
    regular_run,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.events import WorkEvent

__all__ = [
    "DEFAULT_CASES",
    "DefaultCase",
    "Request",
]

type Request = PeriodInput | CompetenceYearPlan | TaxYearPlan


@dataclass(frozen=True)
class DefaultCase:
    """One field stated and left to its default, all else equal.

    Attributes:
        true: The request stating the fact.
        default: The same request with the field left to its default.
        names: Detail of the blocker the default adds and the fact lacks,
            ``None`` when the scenario does not reach a branch the fact
            decides (the property alone is checked).
        engine: Optional engine with an in-memory agreement rule for this pair.
    """

    true: Request
    default: Request
    names: str | None = None
    engine: PayrollEngine | None = None


def _uniontessile_june(paid: Decimal | None) -> PeriodInput:
    """Set or omit only the worker's qualifying second-level pay.

    Returns:
        The June Uniontessile run in which the EUR 110 award falls due.
    """
    worker = replace(
        CONCIA_D2,
        ccnl_id="tessile-pmi-uniontessile",
        level_code="5",
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    return replace(
        regular_run(
            6,
            employment=worker,
            facts=replace(FACTS, qualifying_second_level_paid=paid),
        ),
        employer=replace(EMPLOYER, second_level_premium=True),
    )


def _reduced_thirteenth(lost: Decimal | None) -> PeriodInput:
    """School extra month with or without the earlier reduced-pay fact.

    Returns:
        The December thirteenth request of the same employee.
    """
    worker = replace(
        CONCIA_D2,
        ccnl_id="istruzione-ricerca-aran",
        level_code="ASSISTENTE",
        category=WorkerCategory.IMPIEGATO,
    )
    return replace(
        regular_run(
            12, employment=worker, facts=replace(FACTS, thirteenth_reduced_ratei=lost)
        ),
        run=PayrollRun.thirteenth(2026, 12),
    )


def _january(
    employment: Employment = CONCIA_D2,
    *,
    events: tuple[WorkEvent, ...] = (),
    family: FamilyComposition | None = None,
) -> PeriodInput:
    """Return the January run of a hire on 1 January: the zero state is a fact.

    Returns:
        The request with every other fact explicit.
    """
    facts = FACTS if family is None else replace(FACTS, family_composition=family)
    return regular_run(
        1,
        employment=employment,
        facts=facts,
        events=events,
        opening_state=PeriodState.zero(),
    )


def _edilizia_operaio(province: str | None) -> PeriodInput:
    """Build the January run of an ANCE operaio of level 2 in a province.

    Milano prices every element of its table in January 2026 (21 days for
    the daily mensa and trasporto); no province leaves them out.

    Returns:
        The run with 168 ordinary hours and no eligible holiday.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="edilizia-ance",
        level_code="2",
        category=WorkerCategory.OPERAIO,
    )
    facts = replace(
        FACTS,
        ordinary_hours_worked=ContributableHours(Decimal(168)),
        paid_holiday_days=PaidHolidayDays(0),
        presence_days=21,
        work_province=province,
    )
    return replace(_january(employment), facts=facts)


def _saturday_absence(week_days: int | None) -> PeriodInput:
    """Build the January run of Commercio VII without pay on the 16th and 17th.

    The month pays less than the INPS minimum; Friday and Saturday are one
    day of a week of five and two of a week of six.

    Returns:
        The run with the days of the week, or without them.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="commercio-confcommercio",
        level_code="7",
        full_time_week_days=week_days,
    )
    absence = AbsenceEvent(
        date(2026, 1, 16),
        Decimal(16),
        end_date=date(2026, 1, 17),
        suspends_accrual=False,
        no_pay_due=True,
        working_days=2,
    )
    return _january(employment, events=(absence,))


def _panificazione(province: str | None) -> PeriodInput:
    """Build the January run of a panificazione operaio of level A2.

    Milano is outside the Veneto table: no element, no issue; no province
    adds the provisional notice ``work_province``, no blocker.

    Returns:
        The run with every other fact explicit.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="panificazione-artigianato-confartigianato",
        level_code="A2",
        category=WorkerCategory.OPERAIO,
    )
    run = _january(employment)
    return replace(run, facts=replace(run.facts, work_province=province))


#: The lifts of the building with the on-call duty a full-time contract includes.
_ON_CALL = {"on_call": Decimal(1), "lifts": Decimal(2)}


_TEACHER = replace(
    CONCIA_D2,
    ccnl_id="scuole-materne-fism",
    level_code="VI",
    category=None,
    roles=frozenset(),
)


def _dismissed_on_call(worked: Decimal | None) -> PeriodInput:
    """Build the January run of an intermittent teacher FISM lets go.

    Returns:
        The run whose notice is a tenth of the hours ``worked`` in a year.
    """
    ended = date(2026, 1, 31)
    employment = replace(
        _TEACHER,
        roles=frozenset({"lavoro_intermittente"}),
        employment_period=EmploymentPeriod(
            date(2024, 1, 1), ended, TerminationCause.DISMISSAL, just_cause=False
        ),
    )
    act = NoticeIndemnityEvent(ended, hours_worked_last_year=worked)
    return _january(employment, events=(act,))


def _portieri(
    lodging: ServiceLodging | None, tasks: dict[str, Decimal] | None = None
) -> PeriodInput:
    """Build the January run of a Portieri A2 with a service lodging.

    The lodging stated in full adds its fringe benefit; one left out, or
    without its rendita or expenses, adds the non-blocking notice
    ``service_lodging``, no blocker.  So does the notice of the tasks left
    unstated.

    Returns:
        The run with every other fact explicit.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="portieri-fabbricati-confedilizia",
        level_code="A2",
        category=None,
        service_lodging=lodging,
        assigned_tasks=tasks,
    )
    return _january(employment)


def _old_service(keeps: bool | None) -> PeriodInput:
    """Build a run hired in 1995 with a service recognised from 1980.

    The element of 1983 of Unionchimica (art. 22) is for who was in service by 5
    February 1987: the recognised service alone does not say whether it was.

    Returns:
        The request with the fact stated, or left to its default.
    """
    return _january(
        Employment(
            ccnl_id="chimica-affini-pmi-unionchimica",
            level_code="F",
            contract_type=Permanent(),
            category=WorkerCategory.IMPIEGATO,
            seniority=SeniorityFact.since(
                date(1980, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            employment_period=EmploymentPeriod(date(1995, 1, 1)),
            legacy_pay_element=keeps,
        )
    )


def _domestic(pattern: WorkPattern | None) -> PeriodInput:
    """Return the January run of an hourly domestic worker (art. 16 c. 2).

    Returns:
        The run with every other fact explicit.
    """
    hours = WeeklyHours(Decimal(40))
    employment = replace(
        CONCIA_D2,
        ccnl_id="lavoro-domestico-non-convivente",
        level_code="BS",
        weekly_hours=hours,
        full_time_weekly_hours=hours,
        work_pattern=pattern,
    )
    run = _january(employment)
    worked = ContributableHours(Decimal(173))
    return replace(run, facts=replace(run.facts, contributable_hours=worked))


_MONDAY_TO_FRIDAY = WorkPattern(
    weekday_hours=tuple(Decimal(h) for h in (8, 8, 8, 8, 8, 0, 0))
)

_LODGING = ServiceLodging(
    heating="central",  # type: ignore[arg-type]
    cadastral_income=Decimal(600),
    employer_expenses=Decimal(1200),
)


def _par_expiry(elements: Decimal | None) -> PeriodInput:
    """Build a run with ten hours of PAR left at their expiry.

    Returns:
        The December run with the caller's hourly elements fact.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="metalmeccanico-confapi",
        level_code="5",
        category=None,
        seniority=None,
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
    )
    opening = PeriodState.zero()
    balance = LeaveBalance(LeaveBucket.ROL, 2025, Decimal(120), Decimal(0))
    return replace(
        _january(employment),
        run=PayrollRun.regular(2027, 12),
        payment_date=date(2027, 12, 27),
        opening_state=replace(
            opening, accrual=replace(opening.accrual, leave=LeaveAccount((balance,)))
        ),
        facts=replace(FACTS, hourly_pay_elements=elements),
    )


def _service_percentage(received: Decimal | None) -> PeriodInput:
    """Build the January run of a waiter paid by the service percentage.

    Returns:
        The run with every other fact explicit.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="pubblici-esercizi-fipe-angem",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"percentualista"}),
    )
    facts = replace(
        FACTS, service_percentage_pay=received, paid_holiday_days=PaidHolidayDays(2)
    )
    return replace(_january(employment), facts=facts)


def _home_work(work: HomeWorkFacts | None) -> PeriodInput:
    """Build the January run of a home worker of the Area comunicazione.

    Returns:
        The run with every other fact explicit.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="comunicazione-artigianato-confartigianato",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"lavorante_a_domicilio"}),
    )
    facts = replace(FACTS, home_work=work, presence_days=20)
    return replace(_january(employment), facts=facts)


def _studi_fourteenth(amount: Decimal | None) -> PeriodInput:
    """Build the June fourteenth of a worker employed at contract entry.

    Returns:
        A run that must read the historical extra-month amount.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="4",
        category=None,
        seniority=None,
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        prior_extra_month_amount=amount,
    )
    return replace(
        _january(employment),
        run=PayrollRun.fourteenth(2026, 6),
        payment_date=date(2026, 6, 28),
    )


def _employment_pair(
    true: Employment, default: Employment, names: str | None = None
) -> DefaultCase:
    return DefaultCase(_january(true), _january(default), names)


def _nurse_pair(
    true: WorkEvent,
    default: WorkEvent,
    names: str | None = None,
    *,
    part_time: bool = False,
) -> DefaultCase:
    """Return the January runs of a nurse, whose ente pays the leaves itself.

    Returns:
        The runs with ``true`` and with ``default``.
    """
    nurse = replace(
        CONCIA_D2,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere"}),
        weekly_hours=WeeklyHours(Decimal(18)) if part_time else CONCIA_D2.weekly_hours,
        full_time_weekly_hours=(
            WeeklyHours(Decimal(36)) if part_time else CONCIA_D2.full_time_weekly_hours
        ),
    )
    return DefaultCase(
        _january(nurse, events=(true,)), _january(nurse, events=(default,)), names
    )


def _event_pair(
    true: WorkEvent, default: WorkEvent, names: str | None = None
) -> DefaultCase:
    request = replace(_january(), prior_year=_ELIGIBLE_PRIOR)
    return DefaultCase(
        replace(request, facts=replace(request.facts, events=(true,))),
        replace(request, facts=replace(request.facts, events=(default,))),
        names,
    )


def _dependent_pair(fact: str, dependent: Dependent) -> DefaultCase:
    fields: dict[str, Any] = {fact: None}
    unknown = replace(dependent, **fields)
    return DefaultCase(
        _january(family=FamilyComposition(dependents=(dependent,))),
        _january(family=FamilyComposition(dependents=(unknown,))),
        fact,
    )


#: Part time on a 40-hour week: the income of the year is within the
#: 20,000 EUR limit of the somma esente (L. 207/2024 art. 1 c. 4), whose
#: reddito complessivo reads the income beyond this employment.
_PART_TIME = replace(CONCIA_D2, weekly_hours=WeeklyHours(Decimal(20)))
#: Hired on 1 January 2025: a run of 2026 needs the history of 2025.
_SINCE_2025 = replace(CONCIA_D2, employment_period=EmploymentPeriod(date(2025, 1, 1)))
_PART_TIME_SINCE_2025 = replace(_SINCE_2025, weekly_hours=WeeklyHours(Decimal(20)))
#: A bonus above the IVS massimale of 2026 (L. 335/1995 art. 2 c. 18), whose
#: application depends on the first enrolment of the worker.
_LARGE_BONUS = BonusEvent(event_date=date(2026, 1, 15), amount=Decimal(150_000))
#: Prior-year income within the income caps of the renewal and night-work
#: substitute tax regimes of the bundle.
_ELIGIBLE_PRIOR = PriorYearTaxFacts(employment_income=Decimal(20_000))
_EVENT_DAY = date(2026, 1, 15)
_SIGNED_ON = date(2025, 3, 1)
#: The explicit worker with no category, for a level that fixes another one.
_UNCATEGORISED = replace(CONCIA_D2, category=None)
_TABACCO_3A = replace(
    _UNCATEGORISED, ccnl_id="tabacco-apti", level_code="3A", pension_fund=None
)
_ALIFOND = PensionFundEnrolment("ALIFOND", Decimal("0.01"), tfr_to_fund=False)
#: Confapi January 2026: New Year and Epiphany both fall on weekdays.
_CONFAPI_HOLIDAYS = replace(
    _UNCATEGORISED,
    ccnl_id="metalmeccanico-confapi",
    level_code="5",
    roles=frozenset({"former_legal_operaio"}),
    holiday_company_offset=Decimal(0),
)
#: Alimentari 1S, a quadro level paying the IND_FUNZIONE_QUADRO allowance
#: to the holders of the role ``quadro``.
_ALIMENTARI_1S = replace(
    _UNCATEGORISED, ccnl_id="alimentari-federalimentare", level_code="1S"
)
_ASCENDANT = declared_dependent(DependentRelationship.ASCENDANT)
_SPOUSE = declared_dependent(DependentRelationship.SPOUSE)
_CHILD = declared_dependent(DependentRelationship.CHILD, birth_date=date(2004, 3, 1))
_CURRENT = CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1))


def _renewal(signed_on: date | None = _SIGNED_ON) -> BonusEvent:
    return BonusEvent(
        event_date=_EVENT_DAY,
        amount=Decimal(2_000),
        kind="contract_renewal",
        agreement_signed_on=signed_on,
    )


def _night_shift(employer: EmployerProfile) -> PeriodInput:
    request = replace(_january(), employer=employer, prior_year=_ELIGIBLE_PRIOR)
    night = NightShiftEvent(_EVENT_DAY, Decimal(500))
    return replace(request, facts=replace(request.facts, events=(night,)))


def _arrears(reference_period: PeriodId | None) -> ArrearsEvent:
    return ArrearsEvent(_EVENT_DAY, Decimal(500), Decimal("0.23"), reference_period)


def _unrated() -> ArrearsEvent:
    return ArrearsEvent(_EVENT_DAY, Decimal(500), reference_period=PeriodId(2025, 6))


def _leave(suspends_accrual: bool | None) -> AbsenceEvent:
    # Unpaid leave of March 2026 but the 1st: suspending, March keeps one day.
    return AbsenceEvent(
        date(2026, 3, 2),
        Decimal(173),
        Decimal("11.86"),
        end_date=date(2026, 3, 31),
        suspends_accrual=suspends_accrual,
    )


def _year_with_leave(suspends_accrual: bool | None) -> CompetenceYearPlan:
    return competence_year(
        periods={3: replace(FACTS, events=(_leave(suspends_accrual),))}
    )


def _imported(inps_base: InpsBaseYtd) -> PeriodState:
    return PayrollEngine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(inps_base,),
            recoveries=(),
            surtax_obligations=(),
        )
    )


#: Hired on 1 January 2025 and out on 31 January 2026, with the TFR fund
#: at 31 December 2025 stated in full: the January run settles the TFR.
_LEAVING = replace(
    _SINCE_2025,
    employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 1, 31)),
    tfr_fund=TfrFundBalance(2025, Decimal(2_000), Decimal(0), Decimal(0)),
)


def _vertical_leave(paid_days: int | None) -> PeriodInput:
    """Return an extraordinary leave of a vertical part time, three days a week.

    Returns:
        The January run; the indemnity divides by the paid days when stated.
    """
    days = (Decimal(8),) * 3 + (Decimal(0),) * 4
    employment = replace(
        CONCIA_D2,
        weekly_hours=WeeklyHours(Decimal(24)),
        work_pattern=WorkPattern(weekday_hours=days),
    )
    leave = ExtraordinaryLeaveEvent(
        date(2026, 1, 12),
        date(2026, 1, 23),
        Decimal(1300),
        last_month_paid_days=paid_days,
    )
    return _january(employment, events=(leave,))


def _farm_sickness(days: AgriculturalDays | None) -> PeriodInput:
    """Return a sickness of an operaio agricolo a tempo determinato.

    Returns:
        The January run; INPS pays it within the elenchi days when stated.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="operai-agricoli-florovivaisti",
        level_code="Area1",
        category=WorkerCategory.OPERAIO,
        contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE),
    )
    episode = SicknessEpisode(
        "AG", date(2026, 1, 12), date(2026, 1, 16), agricultural_days=days
    )
    return _january(employment, events=(episode,))


def _certified_studi_sickness(stated: bool | None) -> PeriodInput:
    """Return a Studi sickness with direct disability attribution stated or unknown.

    Returns:
        The December run, past the 180 days of the ordinary comporto, with the
        certified episode fact or its default.
    """
    employment = replace(
        CONCIA_D2, ccnl_id="studi-professionali-confprofessioni", level_code="3"
    )
    episode = SicknessEpisode(
        "SD",
        date(2026, 6, 1),
        date(2026, 12, 16),
        intensive_support_disability_illness=stated,
    )
    return regular_run(
        12,
        employment=employment,
        facts=FACTS,
        events=(episode,),
        opening_state=PeriodState.zero(),
    )


def _ending(case: NaspiCase | None) -> Employment:
    """Return a dismissal on 31 January 2026, with or without its NASpI case.

    Returns:
        The employment of :data:`_SINCE_2025` ending by dismissal.
    """
    period = EmploymentPeriod(
        date(2025, 1, 1), date(2026, 1, 31), TerminationCause.DISMISSAL, False, case
    )
    return replace(_SINCE_2025, employment_period=period)


def _leaving(
    employment: Employment = _LEAVING, opening: PeriodState | None = None
) -> PeriodInput:
    """Return the January run that settles the TFR of :data:`_LEAVING`.

    Returns:
        The request, opened with ``opening`` or the zero state.
    """
    return regular_run(
        1,
        employment=employment,
        events=(TerminationTFREvent(date(2026, 1, 31)),),
        opening_state=PeriodState.zero() if opening is None else opening,
    )


def _imported_quotas(quotas: tuple[TfrQuotaYtd, ...] | None) -> PeriodState:
    return PayrollEngine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2026, Decimal(0), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
            tfr_quotas=quotas,
        )
    )


def _fund_case(fund: TfrFundBalance, names: str) -> DefaultCase:
    return DefaultCase(_leaving(), _leaving(replace(_LEAVING, tfr_fund=fund)), names)


def _since_2025_january(opening: PeriodState) -> PeriodInput:
    request = regular_run(1, employment=_SINCE_2025, opening_state=opening)
    return replace(request, current_year=None)


def _tax_year(
    opening_state: PeriodState | None = None,
    current_year: CurrentYearTaxFacts | None = None,
    employment: Employment = _SINCE_2025,
) -> TaxYearPlan:
    plan = replace(competence_year(employment=employment), current_year=None)
    return TaxYearPlan(
        tax_year=2026,
        competence_years=(plan,),
        opening_state=opening_state,
        current_year=current_year,
    )


def _turismo_young(birth: date | None) -> PeriodInput:
    """Return a Turismo run of a worker whose increments count from age 18.

    Returns:
        The January request with the birth date stated or not.
    """
    request = _january(
        replace(CONCIA_D2, ccnl_id="turismo-federalberghi", level_code="4")
    )
    seniority = request.employment.seniority
    assert seniority is not None
    employment = replace(
        request.employment, seniority=replace(seniority, birth_date=birth)
    )
    return replace(request, employment=employment)


def _seasonal_hotel(rate: Decimal | None) -> PeriodInput:
    """Return June 2026 of a Turismo level 4 hired for the season.

    Args:
        rate: Seasonal share of the territorial agreement, ``None`` when not
            stated.

    Returns:
        The input.
    """
    hired = date(2026, 6, 1)
    employment = Employment(
        ccnl_id="turismo-federalberghi",
        level_code="4",
        contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )
    employer = EmployerProfile(
        headcount=Headcount(20),
        options={"seasonal_business": "seasonal"},
        seasonal_rate=rate,
    )
    return replace(regular_run(6, employment=employment), employer=employer)


def _pharmacist(career: int | None) -> PeriodInput:
    """Return a Farmacie Q3 run whose ISQ follows the career in Area Q.

    Returns:
        The January request with the career months stated or not.
    """
    request = _january(
        replace(
            CONCIA_D2,
            ccnl_id="farmacie-private-h121",
            level_code="Q3",
            category=WorkerCategory.QUADRO,
        )
    )
    seniority = request.employment.seniority
    assert seniority is not None
    employment = replace(
        request.employment, seniority=replace(seniority, career_months=career)
    )
    return replace(request, employment=employment)


def _on_probation(until: date | None) -> PeriodInput:
    """Return a March Igiene ambientale run whose FASDA skips the probation.

    Returns:
        The request with the end of the probation stated or not.
    """
    employment = replace(
        CONCIA_D2, ccnl_id="igiene-ambientale-utilitalia", level_code="C1"
    )
    period = employment.employment_period
    assert period is not None
    employment = replace(
        employment, employment_period=replace(period, probation_until=until)
    )
    return regular_run(
        3, employment=employment, facts=FACTS, opening_state=PeriodState.zero()
    )


def _apprentice_on_probation(until: date | None) -> PeriodInput:
    """Return March of a Commercio apprentice sick from 2 to 13 March 2026.

    Art. 54 pays the 60% carenza from the end of the probation.

    Returns:
        The request with the end of the probation stated or not.
    """
    period = EmploymentPeriod(date(2026, 1, 1), probation_until=until)
    employment = replace(
        CONCIA_D2,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(months_elapsed=2, track="livelli_2_5"),
        employment_period=period,
    )
    episode = SicknessEpisode(
        "APP", date(2026, 3, 2), date(2026, 3, 13), hospital_stays=()
    )
    return regular_run(
        3,
        employment=employment,
        facts=FACTS,
        events=(episode,),
        opening_state=PeriodState.zero(),
    )


#: The cases of each ``requires_fact`` field, keyed ``Type.field``.
class _FractionalCreditRepository(BundledKnowledgeRepository):
    """Serve the verified share in memory without editing production knowledge."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the unchanged agreement except for the tested credit rule.

        Returns:
            The agreement with an in-memory fractional-credit rule.
        """
        ccnl = load_ccnl(ccnl_id)
        if ccnl_id != "metalmeccanico-confapi":
            return ccnl
        rules = ccnl.parameters.seniority_increments.model_copy(
            update={"apprenticeship_credit_share": Decimal("0.65")}
        )
        return ccnl.model_copy(
            update={
                "parameters": ccnl.parameters.model_copy(
                    update={"seniority_increments": rules}
                )
            }
        )


def _apprenticeship_credit(duration: int | None) -> PeriodInput:
    """Return a retained worker with stated or unknown past apprenticeship.

    Returns:
        The January run of the retained worker.
    """
    seniority = SeniorityFact(
        months=0,
        as_of=date(2026, 1, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
        apprenticeship_months=duration,
    )
    employment = replace(
        CONCIA_D2,
        ccnl_id="metalmeccanico-confapi",
        level_code="2",
        category=None,
        seniority=seniority,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    return _january(employment)


def _assessed_step(adjustment: int | None) -> PeriodInput:
    """Return a technologist with a step assessed or with a silent assessment.

    Returns:
        The April run of a university technologist in service since 2015.
    """
    start = date(2015, 1, 1)
    employment = replace(
        CONCIA_D2,
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=None,
        seniority=SeniorityFact(
            months=0,
            as_of=start,
            source=SenioritySource.EMPLOYER_RECORDS,
            step_months_adjustment=adjustment,
        ),
        employment_period=EmploymentPeriod(start),
    )
    return regular_run(
        4, employment=employment, facts=FACTS, opening_state=PeriodState.zero()
    )


def _staff_of_1979(earned: EarnedIncrements | None) -> PeriodInput:
    """Return the January run of an operaio of the Terme hired in 1975.

    Returns:
        The run, with the increments the payslip prints or without them.
    """
    hired = date(1975, 1, 1)
    seniority = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    employment = replace(
        CONCIA_D2,
        ccnl_id="aziende-termali-federterme",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        seniority=replace(seniority, earned=earned),
        employment_period=EmploymentPeriod(hired),
    )
    return _january(employment)


def _third_event_of(months: int | None) -> PeriodInput:
    """Return the January run of a Terme fixed term with three sickness events.

    Returns:
        The run, with the planned length of the contract stated or not.
    """
    events = tuple(
        SicknessEpisode(
            episode_id=f"event-{n + 1}",
            started_on=date(2026, 1, 5 + 7 * n),
            ended_on=date(2026, 1, 7 + 7 * n),
            short_absence_exempt=False,
        )
        for n in range(3)
    )
    employment = replace(
        CONCIA_D2,
        ccnl_id="aziende-termali-federterme",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        contract_type=FixedTerm(planned_months=months),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    return _january(employment, events=events)


def _period_fact_pair(
    name: str,
    stated: object,
    facts: dict[str, Any],
    *,
    ccnl_id: str = "universita-aran",
    level_code: str = "FUNZIONARIO",
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
) -> DefaultCase:
    """Contrast a stated clause fact with its missing-fact notice.

    Returns:
        The January run with and without that fact.
    """
    request = _january(
        replace(
            CONCIA_D2,
            ccnl_id=ccnl_id,
            level_code=level_code,
            category=category,
        )
    )
    explicit = replace(cast("Any", request.facts), **facts, **{name: stated})
    return DefaultCase(
        replace(request, facts=explicit),
        replace(request, facts=replace(cast("Any", explicit), **{name: None})),
        name,
    )


def _hospital_attendance_cases() -> dict[str, tuple[DefaultCase, ...]]:
    """State the two different attendance ledgers, including a known zero.

    Returns:
        The July award pair and the qualified ward attendance pair.
    """
    worker = replace(
        CONCIA_D2, ccnl_id="sanita-privata-aiop-aris", level_code="D", roles=frozenset()
    )
    award = regular_run(7, employment=worker)
    ward = regular_run(
        1, employment=replace(worker, roles=frozenset({"home_care_upper_band"}))
    )
    return {
        "PeriodFacts.annual_attendance": (
            DefaultCase(
                replace(
                    award,
                    facts=replace(
                        award.facts,
                        annual_attendance=AnnualAttendance(
                            worked_days=0, protected_days=0
                        ),
                    ),
                ),
                award,
                "annual_attendance",
            ),
        ),
        "PeriodFacts.qualifying_presence_days": (
            DefaultCase(
                replace(
                    ward,
                    facts=replace(
                        ward.facts,
                        qualifying_presence_days={"HOME_CARE_UPPER_DAY": Decimal(0)},
                    ),
                ),
                ward,
                "qualifying_presence_days",
            ),
        ),
    }


DEFAULT_CASES: Mapping[str, tuple[DefaultCase, ...]] = {
    "PeriodFacts.annual_cap_salary": (
        _period_fact_pair(
            "annual_cap_salary",
            Decimal(50000),
            {
                "project_paid_ytd": Decimal(2500),
                "events": (
                    BonusEvent(date(2026, 1, 15), Decimal(12000), project_pay=True),
                ),
            },
            ccnl_id="dirigenza-funzioni-locali-aran",
            level_code="SEGRETARIO_C",
            category=WorkerCategory.DIRIGENTE,
        ),
    ),
    **_hospital_attendance_cases(),
    "PeriodFacts.thirteenth_reduced_ratei": (
        DefaultCase(_reduced_thirteenth(Decimal(0)), _reduced_thirteenth(None)),
    ),
    "Employment.prior_extra_month_amount": (
        DefaultCase(
            _studi_fourteenth(Decimal(400)),
            _studi_fourteenth(None),
            "prior_extra_month_amount",
        ),
    ),
    "PeriodInput.current_year": (
        DefaultCase(
            _january(_PART_TIME),
            replace(_january(_PART_TIME), current_year=None),
            "current_year",
        ),
    ),
    "PeriodInput.opening_state": (
        DefaultCase(
            regular_run(1, employment=_SINCE_2025, opening_state=fresh_tax_year()),
            regular_run(1, employment=_SINCE_2025),
            "opening_state",
        ),
    ),
    "CompetenceYearPlan.current_year": (
        DefaultCase(
            competence_year(employment=_PART_TIME),
            replace(competence_year(employment=_PART_TIME), current_year=None),
            "current_year",
        ),
    ),
    "CompetenceYearPlan.opening_state": (
        DefaultCase(
            replace(
                competence_year(employment=_SINCE_2025),
                opening_state=fresh_tax_year(),
            ),
            competence_year(employment=_SINCE_2025),
            "opening_state",
        ),
    ),
    "TaxYearPlan.opening_state": (
        DefaultCase(
            _tax_year(opening_state=fresh_tax_year(), current_year=_CURRENT),
            _tax_year(current_year=_CURRENT),
            "opening_state",
        ),
    ),
    "TaxYearPlan.current_year": (
        DefaultCase(
            _tax_year(fresh_tax_year(), _CURRENT, _PART_TIME_SINCE_2025),
            _tax_year(fresh_tax_year(), None, _PART_TIME_SINCE_2025),
            "current_year",
        ),
    ),
    "EmployerProfile.activity": (
        DefaultCase(
            _night_shift(EMPLOYER),
            _night_shift(replace(EMPLOYER, activity=None)),
            "activity",
        ),
    ),
    "EmployerProfile.seasonal_rate": (
        DefaultCase(
            _seasonal_hotel(Decimal("0.08")), _seasonal_hotel(None), "seasonal_rate"
        ),
    ),
    "Employment.category": (_employment_pair(CONCIA_D2, _UNCATEGORISED, "category"),),
    "Employment.employment_period": (
        # Hired on the first of a month: Concia's quota of 1/25 leaves the
        # payable days of a partly employed month undefined, so a hire in
        # mid-month is not computed at all.
        DefaultCase(
            competence_year(
                employment=replace(
                    CONCIA_D2, employment_period=EmploymentPeriod(date(2026, 6, 1))
                )
            ),
            replace(
                competence_year(employment=replace(CONCIA_D2, employment_period=None)),
                opening_state=fresh_tax_year(),
            ),
        ),
        _employment_pair(_TEACHER, replace(_TEACHER, employment_period=None)),
    ),
    "NoticeIndemnityEvent.hours_worked_last_year": (
        DefaultCase(
            _dismissed_on_call(Decimal(400)),
            _dismissed_on_call(None),
            "hours_worked_last_year",
        ),
    ),
    "Employment.weekly_hours": (
        _employment_pair(
            _PART_TIME,
            replace(CONCIA_D2, weekly_hours=None, full_time_weekly_hours=None),
        ),
    ),
    "Employment.full_time_weekly_hours": (
        _employment_pair(
            _PART_TIME,
            replace(_PART_TIME, full_time_weekly_hours=None),
            "full_time_weekly_hours",
        ),
    ),
    "Employment.seniority": (
        _employment_pair(CONCIA_D2, replace(CONCIA_D2, seniority=None), "seniority"),
    ),
    "Employment.holiday_company_offset": (
        _employment_pair(
            _CONFAPI_HOLIDAYS,
            replace(_CONFAPI_HOLIDAYS, holiday_company_offset=None),
        ),
    ),
    "Employment.legacy_pay_element": (
        DefaultCase(_old_service(False), _old_service(None), "legacy_pay_element"),
    ),
    "Employment.qualifying_shifts": (
        _employment_pair(
            replace(_CONFAPI_HOLIDAYS, qualifying_shifts=False),
            _CONFAPI_HOLIDAYS,
        ),
    ),
    "Employment.roles": (
        _employment_pair(
            replace(_ALIMENTARI_1S, roles=frozenset({"quadro"})),
            _ALIMENTARI_1S,
            "roles",
        ),
        _employment_pair(
            replace(_ALIMENTARI_1S, roles=frozenset()), _ALIMENTARI_1S, "roles"
        ),
    ),
    "Employment.contribution_history": (
        DefaultCase(
            _january(events=(_LARGE_BONUS,)),
            _january(
                replace(CONCIA_D2, contribution_history=None), events=(_LARGE_BONUS,)
            ),
            "contribution_history",
        ),
    ),
    "Employment.sector": (
        DefaultCase(
            replace(
                _january(events=(_renewal(),)),
                prior_year=_ELIGIBLE_PRIOR,
            ),
            replace(
                _january(replace(CONCIA_D2, sector=None), events=(_renewal(),)),
                prior_year=_ELIGIBLE_PRIOR,
            ),
            "sector",
        ),
    ),
    "Employment.tfr_fund": (
        DefaultCase(
            replace(
                competence_year(
                    employment=replace(
                        _SINCE_2025, tfr_fund=TfrFundBalance(2025, Decimal(2_000))
                    )
                ),
                opening_state=fresh_tax_year(),
            ),
            replace(
                competence_year(employment=_SINCE_2025),
                opening_state=fresh_tax_year(),
            ),
            "tfr_fund",
        ),
    ),
    "TfrFundBalance.revaluations": (
        _fund_case(
            TfrFundBalance(2025, Decimal(2_000), advances=Decimal(0)), "revaluations"
        ),
    ),
    "TfrFundBalance.advances": (
        _fund_case(
            TfrFundBalance(2025, Decimal(2_000), revaluations=Decimal(0)), "advances"
        ),
    ),
    "TfrFundBalance.advances_taxable": (
        _fund_case(
            TfrFundBalance(
                2025,
                Decimal(2_000),
                Decimal(0),
                Decimal(500),
                advances_tax=Decimal(115),
            ),
            "advances_taxable",
        ),
    ),
    "TfrFundBalance.advances_tax": (
        _fund_case(
            TfrFundBalance(
                2025,
                Decimal(2_000),
                Decimal(0),
                Decimal(500),
                advances_taxable=Decimal(500),
            ),
            "advances_taxable",
        ),
    ),
    "OpeningBalances.tfr_quotas": (
        DefaultCase(
            _leaving(opening=_imported_quotas(())),
            _leaving(opening=_imported_quotas(None)),
            "tfr_quotas",
        ),
    ),
    "Employment.tfr_treasury_fund": (
        _employment_pair(
            CONCIA_D2,
            replace(CONCIA_D2, tfr_treasury_fund=None),
            "tfr_treasury_fund",
        ),
    ),
    "Employment.pension_fund": (
        _employment_pair(
            replace(_TABACCO_3A, pension_fund=_ALIFOND), _TABACCO_3A, "pension_fund"
        ),
        _employment_pair(
            replace(_TABACCO_3A, pension_fund=NoPensionFund()),
            _TABACCO_3A,
            "pension_fund",
        ),
        _employment_pair(
            CONCIA_D2, replace(CONCIA_D2, pension_fund=None), "pension_fund"
        ),
    ),
    "PeriodFacts.cash_duty_days": (
        DefaultCase(
            replace(
                _january(
                    replace(
                        CONCIA_D2,
                        ccnl_id="bancari-abi",
                        level_code="3A1",
                        category=WorkerCategory.IMPIEGATO,
                        roles=frozenset({"cash_duty_a_busy"}),
                    )
                ),
                facts=replace(FACTS, cash_duty_days=((Decimal(1), Decimal("7.5")),)),
            ),
            _january(
                replace(
                    CONCIA_D2,
                    ccnl_id="bancari-abi",
                    level_code="3A1",
                    category=WorkerCategory.IMPIEGATO,
                    roles=frozenset({"cash_duty_a_busy"}),
                )
            ),
            "cash_duty_days",
        ),
    ),
    "PeriodFacts.service_percentage_pay": (
        DefaultCase(
            _service_percentage(Decimal(2000)),
            _service_percentage(None),
            "service_percentage_pay",
        ),
    ),
    "PeriodFacts.home_work": (
        DefaultCase(
            _home_work(HomeWorkFacts(Decimal(0))), _home_work(None), "home_work"
        ),
    ),
    "HomeWorkFacts.measured_hours": (
        DefaultCase(
            _home_work(HomeWorkFacts(Decimal(1300), measured_hours=Decimal(80))),
            _home_work(HomeWorkFacts(Decimal(1300))),
            "measured_hours",
        ),
    ),
    "PeriodFacts.hourly_pay_elements": (
        DefaultCase(_par_expiry(Decimal(0)), _par_expiry(None), "hourly_pay_elements"),
    ),
    "PeriodFacts.foreign_iis_monthly": (
        _period_fact_pair(
            "foreign_iis_monthly", Decimal(120), {"foreign_service": True}
        ),
    ),
    "PeriodFacts.meal_voucher_cost": (
        _period_fact_pair(
            "meal_voucher_cost",
            Decimal(10),
            {"meal_voucher_count": 3, "standard_meal_cost": Decimal(4)},
        ),
    ),
    "PeriodFacts.standard_meal_cost": (
        _period_fact_pair(
            "standard_meal_cost",
            Decimal(4),
            {"meal_voucher_count": 3, "meal_voucher_cost": Decimal(10)},
        ),
    ),
    "PeriodFacts.qualifying_second_level_paid": (
        DefaultCase(_uniontessile_june(Decimal(40)), _uniontessile_june(None)),
    ),
    "PeriodFacts.project_paid_ytd": (
        _period_fact_pair(
            "project_paid_ytd",
            Decimal(2500),
            {
                "events": (
                    BonusEvent(date(2026, 1, 15), Decimal(800), project_pay=True),
                ),
            },
        ),
    ),
    "PeriodFacts.meal_benefit_days": (
        DefaultCase(
            replace(
                _january(
                    replace(
                        CONCIA_D2,
                        ccnl_id="ced-assoced",
                        level_code="4",
                        category=WorkerCategory.IMPIEGATO,
                    )
                ),
                facts=replace(FACTS, meal_benefit_days=0),
            ),
            _january(
                replace(
                    CONCIA_D2,
                    ccnl_id="ced-assoced",
                    level_code="4",
                    category=WorkerCategory.IMPIEGATO,
                )
            ),
            "meal_benefit_days",
        ),
    ),
    "Employment.full_time_week_days": (
        DefaultCase(
            _saturday_absence(5), _saturday_absence(None), "full_time_week_days"
        ),
    ),
    "Employment.work_pattern": (
        DefaultCase(_domestic(_MONDAY_TO_FRIDAY), _domestic(None)),
    ),
    "Employment.assigned_tasks": (
        DefaultCase(_portieri(_LODGING, _ON_CALL), _portieri(_LODGING)),
    ),
    "Employment.service_lodging": (DefaultCase(_portieri(_LODGING), _portieri(None)),),
    "ServiceLodging.cadastral_income": (
        DefaultCase(
            _portieri(_LODGING),
            _portieri(replace(_LODGING, cadastral_income=None)),
        ),
    ),
    "ServiceLodging.employer_expenses": (
        DefaultCase(
            _portieri(_LODGING),
            _portieri(replace(_LODGING, employer_expenses=None)),
        ),
    ),
    "ServiceLodging.heating_months": (
        DefaultCase(
            _portieri(
                replace(
                    _LODGING,
                    heating="substitute",  # type: ignore[arg-type]
                    heating_months=frozenset({1, 2}),
                )
            ),
            _portieri(replace(_LODGING, heating="substitute")),  # type: ignore[arg-type]
        ),
    ),
    "ServiceLodging.autonomous_heating_refund": (
        DefaultCase(
            _portieri(
                replace(
                    _LODGING,
                    heating="autonomous",  # type: ignore[arg-type]
                    autonomous_heating_refund=Decimal(40),
                )
            ),
            _portieri(replace(_LODGING, heating="autonomous")),  # type: ignore[arg-type]
        ),
    ),
    "ServiceLodging.energy_substitute": (
        DefaultCase(
            _portieri(
                replace(_LODGING, non_resident_rooms=3, energy_substitute=Decimal(9))
            ),
            _portieri(replace(_LODGING, non_resident_rooms=3)),
        ),
    ),
    "PeriodFacts.work_province": (
        DefaultCase(
            _edilizia_operaio("IT-MI"), _edilizia_operaio(None), "work_province"
        ),
        DefaultCase(_panificazione("IT-MI"), _panificazione(None)),
    ),
    "PeriodFacts.regione": (
        DefaultCase(
            _january(),
            # A known comune names its region: only an unknown one leaves it out.
            replace(
                _january(),
                facts=replace(FACTS, regione=None, comune_belfiore="Z999"),
            ),
            "facts.regione",
        ),
    ),
    "PeriodFacts.comune_belfiore": (
        DefaultCase(
            _january(),
            replace(_january(), facts=replace(FACTS, comune_belfiore=None)),
            "facts.comune_belfiore",
        ),
    ),
    "PeriodFacts.family_composition": (
        DefaultCase(
            _january(),
            replace(_january(), facts=replace(FACTS, family_composition=None)),
            "facts.family_composition",
        ),
    ),
    "Dependent.own_income": (_dependent_pair("own_income", _SPOUSE),),
    "Dependent.allocation_pct": (_dependent_pair("allocation_pct", _CHILD),),
    "Dependent.cohabiting": (_dependent_pair("cohabiting", _ASCENDANT),),
    "Dependent.residency_eligibility": (
        _dependent_pair("residency_eligibility", _SPOUSE),
    ),
    "InpsBaseYtd.other_employers": (
        DefaultCase(
            _since_2025_january(_imported(InpsBaseYtd(2026, Decimal(0), Decimal(0)))),
            _since_2025_january(_imported(InpsBaseYtd(2026, Decimal(0)))),
            "other_employers",
        ),
    ),
    "InpsBaseYtd.other_employers_additional_ivs": (
        DefaultCase(
            _since_2025_january(
                _imported(
                    InpsBaseYtd(
                        2026,
                        Decimal(0),
                        Decimal(0),
                        other_employers_additional_ivs=Decimal(0),
                    )
                )
            ),
            _since_2025_january(_imported(InpsBaseYtd(2026, Decimal(0), Decimal(0)))),
        ),
    ),
    "PriorYearTaxFacts.employment_income": (
        DefaultCase(
            replace(_january(events=(_renewal(),)), prior_year=_ELIGIBLE_PRIOR),
            replace(_january(events=(_renewal(),)), prior_year=PriorYearTaxFacts()),
            "employment_income",
        ),
    ),
    "AbsenceEvent.suspends_accrual": (
        DefaultCase(_year_with_leave(True), _year_with_leave(None), "suspends_accrual"),
        DefaultCase(
            _year_with_leave(False), _year_with_leave(None), "suspends_accrual"
        ),
    ),
    "ExtraordinaryLeaveEvent.last_month_paid_days": (
        DefaultCase(_vertical_leave(13), _vertical_leave(None), "last_month_paid_days"),
    ),
    "EmploymentPeriod.naspi_case": (
        _employment_pair(_ending(NaspiCase.ORDINARY), _ending(None), "naspi_case"),
    ),
    "SicknessEpisode.intensive_support_disability_illness": (
        DefaultCase(
            _certified_studi_sickness(True),
            _certified_studi_sickness(None),
            "intensive_support_disability_illness",
        ),
    ),
    "SicknessEpisode.agricultural_days": (
        DefaultCase(
            _farm_sickness(AgriculturalDays(100, 0)),
            _farm_sickness(None),
            "agricultural_days",
        ),
    ),
    "ArrearsEvent.unused_deductions": (
        _event_pair(
            replace(_arrears(PeriodId(2025, 6)), unused_deductions=Decimal(40)),
            _arrears(PeriodId(2025, 6)),
            "unused_deductions",
        ),
    ),
    "ArrearsEvent.reference_period": (
        _event_pair(_arrears(PeriodId(2025, 6)), _arrears(None), "reference_period"),
    ),
    "PriorYearTaxFacts.net_income_biennio": (
        DefaultCase(
            replace(
                _january(events=(_unrated(),)),
                prior_year=replace(
                    _january().prior_year,
                    net_income_biennio=(Decimal(30_000), Decimal(32_000)),
                ),
            ),
            _january(events=(_unrated(),)),
            "net_income_biennio",
        ),
    ),
    "BonusEvent.agreement_signed_on": (
        _event_pair(_renewal(), _renewal(None), "agreement_signed_on"),
    ),
    "SeniorityFact.step_months_adjustment": (
        DefaultCase(_assessed_step(0), _assessed_step(None)),
    ),
    "SeniorityFact.apprenticeship_months": (
        DefaultCase(
            _apprenticeship_credit(36),
            _apprenticeship_credit(None),
            engine=PayrollEngine(repository=_FractionalCreditRepository()),
        ),
    ),
    "FixedTerm.planned_months": tuple(
        DefaultCase(_third_event_of(months), _third_event_of(None), "planned_months")
        for months in (4, 5)
    ),
    "SeniorityFact.earned": (
        DefaultCase(
            _staff_of_1979(EarnedIncrements(6, Decimal("68.16"))),
            _staff_of_1979(None),
            "earned",
        ),
    ),
    "SeniorityFact.birth_date": tuple(
        DefaultCase(_turismo_young(birth), _turismo_young(None))
        for birth in (date(1990, 4, 2), date(2009, 4, 2))
    ),
    "EmploymentPeriod.uninterrupted_service_started_on": (
        _employment_pair(
            replace(
                CONCIA_D2,
                employment_period=EmploymentPeriod(
                    date(2025, 1, 1),
                    uninterrupted_service_started_on=date(2025, 1, 2),
                ),
            ),
            replace(
                CONCIA_D2,
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
            ),
        ),
    ),
    "EmploymentPeriod.probation_until": (
        *(
            DefaultCase(_on_probation(until), _on_probation(None))
            for until in (date(2026, 2, 28), date(2026, 3, 31))
        ),
        DefaultCase(
            _apprentice_on_probation(date(2026, 2, 28)),
            _apprentice_on_probation(None),
            "probation_until",
        ),
    ),
    "SeniorityFact.career_months": tuple(
        DefaultCase(_pharmacist(career), _pharmacist(None)) for career in (0, 200)
    ),
    **comparator_cases(_january(), DefaultCase),
    **absence_cases(_event_pair),
    **child_sickness_cases(_nurse_pair),
    **exam_day_cases(_nurse_pair),
    **monthly_supplementary_cases(partial(_nurse_pair, part_time=True)),
    **fixed_term_cases(_employment_pair),
    **pension_cases(_employment_pair, _january, DefaultCase),
    **employer_cases(_january, DefaultCase),
    **sickness_cases(DefaultCase),
}
