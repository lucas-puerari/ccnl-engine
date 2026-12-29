# `ccnl_engine.events`

Passa gli eventi di lavoro in `PeriodFacts.events` quando calcoli una busta paga. Ogni evento modifica lordo, netto e costo del datore di lavoro secondo il proprio trattamento. Per le regole e le fasce CCNL, leggi [Regole di lavoro](../engine/work-rules.md).

::: ccnl_engine.events.AbsenceEvent

::: ccnl_engine.events.ArrearsEvent

::: ccnl_engine.events.BilateralFundEvent

::: ccnl_engine.events.BonusEvent

::: ccnl_engine.events.DisabilityPermitEvent

::: ccnl_engine.events.ExtraordinaryLeaveEvent

::: ccnl_engine.events.FringeEvent

::: ccnl_engine.events.HolidayWorkEvent

::: ccnl_engine.events.HolidayWorkKind

::: ccnl_engine.events.HourlyParentalLeaveEvent
::: ccnl_engine.events.InsuredPermitKind

::: ccnl_engine.events.LeaveBucket

::: ccnl_engine.events.LeaveTakenEvent
::: ccnl_engine.events.FlexibilityWeekEvent
::: ccnl_engine.events.MaternityLeaveEvent

::: ccnl_engine.events.MaternityVariablePay

::: ccnl_engine.events.MonthlyRateiEvent

::: ccnl_engine.events.NoticeIndemnityEvent

::: ccnl_engine.events.NursingRestEvent

::: ccnl_engine.events.BoardLodgingEvent

::: ccnl_engine.events.BoardTakenEvent

::: ccnl_engine.events.DisciplinaryFineEvent

::: ccnl_engine.events.HardshipWorkEvent

::: ccnl_engine.events.TrainingHoursEvent

::: ccnl_engine.events.CallBackEvent

::: ccnl_engine.events.SeparateWorkEvent

::: ccnl_engine.events.SeparateWorkKind

::: ccnl_engine.events.SeparateWorkTime

::: ccnl_engine.events.PieceworkEvent

::: ccnl_engine.events.AbsentTeammateEvent

::: ccnl_engine.events.PollingDutyEvent

::: ccnl_engine.events.StudyPermitEvent

::: ccnl_engine.events.StudyPermitKind

::: ccnl_engine.events.MealIndennityEvent

::: ccnl_engine.events.NightShiftEvent

::: ccnl_engine.events.OvertimeEvent

::: ccnl_engine.events.OvertimeKind

::: ccnl_engine.events.ParentalLeaveEvent

::: ccnl_engine.events.ParentalLeaveTaken

::: ccnl_engine.events.PaternityLeaveEvent

::: ccnl_engine.events.GenderViolenceLeaveEvent

::: ccnl_engine.events.MilitaryRecallEvent

::: ccnl_engine.events.PeriodId

::: ccnl_engine.events.LeaveHours

::: ccnl_engine.events.ShiftKind

::: ccnl_engine.events.ShiftWorkEvent

::: ccnl_engine.events.SickLeaveEvent

::: ccnl_engine.events.SicknessEpisode

::: ccnl_engine.events.SeriousIllnessKind

In un episodio di malattia, `serious_illness_kind` registra una condizione documentata, non l'idoneità prevista dal contratto. Il contratto seleziona le condizioni ammesse con `SicknessCumulation.qualifying_kinds`. Se l'insieme è vuoto, il flag `serious_illness` determina i limiti estesi. Per l'art. 41 II servono un certificato specialistico attuale per una grave patologia elencata, l'invalidità civile certificata ai sensi della L. 68/99 oppure una terapia salvavita certificata collegata a una delle due condizioni.

::: ccnl_engine.events.InpsSicknessBase

::: ccnl_engine.events.SpettacoloSicknessBase

::: ccnl_engine.events.AgriculturalDays

::: ccnl_engine.events.StandbyEvent

::: ccnl_engine.events.IntermittentAvailabilityEvent

::: ccnl_engine.events.PresenceWorkEvent

::: ccnl_engine.events.StandbyKind

::: ccnl_engine.events.TerminationTFREvent

::: ccnl_engine.events.TfrAdvanceEvent

::: ccnl_engine.events.TravelAllowanceEvent

::: ccnl_engine.events.WeatherStopDay

::: ccnl_engine.events.WeatherStopEvent

::: ccnl_engine.events.WelfareEvent

::: ccnl_engine.events.WorkEvent

::: ccnl_engine.events.WorkInjuryEvent
