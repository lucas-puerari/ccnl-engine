"""Handler registry mapping each WorkEvent type to its handler function.

A companion test asserts that the registry covers every member of ``WorkEvent``,
providing the same exhaustiveness guarantee as the ``assert_never`` it replaces.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from italian_payroll_engine.absence.insured.extraordinary.handlers import (
    _handle_extraordinary_leave,
)
from italian_payroll_engine.absence.insured.handlers import (
    _handle_maternity_leave,
    _handle_work_injury,
)
from italian_payroll_engine.absence.insured.parental.handlers import (
    _handle_parental_leave,
)
from italian_payroll_engine.absence.insured.parental.hourly.handlers import (
    _handle_hourly_parental,
)
from italian_payroll_engine.absence.insured.paternity.handlers import (
    _handle_paternity_leave,
)
from italian_payroll_engine.absence.insured.permit.handlers import (
    _handle_disability_permit,
)
from italian_payroll_engine.absence.insured.public.child.handlers import (
    handle_public_absence,
)
from italian_payroll_engine.absence.insured.public.extraordinary.handlers import (
    handle_public_extraordinary,
)
from italian_payroll_engine.absence.insured.public.handlers import (
    by_payer,
    handle_public_permit,
    handle_public_span,
    handle_public_violence,
)
from italian_payroll_engine.absence.insured.public.parental.handlers import (
    handle_public_parental,
    handle_public_parental_hours,
)
from italian_payroll_engine.absence.insured.public.rest.handlers import (
    handle_public_rest,
)
from italian_payroll_engine.absence.insured.recall.handlers import (
    _handle_military_recall,
)
from italian_payroll_engine.absence.insured.rest.handlers import _handle_nursing_rest
from italian_payroll_engine.absence.insured.support.handlers import handle_wage_support
from italian_payroll_engine.absence.insured.violence.handlers import (
    _handle_gender_violence_leave,
)
from italian_payroll_engine.absence.insured.weather.handlers import _handle_weather_stop
from italian_payroll_engine.compensation.board.handlers import _handle_board_lodging
from italian_payroll_engine.compensation.board.price.handlers import _handle_board_taken
from italian_payroll_engine.compensation.hardship.handlers import _handle_hardship_work
from italian_payroll_engine.compensation.meal.handlers import _handle_meal_indennity
from italian_payroll_engine.compensation.polling_duty.handlers import (
    _handle_polling_duty,
)
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    AbsentTeammateEvent,
    ArrearsEvent,
    BilateralFundEvent,
    BoardLodgingEvent,
    BoardTakenEvent,
    BonusEvent,
    CallBackEvent,
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    ExtraordinaryLeaveEvent,
    FlexibilityWeekEvent,
    FringeEvent,
    GenderViolenceLeaveEvent,
    HardshipWorkEvent,
    HolidayWorkEvent,
    HourlyParentalLeaveEvent,
    IntermittentAvailabilityEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MealIndennityEvent,
    MedicalVisitEvent,
    MilitaryRecallEvent,
    MonthlyRateiEvent,
    NightShiftEvent,
    NoticeIndemnityEvent,
    NursingRestEvent,
    OvertimeEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    PieceworkEvent,
    PollingDutyEvent,
    PresenceWorkEvent,
    SeparateWorkEvent,
    ShiftWorkEvent,
    SickLeaveEvent,
    SicknessEpisode,
    StandbyEvent,
    StudyPermitEvent,
    TerminationTFREvent,
    TfrAdvanceEvent,
    TrainingHoursEvent,
    TravelAllowanceEvent,
    WageSupportEvent,
    WeatherStopEvent,
    WelfareEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
)
from italian_payroll_engine.extra_month.monthly.handlers import _handle_monthly_ratei
from italian_payroll_engine.leave.flexibility.handlers import _handle_flexibility_week
from italian_payroll_engine.leave.handlers import _handle_leave_taken
from italian_payroll_engine.leave.study.handlers import _handle_study_permit
from italian_payroll_engine.personal_withholding.fine.handlers import (
    _handle_disciplinary_fine,
)
from italian_payroll_engine.sickness.handlers import (
    _handle_sickness_episode,
)
from italian_payroll_engine.sickness.medical.handlers import handle_medical_visit
from italian_payroll_engine.termination.handlers import (
    _handle_bilateral_fund,
    _handle_termination_tfr,
    _handle_tfr_advance,
)
from italian_payroll_engine.termination.notice.handlers import _handle_notice_indemnity
from italian_payroll_engine.variable_pay.arrears.handlers import _handle_arrears
from italian_payroll_engine.variable_pay.benefit.handlers import (
    _handle_fringe,
    _handle_welfare,
)
from italian_payroll_engine.variable_pay.crew.handlers import _handle_absent_teammate
from italian_payroll_engine.variable_pay.piecework.handlers import _handle_piecework
from italian_payroll_engine.variable_pay.rating.handlers import handle_rating_bonus
from italian_payroll_engine.variable_pay.reinstatement.handlers import (
    _handle_reinstatement,
)
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from italian_payroll_engine.variable_pay.travel.handlers import _handle_travel_allowance
from italian_payroll_engine.working_time.availability.handlers import (
    _handle_availability,
)
from italian_payroll_engine.working_time.call_back.handlers import _handle_call_back
from italian_payroll_engine.working_time.handlers import (
    _handle_absence,
    _handle_standard,
)
from italian_payroll_engine.working_time.presence.handlers import _handle_presence_work
from italian_payroll_engine.working_time.separate.handlers import _handle_separate_work
from italian_payroll_engine.working_time.standby.handlers import _handle_standby
from italian_payroll_engine.working_time.supplement.overtime.handlers import (
    _handle_overtime,
)
from italian_payroll_engine.working_time.training.handlers import _handle_training_hours

__all__ = ["_HANDLER_REGISTRY", "EventEffect", "_EventHandlerCtx", "_EventHandlerFn"]

_EventHandlerFn = Callable[[Any, _EventHandlerCtx], EventEffect]

_HANDLER_REGISTRY: dict[type, _EventHandlerFn] = {
    OvertimeEvent: _handle_overtime,
    NightShiftEvent: _handle_standard,
    HolidayWorkEvent: _handle_standard,
    ShiftWorkEvent: _handle_standard,
    StandbyEvent: _handle_standby,
    IntermittentAvailabilityEvent: _handle_availability,
    PresenceWorkEvent: _handle_presence_work,
    AbsenceEvent: by_payer(_handle_absence, handle_public_absence),
    SickLeaveEvent: _handle_standard,
    BonusEvent: handle_rating_bonus,
    WelfareEvent: _handle_welfare,
    FringeEvent: _handle_fringe,
    TravelAllowanceEvent: _handle_travel_allowance,
    ArrearsEvent: _handle_arrears,
    ReinstatementBackpayEvent: _handle_reinstatement,
    BilateralFundEvent: _handle_bilateral_fund,
    TerminationTFREvent: _handle_termination_tfr,
    TfrAdvanceEvent: _handle_tfr_advance,
    SicknessEpisode: _handle_sickness_episode,
    MedicalVisitEvent: handle_medical_visit,
    LeaveTakenEvent: _handle_leave_taken,
    FlexibilityWeekEvent: _handle_flexibility_week,
    MaternityLeaveEvent: by_payer(_handle_maternity_leave, handle_public_span),
    PaternityLeaveEvent: by_payer(_handle_paternity_leave, handle_public_span),
    GenderViolenceLeaveEvent: by_payer(
        _handle_gender_violence_leave, handle_public_violence
    ),
    MilitaryRecallEvent: _handle_military_recall,
    WageSupportEvent: handle_wage_support,
    WeatherStopEvent: _handle_weather_stop,
    ParentalLeaveEvent: by_payer(_handle_parental_leave, handle_public_parental),
    DisabilityPermitEvent: by_payer(_handle_disability_permit, handle_public_permit),
    NursingRestEvent: by_payer(_handle_nursing_rest, handle_public_rest),
    HourlyParentalLeaveEvent: by_payer(
        _handle_hourly_parental, handle_public_parental_hours
    ),
    NoticeIndemnityEvent: _handle_notice_indemnity,
    ExtraordinaryLeaveEvent: by_payer(
        _handle_extraordinary_leave, handle_public_extraordinary
    ),
    WorkInjuryEvent: _handle_work_injury,
    BoardLodgingEvent: _handle_board_lodging,
    BoardTakenEvent: _handle_board_taken,
    DisciplinaryFineEvent: _handle_disciplinary_fine,
    MealIndennityEvent: _handle_meal_indennity,
    HardshipWorkEvent: _handle_hardship_work,
    TrainingHoursEvent: _handle_training_hours,
    CallBackEvent: _handle_call_back,
    SeparateWorkEvent: _handle_separate_work,
    PollingDutyEvent: _handle_polling_duty,
    StudyPermitEvent: _handle_study_permit,
    PieceworkEvent: _handle_piecework,
    AbsentTeammateEvent: _handle_absent_teammate,
    MonthlyRateiEvent: _handle_monthly_ratei,
}
