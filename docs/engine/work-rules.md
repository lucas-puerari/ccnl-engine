# Straordinari, assenze e ferie

Passa gli eventi in `PeriodFacts.events` per valorizzare il lavoro oltre la paga mensile di base. Qui trovi gli input e il trattamento di straordinari, assenze, malattia, permessi e altre voci.

Per una singola elaborazione usa `PeriodInput.facts`; per l'anno usa `CompetenceYearPlan.periods`, indicizzato per mese o identificativo dell'elaborazione. Gli straordinari aumentano `period_gross`, le assenze non pagate compaiono in `unpaid_absence_deduction`; il fondo bilaterale cambia solo `period_net` e `period_employer_cost`. Ogni evento produce voci in `result.pay_items`. Importa i tipi da `italian_payroll_engine.events` e `PeriodFacts` e `PeriodInput` da `italian_payroll_engine`.

```python
--8<-- "docs/examples/event/example.py"
```

---

## Tipi di evento { #event-types }

Gli eventi sono dataclass immutabili. Un evento giornaliero usa di norma `event_date`; un periodo usa inizio e fine. Gli importi sono `Decimal`, validati alla creazione.

| Evento | Scheda |
|---|---|
| `OvertimeEvent` | [Straordinario](#overtimeevent) |
| `NightShiftEvent` | [Notturno](#nightshiftevent) |
| `HolidayWorkEvent` | [Festivo](#holidayworkevent) |
| `ShiftWorkEvent` | [Turni](#shiftworkevent) |
| `AbsenceEvent` | [Assenza](#absenceevent) |
| `SicknessEpisode` | [Malattia](#sicknessepisode) |
| `MaternityLeaveEvent` | [Maternità](#maternityleaveevent) |
| `PaternityLeaveEvent` | [Paternità](#paternityleaveevent) |
| `ParentalLeaveEvent` | [Congedo parentale](#parentalleaveevent) |
| `DisabilityPermitEvent` | [Permessi](#disabilitypermitevent) |
| `BoardLodgingEvent` | [Vitto e alloggio](#boardlodgingevent) |
| `MealIndennityEvent` | [Pasto](#mealindennityevent) |
| `NursingRestEvent` | [Riposi](#nursingrestevent) |
| `ExtraordinaryLeaveEvent` | [Congedo straordinario](#extraordinaryleaveevent) |
| `WorkInjuryEvent` | [Infortunio](#workinjuryevent) |
| `WeatherStopEvent` | [Sospensione](#weatherstopevent) |
| `SickLeaveEvent` | [Importo malattia](#sickleaveevent) |
| `FringeEvent` | [Fringe benefit](#fringeevent) |
| `WelfareEvent` | [Welfare](#welfareevent) |
| `TravelAllowanceEvent` | [Trasferta](#travelallowanceevent) |
| `StandbyEvent` | [Reperibilità](#standbyevent) |
| `BonusEvent` | [Premio](#bonusevent) |
| `BilateralFundEvent` | [Fondo](#bilateralfundevent) |
| `ArrearsEvent` | [Arretrati](#arrearsevent) |
| `TerminationTFREvent` | [Liquidazione TFR](#terminationtfrevent) |
| `PresenceWorkEvent` | [Presenza](#presenceworkevent) |
| `TfrAdvanceEvent` | [Acconto TFR](#tfradvanceevent) |
| `LeaveTakenEvent` | [Ferie e permessi](#leavetakenevent) |
| `StudyPermitEvent` | [Studio](#studypermitevent) |
| `PieceworkEvent` | [Cottimo](#pieceworkevent) |
| `AbsentTeammateEvent` | [Sostituzione](#absentteammateevent) |
| `PollingDutyEvent` | [Seggio](#pollingdutyevent) |

### Input e trattamento degli eventi { #event-input-and-treatment-reference }

Per i costruttori e i default consulta [API degli eventi](../api/events.md).

#### Straordinario { #overtimeevent }

`hours`, `hourly_rate` (default `None`: paga oraria CCNL), `multiplier` (default `None`: fascia CCNL), `kind` (`OvertimeKind`, default `WEEKDAY`). Paga `hours × hourly_rate × multiplier`; soggetto a INPS e IRPEF. Per il TFR vedi [maggiorazioni](#overtime-and-premiums-in-the-tfr-base).

#### Lavoro notturno { #nightshiftevent }

`supplement_amount` oppure `hours`: maggiorazione notturna, soggetta a INPS e IRPEF; TFR secondo la regola più sotto.

#### Lavoro festivo { #holidayworkevent }

`supplement_amount` oppure `hours`, `kind` (`HolidayWorkKind`, default `HOLIDAY`): maggiorazione per festività, domenica o riposo settimanale; INPS, IRPEF e TFR secondo la regola più sotto.

#### Lavoro a turni { #shiftworkevent }

`supplement_amount` oppure `hours`, `kind` (`ShiftKind`): maggiorazione per turno; INPS, IRPEF e TFR secondo la regola più sotto.

#### Assenza { #absenceevent }

`hours`, `hourly_rate` (default `None`: quota CCNL), `working_days`, `end_date`, `suspends_accrual`, `reason`, `no_pay_due`. L'assenza non pagata riduce la retribuzione, l'imponibile INPS e la base TFR.

#### Episodio di malattia { #sicknessepisode }

`episode_id`, `started_on`, `ended_on`, `relapse_of`, `prior_worked_days` (tempo determinato), `hospital_stays`, `has_dependants`, `serious_illness`. Il motore calcola trattenuta, indennità INPS, integrazione CCNL e carenza dei giorni del mese. Vedi [malattia](#sickness).

#### Maternità { #maternityleaveevent }

`started_on`, `ended_on`, `maternity_base_pay`, `first_day_of_leave`: congedo obbligatorio. Il motore calcola trattenuta, indennità INPS anticipata e integrazione CCNL per il mese. Vedi [congedi e infortunio](work-rules-events.md#maternity-and-paternity-leave).

#### Paternità { #paternityleaveevent }

`days`, `paternity_base_pay`: congedo obbligatorio di 10 giorni, 20 per nascita plurima. Il motore calcola trattenuta e indennità INPS anticipata nel mese. Vedi [congedi e infortunio](work-rules-events.md#maternity-and-paternity-leave).

#### Congedo parentale { #parentalleaveevent }

`started_on`, `ended_on`, `child_born_on`, `taken` (`ParentalLeaveTaken`), `protection_ended_on`, `single_parent`, `parental_base_pay`. Per il figlio della coppia, il motore calcola la trattenuta e l'indennità INPS giornaliera al 30% o all'80%. Vedi [congedi e infortunio](work-rules-events.md#maternity-and-paternity-leave).

#### Permesso per disabilità { #disabilitypermitevent }

`days`, `hours` (`LeaveHours`: `day`, `hours`), `kind`, `permit_base_pay`. Per assistere una persona con disabilità grave (art. 33 c. 3 L. 104/1992), il motore trattiene e restituisce per intero come indennità INPS anticipata. `kind` distingue le dieci ore mediche della L. 106/2025 e il congedo matrimoniale. Vedi [congedi e infortunio](work-rules-events.md#maternity-and-paternity-leave).

#### Vitto e alloggio { #boardlodgingevent }

`event_date`, `days`: giorni in cui il lavoratore domestico convivente non riceve vitto e alloggio in natura (CCNL lavoro domestico artt. 17 c. 7, 18 c. 1, 24 c. 2, 27 c. 9, 29 c. 7). Il motore paga in denaro il valore mensile in natura diviso 30 per i giorni (art. 36 c. 3: 6,66 € al giorno nel 2026). La base TFR non cambia: comprende già il valore dell'intero mese.

#### Indennità pasto { #mealindennityevent }

`event_date`, `days`: giorni senza il pasto dovuto a un domestico con presenza continuativa di almeno 6 ore (CCNL lavoro domestico art. 14 c. 8). Il motore paga il valore convenzionale `CCNLParameters.meal_indennity_daily` per i giorni (Tabella F 2026: 2,33 €).

#### Riposi per allattamento { #nursingrestevent }

`hours` (`LeaveHours`: `day`, `hours`), `child_born_on`: riposi nel primo anno del figlio (artt. 39-41 D.Lgs. 151/2001). Il motore trattiene la quota oraria CCNL e la restituisce per intero come indennità INPS anticipata. Vedi [congedi e infortunio](work-rules-events.md#maternity-and-paternity-leave).

#### Congedo straordinario { #extraordinaryleaveevent }

`started_on`, `ended_on`, `last_fixed_pay`: assistenza a persona con disabilità grave (art. 42 c. 5 D.Lgs. 151/2001). Il motore trattiene i giorni e anticipa l'indennità INPS entro il massimo annuo. Vedi [congedi e infortunio](work-rules-events.md#maternity-and-paternity-leave).

#### Infortunio { #workinjuryevent }

`injury_on`, `ended_on`, `inail_extra_months_pay`, `inail_ferie_pay`, `unjustified_absence_hours_before`, `disease_days_before` (solo malattia professionale), `contractual_wage_by_year`, `top_up_days_in_year`. Per l'inabilità temporanea il motore calcola trattenuta, carenza, indennità INAIL anticipata o meno e integrazione CCNL. Vedi [congedi e infortunio](work-rules-events.md#maternity-and-paternity-leave).

#### Sospensione per maltempo { #weatherstopevent }

`days` (`WeatherStopDay`: `day`, `hours`, `on_site`), `pending_hours`, `days_in_year`, `other_cause`, `daily_pay_before`: ore ferme in cantiere o giornate CISOA agricole. Il motore anticipa l'integrazione INPS e registra a parte la paga ancora dovuta per le ore in cantiere. Le ore non entrano in `ordinary_hours_worked`. Vedi [congedi e infortunio](work-rules-events.md#maternity-and-paternity-leave) e [CISOA](work-rules-taxed-events.md#days-of-cisoa-of-a-farm-worker).

#### Malattia calcolata dall'utente { #sickleaveevent }

`amount`, `sick_days`, `waiting_period_days`: importo sostitutivo del calcolo del motore. Soggetto a INPS e IRPEF, escluso dal TFR. Il risultato non è pagabile.

#### Fringe benefit { #fringeevent }

`amount`: art. 51 c. 3 TUIR. Esente finché il totale annuo resta entro la soglia; oltre la soglia diventa imponibile l'intero totale. Vedi [fringe benefit](work-rules-taxed-events.md#fringe-benefits).

#### Welfare { #welfareevent }

`amount`: esente da INPS e IRPEF, escluso dal TFR.

#### Trasferta { #travelallowanceevent }

`days`, `outside_municipality`, `meals_lodging` (obbligatorio), `daily_amount` oppure `hours_away`, `tfr_base`, `abroad`, `host_province`. Indennità giornaliera in denaro. Fuori comune è esente da INPS e IRPEF fino a 46,48 € al giorno (77,47 € all'estero); il limite scende di un terzo o due terzi se vitto o alloggio sono rimborsati o forniti (art. 51 c. 5 TUIR, art. 12 c. 2 L. 153/1969). Nel comune è tutta imponibile.

Senza `daily_amount` il motore usa `work_rules.travel_allowance`: fascia di `hours_away` per il personale viaggiante Logistica, art. 62, oppure `quotas` per i pasti e il pernottamento (Federmeccanica art. 7). Due pasti e pernottamento danno la trasferta intera; altrimenti valgono le singole quote indicate con `meals` e `overnight`. La base TFR prende nulla, tutto o la parte oltre l'esenzione secondo `tfr_base` o il CCNL. Un `trasfertista` (art. 51 c. 6) viene rifiutato.

Federmeccanica art. 7: `harsh_site` aumenta ogni importo del 10% (alta montagna, sottosuolo). `sick_days` e `sick_days_before` (quest'ultimo indica i giorni già pagati da altro evento o elaborazione) limitano a dieci i giorni di malattia in trasferta. `travel_hours` paga ciascuna ora di viaggio fuori orario all'85% della paga oraria, come retribuzione imponibile; i giorni di viaggio sono eventi separati. Se `travel_hours` è omesso, l'indennità viene comunque pagata (senza indennità l'evento è rifiutato); un avviso non bloccante chiede il campo, anche 0. Non si applica al quadro, al livello A1 o a `personale_direttivo`, che non ricevono quella paga. Per Edilizia ANCE operai art. 21 A, nei giorni con pernottamento `host_province` indica la provincia del cantiere: l'indennità territoriale maggiore si paga sulle ore ordinarie come retribuzione ordinaria.

#### Reperibilità { #standbyevent }

`kind` (`StandbyKind`: ore, giorno lavorato, riposo, festivo, settimana, settimana con festivo, settimana con festivo e riposo; notte, giorno o mese residenziale a quota fissa in Cooperative sociali e RSA AIOP art. 60), `quantity`, `calls`. Usa le tariffe per fascia di livello e data in `work_rules.standby_rules`, più il compenso per ogni chiamata con intervento. Imponibile IRPEF e INPS; TFR secondo CCNL (Federmeccanica: escluso). Senza tariffa per CCNL o data: `MissingRuleError`.

#### Premio { #bonusevent }

`amount`, `kind`, `agreement_signed_on`: premio una tantum. `kind` sceglie IRPEF ordinaria, regime PdR o regime del rinnovo.

#### Fondo bilaterale { #bilateralfundevent }

`employee_amount`, `employer_amount`, `in_cassa_edile_share`, `fund`, `employer_amount_taxable`: contributo al fondo bilaterale o sanitario. La quota datoriale entra nell'imponibile IRPEF se `employer_amount_taxable`. Vedi [fondi](pay-components-funds.md#bilateral-funds-fondi-bilaterali).

#### Arretrati { #arrearsevent }

`amount`, `separate_tax_rate` (facoltativo), `reference_period`, `in_tfr_base`: arretrati del rinnovo. Vedi [arretrati](work-rules-taxed-events.md#renewal-arrears).

#### Liquidazione TFR { #terminationtfrevent }

`amount`, `separate_tax_rate` (entrambi facoltativi): TFR alla cessazione (art. 19 TUIR). Vedi [liquidazione](pay-components.md#settlement-at-the-termination).

Se il CCNL prevede un'anzianità minima in caso di morte, indica `eligible_death_survivor=True` solo per il coniuge superstite o per un figlio minorenne già convivente e a carico del lavoratore. Con `False` il motore paga TFR e preavviso ordinari. Se non lo indichi, paga gli importi ordinari e segnala che il risultato è provvisorio. Il dato sta nell'evento del TFR e sceglie anche la fascia di preavviso per morte, se i due eventi sono nella stessa esecuzione. Chi è in prova, chi ha un contratto a termine e chi ha già superato il minimo mantengono l'anzianità ordinaria.

#### Lavoro durante la presenza { #presenceworkevent }

`hours`, `night_hours`, `level_code`, `rest_day_or_holiday`: lavoro richiesto durante la presenza notturna, alla paga oraria del livello (`work_rules.presence_work`) con una maggiorazione. Imponibile IRPEF, INPS e TFR. Vedi [assistenza notturna](domestic-work.md#night-care-and-relief-carers).

#### Acconto TFR { #tfradvanceevent }

`amount`, oppure nessun importo per la quota del mese: TFR anticipato, tassato separatamente dal datore che trattiene l'imposta. Vedi [acconto TFR](work-rules-taxed-events.md#tfr-advance-during-the-employment).

#### Ferie e permessi fruiti { #leavetakenevent }

`bucket` (`LeaveBucket`: `ferie`, `rol`, `ex_festivita`, `banca_ore`), `quantity` (giorni di ferie o ore di permesso). Non aggiunge paga: è già nel mensile. Scala il saldo. Vedi [ferie e permessi](#paid-leave-ferie-rol-and-ex-festivita).

#### Permesso studio { #studypermitevent }

`kind` (`StudyPermitKind`: `exam_preparation`, `right_to_study`, `compulsory_schooling`, `university_exam`, `graduation_exam`), `hours`, `hours_taken_before`. La paga mensile lo include. Il motore rifiuta le ore oltre il limite CCNL, riproporzionato per il part time quando previsto. Se il CCNL concede ore per un esame, usa un evento per ogni esame, indica solo le ore retribuite previste per quell'esame e lascia `hours_taken_before` a zero. Un CCNL può riservare queste ore a un ruolo, per esempio `sales_rep`.

#### Cottimo { #pieceworkevent }

`hours`, `profit`, `guarantee`, `average_profit`, `already_paid`. L'utile di cottimo si aggiunge al mensile; `work_rules.piecework` lo porta al minimo CCNL: quota del minimo orario per ora (Federmeccanica art. 2: 0,87% fino a 0,98%; Chimica affini PMI art. 28: 5%, senza la contingenza del 1994 tolta dal minimo con `base_deduction`). Per tariffa in assestamento o lavoro indiretto della squadra siderurgica vale una quota dell'utile medio.

Per un lavoro lungo, registra l'intero lavoro alla fine e sottrai gli acconti in `already_paid`. Il ruolo `cottimista` maggiora la paga oraria del minimo di cottimo per straordinario, notte, festivi e turni (p. 121), anche senza evento di cottimo. Con cottimo e maggiorazioni ma senza ruoli dichiarati, arriva un avviso non bloccante che chiede il ruolo. Imponibile IRPEF, INPS e TFR, salvo `supplement_tfr.piecework`; senza regola CCNL l'evento è rifiutato. Se il profitto è già parte delle ore (`work_rules.piecework.element`, Edilizia ANCE operai), usa invece un `IndividualElement` con quel codice.

#### Collega assente { #absentteammateevent }

`absent_pay`, `sharers`: dividi in parti uguali la paga del membro assente fra chi ha svolto il lavoro (`work_rules.crew_cover`; Federmeccanica, acciaierie, art. 9). Imponibile IRPEF, INPS e TFR. Rifiutato senza clausola nel CCNL o sottosettore.

#### Servizio al seggio { #pollingdutyevent }

`days`, `compensatory_rest`: servizio elettorale nel riposo, in giorno non lavorativo o festivo (art. 1 L. 69/1992). Aggiunge una quota giornaliera della paga mensile per giorno; con riposo compensativo non cambia nulla.

### Moltiplicatore dello straordinario { #overtime-multiplier }

L'art. 5 c. 5 D.Lgs. 66/2003 lascia la maggiorazione al CCNL: non esiste un moltiplicatore legale predefinito.

| `multiplier` | Fascia CCNL | Paga | Esito |
|---|---|---|---|
| `None` | presente | `1 + band` | decisione `overtime` `ccnl_overtime_band_applied`, origine `engine`, fascia e fonte |
| `None` | assente | nulla, `MissingRuleError` | elaborazione rifiutata; passa un moltiplicatore esplicito |
| esplicito | uguale alla fascia | valore passato | solo decisione `caller_supplied` |
| esplicito | diverso | valore passato | `caller_supplied` e problema `provisional` `caller_multiplier_differs_from_ccnl`, con entrambi i valori |
| esplicito | fascia assente | valore passato | solo `caller_supplied` |

Ogni moltiplicatore passato dall'utente è un blocco `caller_supplied_rule`: valida il valore fuori dal motore prima di pagare.

`kind` seleziona la fascia tramite `applies_to_kinds` in `work_rules.time_supplements.overtime_bands`: `WEEKDAY`, `NIGHT`, `HOLIDAY`, `REST_DAY`, `NIGHT_HOLIDAY`. `REST_DAY` è lo straordinario diurno nel riposo settimanale, distinto dalle festività dove previsto (Logistica viaggiante art. 13 c. 6: 30% sabato e domenica, 65% festività); senza fascia propria usa `HOLIDAY`. `HOLIDAY_COMPENSATORY_REST` e `NIGHT_HOLIDAY_COMPENSATORY_REST` valgono solo se il riposo è concesso (metalmeccanici: 35% anziché 55%). Altrimenti usa `HOLIDAY` o `NIGHT_HOLIDAY` a tariffa piena; anche in assenza della fascia compensativa. Per lavoro notturno nel riposo, usa `NIGHT_HOLIDAY` se il CCNL equipara riposo e festivo, altrimenti `NIGHT` (Turismo art. 220: dieci ore notturne del livello 4 valgono 157,74 € nel riposo, 177,46 € nel festivo).

Per il riposo settimanale a rotazione, `PeriodFacts.weekly_rest_days` indica le date del mese e sostituisce `Employment.weekly_rest_day` solo per la coincidenza con le festività.

`SUNDAY` e `NIGHT_SUNDAY` riguardano chi riposa in un altro giorno. Se li invii nel giorno `Employment.weekly_rest_day` (domenica per default), vengono pagati come inviati; se il CCNL prevede un'altra tariffa per il riposo, l'avviso provvisorio `sunday_overtime_on_the_weekly_rest_day` indica `REST_DAY`.

La prima fascia è quella percentuale `OT_*` senza soglie né condizioni. Se esistono soglie, il motore divide le ore e calcola un moltiplicatore ponderato, registrando `hour_tiers`:

- Settimanale (Commercio: 15% fino a 48 ore, poi 20%): passa `weekly_hours_before`.
- Supplementari part time (Autoscuole: 18% dalla seconda ora settimanale): conta gli eventi da lunedì a domenica per `event_date`. Fai un evento per settimana. Per ore già pagate nel mese precedente passa `weekly_supplementary_hours_before`; altrimenti avviso non bloccante `overtime_supplementary_week_unknown`.
- Giornaliera (metalmeccanici: 25% prime due ore, poi 30%): conta gli eventi della stessa data nell'ordine inviato. Contano tutti gli straordinari, anche notturni, sabato, festivi, riposo, accantonati o con moltiplicatore esplicito; non supplementari, elastiche o plurisettimanali. Separa i giorni e ordina le ore effettive.
- Ore lavorate nella giornata, ordinarie incluse (`daily_count: worked`: portieri dalla 10ª ora, terme oltre 8 ore nel riposo): passa `daily_hours_before`. `daily_hours_before` colloca anche gli straordinari successivi della stessa data. Per lo straordinario nel riposo (`REST_DAY`, o `SUNDAY` se domenica è riposo), si può omettere `daily_hours_before`: contano soltanto il lavoro festivo e lo straordinario precedente della data. Un'ora in due eventi riceve entrambe le maggiorazioni.
- Con soglia giornaliera e settimanale prende la fascia più alta raggiunta; una singola fascia con entrambe richiede entrambe le condizioni.

Se non può collocare una soglia, paga le ore alla fascia inferiore e segnala `provisional` `overtime_tier_not_applied`: manca `weekly_hours_before`; una data supera 24 ore straordinarie; i supplementari superano le ore disponibili fino al tempo pieno nella settimana; oppure manca `daily_hours_before` per la fascia sulle ore lavorate. Passa un moltiplicatore esplicito per le ore eccedenti; uguale alla fascia alta non genera differenza. Per eccezioni non verificabili (metalmeccanici: 50% dopo due ore di sabato, salvo riparazione e manutenzione), avviso non bloccante `overtime_tier_exception_not_checked`.

Per aliquote proprie dei turnisti (Telecomunicazioni: notte 40% invece di 50%; Energia: straordinario feriale dei quadri), senza `in_periodic_shift` paga come non turnista e avvisa `overtime_shift_status_unknown`. Nella settimana del terzo turno (Area comunicazione: 36 ore alla stessa paga, mese oltre 156 anziché 173) passa `third_shift_week` sull'evento straordinario, festivo o notturno del turnista; altrimenti usa l'ora normale e avvisa `third_shift_week_unknown`, senza bloccare. Se tutte le fasce di quel tipo iniziano oltre una soglia o non valgono alla data, non si ricava un moltiplicatore. Se esiste soltanto una tariffa oraria fissa `indennita_per_hour` (PA, scuola ATA Tabella E1.7), usa quella al posto di `hourly_rate` con moltiplicatore 1. `levels` restringe la fascia ai livelli indicati. La fonte della regola pagabile `overtime` compare in `capability_report.rule_sources`.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind

# Metalmeccanico OT_NOTTURNO 50%: 2 h x 15.00 EUR x 1.50 = 45.00 EUR.
night = OvertimeEvent(
    date(2026, 3, 10), Decimal(2), Decimal("15.00"), kind=OvertimeKind.NIGHT
)
# Without hourly_rate: 2 h x the CCNL hourly base x 1.50.
derived = OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=OvertimeKind.NIGHT)
```

### Paga oraria, maggiorazioni e quota di assenza CCNL { #hourly-rate-supplements-and-absence-quota-from-the-ccnl }

Se non passi `OvertimeEvent.hourly_rate`, `supplement_amount` per notte, festivo o turno, oppure `AbsenceEvent.hourly_rate`, il motore ricava il valore solo da una regola con fonte verificata.

| Valore | Calcolo | Regola |
|---|---|---|
| Base oraria | elementi mensili di `hourly_base_method` divisi per `parameters.hourly_divisor` vigente alla data | `work_rules.time_supplements.hourly_base_method` solo con `hourly_base_provenance` `verified` |
| Straordinario | base oraria | `ccnl_hourly_rate_derived` |
| Notte, festivo, domenica, riposo, turno | `rate × hours × hourly base`, oppure `base` della fascia | `supplement_bands` per lavoro, livello e ruolo; `ccnl_supplement_applied` |
| Assenza | `by_hourly`: ore per base oraria; `by_26`: `working_days × monthly / 26` (anche 22 e 30); `by_month_hours`: lunedì a venerdì del mese, oppure, senza `working_days`, `hours × monthly / hours of the full-time schedule in the month`; per assenza a ore, `hours × base oraria` fino alla quota giornaliera con `up_to_day`, oppure per ogni ora con `each_hour` (Cooperative sociali art. 41 e `each_hour_reasons`, sciopero di Funzioni centrali, Funzioni locali, Sanità). Il mensile è quello della base oraria salvo esclusioni `base_excluded` (Alimentari, ANAV). Il part time orizzontale usa le ore lavorate (art. 7 c. 2 D.Lgs. 81/2015); quello verticale è rifiutato. La trattenuta resta entro la [paga mensile](work-rules-events.md#unpaid-absences-and-the-pay-of-the-month). | `work_rules.absence_rules`: giorno solo `verified`, ora anche per analogia; `ccnl_absence_quota_applied` |
| Mese intero senza paga | intera paga mensile | `AbsenceEvent.no_pay_due`, `whole_month_without_pay` |

`hourly_base_method` sceglie elementi della paga mensile a tempo pieno; l'apprendista usa la percentuale della propria progressione. Opzioni: `minimo_tabellare`; `minimo_e_anzianita` (chimica art. 15 punto 1); `minimo_anzianita_e_contingenza` (Terme art. 24); `gross_incl_allowances` (minimo, scatti e indennità fisse in denaro). Per `Employment.individual_elements` (superminimi, merito, assegni ad personam), `time_supplements.individual_elements` stabilisce `included` nell'ora e maggiorazione (chimica art. 15 punto 1, Federmeccanica art. 3, Confapi art. 38, Studi artt. 95 e 135, Turismo artt. 148 e 151, FIPE artt. 157 e 160), `excluded` da entrambe, oppure `hour_only` (Commercio e Terziario art. 149: ora sulla retribuzione di fatto, maggiorazione sulla retribuzione normale; decisione con `multiplier_on_hour`). Se la fascia usa la sola paga base, eventualmente con contingenza, li esclude (Turismo art. 126, Terme art. 24 X: domenica 10%). La decisione indica `individual_elements`: `included`, `not_included` o `none`. Con elementi individuali e nessuna regola `verified` o `derived`, non ricava la tariffa.

Se il CCNL ha `hourly_divisor_weekly_hours` (Turismo, Pubblici Esercizi, Terziario: 40) e l'orario a tempo pieno dichiarato è diverso, il divisore non è modellato. Per livelli con più settimane normali (`usual_levels` in `week_divisors`: FISM 32 ore docenti, 35 educatori), senza `full_time_weekly_hours` usa il divisore CCNL e avvisa `full_time_week_default`. Per `role_week` (Chimica affini PMI art. 16: `discontinuo` fino a 48 ore), dichiara ruolo e `full_time_weekly_hours`: minimo, scatti, divisore e `long_week_overtime_bands` seguono l'orario. La clausola `lower` del sottosettore anticipa la soglia (concerie fino a 45 ore, 10% dalla 46ª invece della 49ª). `role_overtime_bands` sostituisce le fasce generali dello stesso tipo; `weekly_count: overtime` conta solo le ore straordinarie settimanali.

`SupplementBand` copre `night`, `holiday`, `holiday_compensatory_rest`, `sunday`, `rest_day`, `day_shift`, `night_shift`, talvolta solo livelli o ruoli di `Employment.roles` (Turismo `qualifica_notturna`: 12%; Terziario `impianto_carburante_autostradale`: 10% domenica). Per fasce di ruolo, indica i ruoli. Il motore registra soltanto la maggiorazione: se le ore vanno pagate a parte (`hours_paid_apart: true`, Turismo art. 220) o la clausola è incerta (`null`, chimica e metalmeccanici), segnala `provisional` `supplement_hours_not_posted`: non aggiunge la paga ordinaria di quelle ore. Se un ruolo non riceve straordinario (Metalmeccanico artigianato `funzioni_direttive` livello 1; Commercio, Confesercenti e DMO `preposto_direzione` nei primi due livelli, sola maggiorazione domenicale 30%), senza ruoli dichiarati paga come agli altri e avvisa `overtime_role_exclusion_unknown`.

Notte o turno di domenica sono trattati come ordinaria notte. Con `sunday_apart` nella fascia, il problema `provisional` `sunday_night_paid_as_ordinary_night` indica quale `HolidayWorkEvent` inviare. Se notte e festivo coincidono, invia un solo evento `NIGHT_HOLIDAY` o `NIGHT_SUNDAY` (Federmeccanica art. 7, maggiorazione onnicomprensiva; Chimica affini PMI art. 17, la maggiore assorbe la minore). Due eventi pagano due maggiorazioni.

Gli 8 CCNL pilota indicano nelle note di copertura «HOURLY RATE AND SUPPLEMENTS» cosa deriva il motore e cosa resta all'utente:

| CCNL | Notte | Festivo | Altro | Assenza |
|---|---|---|---|---|
| chimica-farmaceutica-federchimica | utente (finestra aziendale) | 50% | turno diurno 4% | utente (regola derivata) |
| turismo-federalberghi | 25% (ruolo 12%) | 20% | | 1/26 |
| pubblici-esercizi-fipe-angem | 25% | 20% | domenica 10% su paga base e contingenza | 1/26 |
| terziario-confesercenti, commercio-confcommercio | 15% | 30% | domenica 30% (ruolo 10%), riposo 30% | 1/26 |
| metalmeccanico-confapi | utente (finestra, colonna turni) | 55% | riposo compensativo 10% | utente (regola derivata) |
| metalmeccanico-federmeccanica | utente (finestra, colonna turni) | 50% | riposo compensativo 10% | utente (regola derivata) |
| studi-professionali-confprofessioni | utente (non confermato) | 30% | | 1/26 |

Se la categoria cambia la tariffa (Terme art. 24: domenica 50% operai, 65% impiegati), senza `Employment.category` il motore confronta le categorie del livello: paga la tariffa comune, ma se diversa o disponibile solo a una paga le ore senza maggiorazione. Segnala `incomplete` `premium_category_unknown` solo su quell'evento. Senza regola applicabile, `MissingRuleError` indica motivo e campo da fornire. Se manca un input (giorni lavorativi dell'assenza, ruoli, tipo di turno), `InvalidInputError` lo nomina. Un valore passato dall'utente viene usato come tale nella decisione `caller_supplied`, con i soli campi passati. Per arretrati `separate_tax_rate` viene dall'utente; il motore calcola la liquidazione TFR, con importo e aliquota modificabili.

### Straordinari e maggiorazioni nella base TFR { #overtime-and-premiums-in-the-tfr-base }

L'art. 2120 c. 2 c.c. include nel TFR le somme non occasionali salvo diversa previsione CCNL. Il motore legge prima `tfr` della fascia, poi `work_rules.supplement_tfr`, distinto per `overtime` (oltre l'orario normale) e `premiums` (notte, turni, domenica, festivo, supplementari part time e ore plurisettimanali entro l'orario normale).

| Valore | Effetto |
|---|---|
| `included` | incluso |
| `excluded` | escluso |
| `if_regular` | incluso se abituale, quando il CCNL tace |

Indica l'abitualità con `NightShiftEvent.regular`, `HolidayWorkEvent.regular`, `ShiftWorkEvent.regular` o `OvertimeEvent.non_occasional`. Il turno è abituale salvo `regular=False`; gli altri eventi senza indicazione restano esclusi e danno l'avviso `supplement_regularity_unstated` con l'importo escluso. Se la regola CCNL non è stata letta, esclude e avvisa `supplement_tfr_not_read`. Nessuno dei due avvisi blocca il cedolino. Chi matura TFS nella PA non matura TFR e non riceve questi avvisi.

### Malattia { #sickness }

Invia un `SicknessEpisode` con `episode_id` stabile e date dei certificati. Per una ricaduta usa `relapse_of`. Ripeti identificativo e inizio in ogni elaborazione ordinaria interessata; puoi prolungare `ended_on`. Solo l'elaborazione che registra il mensile, ordinaria o di cessazione senza ordinaria chiusa, accetta l'episodio. I giorni non vengono pagati due volte.

Il numero del giorno nell'episodio prosegue dopo una ricaduta:

| Giorni | INPS | Al lavoratore |
|---|---|---|
| 1-3, carenza | nulla | `carenza_integration_rate` CCNL, soltanto dopo `carenza_min_days` se previsti |
| 4-20 | 50% | quota della fascia CCNL o indennità INPS se maggiore; nessuna integrazione se la fascia è inferiore |
| 21-180 | 66,66% | stessa regola |
| oltre comporto | fascia INPS entro 180 giorni annui | sola quota INPS, con trattenuta e senza integrazione CCNL; problema `provisional`: il comporto chiude trattamento CCNL e tutela del posto, non l'indennità INPS (art. 2110 c.c.) |

La carenza non pagata non genera trattenuta in un giorno senza lavoro dovuto. Con part time verticale settimanale (`Employment.work_pattern`) scala solo i giorni pattuiti alla quota CCNL: in FIPE, lavoro lunedì a mercoledì e malattia giovedì a domenica, nessuna trattenuta. Giorni indennizzati, quote su 30 (domestici: giorni di calendario) e lavoratori senza orario dichiarato mantengono tutti i giorni della settimana. Se la malattia inizia in un giorno libero, applica l'intera aliquota INPS (circ. 182/1997 par. 1); la circ. 41/2006 par. 6-2 riduce quella iniziata in una pausa, senza chiarire la settimana: è una lettura dichiarata.

Durante `SicknessEpisode.hospital_stays`, senza familiari a carico (`has_dependants=False`), INPS paga due quinti dell'aliquota fino al giorno precedente le dimissioni (circ. INPS 132/2021 punto 2.3). Senza indicazione paga l'intera aliquota e avvisa `sickness_dependants_unknown`. Il CCNL integra la riduzione, tranne con `integration_follows_indemnity` (Turismo art. 228 c. 4). Day hospital conta come ricovero, ma un ricovero di un giorno viene letto come giorno di dimissione e pagato intero: limite noto.

Con `inps_recognized=False` INPS non paga. Per default il datore paga l'obiettivo CCNL meno la quota INPS; dopo la carenza non paga con `integration_follows_indemnity`, ma paga l'intera festività se `SicknessHoliday.when_denied` lo prevede (Pubblici Esercizi art. 131 c. 4). Senza diniego dichiarato la malattia è accettata. Con quota datoriale fissa `employer_share` (stabilimenti balneari e alberghi diurni), il festivo paga il maggiore fra quota e differenza rispetto all'indennità INPS. Se `inps_recognized` non è indicato, la quota fissa è omessa: il festivo arriva al massimo alla giornata intera e può risultare inferiore al dovuto.

Per stagionali, INPS paga direttamente malattia, maternità, paternità, congedo parentale e per violenza di genere, salvo anticipo previsto dal CCNL (art. 1 c. 6 D.L. 663/1979). È stagionale il `FixedTerm` con `naspi_exclusion` `SEASONAL` o `peak_period`. Con `seasonal_advanced` letto nel CCNL (Turismo e Pubblici Esercizi), il cedolino omette l'indennità e conserva l'integrazione. Altrimenti il datore anticipa e riceve l'avviso `inps_seasonal_payer_unknown`.

Per tempo determinato, INPS copre al massimo i giorni lavorati presso qualsiasi datore nei 12 mesi precedenti (`SicknessEpisode.prior_worked_days`, art. 5 c. 1 D.L. 463/1983). Con 30 giorni o meno, copre al massimo 30 giorni nell'anno solare e paga direttamente (c. 3). Il datore anticipa solo entro i giorni di calendario di impiego nei 12 mesi: i successivi sono pagati direttamente da INPS (c. 5), non nel cedolino. Gli operai agricoli a termine (`inps_regime` `agricoltura`, operai agricoli e florovivaisti) sono pagati direttamente dal primo giorno indennizzato, senza il limite del c. 1. Servono almeno 51 giorni negli elenchi (`SicknessEpisode.agricultural_days`), nell'anno precedente o, se la malattia passa al nuovo anno, nell'anno iniziale (circ. INPS 157/1984 punto 2.4). Contano anche i giorni non pagati. Il cambio d'anno non riavvia i limiti del c. 1 o del c. 3 nello stesso episodio (circ. INPS 160/1983). Oltre il limite, i giorni sono malattia non pagata `fixed_term_limit`, con trattenuta. Senza `prior_worked_days`, il limite non si applica e appare `provisional` `sickness_fixed_term_prior_work_unknown`. I 30 giorni e la fonte sono in `fixed_term` di `sickness/indemnity/rates.json`, citato fra le fonti della regola.

`work_rules.sickness_rules.inps_regime` sostituisce le aliquote INPS, non carenza, massimo di 180 giorni e copertura. Il bundle contiene `pubblici_esercizi`: 80% dal giorno 4 al 180 per dipendenti di pubblici esercizi e laboratori di pasticceria, con contributo datoriale aggiuntivo 0,77% (pagina INPS e circ. 71/1985). Regime senza tabella è errore dati. `inps.sick_pay_supplements` dell'anno aggiunge il contributo `sick_pay_supplement_employer` sul relativo imponibile INPS; se manca è errore dati. `meta.insured_groups` del CCNL associa i livelli ai gruppi; `inps.insured_groups` dell'anno esclude contributi di categoria (proprietari di fabbricati: portiere con IVS ridotta e senza malattia, impiegato senza malattia, circ. INPS 194/2014 Tabella 7.20). Senza contributo non c'è indennità INPS; l'apprendista segue aliquote e copertura legali. `sickness_rules.entitlement` specifica anzianità minima `service_months` e primi giorni non pagati `short_unpaid_days` di una malattia breve.

Stabilimenti balneari e alberghi diurni sono esclusi dal regime dei pubblici esercizi: artt. 250 e 266 CCNL danno INPS al 50% e a due terzi; la circ. 71/1985 collega l'80% e lo 0,77% alla classificazione dell'azienda. Usa `EmployerProfile.subsector` `stabilimenti_balneari` o `alberghi_diurni`. Il bar o ristorante interno è pubblico esercizio (art. 1 c. 1, I g): elabora il personale senza `subsector`, con 80% e 0,77%. Non è stato trovato un testo INPS che specifichi l'aliquota del CSC 7.05.03 o degli alberghi diurni.

INPS indennizza al massimo 180 giorni di malattia per anno solare, inclusi carenza, domeniche e festivi di tutti gli episodi registrati (circ. INPS 120/2004 allegato 2); non vede gli episodi non registrati. L'episodio che attraversa l'anno conserva carenza e fascia, ma può ottenere altri 180 giorni (circ. INPS 9/1983 punto 1 e 145/1993 punto 6):

- Se non aveva esaurito i 180 giorni al 31 dicembre, dal 1 gennaio.
- Se li aveva esauriti, dal 1 gennaio solo con lavoro ancora in corso e una retribuzione, anche piccola, a carico del datore. Oltre comporto: niente INPS e `provisional` `sickness_inps_new_year_suspended`. Entro comporto ma senza paga CCNL: calcola la quota e segnala `sickness_inps_new_year_unpaid` con lettura alternativa 0,00 €.
- Nel terzo anno, solo dopo una ripresa del lavoro, anche un giorno tra episodi.

La copertura deriva da `knowledge/sickness/indemnity/rates.json`: operai industria e terziario e impiegati terziario (fonte secondaria), operai edilizia e artigianato, quadri terziario e apprendisti (non verificati); esclusi impiegati e quadri industria (fonte secondaria), dirigenti, dipendenti pubblici e domestici (non verificati). Il file cita le fonti. Senza regola, paga solo il CCNL e segnala `provisional` `sickness_inps_cover_unknown`, indicando `category` se il livello non la determina. Di norma ogni giorno usa la fascia del mese di malattia, su 30 giorni. Il comporto termina oltre `max_duration_days` dell'episodio e ricadute; oltre `continuous_comporto_days` avvisa `sickness_continuous_comporto_passed` ma mantiene la paga. Alcuni CCNL sommano più episodi: vedi [cumulo della malattia](work-rules-sickness.md#sickness-counted-over-several-episodes).

La quota dei giorni usa `work_rules.absence_rules.daily_divisor_method`, come nei mesi di assunzione o cessazione, salvo `work_rules.sickness_rules.daily_divisor_method` (domestici: malattia in trentesimi, assenze in ventiseiesimi). Vedi [riposo settimanale](work-rules-sickness.md#days-and-weekly-rest). Il motore ordina gli episodi per inizio e scarta i giorni che superano la paga mensile ancora disponibile, indipendentemente dall'ordine negli input. Arrotonda una sola volta sul totale dei giorni: la trattenuta non supera il mensile. Registra `absence_deduction`, indennità `sickness_inps_item` fuori dall'imponibile contributivo (contributi figurativi), integrazione e carenza `sickness_item`. Il TFR conserva il mensile pieno (art. 2120 c. 3 c.c.).

Alcuni CCNL imputano al mensile soltanto la parte mensile dell'indennità e recuperano i ratei della 13ª e 14ª quando le pagano (`counted_indemnity: monthly_pay`, Autoscuole art. 23 D cc. 3-6). Il mese di malattia registra `ExtraMonthWindow.insurer_ratei`; l'elaborazione della mensilità aggiuntiva o l'ultima del rapporto trattiene `insurer_ratei_<run>`, fuori dagli imponibili INPS e IRPEF, non dalla base TFR. Se la malattia segue il pagamento della mensilità, trattiene nella propria elaborazione. Senza quota nota, `insurer_ratei_unknown` e nessuna trattenuta. La maternità usa analogamente `extra_months_withheld`.

Lo stato chiuso salva gli episodi fino all'ultimo giorno elaborato in `EmploymentAccrualState.sickness_episodes`; `OpeningBalances` importa le stesse registrazioni da un altro fornitore. Ogni episodio produce una decisione `sickness` con giorni classificati negli input. Senza `work_rules.sickness_rules` non registra nulla e segnala `incomplete` `sickness_rule_missing`; senza quota giornaliera CCNL, `incomplete` `sickness_daily_quota_missing`. Base giornaliera INPS, fasce e cumulo sono in [base INPS ed episodi](work-rules-sickness.md).

#### Mese con giorni diversi dal divisore { #a-month-whose-days-differ-from-the-divisor }

Nessun testo CCNL nel bundle spiega la trattenuta quando i giorni pagabili del mese differiscono dal divisore. Perciò `provisional` `sickness_month_quota_mismatch` compare se tutti i giorni pagabili di un mese interamente elaborato sono malattia ma resta paga (24/26 in febbraio con divisore 26), o se un giorno è lavorato ma la malattia esaurisce la paga (malato dal 1 al 30 in un mese di 31 giorni con divisore 30). Una sospensione o assenza non pagata alla quota CCNL non è lavoro: [assorbe il residuo](work-rules-events.md#unpaid-absences-and-the-pay-of-the-month).

`SickLeaveEvent` sostituisce esplicitamente il calcolo con l'importo dell'utente; produce una decisione `sickness` dell'utente e non è mai pagabile.

### Ferie, ROL ed ex festività {#paid-leave-ferie-rol-and-ex-festivita}

`work_rules.leave_rules` definisce i saldi soltanto per CCNL con clausole lette. `ferie_accrual` contiene dodicesimi dei giorni annui di `entitlement_tiers`, frazioni di mese e l'eventuale `first_month` dell'anno ferie (FISM: da settembre, saldi identificati dall'anno di chiusura). `permits` definisce ore annue `rol` e `ex_festivita` secondo dimensione aziendale; con `includes_ex_festivita` sono un unico saldo `rol`. Un `ramp` per nuovi assunti vale solo per chi è assunto entro `hired_until` o per datori fino a `headcount_max` se lo dice la clausola. `day_hours` converte in giornate il residuo da pagare. `termination` definisce la base dell'indennità residua. Senza clausole il motore non matura saldi.

Ogni elaborazione ordinaria accredita il mese di competenza secondo `whole_month`, `more_than_half` (oltre quindici giorni), `half_or_more` o `cumulated` (frazioni cumulate nell'anno). Con `twenty_sixths` accredita la parte del dodicesimo proporzionale ai giorni serviti lunedì-sabato su 26 (Turismo art. 225). I giorni serviti sono quelli del rapporto meno assenze con `suspends_accrual`. Per permessi che escludono assenze senza paga, `unpaid_days_unserved` sottrae tutti i giorni senza paga o un ventiseiesimo del mese (FIPE art. 114, Turismo art. 111), anche senza `suspends_accrual`; `absences_by_day` riduce il dodicesimo per quota dei giorni lavorativi (Terme art. 18). `parental_leave_unserved` applica la stessa riduzione ai giorni di congedo parentale (Logistica art. 9, CED art. 119). Per part time riproporziona le ore di permesso all'orario settimanale; usa il gradino del `ramp` in vigore l'ultimo giorno del mese.

Se manca un dato, non indovina: frazione non disciplinata, nessuna maturazione; anzianità sconosciuta, giorni default; data di assunzione ignota, primo gradino del `ramp`; assenza senza `suspends_accrual`, giorno servito. Il saldo diventa `exact = False`.

`LeaveTakenEvent` produce una decisione `leave` finale a importo zero se il CCNL matura il saldo; altrimenti `incomplete` `leave_bucket_not_modelled`. Scala prima il residuo più vecchio, poi l'anno corrente, che può diventare negativo per ferie anticipate. Un'assenza non retribuita resta `AbsenceEvent`.

Alla cessazione, paga i residui in `leave_settlement_item`, soggetti a IRPEF ordinaria, INPS e TFR. `termination_residual_leave` è finale, oppure provvisoria per saldo inesatto; è `incomplete` e non paga se mancano maturazione (`leave_accrual_not_modelled`), base (`termination_basis_not_sourced`) o saldi importati (`missing_fact leave_balances`). Se ferie e permessi sono pagati con ogni ora del lavoro intermittente (`leave_paid_with_hours`), è finale a zero. Ogni saldo è separato: quello negativo (`leave_taken_beyond_accrual`, recupero senza fonte) o privo di base (`permit_basis_not_sourced`) resta fuori, con blocco che indica ore o giorni; gli altri vengono pagati, senza compensazione del negativo.

`OvertimeEvent.banked` accredita il saldo in `leave_rules.banked_overtime`: `rol` come altri permessi (Confapi) oppure `banca_ore`, pagata con dicembre del suo anno (`year_end`, Autoscuole art. 16 c. 14). Ogni elaborazione prende solo eventi del proprio mese: se lo straordinario arriva dopo il cedolino di dicembre, ricalcola dicembre dallo stesso stato iniziale. Le ore di un anno precedente ancora aperte in `OpeningBalances` sono pagate alla prima elaborazione, con `banked_overtime_paid_late`.

Con `payout_after_months`, ogni saldo con `LeaveBalance.accrual_month` scade a distanza dalla maturazione (12 mesi per legno e lapidei artigiani). Un saldo senza mese scade a dicembre dell’anno di maturazione; se già scaduto, viene pagato alla prima elaborazione con l’avviso di ritardo.

`EmployerProfile.bank_service_lapsed_hours` indica le ore non riposate entro la scadenza per esigenze di servizio (zero se nessuna).
`EmployerProfile.bank_overtime_hourly_amount` indica l'importo straordinario complessivo per ora dovuto sulle ore non riposate.

Se il CCNL ammette il recupero delle ferie eccedenti (`leave_rules.termination.excess_recovery`, Autoscuole art. 22 c. 7), dichiara `EmploymentPeriod.recover_excess_ferie`: `True` trattiene i giorni alla stessa quota giornaliera, riducendo imponibili INPS, IRPEF e TFR; `False` li lascia al lavoratore. Senza scelta, il saldo esce dalla liquidazione con blocco `missing_fact recover_excess_ferie`. Se la trattenuta supera la paga dell'elaborazione, `OutOfScopeError` (`negative_net`).

| CCNL | Ferie | Permessi | Residui alla cessazione |
|---|---|---|---|
| Commercio, Confesercenti | 26 giorni, regola del mese non dichiarata | ex festività 32 h, ROL 56 h (72 oltre 15 dipendenti; 0% / 50% / 100% a 0 / 24 / 48 mesi per assunti dopo 1 marzo 2011), mesi interi | ferie: mensile / 26; permessi: mensile / divisore orario |
| DMO Federdistribuzione | 26 giorni, regola del mese non dichiarata | come Commercio (art. 141) | ferie: mensile / 26; permessi: mensile / 168 |
| Farmacie private | 26 giorni, regola del mese non dichiarata | ex festività 32 h, ROL 40 h (0% / 50% / 100% a 0 / 36 / 72 mesi per assunti dal 1 novembre 2021 in farmacie fino a 40 dipendenti) | ferie: mensile / 26; permessi: mensile / 173 |
| Turismo | 26 giorni, frazioni cumulate non modellate | saldo unico di 104 h con ex festività | ferie: mensile / 26; saldo: mensile / 172 |
| FIPE, Ristorazione collettiva | 26 giorni, frazioni cumulate non modellate | ex festività 32 h, ROL 72 h (0% / 50% / 100% per assunti dopo 1 gennaio 2018) | ferie: mensile / 26; permessi: mensile / 172 |
| Metalmeccanici (Federmeccanica, Confapi) | 20 / 21 / 25 giorni, frazione > 15 giorni | saldo PAR 104 h | divisore non dichiarato |
| Studi professionali | 22 giorni (settimana di cinque giorni), regola del mese non dichiarata | ex festività 32 h; ROL 40 h per cinque giorni (0% / 50% / 75% / 100% per assunti nel periodo 2024-2027), mesi interi | ferie: mensile / 26; ex festività a giorno di 8 h: mensile / 26; ROL: mensile / 170 |
| Chimica | 20 / 25 giorni, frazione > 15 giorni | ROL 68 h (giornalieri, 2x5, 2x6), part time pagato per mese (`part_time_pay`), ex festività 40 h | divisore non dichiarato |

I saldi sono nello stato e in `PeriodResult.leave_balances`: vedi [stato paghe](payroll-state.md#leave-balances). Non sono modellati il pagamento dei permessi residui alla scadenza CCNL (Commercio 30 giugno; Federmeccanica conto ore dopo 24 mesi), le ore assorbite da settimane di 38 o 39 ore, ore di settore, turno o comparto e part time verticale. Per gli altri casi vedi [assenze e cessazione](work-rules-events.md).
