"""JSON form of a request: round trip, registry, envelope, rejected values."""

from __future__ import annotations

import dataclasses
import json
import typing
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent, SickLeaveEvent
from italian_payroll_engine.absence.insured.extraordinary.inputs import (
    ExtraordinaryLeaveEvent,
)
from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    MaternityVariablePay,
    PaternityLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.absence.insured.permit.inputs import (
    DisabilityPermitEvent,
    InsuredPermitKind,
)
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.rest.inputs import NursingRestEvent
from italian_payroll_engine.absence.insured.support.inputs import WageSupportEvent
from italian_payroll_engine.absence.insured.violence.inputs import (
    GenderViolenceLeaveEvent,
)
from italian_payroll_engine.absence.insured.weather.inputs import (
    WeatherStopDay,
    WeatherStopEvent,
)
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.serializers import STATE_TYPES
from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.compensation.board.inputs import BoardLodgingEvent
from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent
from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.meal.inputs import MealIndennityEvent
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
    MothersExemption,
)
from italian_payroll_engine.contribution.inail.types import InailCoverage
from italian_payroll_engine.contribution.zone.models import AgriculturalZone
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.employment.duties.inputs import HigherDuties
from italian_payroll_engine.employment.fact.hours.inputs import (
    ContributableHours,
    LevelHours,
)
from italian_payroll_engine.employment.fact.inputs import (
    PublicEndOfService,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.employment.inputs import (
    Apprentice,
    Contract,
    Employment,
    Permanent,
)
from italian_payroll_engine.employment.lodging.inputs import (
    LodgingHeating,
    ServiceLodging,
)
from italian_payroll_engine.employment.period.inputs import (
    CollectiveDismissal,
    DismissalGround,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
)
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.employment.sharing.inputs import SharedWeeklyHours
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import WorkEvent
from italian_payroll_engine.events import ReinstatementBackpayEvent
from italian_payroll_engine.extra_month.monthly.inputs import MonthlyRateiEvent
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.family.inputs import (
    Dependent,
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.fund.health.stated.inputs import FundRate, FundRateBase
from italian_payroll_engine.interchange.request.serializers import (
    REQUEST_SCHEMA_VERSION,
    REQUEST_TYPES,
    Request,
    request_from_json,
    request_to_json,
)
from italian_payroll_engine.irpef.declaration.inputs import (
    PriorYearTaxFacts,
    ShortfallDeferralRequest,
)
from italian_payroll_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome
from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from italian_payroll_engine.leave.inputs import FerieDonation, LeaveTakenEvent
from italian_payroll_engine.leave.study.inputs import StudyPermitEvent
from italian_payroll_engine.leave.study.models import StudyPermitKind
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pension_fund.inputs import (
    NoPensionFund,
    PaidAbsenceCashShares,
    PensionFundEnrolment,
)
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.period.inputs import PeriodFacts, PeriodInput
from italian_payroll_engine.personal_withholding.damage.inputs import (
    DamageClaim,
    DamagedThing,
)
from italian_payroll_engine.personal_withholding.fine.inputs import (
    DisciplinaryFineEvent,
)
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.regime.models import (
    EmployerActivity,
    EmploymentSector,
    SubstituteTaxRegime,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent
from italian_payroll_engine.severance.provision.models import TfrFundBalance
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
from italian_payroll_engine.sickness.models import SeriousIllnessKind, SicknessEpisode
from italian_payroll_engine.tax_credit.art15.inputs import Art15Expense, Art15Kind
from italian_payroll_engine.tax_credit.foreign.inputs import (
    EarlierYearTax,
    ForeignTaxPaid,
)
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.crew.inputs import AbsentTeammateEvent
from italian_payroll_engine.variable_pay.inputs import (
    BilateralFundEvent,
    BonusEvent,
    FringeEvent,
    WelfareEvent,
)
from italian_payroll_engine.variable_pay.piecework.inputs import PieceworkEvent
from italian_payroll_engine.variable_pay.travel.inputs import (
    DocumentedRefund,
    TravelAllowanceEvent,
)
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Kind,
    Form730Line,
    Form730Settlement,
)
from italian_payroll_engine.working_time.availability.inputs import (
    IntermittentAvailabilityEvent,
)
from italian_payroll_engine.working_time.call_back.inputs import CallBackEvent
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.presence.inputs import PresenceWorkEvent
from italian_payroll_engine.working_time.separate.inputs import (
    SeparateWorkEvent,
    SeparateWorkKind,
    SeparateWorkTime,
)
from italian_payroll_engine.working_time.standby.inputs import StandbyEvent, StandbyKind
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
)
from italian_payroll_engine.working_time.supplement.models import SupplementWork
from italian_payroll_engine.working_time.training.inputs import TrainingHoursEvent
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from tests.unit.italian_payroll_engine import support

_DAY = date(2026, 3, 10)
_AMOUNT = Decimal("120.50")

#: One event of each work event type.
_EVENTS: dict[type, WorkEvent] = {
    type(event): event
    for event in (
        AbsenceEvent(_DAY, Decimal(8), Decimal("12.40"), end_date=date(2026, 3, 11)),
        ArrearsEvent(
            _DAY, _AMOUNT, Decimal("0.23"), reference_period=PeriodId(2025, 6)
        ),
        ReinstatementBackpayEvent(
            _DAY, date(2026, 1, 1), date(2026, 1, 31), Decimal(0)
        ),
        BilateralFundEvent(_DAY, Decimal("10.00"), Decimal("20.00")),
        BonusEvent(
            _DAY, _AMOUNT, kind="contract_renewal", agreement_signed_on=date(2025, 1, 1)
        ),
        FringeEvent(_DAY, _AMOUNT),
        HolidayWorkEvent(_DAY, _AMOUNT, kind=HolidayWorkKind.HOLIDAY),
        LeaveTakenEvent(_DAY, next(iter(LeaveBucket)), Decimal(2)),
        LeaveTakenEvent(
            _DAY,
            LeaveBucket.FERIE,
            Decimal("1.5"),
            donation=FerieDonation(Decimal(30), Decimal(27), Decimal("1.5")),
        ),
        FlexibilityWeekEvent(_DAY, Decimal(42)),
        HolidayWorkEvent(_DAY, _AMOUNT),
        MaternityLeaveEvent(
            _DAY,
            date(2026, 8, 7),
            variable_pay=(
                MaternityVariablePay("unit_productivity", Decimal("100.00")),
            ),
        ),
        PaternityLeaveEvent((_DAY,)),
        GenderViolenceLeaveEvent(
            (_DAY,), (LeaveHours(_DAY + timedelta(days=1), Decimal(4)),)
        ),
        DisabilityPermitEvent((_DAY,), (LeaveHours(date(2026, 3, 3), Decimal("1.5")),)),
        DisabilityPermitEvent((_DAY,), kind=InsuredPermitKind.MARRIAGE),
        ExtraordinaryLeaveEvent(_DAY, _DAY, Decimal("2000.00")),
        MilitaryRecallEvent(_DAY, _DAY, Decimal("1000.00"), 1),
        WageSupportEvent(
            _DAY,
            hours=Decimal(40),
            scheduled_hours=Decimal(160),
            reference_monthly_pay=Decimal(2400),
            reference_hourly_pay=Decimal(15),
            deduction=Decimal(600),
        ),
        WeatherStopEvent(
            (WeatherStopDay(_DAY, Decimal(8), Decimal("2.5")),), Decimal(40)
        ),
        NursingRestEvent((LeaveHours(_DAY, Decimal(2)),), date(2026, 1, 15)),
        BoardLodgingEvent(_DAY, 5),
        MealIndennityEvent(_DAY, 5),
        BoardTakenEvent(_DAY, meals=2, meal_price=Decimal("1.50")),
        BoardTakenEvent(
            _DAY,
            live_in="lodging",
            live_in_charged=True,
            live_in_value=Decimal("150.00"),
        ),
        MonthlyRateiEvent(_DAY),
        DisciplinaryFineEvent(_DAY, Decimal("12.50"), unjustified_absence=True),
        MedicalVisitEvent(_DAY, hours=Decimal(2), used_hours=Decimal(4)),
        HardshipWorkEvent(
            _DAY, Decimal(8), ("galleria_fronte",), {"galleria_fronte": Decimal("0.4")}
        ),
        TrainingHoursEvent(_DAY, Decimal(6)),
        PieceworkEvent(
            _DAY,
            Decimal(20),
            Decimal(1),
            guarantee="settling",
            average_profit=Decimal("0.5"),
            already_paid=Decimal(3),
        ),
        AbsentTeammateEvent(_DAY, Decimal(90), 3),
        PollingDutyEvent((date(2026, 3, 8),), compensatory_rest=False),
        CallBackEvent(_DAY, at_night=True),
        SeparateWorkEvent(
            _DAY, Decimal(1), SeparateWorkKind.DETACHED_OVERTIME, SeparateWorkTime.NIGHT
        ),
        StudyPermitEvent(_DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(6), Decimal(10)),
        HourlyParentalLeaveEvent(
            (LeaveHours(_DAY, Decimal(4)), LeaveHours(date(2026, 3, 11), Decimal(4))),
            date(2025, 6, 1),
            ParentalLeaveTaken(0, 0, 0),
            Decimal(8),
        ),
        NoticeIndemnityEvent(_DAY),
        ParentalLeaveEvent(
            _DAY,
            _DAY,
            date(2025, 6, 1),
            ParentalLeaveTaken(30, 10, 0),
            single_parent=True,
        ),
        NightShiftEvent(_DAY, _AMOUNT),
        OvertimeEvent(
            _DAY,
            Decimal("2.5"),
            Decimal("15.00"),
            Decimal("1.25"),
            list(OvertimeKind)[-1],
        ),
        ShiftWorkEvent(_DAY, _AMOUNT, kind=ShiftKind.NIGHT),
        SickLeaveEvent(_DAY, _AMOUNT, sick_days=3, waiting_period_days=3),
        SicknessEpisode(
            "E1",
            date(2026, 3, 2),
            date(2026, 3, 13),
            hospital_stays=((date(2026, 3, 3), date(2026, 3, 5)),),
            serious_illness_kind=SeriousIllnessKind.ONCOLOGICAL,
            excluded_comporto_days=(date(2026, 3, 4),),
        ),
        StandbyEvent(_DAY, next(iter(StandbyKind)), Decimal(2), calls=1),
        IntermittentAvailabilityEvent(_DAY, Decimal("0.5")),
        # Dated on the end of the employment, as every settlement is.
        TerminationTFREvent(date(2030, 12, 31), _AMOUNT, Decimal("0.23")),
        TfrAdvanceEvent(_DAY, _AMOUNT),
        PresenceWorkEvent(
            _DAY, Decimal(2), Decimal(1), "BS", rest_day_or_holiday=False
        ),
        TravelAllowanceEvent(
            _DAY, 2, True, "one", daily_amount=Decimal("46.48"), tfr_base="whole"
        ),
        WelfareEvent(_DAY, _AMOUNT),
        WorkInjuryEvent(_DAY, date(2026, 4, 20)),
    )
}

#: A trip whose documented expense is repaid.
_REFUND = TravelAllowanceEvent(
    _DAY,
    1,
    True,
    "none",
    documented_refund=DocumentedRefund("board", Decimal(30), Decimal(25)),
)

#: One contract of each contract type.
_CONTRACTS: dict[type, Contract] = {
    type(contract): contract
    for contract in (
        Permanent(),
        FixedTerm(renewals=1, naspi_exclusion=next(iter(NaspiExclusion))),
        Apprentice(
            months_elapsed=7,
            track="qualifica",
            programme=ApprenticeshipProgramme.FIRST_LEVEL,
            school_year=2,
            programme_months=36,
            hours=DualHours(Decimal(60), Decimal(20), Decimal(80)),
        ),
    )
}


def _employment(contract: Contract) -> Employment:
    return Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        contract_type=contract,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            date(2020, 1, 1),
            date(2030, 12, 31),
            TerminationCause.DISMISSAL,
            False,
            # A collective dismissal for the open-ended sample, a case else.
            CollectiveDismissal(False, True)
            if isinstance(contract, Permanent)
            else NaspiCase.CONTRACTOR_CHANGE,
            dismissal_ground=DismissalGround.JUSTIFIED_REASON,
        ),
        weekly_hours=WeeklyHours(Decimal(30)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        full_time_week_days=5,
        rota=Rota.SIX_ONE_ONE,
        higher_duties=(
            HigherDuties("C4", date(2026, 3, 10), date(2026, 3, 20), True),
            HigherDuties("C4", date(2026, 5, 4)),
        ),
        work_pattern=WorkPattern(
            weekday_hours=(Decimal(6),) * 5 + (Decimal(0),) * 2,
            months=frozenset(range(1, 12)),
        ),
        weekly_rest_day=Weekday.SATURDAY,
        seniority=SeniorityFact(
            60,
            date(2025, 12, 31),
            next(iter(SenioritySource)),
            EarnedIncrements(2, Decimal("40.00")),
            SeniorityPromotion(date(2025, 7, 1), "C2"),
        ),
        roles=frozenset({"capo_squadra", "addetto_primo_soccorso"}),
        contribution_history=ContributionHistory(date(2001, 9, 1)),
        impatriati=ImpatriatiRegime(date(2024, 3, 1), minor_child=True),
        sector=next(iter(EmploymentSector)),
        pension_fund=PensionFundEnrolment(
            "cometa",
            Decimal("0.012"),
            True,
            paid_absence_cash_shares=PaidAbsenceCashShares(
                employer=Decimal("12.34"),
                employee=Decimal("23.45"),
            ),
        ),
        tfr_fund=TfrFundBalance(2025, Decimal("8000.00")),
        tfr_treasury_fund=True,
        individual_elements=(
            IndividualElement(
                "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
            ),
        ),
        erc_amount=Decimal(0),
        public_end_of_service=None,
        personal_withholdings=(
            PersonalWithholding(
                "cessione_1",
                PersonalWithholdingKind.SALARY_ASSIGNMENT,
                date(2025, 11, 3),
                date(2026, 1, 1),
                Decimal("9000.00"),
                Decimal("250.00"),
            ),
            PersonalWithholding(
                "damage_1",
                PersonalWithholdingKind.EMPLOYER_ADVANCE,
                date(2025, 12, 8),
                date(2026, 1, 1),
                Decimal("900.00"),
                damage=DamageClaim(DamagedThing.LIGHT_VEHICLE, gross_fault=False),
            ),
        ),
        tax_returns=(
            Form730Settlement(
                date(2026, 6, 20),
                (Form730Line(Form730Kind.IRPEF_BALANCE, Decimal("-120.00")),),
                2,
            ),
        ),
        contribution_exemption=ContributionExemption(
            ExemptionMeasure.WOMEN, date(2026, 1, 1), territorial=True
        ),
        mothers_exemption=MothersExemption(date(2015, 4, 2)),
    )


