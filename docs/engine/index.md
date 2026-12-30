# Motore { #engine }

Usa `PayrollEngine` per calcolare un cedolino o un anno di competenza. Passi rapporto, datore di lavoro, dati del periodo e regole applicabili; ricevi un `PeriodResult` dettagliato. A parità di input e versione delle regole, il risultato è identico: il motore è una funzione pura.

## Punto di ingresso: `PayrollEngine` { #entry-point-payrollengine }

Crea il motore con `PayrollEngine.bundled()`. Chiama `calculate_period()` per un cedolino, `calculate_competence_year()` per l'anno.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()
employment = Employment(
    ccnl_id="metalmeccanico-federmeccanica",
    level_code="C3",
    contract_type=Permanent(),
)
employer = EmployerProfile(headcount=Headcount(50))

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=employment,
        employer=employer,
    )
)
print(result.is_payable, [blocker.code.value for blocker in result.blockers])
print(result.period_gross)
print(result.period_net)
```

Questo primo calcolo è una simulazione. La mancanza della storia del rapporto o di dati obbligatori può impedire il pagamento. Leggi [lo stato iniziale](opening-state.md) e [i dati richiesti](integration.md#facts-a-scenario-needs).

Per aggiungere straordinari, assenze o benefit al periodo, passa gli eventi in `PeriodFacts`. L'esempio riusa `engine`, `employment` ed `employer`:

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import PayrollRun, PeriodInput, PeriodFacts
from italian_payroll_engine.events import OvertimeEvent

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=employment,
        employer=employer,
        facts=PeriodFacts(
            events=(
                OvertimeEvent(
                    event_date=date(2026, 1, 10),
                    hours=Decimal(8),
                    # No hourly_rate: use the contractual hourly rate and band.
                ),
            ),
        ),
    )
)
```

`calculate_period()` restituisce stato di affidabilità, problemi, decisioni, lordo, netto, voci, stato finale e tutte le registrazioni contabili. Leggi [API: `italian_payroll_engine`](../api/italian_payroll_engine.md).

## Anno fiscale e data di pagamento { #tax-year-and-payment-date }

Indica sempre `payment_date` in `PeriodInput`. La data attribuisce l'anno fiscale secondo l'art. 51 c. 1 TUIR (`TaxYearPolicy`). L'anno e il mese del cedolino scelgono invece le regole contrattuali: tabella retributiva, scatti e indennità.

| Pagamento del cedolino di dicembre 2026 | Anno fiscale | Regola |
|---|---|---|
| Qualsiasi giorno di dicembre 2026 | 2026 | Cassa |
| Dal 1 al 12 gennaio 2027 | 2026 | *Cassa allargata* |
| Dal 13 gennaio 2027, entro il 2027 | 2027 | Cassa |
| Giugno 2028 | 2028 | Cassa |

