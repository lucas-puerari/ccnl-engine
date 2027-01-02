# Confrontare due risultati di paga { #comparison-perimeter-and-tolerance }

Vuoi capire se due cedolini coincidono? Confronta gli stessi importi per lo stesso caso. Qui confrontiamo solo il minimo di marzo 2026 con un valore di esempio. La corrispondenza non rende il risultato pagabile.

```python
from datetime import date
from decimal import Decimal
from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.results import compare_totals

result = PayrollEngine.bundled().calculate_period(PeriodInput(
    run=PayrollRun.regular(year=2026, month=3),
    payment_date=date(2026, 3, 27),
    employment=Employment(
        ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
    ),
    employer=EmployerProfile(headcount=Headcount(50)),
    facts=PeriodFacts(),
))
comparison = compare_totals(result, {"base_salary": Decimal("2158.26")}, tolerance=Decimal(0))
print(comparison.matches, comparison.payable)
```

Risultato:

```text
True False
```

Quando confronti il motore con il tuo sistema paghe, distingui importi calcolati sempre, importi calcolati solo se dichiari un fatto e importi da aggiungere tu. Poi applica le tolleranze: altrimenti scambi differenze attese per errori o nascondi errori come arrotondamenti.

### Importi calcolati dal motore { #what-the-engine-owns }

Il confronto usa otto totali. `italian_payroll_engine.results.compare_totals` li legge dai conti del calcolo. I [pacchetti di validazione](validation-packet.md) dichiarano per ogni totale il **perimetro**, cioè che cosa comprende.

