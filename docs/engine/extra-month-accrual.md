# Ratei di tredicesima e quattordicesima

Vuoi pagare la parte di tredicesima o quattordicesima già maturata? Nell’esempio il rapporto termina a settembre. L’ultimo cedolino paga due quote, una per ciascuna mensilità aggiuntiva.

```python
from datetime import date

from italian_payroll_engine import CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent

engine = PayrollEngine.bundled()
employer = EmployerProfile(headcount=Headcount(50))

short = engine.calculate_competence_year(
    CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 7, 1), date(2026, 9, 30)),
        ),
        employer=employer,
    )
)
for item in short.period_results[-1].pay_items:
    if item.kind == "extra_month_earning":
        print(item.amount)
```

Risultato:

```text
445.43
445.43
```

## Maturazione delle mensilità aggiuntive { #extra-month-accrual }

Conta i mesi utili nella finestra di 12 mesi che termina nel mese del pagamento, dalle date del rapporto e non dai cedolini chiusi. Se l'assunzione cade nella finestra, questa parte dall'assunzione: dal 15 marzo, la quattordicesima di giugno matura da marzo a giugno, 4/12.

`parameters.accrual_rule` stabilisce se il mese vale: con `min_days`, `more_than` richiede più giorni della soglia, `at_least` la include. Altri metodi usano giorni, giorni lavorativi o frazioni cumulate.

### Metodi di maturazione { #accrual-methods }

| Metodo | Mese parziale |
|---|---|
| `more_than` | Più di 15 giorni di calendario |
| `at_least` | Almeno 15 giorni di calendario |
| `working_days_26` | Da lunedì a sabato, in ventiseiesimi di rateo |
| `days_365`, `days_360` | Un dodicesimo per mese intero, poi un trecentosessantacinquesimo o trecentosessantesimo annuo per giorno parziale |
| `service_days_365` | Un trecentosessantacinquesimo annuo per giorno di servizio |
| `cumulated_fractions` | Somma i giorni dei mesi parziali: un rateo ogni 30 giorni e uno per un resto di almeno 15 |
| `weekdays_share` | Feriali da lunedì a venerdì del periodo rispetto a quelli del mese, secondo le ore della settimana di cinque giorni |

### Altre condizioni di maturazione { #other-accrual-conditions }

Una clausola rinnovata conserva `valid_from` e `previous`: ogni mese usa la clausola vigente al primo giorno. Nel Turismo, frazioni cumulate fino al 30 giugno 2024, ventiseiesimi dal 1 luglio. La decisione registra i `day_units` oltre i mesi interi. `working_days` può usare i giorni da lunedì a sabato invece dei giorni di calendario (Cooperative sociali art. 79, «superiore ai 15 giorni lavorativi»).

`unpaid_periods_deducted` indica che i periodi non retribuiti non maturano ratei (Turismo art. 160 c. 3: «saranno detratti i ratei relativi ai periodi di assenza dal lavoro non retribuiti»). Un giorno intero di `AbsenceEvent` non matura, qualunque sia `suspends_accrual`. L'assenza di alcune ore lascia maturare il giorno. Se le ore valgono almeno un giorno ma non coprono interamente i giorni interessati, e `suspends_accrual` è `None`, il motore chiede comunque il dato. Con `working_days_26`, ogni giorno assente sottrae un ventiseiesimo anche a febbraio o luglio.

Verifica la fonte nella [scheda del CCNL](../contracts/index.md). Se manca la regola, il motore simula con almeno 15 giorni (fonte `missing`). Se la finestra include un mese parziale, compare `rule_source_missing` e il risultato è `incomplete`; con soli mesi interi la regola non viene letta.

### Dati nella decisione del rateo { #inputs-recorded-on-the-rateo-decision }

Ogni rateo pagato ha una decisione `base_salary` con motivo `extra_month_ratei_counted`. `PeriodInput` non accetta una regola propria. La decisione registra:

- mesi, mesi parziali, soglia, confronto e fonte (`ccnl` o `engine_default`);
- `scale` (fattore di ore e quota maternità) e `hours_ratio` del cedolino;
- la finestra dello stato iniziale: `state_through`, `state_matured`, `state_liquidated`, `state_weighted`, `state_days_known`; senza finestra, `"none"`.

### Eccezioni al diritto { #exceptions-that-change-entitlement }