- La cassa allargata vale solo per i cedolini dell'anno precedente. Dicembre 2025 pagato il 10 gennaio 2027 appartiene al 2027.
- Pagare prima del primo giorno del mese di competenza causa `InvalidInputError`. Non c'è un limite massimo per la data. Il motore non modella la tassazione separata degli arretrati (art. 17 TUIR).
- Tabelle fiscali, aliquote INPS, addizionali e stato progressivo sono quelli dell'anno fiscale attribuito. Il bundle include 2026 e tabelle provvisorie 2027 (`italian_payroll_engine.catalog.supported_tax_years()`). Le fonti 2027 non sono ancora pubblicate: il bundle ripete i valori 2026. Un calcolo che le usa, incluso dicembre 2026 pagato dopo il 12 gennaio 2027, non è liquidabile (`provisional_ruleset` o `provisional_inps_ruleset`). Ogni altro anno fiscale causa `UnsupportedTaxYearError`.
- Se manca una regola CCNL alla data di competenza, perché la data precede la prima tranche del bundle o cade in una lacuna dichiarata, il motore causa `MissingRuleError`. L'errore indica CCNL (`ruleset`), `feature`, data (`as_of`), `gap_kind` e `remediation`. Per esempio mancano gli importi degli scatti di `grafica-editoria-aieg` prima di luglio 2026. Il motore legge la regola solo quando deve pagare quella voce: senza scatti dovuti può comunque calcolare il cedolino.
- Se è impostato, `opening_state.tax_year` deve corrispondere all'anno fiscale attribuito. Dicembre 2026 pagato il 13 gennaio 2027 non chiude nello stato 2026: causa `InvalidInputError`. Apri il nuovo anno con `PayrollEngine.close_tax_year()` sullo stato finale dell'ultimo cedolino dell'anno precedente. Il metodo azzera lo stato fiscale di cassa e conserva gli obblighi, come un recupero rateale, e i cedolini di competenza già chiusi. Leggi [lo stato al cambio d'anno](payroll-state.md).
- `opening_state` conserva la storia del rapporto. Lo stato zero è un dato valido solo per il primo cedolino se indichi la data di assunzione. Devi dichiarare anche l'imponibile INPS degli altri rapporti del lavoratore: senza questi dati il cedolino non è liquidabile. Leggi [i saldi iniziali importati](opening-state.md).

## Anno intero: `calculate_competence_year()` { #full-year-calculate_competence_year }

`calculate_competence_year()` calcola tutti i cedolini dell'anno di competenza. Il calendario deriva da `additional_months` del CCNL: tredicesima a dicembre e, se prevista, quattordicesima a giugno. Le trattenute IRPEF seguono i pagamenti effettivi nei rispettivi anni fiscali. Se paghi dicembre dopo il 12 gennaio, la tredicesima chiude il conguaglio dell'anno e il cedolino di dicembre apre l'anno fiscale seguente. Leggi [i piani per competenza e anno fiscale](payroll-state.md#competence-and-tax-year-plans). `calculate_tax_year(TaxYearPlan(...))` calcola invece tutti i pagamenti di un anno fiscale, inclusi quelli tardivi di anni di competenza precedenti.

L'esempio riusa `engine` ed `employer`:

```python
from italian_payroll_engine import CompetenceYearPlan, Employment
from italian_payroll_engine.inputs import Permanent

commercio = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
)
year = engine.calculate_competence_year(
    CompetenceYearPlan(year=2026, employment=commercio, employer=employer)
)
print(len(year.period_results))  # 14: 12 regular runs, tredicesima, quattordicesima
```

Per ogni cedolino, il motore prende `PeriodFacts` da `CompetenceYearPlan.periods`, indicizzato con il mese (1-12, cedolino ordinario) oppure con l'identificativo, per esempio `"2026-12-thirteenth"`. Altrimenti usa `default_facts`. La voce specifica sostituisce interamente `default_facts`: ripeti quindi regione e famiglia, per esempio con `dataclasses.replace(default_facts, events=...)`. `default_facts` non può contenere eventi. Indicare due volte lo stesso cedolino, per mese e identificativo, causa `InvalidInputError`. `year.closing_state` è lo stato dopo l'ultimo calcolo; `year.next_opening_state` apre l'anno di competenza successivo.

Per cambiare calendario passa `CalendarOverride`, con `CalendarOverrideReason` e una nota non vuota. Il motore confronta la modifica con il CCNL; se non rispetta queste regole causa `InvalidInputError`:

| Motivo | Consentito | Non consentito |
|---|---|---|
| `PAYMENT_MONTH` | Cambiare il mese di pagamento, per esempio quattordicesima a luglio, se il CCNL non indica il periodo di maturazione. Se lo indica (da luglio a giugno), sposta il giorno con `payment_dates` | Cambiare mensilità aggiuntive o frazioni; pagare in un mese diverso dall'ultimo del periodo di maturazione |
| `MORE_FAVOURABLE_TREATMENT` (art. 2077 c.c.) | Aggiungere una mensilità o aumentare una frazione | Una modifica che non concede nulla in più |