def _employer() -> EmployerProfile:
    return EmployerProfile(
        headcount=Headcount(50),
        activity=next(iter(EmployerActivity)),
        agricultural_zone=next(iter(AgriculturalZone)),
        inps_sector=next(iter(TaxSector)),
        inail_rate=InailCoverage.NOT_APPLICABLE,
        options={"patron_permits": "permits"},
        fund_rates={
            "ascom_covelco": FundRate(
                Decimal("0.012"), Decimal("0.001"), FundRateBase.MONTHLY_PAY
            )
        },
        second_level_elements=(
            SecondLevelElement(
                "premio_presenza",
                Decimal("50.00"),
                SecondLevelAgreement.TERRITORIAL,
                date(2026, 1, 1),
                date(2026, 12, 31),
                levels=("C3",),
                extra_months=False,
                tfr_relevant=False,
            ),
        ),
        second_level_rates=(
            SecondLevelRate(
                SupplementWork.NIGHT,
                Decimal("0.25"),
                RateUnit.PERCENTAGE,
                SecondLevelAgreement.COMPANY,
                date(2026, 1, 1),
                date(2026, 12, 31),
                levels=("C3",),
                hours_paid_apart=True,
            ),
        ),
    )


def _family() -> FamilyComposition:
    child = Dependent(
        list(DependentRelationship)[1],
        birth_date=date(2015, 4, 2),
        allocation_pct=Decimal("0.5"),
        dependent_from=None,
        dependent_until=None,
    )
    return FamilyComposition(dependents=(child,))


