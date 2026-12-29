# `ccnl_engine.inputs`

Usa questo namespace per i dati oltre al percorso comune della radice: campi opzionali di `Employment`, `EmployerProfile` e `PeriodFacts`, fisco, calendario, modalità del motore, stato iniziale e saldi importati. Per i tipi di stato leggi [Stato iniziale e saldi importati](../engine/opening-state.md).

## Contratto, ore e anzianità { #contract-type-hours-and-seniority }

::: ccnl_engine.inputs.Apprentice

::: ccnl_engine.inputs.ApprenticeshipProgramme

::: ccnl_engine.inputs.DualHours

::: ccnl_engine.inputs.FixedTerm

::: ccnl_engine.inputs.NaspiExclusion

::: ccnl_engine.inputs.Permanent

::: ccnl_engine.inputs.WorkerCategory

::: ccnl_engine.inputs.EmploymentChange

::: ccnl_engine.inputs.EmploymentPeriod

::: ccnl_engine.inputs.EmploymentSpell

::: ccnl_engine.inputs.WeeklyHours

::: ccnl_engine.inputs.WorkPattern

::: ccnl_engine.inputs.Weekday

::: ccnl_engine.inputs.ServiceLodging

::: ccnl_engine.inputs.SharedWeeklyHours

::: ccnl_engine.inputs.ImpatriatiRegime

::: ccnl_engine.inputs.LodgingHeating

::: ccnl_engine.inputs.Rota

::: ccnl_engine.inputs.HigherDuties

::: ccnl_engine.inputs.CommissionFacts

::: ccnl_engine.inputs.HomeWorkFacts

::: ccnl_engine.inputs.ContributableHours

::: ccnl_engine.inputs.LevelHours

::: ccnl_engine.inputs.PaidHolidayDays

::: ccnl_engine.inputs.SecondLevelAgreement

::: ccnl_engine.inputs.SecondLevelElement

::: ccnl_engine.inputs.SecondLevelRate

::: ccnl_engine.inputs.RateUnit

::: ccnl_engine.inputs.FundRate

::: ccnl_engine.inputs.FundRateBase

::: ccnl_engine.inputs.SeniorityFact

::: ccnl_engine.inputs.SeniorityPromotion

::: ccnl_engine.inputs.EarnedIncrements

::: ccnl_engine.inputs.SenioritySource

::: ccnl_engine.inputs.ContributionHistory

::: ccnl_engine.inputs.EmploymentSector

::: ccnl_engine.inputs.PensionFundEnrolment

::: ccnl_engine.inputs.NoPensionFund

::: ccnl_engine.inputs.PublicEndOfService

::: ccnl_engine.inputs.TfrFundBalance

::: ccnl_engine.inputs.TfrQuotaYtd

::: ccnl_engine.inputs.TfrAdvancePaid

::: ccnl_engine.inputs.EmployerActivity

::: ccnl_engine.inputs.AgriculturalZone

::: ccnl_engine.inputs.InailCoverage

::: ccnl_engine.inputs.TaxSector

::: ccnl_engine.inputs.TerminationCause

::: ccnl_engine.inputs.DismissalGround

::: ccnl_engine.inputs.NaspiCase

::: ccnl_engine.inputs.CollectiveDismissal

## Famiglia e dati fiscali { #family-and-tax-facts }

::: ccnl_engine.inputs.FamilyComposition

::: ccnl_engine.inputs.Dependent

::: ccnl_engine.inputs.DependentRelationship

::: ccnl_engine.inputs.IndividualElement

::: ccnl_engine.inputs.PriorYearTaxFacts

::: ccnl_engine.inputs.CurrentYearTaxFacts

::: ccnl_engine.inputs.IncomeEstimateQuality

::: ccnl_engine.inputs.ForeignTaxPaid

::: ccnl_engine.inputs.ContributionExemption

::: ccnl_engine.inputs.ExemptionMeasure

::: ccnl_engine.inputs.MothersExemption

::: ccnl_engine.inputs.ShortfallDeferralRequest

::: ccnl_engine.inputs.SubstituteTaxRegime

## Pignoramenti e cessioni del quinto { #garnishments-and-salary-assignments }