| Totale | Origine |
|---|---|
| `base_salary` | Voci di paga base delle tabelle |
| `gross` | `period_gross`, retribuzione lorda pagata |
| `employee_contributions` | Conto dei contributi del lavoratore |
| `employer_contributions` | Intero conto del datore: INPS e, quando registrati, premio INAIL, contributo NASpI per licenziamento e quota di solidarietà del fondo contrattuale, al netto degli esoneri |
| `tax` | IRPEF, addizionali, imposta sostitutiva e separata trattenute, meno i rimborsi IRPEF e delle addizionali |
| `net` | `period_net` |
| `tfr` | TFR maturato in azienda, nel fondo pensione e nel Fondo Tesoreria |
| `employer_cost` | `period_employer_cost`, al netto delle indennità anticipate per INPS, INAIL e altri istituti ([costo del datore](../engine/payroll-result.md#employer-cost)) |

### Importi calcolati se dichiari un fatto { #what-the-engine-computes-on-a-stated-fact }

Queste funzioni hanno un percorso attivo nella [matrice delle funzioni](../contracts/capability-matrix.md). Se dichiari il fatto, il motore le include: non sottrarle dai totali del fornitore o le conterai due volte. Ogni esecuzione registra la decisione sotto il nome della funzione.

| Voce | Fatto richiesto | Totali modificati |
|---|---|---|
| Premio INAIL (`inail`) | `EmployerProfile.inail_rate` per mille; per gli operai agricoli senza aliquota vale quella di legge del settore | `employer_contributions`, `employer_cost` |
| Esoneri per assunzioni (`contribution_exemption`) | `Employment.contribution_exemption` (`young`, `women`, `zes`, `mothers`) | `employer_contributions`, `employer_cost` |
| Esonero madri | `Employment.mothers_exemption` (quota IVS, la pensione, di madri con almeno tre figli) | `employee_contributions`, `tax`, `net` |
| Cooperativa sociale di tipo B (art. 4 L. 381/1991) | `Employment.type_b_disadvantaged` o `type_b_detainee` | Contributi di entrambi, `tax`, `net`, `employer_cost` |
| Una tantum contrattuale (`una_tantum`) | Nessuno per le rate nei dati CCNL | `gross`, contributi di entrambi, `tax`, `net`, `tfr`, `employer_cost` |
| Trattenute personali (`personal_withholdings`) | `Employment.personal_withholdings`: pignoramenti, cessioni dello stipendio o deleghe di pagamento notificati | Solo `net` |
| Conguaglio 730-4 (`fiscal_adjustment`): il risultato della dichiarazione dei redditi in busta | `Employment.tax_returns`: righe, rate e importi di ciascun prospetto | Trattenute: `tax`, `net`. Rimborsi: solo `net`, come credito fuori dal totale `tax` |
| Redditi da altri sostituti (`additional_irpef_base`) | `CurrentYearTaxFacts.prior_employers`, uno per CU (certificazione unica dei redditi), con lo stesso reddito anche in `other_employment_income` | `tax`, `net` nell'esecuzione del conguaglio |
| Detrazioni art. 15 TUIR (`art15_deductions`) | `CurrentYearTaxFacts.art15_expenses`: spese trattenute o pagate dal datore in base a un accordo | `tax`, `net` nel conguaglio |

I limiti:

- **INAIL:** solo il premio della posizione ordinaria sull'imponibile INPS dell'esecuzione, maturato mensilmente; niente autoliquidazione.
- **Esoneri e cooperative:** restano fuori altri incentivi e misure non documentate o non modellate negli [esoneri contributivi](../engine/pay-components-funds.md#contribution-exemptions).
- **Una tantum:** solo quella presente nel file CCNL (`una_tantum`). `Employment.employment_period` determina i mesi dovuti, `Employment.una_tantum_reduced_months` quelli ridotti dalla clausola, `PriorYearTaxFacts.net_income_biennio` l'aliquota sulla quota degli anni precedenti. Senza periodo di impiego o mesi ridotti la decisione è incompleta.
- **Trattenute personali:** due dello stesso tipo si dividono la misura nell'ordine di notifica (limite chiuso `personal_withholding_same_kind`). Nessuna trattenuta sul TFR dell'ultima esecuzione ([pignoramenti e cessioni](../engine/personal-withholdings.md#garnishments-and-salary-assignments)).
- **Conguaglio 730-4:** gli importi del prospetto non si ricalcolano; il rimborso è intero nel primo cedolino ([conguaglio del 730-4](../engine/fiscal-adjustments.md#settlement-of-the-730-4-statement)).
- **Altri sostituti:** solo impieghi precedenti nello stesso anno per cui il lavoratore consegna la CU ([impieghi precedenti](../engine/fiscal-adjustments.md#earlier-employments-of-the-year-at-the-conguaglio)).
- **Art. 15:** solo spese mediche (lettera c) e premi (lettera f). Le altre spese art. 15 e quelle non trattenute né pagate dal datore restano a tuo carico ([detrazioni art. 15](../engine/fiscal-adjustments.md#art-15-deductions-at-the-conguaglio)).

Senza `inail_rate` né aliquota settoriale, il motore non matura il premio INAIL e segnala `missing_fact` solo sul costo del datore: il netto resta pagabile. Se il datore non ha posizione INAIL, passa `InailCoverage.NOT_APPLICABLE`: il costo è completo senza premio.

### Importi che aggiungi tu { #what-the-adopter-adds }

Prima di confrontare, togli queste voci dagli importi del fornitore o aggiungile a quelli del motore.

| Voce non calcolata nel caso indicato | Totali interessati |
|---|---|
| Premio INAIL senza aliquota del datore in `EmployerProfile.inail_rate` (blocco `missing_fact` sul costo) | Costo del datore |
| Incentivi ed esoneri diversi da `contribution_exemption`, `mothers_exemption` e cooperativa sociale tipo B | Contributi e costo del datore |
| Fondi sanitari integrativi e bilaterali non modellati nei dati CCNL (`parameters.health_funds`; gli altri sono calcolati in `contractual_funds`) | Lordo o netto per quota del lavoratore, costo del datore |
| Una tantum assente dai dati CCNL | Lordo, contributi, imposte, netto, TFR, costo del datore |
| Spese art. 15 TUIR diverse da quelle mediche e dai premi della lettera f), o detrazioni art. 15 fuori dal conguaglio | Imposte, netto |
| Arrotondamento del netto all'euro | Solo netto |

Dichiara gli elementi di accordi aziendali e territoriali come `SecondLevelElement` sul datore: il motore li paga, ma decidi tu gli importi ([contrattazione di secondo livello](../engine/second-level.md)). Il motore legge le tabelle provinciali incluse nel CCNL in base a `PeriodFacts.work_province`.

### Tolleranze { #tolerance }

| Importo | Tolleranza |
|---|---|
| Paga base e indennità fisse delle tabelle | 0,00 € |
| Ogni riga di contributi o imposte | 0,01 €, con arrotondamento dichiarato dal pacchetto (`half_up_cents`, `half_even_cents`, `truncate_cents`, `whole_euro`) |
| Totali | Somma delle tolleranze delle righe |
| Netto | Confrontalo prima dell'arrotondamento all'euro |

Oltre la tolleranza c'è un errore del motore o dell'altro risultato. Non chiamarlo arrotondamento o differenza spiegata senza fonte citata e revisione datata: il pacchetto registra `explained_difference` solo con spiegazione e revisione che la chiude ([registro delle revisioni](../contributing/quality-and-review.md#review-log)).

## Ambito del confronto per variante { #comparison-scope-by-variant }

La [matrice di validazione](validation-matrix.md) registra risultati indipendenti per contratto e totale. Un caso coincidente non valida gli altri. Controlla i limiti sulla malattia nel risultato e nella pagina del contratto. Confronta un mese di malattia solo se l'episodio fornisce la base giornaliera INPS; confronta contributi e netto solo se sono coperti sia dal risultato sia dal confronto indipendente.