def _facts(events: tuple[WorkEvent, ...]) -> PeriodFacts:
    return PeriodFacts(
        contributable_hours=ContributableHours(Decimal(120)),
        ordinary_hours_worked=ContributableHours(
            Decimal(120), at_levels=(LevelHours("4", Decimal(40)),)
        ),
        paid_holiday_days=PaidHolidayDays(1),
        events=events,
        regione="IT-45",
        comune_belfiore="F257",
        family_composition=_family(),
        commission=CommissionFacts(twelve_month_average=Decimal("800.00")),
        home_work=HomeWorkFacts(Decimal("950.00"), measured_hours=Decimal(80)),
    )


def _prior_year() -> PriorYearTaxFacts:
    return PriorYearTaxFacts(
        employment_income=Decimal("31000.00"),
        waived_regimes=frozenset(SubstituteTaxRegime),
        shortfall_deferral=ShortfallDeferralRequest(date(2026, 1, 15)),
        foreign_taxes=(
            ForeignTaxPaid("FR", Decimal(1000), Decimal(200)),
            ForeignTaxPaid(
                "FR",
                Decimal(500),
                Decimal(80),
                earlier=EarlierYearTax(
                    2025, Decimal(6000), Decimal(4000), Decimal(30000), Decimal(0)
                ),
            ),
        ),
    )