Non puoi eliminare o ridurre una mensilità prevista dal CCNL. Ogni mensilità aggiuntiva matura nei 12 mesi che terminano nel mese di pagamento (`accrual_window_start_month == payment_month % 12 + 1`, impostato da `WorkCalendar.from_additional_months`). Una finestra diversa pagherebbe meno della frazione a chi lavora l'intero anno: la tredicesima resta quindi a dicembre. Il motore non supporta la mensilizzazione dei ratei nei cedolini ordinari. Il risultato annuo espone calendario effettivo e modifica in `calendar` e `calendar_override`.

Ogni cedolino è pagato il `payment_day` del suo mese, per default il 28. Sono validi i giorni da 1 a 28; gli altri causano `InvalidInputError`. Se il CCNL fissa il giorno della quattordicesima (`parameters.fourteenth_payment_day`), il motore usa quello, salvo modifica del calendario: nel Commercio la quattordicesima di giugno è pagata il 1 luglio (art. 221 CCNL Terziario). `payment_dates` assegna una data a ciascun cedolino, con le stesse chiavi di `periods`. Un datore di lavoro può pagare il 10 del mese seguente e le mensilità aggiuntive prima dello stipendio del loro mese. Sono rifiutate date precedenti al primo giorno del mese di competenza e date di cedolini non calcolati dal piano.

Questo esempio riusa `engine`, `commercio` ed `employer`:

```python
tenth = engine.calculate_competence_year(
    CompetenceYearPlan(year=2026, employment=commercio, employer=employer, payment_day=10)
)
print(tenth.period_results[0].payment_date)  # 2026-01-10
```

### Cambiamenti durante l'anno { #changes-during-the-year }

Elenca in ordine di data in `CompetenceYearPlan.employment_changes` i cambi di livello, ore settimanali o categoria. I cambi mensili iniziano il primo giorno. Una promozione può iniziare in qualunque giorno: il motore valorizza ciascun livello per i giorni spettanti. Le mensilità aggiuntive seguono la retribuzione in atto al pagamento: la promozione aumenta tutto il rateo. Se cambiano le ore, ogni tratto del rateo conserva invece le ore a cui è maturato. Il cambio di livello viene registrato nell'anzianità come ultima promozione, se il CCNL rivaluta gli scatti precedenti solo al successivo. Tornare al livello lasciato elimina tale promozione. Leggi [le componenti della paga](pay-components.md).

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine.inputs import EmploymentChange, WeeklyHours

