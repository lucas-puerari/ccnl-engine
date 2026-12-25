"""Handler registry mapping each WorkEvent type to its handler function.

A companion test asserts that the registry covers every member of ``WorkEvent``,
providing the same exhaustiveness guarantee as the ``assert_never`` it replaces.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ccnl_engine.absence.insured.extraordinary.handlers import (
    _handle_extraordinary_leave,
)
from ccnl_engine.absence.insured.handlers import (
    _handle_maternity_leave,
    _handle_work_injury,
)
from ccnl_engine.absence.insured.parental.handlers import _handle_parental_leave
from ccnl_engine.absence.insured.parental.hourly.handlers import (
    _handle_hourly_parental,
)
from ccnl_engine.absence.insured.paternity.handlers import _handle_paternity_leave
from ccnl_engine.absence.insured.permit.handlers import _handle_disability_permit
from ccnl_engine.absence.insured.recall.handlers import _handle_military_recall
from ccnl_engine.absence.insured.rest.handlers import _handle_nursing_rest
from ccnl_engine.absence.insured.violence.handlers import (
    _handle_gender_violence_leave,
)
from ccnl_engine.compensation.board.handlers import _handle_board_lodging
from ccnl_engine.compensation.board.price.handlers import _handle_board_taken
from ccnl_engine.compensation.hardship.handlers import _handle_hardship_work
from ccnl_engine.compensation.meal.handlers import _handle_meal_indennity
from ccnl_engine.compensation.polling_duty.handlers import _handle_polling_duty
from ccnl_engine.event.facade import (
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
    WelfareEvent,
    WorkInjuryEvent,
)
from ccnl_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
)
from ccnl_engine.extra_month.monthly.handlers import _handle_monthly_ratei
from ccnl_engine.leave.flexibility.handlers import _handle_flexibility_week
from ccnl_engine.leave.handlers import _handle_leave_taken
from ccnl_engine.leave.study.handlers import _handle_study_permit
from ccnl_engine.personal_withholding.fine.handlers import _handle_disciplinary_fine
from ccnl_engine.sickness.handlers import (
    _handle_sickness_episode,
)
from ccnl_engine.termination.handlers import (
    _handle_bilateral_fund,
    _handle_termination_tfr,
    _handle_tfr_advance,
)
from ccnl_engine.termination.notice.handlers import _handle_notice_indemnity
from ccnl_engine.variable_pay.arrears.handlers import _handle_arrears
from ccnl_engine.variable_pay.benefit.handlers import (
    _handle_fringe,
    _handle_welfare,
)
from ccnl_engine.variable_pay.crew.handlers import _handle_absent_teammate
from ccnl_engine.variable_pay.piecework.handlers import _handle_piecework
from ccnl_engine.variable_pay.travel.handlers import _handle_travel_allowance
from ccnl_engine.working_time.availability.handlers import _handle_availability
from ccnl_engine.working_time.call_back.handlers import _handle_call_back
from ccnl_engine.working_time.handlers import _handle_absence, _handle_standard
from ccnl_engine.working_time.presence.handlers import _handle_presence_work
from ccnl_engine.working_time.separate.handlers import _handle_separate_work
from ccnl_engine.working_time.standby.handlers import _handle_standby
from ccnl_engine.working_time.training.handlers import _handle_training_hours

__all__ = ["_HANDLER_REGISTRY", "EventEffect", "_EventHandlerCtx", "_EventHandlerFn"]

_EventHandlerFn = Callable[[Any, _EventHandlerCtx], EventEffect]

_HANDLER_REGISTRY: dict[type, _EventHandlerFn] = {
    OvertimeEvent: _handle_standard,
    NightShiftEvent: _handle_standard,
    HolidayWorkEvent: _handle_standard,
    ShiftWorkEvent: _handle_standard,
    StandbyEvent: _handle_standby,
    IntermittentAvailabilityEvent: _handle_availability,
    PresenceWorkEvent: _handle_presence_work,
    AbsenceEvent: _handle_absence,
    SickLeaveEvent: _handle_standard,
    BonusEvent: _handle_standard,
    WelfareEvent: _handle_welfare,
    FringeEvent: _handle_fringe,
    TravelAllowanceEvent: _handle_travel_allowance,
    ArrearsEvent: _handle_arrears,
    BilateralFundEvent: _handle_bilateral_fund,
    TerminationTFREvent: _handle_termination_tfr,
    TfrAdvanceEvent: _handle_tfr_advance,
    SicknessEpisode: _handle_sickness_episode,
    LeaveTakenEvent: _handle_leave_taken,
    FlexibilityWeekEvent: _handle_flexibility_week,
    MaternityLeaveEvent: _handle_maternity_leave,
    PaternityLeaveEvent: _handle_paternity_leave,
    GenderViolenceLeaveEvent: _handle_gender_violence_leave,
    MilitaryRecallEvent: _handle_military_recall,
    ParentalLeaveEvent: _handle_parental_leave,
    DisabilityPermitEvent: _handle_disability_permit,
    NursingRestEvent: _handle_nursing_rest,
    HourlyParentalLeaveEvent: _handle_hourly_parental,
    NoticeIndemnityEvent: _handle_notice_indemnity,
    ExtraordinaryLeaveEvent: _handle_extraordinary_leave,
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
