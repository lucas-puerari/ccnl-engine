"""Variable work events for the period-first payroll engine.

Each event type carries the data needed to compute its gross amount and
accounting treatment (INPS, IRPEF, TFR bases).  Events are passed on
:class:`~italian_payroll_engine.period.requests.PeriodCalculationRequest` and
processed in ``calculate_period``.
"""

from __future__ import annotations

from italian_payroll_engine.absence.inputs import (
    AbsenceEvent,
    SickLeaveEvent,
)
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
from italian_payroll_engine.compensation.board.inputs import BoardLodgingEvent
from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent
from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.compensation.meal.inputs import MealIndennityEvent
from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent
from italian_payroll_engine.event.types import WORK_EVENT_TYPES, WorkEvent
from italian_payroll_engine.extra_month.monthly.inputs import MonthlyRateiEvent
from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from italian_payroll_engine.leave.inputs import FerieDonation, LeaveTakenEvent
from italian_payroll_engine.leave.study.inputs import StudyPermitEvent
from italian_payroll_engine.leave.study.models import StudyPermitKind
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.personal_withholding.fine.inputs import (
    DisciplinaryFineEvent,
)
from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from italian_payroll_engine.variable_pay.crew.inputs import AbsentTeammateEvent
from italian_payroll_engine.variable_pay.inputs import (
    BilateralFundEvent,
    BonusEvent,
    FringeEvent,
    WelfareEvent,
)
from italian_payroll_engine.variable_pay.piecework.inputs import PieceworkEvent
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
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
from italian_payroll_engine.working_time.training.inputs import TrainingHoursEvent

__all__ = [
    "WORK_EVENT_TYPES",
    "AbsenceEvent",
    "AbsentTeammateEvent",
    "ArrearsEvent",
    "BilateralFundEvent",
    "BoardLodgingEvent",
    "BoardTakenEvent",
    "BonusEvent",
    "CallBackEvent",
    "DisabilityPermitEvent",
    "DisciplinaryFineEvent",
    "ExtraordinaryLeaveEvent",
    "FerieDonation",
    "FlexibilityWeekEvent",
    "FringeEvent",
    "GenderViolenceLeaveEvent",
    "HardshipWorkEvent",
    "HolidayWorkEvent",
    "HolidayWorkKind",
    "HourlyParentalLeaveEvent",
    "InsuredPermitKind",
    "IntermittentAvailabilityEvent",
    "LeaveBucket",
    "LeaveHours",
    "LeaveTakenEvent",
    "MaternityLeaveEvent",
    "MaternityVariablePay",
    "MealIndennityEvent",
    "MedicalVisitEvent",
    "MilitaryRecallEvent",
    "MonthlyRateiEvent",
    "NightShiftEvent",
    "NoticeIndemnityEvent",
    "NursingRestEvent",
    "OvertimeEvent",
    "OvertimeKind",
    "ParentalLeaveEvent",
    "ParentalLeaveTaken",
    "PaternityLeaveEvent",
    "PieceworkEvent",
    "PollingDutyEvent",
    "PresenceWorkEvent",
    "ReinstatementBackpayEvent",
    "SeparateWorkEvent",
    "SeparateWorkKind",
    "SeparateWorkTime",
    "ShiftKind",
    "ShiftWorkEvent",
    "SickLeaveEvent",
    "SicknessEpisode",
    "StandbyEvent",
    "StandbyKind",
    "StudyPermitEvent",
    "StudyPermitKind",
    "TerminationTFREvent",
    "TfrAdvanceEvent",
    "TrainingHoursEvent",
    "TravelAllowanceEvent",
    "WageSupportEvent",
    "WeatherStopDay",
    "WeatherStopEvent",
    "WelfareEvent",
    "WorkEvent",
    "WorkInjuryEvent",
]
