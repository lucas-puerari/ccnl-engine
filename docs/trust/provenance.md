# Provenienza

Consulta la provenienza per sapere da quale fonte arriva un importo e quanto quella fonte lo sostiene. Ogni regola pagabile nel bundle ha un record leggibile dal programma; senza una fonte il motore non presenta l'importo come affidabile.

### Regole pagabili { #payable-rules }

Una regola pagabile è un valore del bundle letto durante l'esecuzione per calcolare un importo registrato.

| Regola | Dove si trova | Record |
|---|---|---|
| Paga base | `agreement/*.json`: `levels[].base_salary.periods[]` | Per periodo o ereditato dal livello |
| Indennità fissa | `agreement/*.json`: `levels[].fixed_allowances[]` | Per indennità o ereditato dal livello |
| Scatti | `agreement/*.json`: `parameters.seniority_increments` | Per blocco |
| Mensilità aggiuntive | `agreement/*.json`: `parameters.additional_months.periods[]` | Per periodo |
| Soglia dei ratei | `agreement/*.json`: `parameters.accrual_rule` | Per regola; senza campo il CCNL è `missing` e vale il default del motore |
| Prime fasce di straordinario | `agreement/*.json`: `work_rules.time_supplements.overtime_bands[]`, codice `OT_*`, tipo `percentage`, senza soglia oraria né condizione di contesto | Per fascia |
| Assenze, quota giornaliera di mesi parziali e giorni di malattia | `agreement/*.json`: `work_rules.absence_rules` | Per regola |
| Malattia | `agreement/*.json`: `work_rules.sickness_rules` | Per regola |
| Fasce indennità INPS di malattia | `sickness/indemnity/rates.json`: `bands`, `regimes[<id>]` | `bands_provenance` accanto alle fasce; un `provenance` per regime |
| Aliquote IRPEF | `sector/<year>/<sector>.json`: `irpef_brackets` | `irpef_brackets_provenance` accanto al blocco |
| Detrazione lavoro art. 13 e minimo | `irpef/work_deduction/<year>.json`: `work_deduction`, `work_deduction.minimum` | Per blocco |
| Trattamento integrativo e ulteriore detrazione | `sector/<year>/<sector>.json` | Per blocco |
| Somma esente | `tax_credit/somma_esente/<year>.json`: `somma_esente` | Per blocco |
| Divisore TFR e IVS aggiuntiva | `sector/<year>/<sector>.json`: `tfr`, `tfr.additional_ivs` | Per blocco |
| Addizionale NASpI sui contratti a termine | `sector/<year>/<sector>.json`: `fixed_term_additional_rate`, `fixed_term_renewal_increment`, `fixed_term_exempt_categories` | Un `fixed_term_additional_rate_provenance` per tutti e tre |
| Aliquote INPS, IVS aggiuntiva dell'1% | `contribution/<year>/<sector>.json`: `inps`, `inps.employee_additional`, `apprentice`, `domestic_contributions` | Per blocco |
| Addizionali regionali e comunali | `surtax/regional/<year>.json`, `surtax/municipal/<year>.json` | `provenance` per tabella; una riga può sostituirlo |
| Detrazioni familiari art. 12 | `family/<year>.json`: `spouse`, `children`, `other_dependents` | Per blocco |
| Soglie fringe benefit e limiti PdR | `variable_pay/2026.json`: `fringe_benefit`, `pdr` | Per blocco |
| Regimi d'imposta sostitutiva | `variable_pay/2026.json`: `rinnovo`, `notte_festivi_turni` | Posizione `source` e `source_status` |
| Maggiorazioni notturne, festive e dei turni, e paga oraria di base | `agreement/*.json`: `work_rules.time_supplements.supplement_bands[]`, `hourly_base_provenance` | Per fascia o blocco |
| Maturazione di ferie e permessi, ferie residue alla cessazione | `agreement/*.json`: `work_rules.leave_rules` | Per regola |
| Fondi pensione del datore, contributi contrattuali, di solidarietà e di assistenza | `agreement/*.json`: `parameters.employer_funds`, `contractual_fund_contribution`, `solidarity_fund`, `solidarity_funds`, `assistance_contribution` | Per periodo o blocco |
| Altre voci di paga del CCNL | `agreement/*.json`: `parameters.hourly_pay`, `service_percentage`, `home_work`, `raccordo_element`, `work_rules.subsector_rules` | Per regola |
| TFR, NASpI da licenziamento e assenze indennizzate | `severance/`, `termination/naspi/`, `absence/insured/rates.json` | Per blocco |

