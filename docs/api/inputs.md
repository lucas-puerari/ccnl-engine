# `italian_payroll_engine.inputs`

Usa questo namespace per i dati oltre al percorso comune della radice: campi opzionali di `Employment`, `EmployerProfile` e `PeriodFacts`, fisco, calendario, modalità del motore, stato iniziale e saldi importati. Per i tipi di stato leggi [Stato iniziale e saldi importati](../engine/opening-state.md).

## Contratto, ore e anzianità { #contract-type-hours-and-seniority }

::: italian_payroll_engine.inputs.Apprentice

::: italian_payroll_engine.inputs.ApprenticeshipProgramme

::: italian_payroll_engine.inputs.DualHours

::: italian_payroll_engine.inputs.FixedTerm

::: italian_payroll_engine.inputs.NaspiExclusion

::: italian_payroll_engine.inputs.Permanent

::: italian_payroll_engine.inputs.WorkerCategory

::: italian_payroll_engine.inputs.EmploymentChange

::: italian_payroll_engine.inputs.EmploymentPeriod

::: italian_payroll_engine.inputs.EmploymentSpell

::: italian_payroll_engine.inputs.WeeklyHours

::: italian_payroll_engine.inputs.WorkPattern

::: italian_payroll_engine.inputs.Weekday

::: italian_payroll_engine.inputs.ServiceLodging

::: italian_payroll_engine.inputs.SharedWeeklyHours

::: italian_payroll_engine.inputs.ImpatriatiRegime

::: italian_payroll_engine.inputs.LodgingHeating

::: italian_payroll_engine.inputs.Rota

::: italian_payroll_engine.inputs.HigherDuties

::: italian_payroll_engine.inputs.CommissionFacts

::: italian_payroll_engine.inputs.HomeWorkFacts

::: italian_payroll_engine.inputs.ContributableHours

::: italian_payroll_engine.inputs.LevelHours

::: italian_payroll_engine.inputs.PaidHolidayDays

::: italian_payroll_engine.inputs.SecondLevelAgreement

::: italian_payroll_engine.inputs.SecondLevelElement

::: italian_payroll_engine.inputs.SecondLevelRate

::: italian_payroll_engine.inputs.SupplementWork

::: italian_payroll_engine.inputs.RateUnit

::: italian_payroll_engine.inputs.FundRate

::: italian_payroll_engine.inputs.FundRateBase

::: italian_payroll_engine.inputs.SeniorityFact

::: italian_payroll_engine.inputs.SeniorityPromotion

::: italian_payroll_engine.inputs.EarnedIncrements

::: italian_payroll_engine.inputs.SenioritySource

::: italian_payroll_engine.inputs.ContributionHistory

::: italian_payroll_engine.inputs.EmploymentSector

::: italian_payroll_engine.inputs.PensionFundEnrolment

::: italian_payroll_engine.inputs.NoPensionFund

::: italian_payroll_engine.inputs.PublicEndOfService

::: italian_payroll_engine.inputs.TfrFundBalance

::: italian_payroll_engine.inputs.TfrQuotaYtd

::: italian_payroll_engine.inputs.TfrAdvancePaid

::: italian_payroll_engine.inputs.EmployerActivity

::: italian_payroll_engine.inputs.AgriculturalZone

::: italian_payroll_engine.inputs.InailCoverage

::: italian_payroll_engine.inputs.TaxSector

::: italian_payroll_engine.inputs.TerminationCause

::: italian_payroll_engine.inputs.DismissalGround

::: italian_payroll_engine.inputs.NaspiCase

::: italian_payroll_engine.inputs.CollectiveDismissal

## Famiglia e dati fiscali { #family-and-tax-facts }

::: italian_payroll_engine.inputs.FamilyComposition

::: italian_payroll_engine.inputs.Dependent

::: italian_payroll_engine.inputs.DependentRelationship

::: italian_payroll_engine.inputs.IndividualElement

::: italian_payroll_engine.inputs.PriorYearTaxFacts

::: italian_payroll_engine.inputs.CurrentYearTaxFacts

::: italian_payroll_engine.inputs.PriorEmployerIncome

::: italian_payroll_engine.inputs.Art15Expense

::: italian_payroll_engine.inputs.Art15Kind

::: italian_payroll_engine.inputs.IncomeEstimateQuality

::: italian_payroll_engine.inputs.ForeignTaxPaid

::: italian_payroll_engine.inputs.EarlierYearTax

::: italian_payroll_engine.inputs.Form730Settlement

::: italian_payroll_engine.inputs.Form730Line

::: italian_payroll_engine.inputs.Form730Kind

::: italian_payroll_engine.inputs.Form730Installment

::: italian_payroll_engine.inputs.ContributionExemption

::: italian_payroll_engine.inputs.ExemptionMeasure

::: italian_payroll_engine.inputs.MothersExemption

::: italian_payroll_engine.inputs.ShortfallDeferralRequest

::: italian_payroll_engine.inputs.SubstituteTaxRegime

## Pignoramenti e cessioni del quinto { #garnishments-and-salary-assignments }