* Con `AbsenceEvent.suspends_accrual=True`, per esempio aspettativa non retribuita, i giorni non maturano in nessuna finestra. Passa `False` per un'assenza ordinaria non retribuita: riduce la paga, non i ratei. Se lasci `None`, i giorni maturano; un rateo potenzialmente modificato è `provisional`, con blocco `missing_fact` per `suspends_accrual`.
* In una chiamata isolata a `calculate_period()` per una mensilità aggiuntiva, i mesi precedenti dipendono dallo stato iniziale.
    * Un `closing_state` del motore, anche salvato e riletto, registra per finestra ratei maturati, giorni senza maturazione o ignoti e ratei ponderati per ore e maternità: il calcolo coincide con il piano annuale.
    * `OpeningBalances.extra_month_windows` con `ImportedRatei` registra i ratei fino a un giorno, non i giorni sottostanti: sostituisce i mesi fino a quel giorno, poi conta quelli successivi.
    * Lo stato zero o senza finestre conosce solo le date del rapporto, non assenze e ore precedenti.
* Oltre i mesi per cui è conservato il posto, la malattia non matura mensilità aggiuntive se il CCNL lo prevede (`SicknessCumulation.extra_months_within_comporto`; Commercio, operatori di vendita, protocollo art. 17).
    * `SicknessCumulation.leave_past_comporto` può fermare anche parte delle ferie e dei permessi (Informatica Unimatica, art. 58). Per le categorie indicate le ferie proseguono solo per le quattro settimane di legge, 20 giorni annui su cinque giorni; si fermano anche i permessi aggiunti dalla disabilità certificata.
    * Per Chimica affini PMI, art. 45, i permessi si fermano per tutte le categorie dopo il comporto. Le ferie valgono 20 giorni anche su sei giorni, perché un giorno di ferie è un quinto della settimana (`ferie_in_fifths`).
* Se il rapporto finisce prima del pagamento della mensilità aggiuntiva, l'ultimo cedolino ordinario liquida i ratei come `extra_month_earning`, soggetti a IRPEF ordinaria, INPS e TFR. Dopo una quattordicesima pagata a giugno, la maturazione riparte a luglio: cessare a settembre liquida 3/12 della successiva.
* Se `probation_until` comprende l'ultimo giorno di lavoro, il motore esclude solo i ratei che il CCNL nega chiaramente in caso di cessazione in prova; dopo la conferma il servizio conta dall'assunzione. L’esclusione vale anche per la mensilità aggiuntiva ordinaria se la cessazione in prova è già indicata, salvo le clausole limitate alla liquidazione di fine rapporto. Se la data non è indicata, la cessazione si considera fuori prova.
* Con `raccordo_element` (Elemento di Raccordo Contrattuale, ERC, dei grafici editoriali), il cedolino di tredicesima o liquidazione paga `Employment.erc_amount` per mesi / 12 come `raccordo_element_earning`. È soggetto a IRPEF ordinaria e INPS, escluso dal TFR. Se l'ERC manca, la voce è omessa e compare il blocco `missing_fact` `erc_unknown`.

### Quattordicesima e data di pagamento { #fourteenth-and-payment-date }

Molti CCNL maturano la quattordicesima dal 1 luglio al 30 giugno e la pagano a inizio luglio. Il cedolino è quello di giugno, indipendentemente dal giorno di pagamento: quello di luglio conterebbe un mese in più ed è rifiutato. Per pagarla con lo stipendio di luglio, sposta solo la data di pagamento, per esempio con `payment_dates={"2026-06-fourteenth": date(2026, 7, 27)}`.

La base di norma è quella di giugno. Se la clausola non indica il giorno e paghi da luglio, usa la paga vigente a luglio, aumenti inclusi.

Se passi `extra_month_accrual`, dichiari tu i mesi di maturazione. Se il CCNL non indica il periodo, `CalendarOverride` con `PAYMENT_MONTH` può spostare cedolino e finestra.

Se il CCNL paga la mensilità aggiuntiva come la paga di un altro mese (`extra_month_pay`; Distribuzione cooperativa: tredicesima sulla paga di novembre), uno scatto, un livello o le mansioni superiori che iniziano dopo quel mese non entrano nell'importo.

Per le medie di turno e le altre indennità, vedi [Medie nelle mensilità aggiuntive](extra-month-averages.md).