Ogni tranche e indennità CCNL ha una propria riga e un proprio record. I parametri fiscali di uno stesso comma o articolo condividono la citazione, una per blocco. Un record per aliquota la ripeterebbe. Uno per file mescolerebbe fonti diverse: per esempio l'esenzione sul tempo determinato nella PA viene da un commento scritto accanto alle aliquote IRPEF di legge. Una pubblicazione MEF sostiene ciascuna tabella di addizionali, quindi basta un record per tabella.

Un sottoblocco fiscale con record proprio, come minimo art. 13, IVS aggiuntiva TFR o IVS del lavoratore dell'1%, è una regola pagabile con le funzioni del blocco. L'inventario visita tutti i record annidati, non una lista fissa. Eccezione: per le addizionali conta una regola per tabella, mentre l'esecuzione mostra il record della riga letta.

L'inventario delle regole pagabili non conta:

* le fasce di straordinario oltre una soglia di ore, condizionate o pagate per ora o turno;
* i percorsi di apprendistato, che il motore usa per la paga dell'apprendista;
* le detrazioni dell'art. 15, i cui importi sono scritti nel codice e non nel bundle;
* il blocco `sterilizzazione_detrazioni`, che il calcolo non legge.

Il blocco descrive la riduzione di 440 € dell'art. 16-ter c. 5-bis TUIR (art. 1 c. 4 L. 199/2025), che riduce solo gli oneri al 19%, le donazioni ai partiti e i premi per calamità. Di queste voci il motore calcola solo i premi dell'art. 15 lett. f e applica lì la riduzione. Non riduce le detrazioni degli artt. 12 e 13 né l'ulteriore detrazione.

### Il record di provenienza { #the-provenance-record }

```json
{
  "provenance": {
    "status": "derived",
    "location": {
      "source_document": {
        "document_id": "ccnl-commercio-confcommercio-2019",
        "title": "CCNL Terziario Distribuzione e Servizi, Testo Unico 2019",
        "kind": "associazione",
        "url": "https://www.confcommercio.it/-/ccnl-terziario-distribuzione",
        "published_on": "2024-03-22"
      },
      "section": "Art. 205, Scatti di anzianità",
      "quote": null
    },
    "extraction": {
      "method": "manual",
      "extraction_timestamp": "2026-08-30T00:00:00",
      "verified_by": null,
      "verified_at": null,
      "verification_status": "unverified",
      "effective_from": "1990-01-01",
      "effective_until": null,
      "back_calculation": null
    },
    "transformation": null,
    "note": "Dieci scatti triennali"
  }
}
```

| Campo | Cosa indica | Quando serve |
|---|---|---|
| `status` | `verified`, `derived`, `assumed` o `missing` | Per valutare la prova |
| `location.source_document` | `document_id`, `title`, `kind`, `url`, `published_on`; ID e data identificano la versione | Per ritrovare il documento |
| `location.section` / `page` / `quote` | Articolo, comma o tabella; pagina; citazione letterale | Per trovare il valore |
| `extraction` | Metodo, validità (`effective_from` / `effective_until`) e revisore (`verified_by` / `verified_at`) | Se manca, vale la validità del periodo o dell'insieme di regole |
| `transformation` | Passaggio dal testo al valore, se non letterale | Per ricontrollare il calcolo |
| `note` | Contesto libero, per esempio una semplificazione nota | Per conoscere i limiti |

Sono fonti ufficiali `gazzetta`, `cnel`, `inps_circolare`, `legge`, `dpr`, `dl`, `dlgs`, `amministrazione` (MEF, Agenzia delle Entrate). Sono secondarie `associazione`, `tabella_retributiva`, `rivista`, `altro`. L'autorevolezza è distinta dallo stato: anche `derived` può provenire da una fonte secondaria.

### Stati della provenienza { #provenance-status }

| Stato | Significato | Requisiti |
|---|---|---|
| `verified` | Una persona o un modello AI identificato ha controllato il valore nella fonte in una data registrata | Citazione, `extraction.verified_by`, `extraction.verified_at`; nei CCNL anche `extraction.review_id` |
| `derived` | Valore letto o calcolato dalla fonte citata, senza controllo registrato | Citazione |
| `assumed` | Stima, ricostruzione, estrazione AI non controllata o clausola non trovata | `location` facoltativa |
| `missing` | Nessuna fonte sostiene il valore | Nessuna `location` |

Il modello respinge record incoerenti con lo stato dichiarato.

### Lo stato non supera la prova { #a-label-never-outruns-its-evidence }