Vedi [Stato paga: pignoramenti e cessioni del quinto](../engine/payroll-state-next-year.md#garnishments-and-salary-assignments).

::: italian_payroll_engine.inputs.PersonalWithholding

::: italian_payroll_engine.inputs.PersonalWithholdingKind

::: italian_payroll_engine.inputs.DamageClaim

::: italian_payroll_engine.inputs.DamagedThing

## Calendario e modalità del motore { #calendar-and-engine-mode }

::: italian_payroll_engine.inputs.WorkCalendar

::: italian_payroll_engine.inputs.CalendarOverride

::: italian_payroll_engine.inputs.CalendarOverrideReason

::: italian_payroll_engine.inputs.EngineMode

## Stato iniziale e saldi importati { #opening-state-and-imported-balances }

::: italian_payroll_engine.inputs.PeriodState

::: italian_payroll_engine.inputs.StoredState

::: italian_payroll_engine.inputs.StateProducer

::: italian_payroll_engine.inputs.StateOrigin

::: italian_payroll_engine.inputs.SchemaMigration

::: italian_payroll_engine.inputs.stored_closing_state

::: italian_payroll_engine.inputs.stored_imported_state

::: italian_payroll_engine.inputs.stored_state_to_json

::: italian_payroll_engine.inputs.stored_state_from_json

::: italian_payroll_engine.inputs.OpeningBalances

::: italian_payroll_engine.inputs.InpsBaseYtd

::: italian_payroll_engine.inputs.LeaveBalance

::: italian_payroll_engine.inputs.ImportedRatei

::: italian_payroll_engine.inputs.ExtraMonthKind

::: italian_payroll_engine.inputs.ExtraMonthSchedule

::: italian_payroll_engine.inputs.PaymentId

::: italian_payroll_engine.inputs.PayrollRunId

::: italian_payroll_engine.inputs.RunKind

::: italian_payroll_engine.inputs.RecoveryObligation

::: italian_payroll_engine.inputs.RecoveryPlan

::: italian_payroll_engine.inputs.SurtaxComponent

::: italian_payroll_engine.inputs.SurtaxObligation

::: italian_payroll_engine.inputs.DeferredShortfall

## Saldi di partenza { #state-types }

Sono i tipi che compongono `PeriodState`. Servono se costruisci a mano lo stato iniziale, per esempio quando inizi a calcolare a metà anno: vedi [Stato iniziale e saldi importati](../engine/opening-state.md#state-built-by-hand).

::: italian_payroll_engine.inputs.EmploymentAccrualState

::: italian_payroll_engine.inputs.ExtraMonthWindow

::: italian_payroll_engine.inputs.LeaveAccount

::: italian_payroll_engine.inputs.TaxCashState

::: italian_payroll_engine.inputs.EarningsYtd

::: italian_payroll_engine.inputs.FringeYtd

::: italian_payroll_engine.inputs.TaxYtd

::: italian_payroll_engine.inputs.WithholdingShortfall

::: italian_payroll_engine.inputs.TrattamentoAccount

::: italian_payroll_engine.inputs.SommaEsenteAccount

::: italian_payroll_engine.inputs.UlterioreDetrazioneAccount

::: italian_payroll_engine.inputs.RegimeCapAccount

::: italian_payroll_engine.inputs.EmploymentObligations

::: italian_payroll_engine.inputs.WithheldToDate

::: italian_payroll_engine.inputs.TerminationState

## Formato JSON della richiesta { #json-form-of-a-request }

`request_to_json` scrive in JSON un `PeriodInput`, `CompetenceYearPlan` o `TaxYearPlan`. `request_from_json` lo ricostruisce uguale passando dai costruttori: la convalida è la stessa di una richiesta Python. Ogni valore porta un tag di tipo (`{"$type": "Employment", "fields": {...}}`, `{"$enum": ...}`); i decimali sono stringhe (`{"$decimal": "1234.50"}`), le date seguono ISO 8601 (`{"$date": "2026-01-28"}`). Le mappe indicizzate per esecuzione conservano chiavi `int` o `str` (`{"$map": [[3, ...], ["2026-12-thirteenth", ...]]}`). L'involucro ha `schema_version`, incrementato quando cambia un campo. A differenza dello stato persistito, una richiesta non contiene la versione del motore o del bundle e si legge anche tra release.

La [richiesta di esempio nel repository](../examples/compare-case/request.json) mostra il formato. Ecco un periodo che supera il ciclo di scrittura e lettura:

```python
from datetime import date
from italian_payroll_engine import EmployerProfile, Employment, Headcount, PayrollRun, PeriodInput
from italian_payroll_engine.inputs import Permanent, request_from_json, request_to_json

request = PeriodInput(
    run=PayrollRun.regular(year=2026, month=6),
    payment_date=date(2026, 6, 28),
    employment=Employment(ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent()),
    employer=EmployerProfile(headcount=Headcount(50)),
)
assert request_from_json(request_to_json(request), PeriodInput) == request
```

::: italian_payroll_engine.inputs.request_to_json

::: italian_payroll_engine.inputs.request_from_json

Per importare più righe usa `validate_request_json`: legge lo stesso JSON e restituisce tutti gli errori invece di fermarsi al primo. Ogni `InvalidInputError` indica il percorso del valore rifiutato dalla radice, per esempio `PeriodInput.facts.events[1].hours`; una tupla vuota significa che la richiesta è valida. Un oggetto segnala al massimo un proprio errore e solo dopo la convalida dei figli. CCNL e livello vengono controllati dall'esecuzione, non qui.

::: italian_payroll_engine.inputs.validate_request_json
