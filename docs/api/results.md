# `italian_payroll_engine.results`

Leggi qui i tipi del risultato quando devi controllare stato di verifica, blocchi, decisioni, problemi, limiti del modello, funzioni mancanti, esecuzioni escluse dall'anno, conti contabili e righe di versamento.

## Stato di verifica e pagabilità { #assurance-and-payability }

Per pagabilità, blocchi, decisioni e dimensioni dello stato di verifica, leggi [come leggere un risultato](../trust/reading-a-result.md).

::: italian_payroll_engine.results.PUBLIC_FACTS

::: italian_payroll_engine.results.AccountKind

::: italian_payroll_engine.results.BlockerCode

::: italian_payroll_engine.results.CalculationDecision

::: italian_payroll_engine.results.CalculationIssue

::: italian_payroll_engine.results.CalculationStatus

::: italian_payroll_engine.results.IssueCause

::: italian_payroll_engine.results.CapabilityGap

::: italian_payroll_engine.results.CapabilityScope

::: italian_payroll_engine.results.CoverageStatus

::: italian_payroll_engine.results.DecisionOrigin

::: italian_payroll_engine.results.EvidenceStatus

::: italian_payroll_engine.results.LimitationStatus

::: italian_payroll_engine.results.ModelLimitation

::: italian_payroll_engine.results.MonetaryImpact

::: italian_payroll_engine.results.Payability

::: italian_payroll_engine.results.RemittanceColumn

::: italian_payroll_engine.results.RemittanceLine

::: italian_payroll_engine.results.ResultAssurance

::: italian_payroll_engine.results.ResultBlocker

::: italian_payroll_engine.results.ResultTotal

::: italian_payroll_engine.results.UncoveredRun

::: italian_payroll_engine.results.UnresolvedRequirement

## Risultato in JSON { #json-form-of-a-result }

Usa `result_to_json` per esportare `PeriodResult`, `CompetenceYearResult` o `TaxYearResult`. Il JSON usa gli stessi valori con tag della richiesta. Contiene tutti i campi sotto `result` e, sotto `derived`, `is_payable`, `is_net_pay_payable`, `is_employer_cost_complete`, `blockers`, `notices` e i totali, che chi legge fuori da Python non potrebbe calcolare. È solo un formato di uscita: per ottenere un risultato, ricalcola la richiesta, non rileggere il JSON.

::: italian_payroll_engine.results.result_to_json

::: italian_payroll_engine.results.ExtraMonthProgress

::: italian_payroll_engine.results.PayslipLine

::: italian_payroll_engine.results.Progressives

::: italian_payroll_engine.results.VoceUnit

::: italian_payroll_engine.results.VoceSide

## Confronto con un altro cedolino { #comparing-with-another-payroll }

Per confrontare un'esecuzione con un cedolino calcolato sugli stessi fatti, crea la richiesta con `request_from_json` o con i tipi di ingresso ed eseguila. Passa a `compare_totals` i totali dell'altro cedolino per nome (`TOTALS`). Leggi un `TotalDifference` per ogni totale, quelli esclusi (`not_compared`) e la pagabilità. Il perimetro di ogni totale è descritto nei [pacchetti di verifica](../trust/validation-packet.md).

- Un totale rientra nella tolleranza se la differenza assoluta non supera `tolerance`, pari a un centesimo per default. `matches` è vero solo per i totali forniti: non dice nulla su `not_compared`.
- Una mappa vuota genera `InvalidInputError` sul campo `expected`. Se tutte le colonne di un fornitore sono state scartate, il confronto fallisce. Confronta `not_compared` con i totali esportati dal fornitore per trovare colonne perse.
- Il confronto verifica solo i totali forniti, non rende pagabile l'esecuzione. `payable` riprende `result.is_payable`. Anche con tutti i totali corrispondenti possono esserci blocchi, per fatti mancanti o requisiti irrisolti. Leggi `result.blockers` e `payable` separatamente da `matches`.

```python
--8<-- "docs/examples/comparison/example.py"
```

::: italian_payroll_engine.results.compare_totals

::: italian_payroll_engine.results.TOTALS

::: italian_payroll_engine.results.TotalsComparison

::: italian_payroll_engine.results.TotalDifference

::: italian_payroll_engine.results.ProviderItem

::: italian_payroll_engine.results.UnreconciledItem

::: italian_payroll_engine.results.RequiredFact

::: italian_payroll_engine.results.FactEnforcement