def _current_year() -> CurrentYearTaxFacts:
    return CurrentYearTaxFacts(
        tax_year=2026,
        other_employment_income=Decimal(1000),
        other_employment_inps_base=Decimal(0),
        other_income=Decimal("500.00"),
        main_dwelling_income=Decimal(0),
        exempt_regime_income=Decimal(0),
        estimated_on=date(2026, 1, 10),
        quality=next(iter(IncomeEstimateQuality)),
        prior_employers=(
            PriorEmployerIncome(
                EmploymentSpell(date(2026, 1, 1), date(2026, 1, 31), fixed_term=True),
                Decimal(1000),
                Decimal(150),
                Decimal(0),
                Decimal(20),
                Decimal(5),
                Decimal(8),
                Decimal(0),
            ),
        ),
        art15_expenses=(Art15Expense(Art15Kind.HEALTH, Decimal(300)),),
    )


def _period_input(contract: Contract, events: tuple[WorkEvent, ...]) -> PeriodInput:
    return PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=_employment(contract),
        employer=_employer(),
        facts=_facts(events),
        prior_year=_prior_year(),
        current_year=_current_year(),
    )


def _calendar_override() -> CalendarOverride:
    calendar = WorkCalendar(
        2026,
        extra_months=(
            ExtraMonthSchedule(next(iter(ExtraMonthKind)), "Tredicesima", 12),
        ),
    )
    return CalendarOverride(
        calendar, next(iter(CalendarOverrideReason)), "Company calendar"
    )