Vedi [Stato paga: pignoramenti e cessioni del quinto](../engine/payroll-state-next-year.md#garnishments-and-salary-assignments).

::: ccnl_engine.inputs.PersonalWithholding

::: ccnl_engine.inputs.PersonalWithholdingKind

::: ccnl_engine.inputs.DamageClaim

::: ccnl_engine.inputs.DamagedThing

## Calendario e modalità del motore { #calendar-and-engine-mode }

::: ccnl_engine.inputs.WorkCalendar

::: ccnl_engine.inputs.CalendarOverride

::: ccnl_engine.inputs.CalendarOverrideReason

::: ccnl_engine.inputs.EngineMode

## Stato iniziale e saldi importati { #opening-state-and-imported-balances }

::: ccnl_engine.inputs.PeriodState

::: ccnl_engine.inputs.StoredState

::: ccnl_engine.inputs.StateProducer

::: ccnl_engine.inputs.StateOrigin

::: ccnl_engine.inputs.SchemaMigration

::: ccnl_engine.inputs.stored_closing_state

::: ccnl_engine.inputs.stored_imported_state

::: ccnl_engine.inputs.stored_state_to_json

::: ccnl_engine.inputs.stored_state_from_json

::: ccnl_engine.inputs.OpeningBalances

::: ccnl_engine.inputs.InpsBaseYtd

::: ccnl_engine.inputs.LeaveBalance

::: ccnl_engine.inputs.ImportedRatei

::: ccnl_engine.inputs.ExtraMonthKind

::: ccnl_engine.inputs.PaymentId

::: ccnl_engine.inputs.PayrollRunId

::: ccnl_engine.inputs.RecoveryObligation

::: ccnl_engine.inputs.RecoveryPlan

::: ccnl_engine.inputs.SurtaxComponent

::: ccnl_engine.inputs.SurtaxObligation

::: ccnl_engine.inputs.DeferredShortfall

## Formato JSON della richiesta { #json-form-of-a-request }

`request_to_json` scrive in JSON un `PeriodInput`, `CompetenceYearPlan` o `TaxYearPlan`. `request_from_json` lo ricostruisce uguale passando dai costruttori: la convalida è la stessa di una richiesta Python. Ogni valore porta un tag di tipo (`{"$type": "Employment", "fields": {...}}`, `{"$enum": ...}`); i decimali sono stringhe (`{"$decimal": "1234.50"}`), le date seguono ISO 8601 (`{"$date": "2026-01-28"}`). Le mappe indicizzate per esecuzione conservano chiavi `int` o `str` (`{"$map": [[3, ...], ["2026-12-thirteenth", ...]]}`). L'involucro ha `schema_version`, incrementato quando cambia un campo. A differenza dello stato persistito, una richiesta non contiene la versione del motore o del bundle e si legge anche tra release.

La [richiesta di esempio nel repository](../examples/compare-case/request.json) mostra il formato. Ecco un periodo che supera il ciclo di scrittura e lettura:

```python
from datetime import date
from ccnl_engine import EmployerProfile, Employment, Headcount, PayrollRun, PeriodInput
from ccnl_engine.inputs import Permanent, request_from_json, request_to_json

request = PeriodInput(
    run=PayrollRun.regular(year=2026, month=6),
    payment_date=date(2026, 6, 28),
    employment=Employment(ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent()),
    employer=EmployerProfile(headcount=Headcount(50)),
)
assert request_from_json(request_to_json(request), PeriodInput) == request
```

::: ccnl_engine.inputs.request_to_json

::: ccnl_engine.inputs.request_from_json

Per importare più righe usa `validate_request_json`: legge lo stesso JSON e restituisce tutti gli errori invece di fermarsi al primo. Ogni `InvalidInputError` indica il percorso del valore rifiutato dalla radice, per esempio `PeriodInput.facts.events[1].hours`; una tupla vuota significa che la richiesta è valida. Un oggetto segnala al massimo un proprio errore e solo dopo la convalida dei figli. CCNL e livello vengono controllati dall'esecuzione, non qui.

::: ccnl_engine.inputs.validate_request_json