Loader e controllo dello schema rifiutano `derived` o `verified` se:

- manca una citazione: `location.source_document.url` http(s) e `location.section` oppure `location.page` con articolo, comma o pagina della tabella. Solo titolo o solo URL non bastano;
- l'insieme di regole del file dichiara `source_type: "estimated"`, cioè valori approssimati senza fonte primaria;
- `note` o `transformation` indica una stima.

Un record con `extraction.verification_status: "unverified"` può essere `derived`: il valore è letto da una fonte citata, senza un controllo registrato. Se non supera i requisiti diventa `assumed`. Conserva posizione, citazione e trasformazione, e la nota spiega perché. Per riportarlo a `derived` dopo aver trovato la fonte, elimina la nota di stima: il controllo la legge ancora come tale.

Per `verified` occorrono nome e data del revisore. In `verified_by` una persona è indicata per ruolo (`maintainer`), un modello AI per identificatore (`claude-opus-5-5`). Nei CCNL `extraction.review_id` collega anche la voce del [registro di revisione](../contributing/quality-and-review.md#review-log). Il solo `extraction.verification_status: "verified"` o una voce del registro non identifica chi ha controllato quale valore: quei record restano `derived`.

Un blocco di legge comune ai settori non sta nei file settoriali, che possono essere `estimated`. Sta in un file annuale separato, con insieme di regole `official_primary`.

Per esempio, la somma esente dell'art. 1 cc. 4-5 L. 207/2024 (`tax_credit/somma_esente/<year>.json`, insieme `tax/<year>/somma-esente`) è `verified` nel 2026 e `assumed` nella copia provvisoria del 2027. Il record cita i due commi della Gazzetta Ufficiale e `transformation` spiega le fasce. Il loader la unisce alle regole di ogni settore; una copia nel file settoriale impedisce il caricamento. Nei file del 2027 aliquote IRPEF, detrazione art. 13 e altri crediti restano `assumed` finché non viene citato il testo nello stesso modo.

`scripts/provenance/assign.py` assegna gli stati secondo i record esistenti. Riempie i blocchi fiscali con le citazioni trovate nelle note e nella fonte dell'insieme di regole. Se non ce ne sono, usa i docstring (i commenti nel codice) del modello di regola e lo dichiara in `transformation`. Puoi rieseguirlo senza cambiare il risultato; ricalcola gli hash dei file modificati.

### Conteggi attuali { #current-counts }

Generati dal bundle con `scripts/documentation/trust_count/generate.py`; la CI fallisce se non coincidono.

<!-- trust:provenance-table -->

| Stato | Regole dei CCNL | Blocchi fiscali | Totale |
|---|---:|---:|---:|
| `verified` | 10 538 | 486 | 11 024 |
| `derived` | 4 778 | 60 | 4 838 |
| `assumed` | 0 | 150 | 150 |
| `missing` | 0 | 0 | 0 |

<!-- /trust:provenance-table -->

Delle <!-- trust:rules-missing -->0<!-- /trust:rules-missing --> regole `missing`, <!-- trust:accrual-missing -->0<!-- /trust:accrual-missing --> riguardano soglie dei ratei delle mensilità aggiuntive la cui clausola firmata non è nel bundle. Oggi le regole `assumed` sono blocchi fiscali e contributivi dei file del 2027, provvisori (`source_type: "estimated"`): aliquote e detrazioni, contributi INPS, retribuzione variabile e addizionali. Le soglie dei ratei `assumed` sono <!-- trust:accrual-assumed -->0<!-- /trust:accrual-assumed -->. `python scripts/provenance/check.py --rules` stampa gli stessi conteggi.

### Leggere la provenienza { #reading-provenance }

```python
from italian_payroll_engine.catalog.loaders import load_ccnl

ccnl = load_ccnl("commercio-confcommercio")

for level in ccnl.levels:
    for period in level.base_salary.periods:
        record = period.provenance or level.provenance
        if record is None or record.location is None:
            continue
        src = record.location.source_document
        print(f"{level.code}: {src.title} ({src.url})")
        print(f"  section: {record.location.section}")
        print(f"  status:  {record.status}")
```

Da `PeriodResult` risali alle fonti tramite `result.bundle_version`, gli insiemi in `result.rulesets`, `rule` e `rule_version` di ogni voce di `result.decisions`, e gli stati per funzione in `result.capability_report.rule_sources`. Il JSON completo del contratto, con provenienza, è nella sua pagina in [Contratti](../contracts/index.md).
