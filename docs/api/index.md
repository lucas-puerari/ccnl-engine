# Riferimento API { #api-reference }

Usa queste pagine per trovare costruttori, campi e tipi restituiti dell'API pubblica. Parti dal [primo calcolo](../getting-started/index.md). Per casi più completi, leggi gli [esempi](../examples.md).

## Namespace pubblici { #public-namespaces }

L'API comprende la radice del pacchetto, quattro namespace e la porta dei dati `italian_payroll_engine.repository.ports`. Ogni nome ha un solo percorso di importazione, senza alias.

| Modulo | Cosa contiene |
|---|---|
| [`italian_payroll_engine`](italian_payroll_engine.md) | Percorso comune: `PayrollEngine`, richieste e piani (`PeriodInput`, `PeriodFacts`, `PayrollRun`, `Employment`, `EmployerProfile`, `Headcount`, `CompetenceYearPlan`, `TaxYearPlan`), risultati (`PeriodResult`, `CompetenceYearResult`, `TaxYearResult`), errori pubblici, `engine_version`, `bundle_version` |
| [`italian_payroll_engine.inputs`](inputs.md) | Dati aggiuntivi: contratti, ore, anzianità, famiglia, dati fiscali dell'anno corrente e precedente, calendario, modalità del motore, stato iniziale, saldi importati |
| [`italian_payroll_engine.events`](events.md) | Eventi di lavoro del periodo e `PeriodId` a cui si riferisce un evento di arretrati |
| [`italian_payroll_engine.results`](results.md) | Garanzie, blocchi, decisioni, problemi, limiti del modello, funzioni mancanti, esecuzioni annuali escluse, tipi di conto e righe di versamento |
| [`italian_payroll_engine.catalog`](catalog.md) | Contratti inclusi e ricerca, identità e stato di verifica degli insiemi di regole, catalogo delle funzioni |
| [`italian_payroll_engine.repository.ports`](repository.md) | Porta per estendere il bundle con un repository proprio: `KnowledgeRepository`, `BundledKnowledgeRepository`, modelli restituiti dai loader. Non serve per calcolare con i dati inclusi |

Gli errori sono esportati dalla radice e descritti in [Errori](errors.md). Il [bundle dei dati](knowledge.md) spiega cosa legge il motore e `bundle_version`. I moduli sotto i sei namespace pubblici sono interni, loader compresi: possono cambiare senza preavviso. CI verifica che ogni pagina copra tutti i nomi del suo namespace e nessun modulo interno.

## Guide collegate { #guide-cross-references }

| Guida | API pertinente |
|---|---|
| [Tipi di rapporto](../domain/employment-types.md) | `Permanent`, `FixedTerm`, `NaspiExclusion`, `Apprentice` |
| [Voci fisse](../engine/pay-components.md), [scatti](../engine/pay-components-seniority.md), [part time](../engine/pay-components-part-time.md), [fondi](../engine/pay-components-funds.md) | `Employment.seniority`, `Employment.weekly_hours`, `WorkerCategory`, `BilateralFundEvent` |
| [Secondo livello](../engine/second-level.md) | `CompetenceYearPlan`, `CalendarOverride` |
| [Fisco](../engine/fiscal.md) | `CalculationDecision`, `CalculationIssue` |
| [Lavoro domestico](../engine/domestic-work.md) | `Employment.weekly_hours`, `PeriodFacts.contributable_hours` |
