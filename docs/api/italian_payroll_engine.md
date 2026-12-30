# `italian_payroll_engine`

Usa la radice del pacchetto per facciata, richieste, piani, risultati, errori e versioni del percorso comune. Gli altri nomi pubblici sono nei quattro namespace del [riferimento API](index.md).

## Punto di ingresso { #entry-point }

::: italian_payroll_engine.PayrollEngine
    options:
      inherited_members: true

## Modalità { #modes }

Passa `mode=...` a `PayrollEngine.bundled(mode=...)` per scegliere `simulation` o `operational`. Vedi [come leggere il risultato](../trust/reading-a-result.md#simulation-and-operational-modes).

## Richieste e piani { #requests-and-plans }

Per un cedolino chiama `calculate_period(PeriodInput(...))`. Per l'anno di competenza usa `calculate_competence_year(CompetenceYearPlan(...))`; per i pagamenti di un anno fiscale `calculate_tax_year(TaxYearPlan(...))`. Importa i saldi di un precedente fornitore con `import_opening_balances(OpeningBalances(...))`. La [guida iniziale](../getting-started/index.md) mostra un calcolo mensile. Vedi anche l'[esempio di simulazione annuale](../examples.md#simulate-a-year-of-pay).

| Modello | Cosa indica e quando serve |
|---|---|
| `Employment` | Slug CCNL, livello, tipo di contratto, categoria, `EmploymentPeriod`, ore settimanali e a tempo pieno `WeeklyHours` (Decimal, per esempio `37.5`), `WorkPattern` (part time verticale o misto), `SeniorityFact`, mansioni, `ContributionHistory` (accesso al massimale IVS), settore (`None` se ignoto), `PensionFundEnrolment` o `NoPensionFund` (`None` se ignoto) |
| `EmployerProfile` | `Headcount` obbligatorio (nessuna dimensione presunta) e attività (`None` se ignota) |
| `PriorYearTaxFacts` | Reddito da lavoro dell'anno precedente e regimi rinunciati per iscritto, usati da ogni imposta sostitutiva e dal PdR |
| `CurrentYearTaxFacts` | Reddito dell'anno fiscale oltre a questo lavoro, esclusa l'abitazione principale, con data e `IncomeEstimateQuality`. Le detrazioni familiari dell'art. 12 lo sommano al reddito di lavoro. `None` significa ignoto e blocca il calcolo se un familiare ha diritto alla detrazione |
| `PeriodFacts` | Eventi, ore soggette a contribuzione, regione e codice Belfiore, composizione familiare e figli a carico dell'esecuzione |

Gli altri dati sono in [`italian_payroll_engine.inputs`](inputs.md), gli eventi in [`italian_payroll_engine.events`](events.md).

::: italian_payroll_engine.PeriodInput

::: italian_payroll_engine.PeriodFacts

::: italian_payroll_engine.PayrollRun

::: italian_payroll_engine.Employment

::: italian_payroll_engine.EmployerProfile

::: italian_payroll_engine.Headcount

::: italian_payroll_engine.CompetenceYearPlan

::: italian_payroll_engine.TaxYearPlan

`TaxYearPlan.current_year` dichiara i dati fiscali dell'anno di cassa. Per un pagamento tardivo, l'imponibile INPS deriva invece dalla dichiarazione del piano dell'anno di competenza, o dal suo stato iniziale. La dichiarazione dell'anno di cassa non sostituisce l'imponibile di un altro anno di competenza. Se gli anni coincidono, la dichiarazione vale per entrambi. Per le rate delle addizionali di gennaio si usa il mese di pagamento.

Le due API annuali richiedono l'ordine dei mesi di competenza tra le date di pagamento, anche per pagamenti di anni fiscali diversi e per esecuzioni già chiuse nello stato iniziale. A parità di data conta l'ordine delle esecuzioni. Un piano invertito genera `InvalidInputError` prima del primo cedolino. Vedi [ordine dei pagamenti annuali](../engine/integration.md#annual-payment-order).

## Calendario annuale { #year-calendar }

`CompetenceYearPlan` ricava il calendario dal CCNL se ometti `calendar_override`. Per un calendario diverso passa un `CalendarOverride` convalidato.

## Risultati { #results }

Per garanzie, blocchi, decisioni e report delle funzioni leggi [`italian_payroll_engine.results`](results.md).

::: italian_payroll_engine.PeriodResult

::: italian_payroll_engine.CompetenceYearResult

::: italian_payroll_engine.TaxYearResult

Per gli anni di competenza e fiscali, `assurance`, `is_payable`, `blockers` e `rulesets` valutano solo i pagamenti calcolati dalla chiamata, elencati in `coverage.assessed`. Un pagamento già chiuso nello stato iniziale, per un piano ripreso o ritentato o per dicembre dell'anno precedente pagato tardi, è garantito dal risultato della chiamata che lo ha calcolato. Se la chiamata non calcola pagamenti non valuta nulla: non è pagabile, ha prova `missing` e blocco `rule_source_weak`; in modalità `operational` anche `ruleset_not_production`.

`annual_gross`, `annual_net` e `annual_employer_cost` sommano solo `coverage.assessed`, mai i progressivi dello stato iniziale. `coverage.closed` elenca pagamenti già chiusi, `coverage.uncovered` esecuzioni non coperte dal bundle. `coverage.is_partial` è `True` se uno dei due non è vuoto o non è stato calcolato nulla: riprendendo un piano dopo maggio i totali partono da giugno.

Se per il livello effettivo alla data di competenza manca la paga base nel bundle, l'anno non calcola quell'esecuzione. La copertura usa livello e anzianità del cedolino, inclusi entrambi i livelli di una promozione nel mese. L'esecuzione va in `uncovered_runs` come `UncoveredRun`: contiene `payment`, i campi del `MissingRuleError` che si avrebbe e l'eccezione in `error`. Si aggiunge il blocco `run_not_computed`, con id dell'esecuzione in `detail`. Le altre esecuzioni usano un calendario delle trattenute senza quella mancante: l'anno è parziale e non pagabile. Le esecuzioni successive e il conguaglio hanno il blocco `missing_fact opening_state`; i loro stati finali conservano l'esecuzione non calcolata in `PeriodState.uncomputed_runs`. Vedi [stato iniziale](../engine/opening-state.md). Se manca la paga base per tutte le esecuzioni dell'anno, viene sollevato il `MissingRuleError` della prima.

Se una chiave di `CompetenceYearPlan.periods` o `payment_dates` indica un'esecuzione non calcolata dall'anno (rettifica o mensilità aggiuntiva assente dal calendario, mese fuori dal rapporto), viene sollevato `InvalidInputError` con il campo, prima del calcolo. Altrimenti quei dati entrerebbero nei ratei senza che alcun cedolino applichi le relative voci paga.

## Errori { #errors }

Ogni errore è esportato dalla radice: vedi [Errori](errors.md).

## Versioni { #versions }

::: italian_payroll_engine.engine_version

::: italian_payroll_engine.bundle_version