def _competence_year(opening_state: PeriodState | None = None) -> CompetenceYearPlan:
    periods: dict[int | str, PeriodFacts] = {
        3: _facts(tuple(_EVENTS.values())),
        "2026-12-thirteenth": PeriodFacts(),
    }
    return CompetenceYearPlan(
        year=2026,
        employment=_employment(Permanent()),
        employer=_employer(),
        prior_year=_prior_year(),
        current_year=_current_year(),
        periods=periods,
        calendar_override=_calendar_override(),
        payment_day=27,
        payment_dates={12: date(2027, 1, 10)},
        employment_changes=(EmploymentChange(date(2026, 7, 1), level_code="C2"),),
        opening_state=opening_state,
    )


def _tax_year() -> TaxYearPlan:
    return TaxYearPlan(
        tax_year=2026,
        competence_years=(_competence_year(),),
        opening_state=PeriodState.zero(),
        current_year=_current_year(),
    )


def _public_employee() -> PeriodInput:
    request = _period_input(Permanent(), ())
    employment = dataclasses.replace(
        request.employment,
        pension_fund=NoPensionFund(),
        public_end_of_service=next(iter(PublicEndOfService)),
        tfr_treasury_fund=None,
        weekly_hours=SharedWeeklyHours(Decimal(15), job_hours=Decimal(30)),
        work_pattern=None,
        service_lodging=ServiceLodging(
            heating=LodgingHeating.SUBSTITUTE, cadastral_income=Decimal(1)
        ),
        assigned_tasks={"lifts": Decimal(2), "sums_collected": Decimal("12.50")},
    )
    return dataclasses.replace(request, employment=employment)