changes = (
    EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(20))),
)
```

Il motore rifiuta un cambio mensile in un altro giorno o un cambio fuori dall'anno o dal rapporto. Indica il giorno di assunzione nel rapporto.

### Durata del rapporto { #employment-period }

`Employment.employment_period` seleziona i cedolini dell'anno. Per un mese lavorato solo in parte, paga una quota giornaliera dei giorni di rapporto. Leggi [la durata del rapporto](employment-period.md).

## Sequenza del calcolo { #computation-chain }

Per ogni cedolino, il motore carica le regole, valorizza gli eventi, calcola importi e imposte, registra le voci e compone il risultato. Per seguire le funzioni leggi [una voce del cedolino](trace-a-line.md); per le imposte leggi [fisco](fiscal.md) e [detrazioni art. 15](fiscal-adjustments.md#art-15-deductions-at-the-conguaglio); per gli eventi leggi [regole del lavoro](work-rules.md).

## Tipi di input { #input-types }

| Nome | Cosa indica e quando serve |
|---|---|
| `PeriodInput` | Un cedolino: `PayrollRun`, data di pagamento, rapporto, datore di lavoro, dati del periodo, dati dell'anno precedente, stato iniziale |
| `CompetenceYearPlan` | Tutti i cedolini dell'anno: rapporto, datore, dati dell'anno precedente, `periods`, `default_facts`, calendario, giorno e `payment_dates`, cambi del rapporto, stato iniziale |
| `TaxYearPlan` | Tutti i pagamenti di un anno fiscale: anni di competenza dei cedolini pagati e stato iniziale |
| `OpeningBalances` | Totali, pagamenti, cedolini di competenza e imponibili INPS di un altro fornitore; importa con `engine.import_opening_balances()` |
| `Employment` | Slug CCNL, livello, tipo di contratto, categoria, `EmploymentPeriod`, `WeeklyHours`, `SeniorityFact`, ruoli, `ContributionHistory`, settore; rifiuta valori impossibili alla creazione |
| `EmployerProfile` | Datore di lavoro: `Headcount` obbligatorio (almeno 1) sceglie la fascia di aliquota INPS; `activity` serve per l'esclusione della L. 199/2025 c. 18 |
| `PriorYearTaxFacts` | Reddito da lavoro e rinunce scritte dell'anno precedente, dichiarati una volta per tutti i regimi di imposta sostitutiva |
| `CurrentYearTaxFacts` | Redditi dell'anno fiscale esterni al rapporto (altri datori, altri redditi, esclusa l'abitazione principale), data e qualità del dato. Servono per le detrazioni familiari art. 12 in `PeriodInput.current_year`, `CompetenceYearPlan.current_year` o `TaxYearPlan.current_year` |
| `PeriodFacts` | Eventi, ore contributive, regione, codice Belfiore e famiglia del singolo cedolino |
| `PayrollRun` | Anno, mese e tipo di cedolino: ordinario, tredicesima o quattordicesima |
| `FamilyComposition` | Coniuge, figli e ascendenti a carico (art. 12 TUIR), periodo e condizioni di ciascuno (`None` significa sconosciuto, mai soddisfatto); `sole_parent` per la regola del primo figlio |
| `OvertimeEvent` | Ore di straordinario in una data |
| `AbsenceEvent` | Assenza non retribuita; `suspends_accrual` ferma anche i ratei delle mensilità aggiuntive |
| `SicknessEpisode` | Malattia; il motore paga i giorni nei mesi interessati |
| `MaternityLeaveEvent` | Maternità; il motore paga i giorni nei mesi interessati |
| `WorkInjuryEvent` | Inabilità dopo infortunio; il motore paga i giorni nei mesi interessati |
| `SickLeaveEvent` | Retribuzione di malattia calcolata da chi chiama: sostituzione mai liquidabile |
| `FringeEvent` | Valore del benefit; la soglia annuale dipende dai figli in `PeriodFacts.family_composition` |
| `WelfareEvent` | Importo annuale del welfare |
| `BonusEvent` | Importo e tipo del premio: ordinario, PdR o rinnovo contrattuale con data della firma |

Riferimento completo: [API: `italian_payroll_engine`](../api/italian_payroll_engine.md).

## Risultato: `PeriodResult` { #output-periodresult }

`PeriodResult` contiene lordo, netto e costo. Usa `result` del primo esempio per leggere i campi principali:

```python
result.is_payable           # whether the amounts can be paid as computed
result.blockers             # every reason they cannot: code, feature, detail
result.assurance            # calculation, coverage, evidence, rulesets, mode, payability
result.rulesets             # rulesets read, with id, hash, kind and readiness
result.mode                 # simulation (default) or operational
result.issues               # conditions that lowered the calculation axis
result.decisions            # what each capability decided, with its inputs
result.period_gross         # gross entitlement for the period (before absence deductions)
result.period_net           # net pay for this period
result.period_employer_cost # total employer cost (gross + contributions + TFR accrual)
result.unpaid_absence_deduction  # wages withheld for unpaid absences
result.closing_state        # accrual and tax cash state: opening_state of the next run
result.pay_items            # all pay items produced
result.ledger_entries       # full accounting ledger
result.capability_report    # what the run executed against the capability registry
result.payslip_lines({"base_salary_earning": "0001"})  # the cedolino: one line per earning or deduction
result.progressives         # progressivi: tax year, INPS base, TFR, ratei
```

`payslip_lines()` trasforma le registrazioni in righe di cedolino. Ogni `PayslipLine` espone voce (codice del fornitore se `voci` associa quello del motore, per esempio `{"base_salary_earning": "0001"}`), quantità, unità (ore, giorni o unità), tariffa unitaria e importo nelle competenze o trattenute. Competenze meno trattenute danno `period_net`: non devi rifare il calcolo. Una riga di legge (INPS, IRPEF, addizionale) usa come chiave il conto in cui viene registrata e non ha quantità. Ogni voce retributiva espone `voce_code`, `unit`, `voce_quantity`, `rate` e `side`.

`progressives` mostra, alla chiusura del cedolino, lordo, imponibile, contributi INPS del lavoratore, IRPEF e addizionali dell'anno fiscale; imponibile INPS dell'anno di competenza; TFR maturato presso il datore di lavoro (`tfr_accrued`); e, per cedolino ordinario o cessazione, ratei maturati di ogni mensilità aggiuntiva alla fine del mese (`extra_months`). Ogni `ExtraMonthProgress` indica i mesi della finestra corrente e la quota di stipendio mensile maturata. Sono i ratei della finestra lasciata nello stato finale, contati prima che il pagamento o la cessazione li rimuova. Le assenze che fermano la maturazione contano se sono nel cedolino, nei cedolini precedenti conservati nello stato o, nel piano annuale, negli altri cedolini.

`CompetenceYearResult` e `TaxYearResult` sommano i cedolini in `annual_gross`, `annual_net` e `annual_employer_cost`. Conservano tutti i `PeriodResult` in `period_results` ed espongono `assurance` complessiva, `is_payable`, `blockers`, `rulesets`, `issues`, `decisions`, `closing_state` dell'ultimo cedolino, pagamenti di conguaglio (`conguagli`) e `next_opening_state`. `TaxYearResult` elenca anche i `payments` dell'anno fiscale e il suo `conguaglio`. Leggi [come si determina l'affidabilità](../trust/reading-a-result.md).

## Guide { #guides }

| Pagina | Contenuto |
|---|---|
| [Durata del rapporto](employment-period.md) | Cedolini dell'anno e mesi lavorati in parte |
| [Voci fisse della paga](pay-components.md) | Elementi individuali e indennità di ruolo |
| [Fondi del datore](pay-components-funds.md) | Esoneri contributivi e fondi contrattuali |
| [Secondo livello](second-level.md) | Elementi degli accordi dichiarati da chi chiama |
| [Lavoro a domicilio](home-work.md) | Retribuzione a cottimo e percentuali CCNL |
| [Fisco](fiscal.md) | IRPEF e trattenute |
| [Rettifiche fiscali](fiscal-adjustments.md) | Detrazioni per familiari e art. 15, imponibili contributivi |
| [Addizionali](surtax.md) | Addizionali regionali e comunali, tabelle e decisioni |
| [Crediti d'imposta](tax-credits.md) | Decisioni su ulteriore detrazione e trattamento integrativo |
| [Lavoro domestico](domestic-work.md) | Contributi fissi orari, datore che non trattiene le imposte |
| [Straordinari](work-rules.md) | Ore oltre l’orario normale e collegamenti agli altri eventi |
| [Maternità e paternità](work-rules-events.md) | Congedo obbligatorio e collegamenti alle altre assenze |
| [Ore di assenza](work-rules-absence-hours.md) | Valore di un'ora, limite giornaliero e cambio di ore settimanali nel mese |
| [Congedi dei dipendenti pubblici](work-rules-public-leaves.md) | Maternità, congedo parentale, matrimonio, permessi e congedo per violenza pagati dall'amministrazione |
| [Eventi con imposta propria](work-rules-taxed-events.md) | Fringe benefit, imposte sostitutive e arretrati da rinnovo |
| [Stato dell'anno successivo](payroll-state-next-year.md) | Riporti, pignoramenti e registrazioni |