def _requests() -> list[Request]:
    return [
        _period_input(Permanent(), tuple(_EVENTS.values())),
        _period_input(Permanent(), (_REFUND,)),
        *(_period_input(contract, ()) for contract in _CONTRACTS.values()),
        _public_employee(),
        _competence_year(PeriodState.zero()),
        _tax_year(),
    ]


def test_every_work_event_and_contract_type_has_a_sample() -> None:
    """A new event or contract type fails here until it has a sample."""
    assert set(_EVENTS) == set(typing.get_args(WorkEvent))
    assert set(_CONTRACTS) == set(typing.get_args(Contract.__value__))


@pytest.mark.parametrize(
    "event", list(_EVENTS.values()), ids=lambda e: type(e).__name__
)
def test_a_period_with_each_event_reads_back_equal(event: WorkEvent) -> None:
    """Every work event survives the round trip inside a period."""
    request = _period_input(Permanent(), (event,))
    assert request_from_json(request_to_json(request), PeriodInput) == request


@pytest.mark.parametrize(
    "contract", list(_CONTRACTS.values()), ids=lambda c: type(c).__name__
)
def test_a_period_with_each_contract_reads_back_equal(contract: Contract) -> None:
    """Every contract type survives the round trip inside a period."""
    request = _period_input(contract, ())
    assert request_from_json(request_to_json(request), PeriodInput) == request


def test_rotating_rest_dates_read_back_equal() -> None:
    """The two stated March rest dates survive JSON in date order."""
    request = _period_input(Permanent(), ())
    facts = dataclasses.replace(
        request.facts,
        weekly_rest_days=frozenset({date(2026, 3, 25), date(2026, 3, 26)}),
    )
    stated = dataclasses.replace(request, facts=facts)
    assert request_from_json(request_to_json(stated), PeriodInput) == stated


def test_a_competence_year_reads_back_equal_with_its_run_keys() -> None:
    """Month and run-id keys stay an int and a str, not JSON object keys."""
    plan = _competence_year(PeriodState.zero())
    read = request_from_json(request_to_json(plan), CompetenceYearPlan)
    assert read == plan
    assert set(read.periods) == {3, "2026-12-thirteenth"}
    assert read.facts_for(PayrollRun.regular(2026, 3)) == plan.facts_for(
        PayrollRun.regular(2026, 3)
    )


def test_a_public_employee_without_a_pension_fund_reads_back_equal() -> None:
    """The stated absence of a fund and the end-of-service regime survive."""
    request = _public_employee()
    assert request_from_json(request_to_json(request), PeriodInput) == request


def test_a_tax_year_reads_back_equal() -> None:
    """A tax-year plan with its competence years survives the round trip."""
    plan = _tax_year()
    assert request_from_json(request_to_json(plan), TaxYearPlan) == plan


def test_the_text_is_stable_and_carries_its_schema() -> None:
    """Sets are sorted and keys ordered: one request, one text."""
    request = _period_input(Permanent(), ())
    text = request_to_json(request)
    payload = json.loads(text)
    assert payload["schema_version"] == REQUEST_SCHEMA_VERSION
    assert set(payload) == {"schema_version", "request"}
    roles = payload["request"]["fields"]["employment"]["fields"]["roles"]
    assert roles == {"$set": ["addetto_primo_soccorso", "capo_squadra"]}
    assert request_to_json(request_from_json(text, PeriodInput)) == text


def _tags(value: object) -> set[str]:
    if isinstance(value, list):
        return {tag for item in value for tag in _tags(item)}
    if not isinstance(value, dict):
        return set()
    own = {value[key] for key in ("$type", "$enum") if key in value}
    return own | {tag for item in value.values() for tag in _tags(item)}


def test_the_samples_cover_every_request_type() -> None:
    """Each registered type outside the state is exercised by a round trip.

    The state types are exercised by the tests of the state codec.
    """
    written = {
        tag
        for request in _requests()
        for tag in _tags(json.loads(request_to_json(request)))
    }
    assert set(REQUEST_TYPES) - set(STATE_TYPES) <= written


def test_the_registry_holds_every_type_of_a_request() -> None:
    """Each dataclass and enum a request can hold has a tag, and only those."""
    registered = set(REQUEST_TYPES.values())
    reachable = support.reachable(
        (PeriodInput, CompetenceYearPlan, TaxYearPlan), support.domain_types()
    )
    difference = sorted(
        f"{c.__module__}.{c.__qualname__}" for c in registered ^ reachable
    )
    assert registered == reachable, difference
    assert len({cls.__name__ for cls in registered}) == len(registered)


def _envelope(**changes: object) -> str:
    payload = json.loads(request_to_json(_period_input(Permanent(), ())))
    payload.update(changes)
    return json.dumps(payload)


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("not json", id="not-json"),
        pytest.param("[]", id="not-an-object"),
        pytest.param(_envelope(schema_version=0), id="other-schema"),
        pytest.param(_envelope(request=[1]), id="request-not-an-object"),
        pytest.param(
            _envelope(request={"$type": "TaxYearPlan", "fields": {}}), id="other-kind"
        ),
    ],
)
def test_a_text_that_is_not_a_period_input_is_rejected_whole(text: str) -> None:
    """The envelope is checked before any value: no field is named."""
    with pytest.raises(InvalidInputError) as caught:
        request_from_json(text, PeriodInput)
    assert caught.value.field is None


def test_the_first_rejected_value_is_raised_at_its_path() -> None:
    """A constructor error names the field from the root of the request."""
    payload = json.loads(
        request_to_json(_period_input(Permanent(), (FringeEvent(_DAY, _AMOUNT),)))
    )
    event = payload["request"]["fields"]["facts"]["fields"]["events"]["$tuple"][0]
    event["fields"]["amount"] = {"$decimal": "-1"}
    with pytest.raises(InvalidInputError) as caught:
        request_from_json(json.dumps(payload), PeriodInput)
    assert caught.value.field == "PeriodInput.facts.events[0].amount"


def test_a_sickness_episode_in_the_opening_state_reads_back() -> None:
    """An opening state inside a request is read with the request types."""
    zero = PeriodState.zero()
    accrual = zero.accrual.__class__(
        sickness_episodes=(SicknessEpisode("A", date(2026, 1, 5), date(2026, 1, 9)),),
        sickness_known_from=date(2026, 1, 1),
    )
    state = PeriodState(accrual=accrual, cash=zero.cash, history_known=False)
    plan = TaxYearPlan(
        tax_year=2026, competence_years=(_competence_year(),), opening_state=state
    )
    assert request_from_json(request_to_json(plan), TaxYearPlan) == plan


def test_an_old_schema_names_both_versions_and_what_to_do() -> None:
    """No migration: the error says which schema it found and which it reads."""
    with pytest.raises(InvalidInputError) as caught:
        request_from_json(_envelope(schema_version=1), PeriodInput)
    message = str(caught.value)
    assert "schema_version 1" in message
    assert repr(REQUEST_SCHEMA_VERSION) in message
    assert caught.value.remediation is not None
    assert "release that wrote it" in caught.value.remediation
