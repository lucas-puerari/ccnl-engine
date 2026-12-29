# `ccnl_engine.results`

Leggi qui i tipi del risultato quando devi controllare stato di verifica, blocchi, decisioni, problemi, limiti del modello, funzioni mancanti, esecuzioni escluse dall'anno, conti contabili e righe di versamento.

## Stato di verifica e pagabilità { #assurance-and-payability }

Per pagabilità, blocchi, decisioni e dimensioni dello stato di verifica, leggi [come leggere un risultato](../trust/reading-a-result.md).

::: ccnl_engine.results.PUBLIC_FACTS

::: ccnl_engine.results.AccountKind

::: ccnl_engine.results.BlockerCode

::: ccnl_engine.results.CalculationDecision

::: ccnl_engine.results.CalculationIssue

::: ccnl_engine.results.CalculationStatus

::: ccnl_engine.results.IssueCause

::: ccnl_engine.results.CapabilityGap

::: ccnl_engine.results.CapabilityScope

::: ccnl_engine.results.CoverageStatus

::: ccnl_engine.results.DecisionOrigin

::: ccnl_engine.results.EvidenceStatus

::: ccnl_engine.results.LimitationStatus

::: ccnl_engine.results.ModelLimitation

::: ccnl_engine.results.MonetaryImpact

::: ccnl_engine.results.Payability

::: ccnl_engine.results.RemittanceColumn

::: ccnl_engine.results.RemittanceLine

::: ccnl_engine.results.ResultAssurance

::: ccnl_engine.results.ResultBlocker

::: ccnl_engine.results.ResultTotal

::: ccnl_engine.results.UncoveredRun

::: ccnl_engine.results.UnresolvedRequirement

## Risultato in JSON { #json-form-of-a-result }

Usa `result_to_json` per esportare `PeriodResult`, `CompetenceYearResult` o `TaxYearResult`. Il JSON usa gli stessi valori con tag della richiesta. Contiene tutti i campi sotto `result` e, sotto `derived`, `is_payable`, `is_net_pay_payable`, `is_employer_cost_complete`, `blockers`, `notices` e i totali, che chi legge fuori da Python non potrebbe calcolare. È solo un formato di uscita: per ottenere un risultato, ricalcola la richiesta, non rileggere il JSON.

::: ccnl_engine.results.result_to_json

::: ccnl_engine.results.ExtraMonthProgress

::: ccnl_engine.results.PayslipLine

::: ccnl_engine.results.Progressives

::: ccnl_engine.results.VoceUnit

::: ccnl_engine.results.VoceSide

## Confronto con un altro cedolino { #comparing-with-another-payroll }

Per confrontare un'esecuzione con un cedolino calcolato sugli stessi fatti, crea la richiesta con `request_from_json` o con i tipi di ingresso ed eseguila. Passa a `compare_totals` i totali dell'altro cedolino per nome (`TOTALS`). Leggi un `TotalDifference` per ogni totale, quelli esclusi (`not_compared`) e la pagabilità. Il perimetro di ogni totale è descritto nei [pacchetti di verifica](../trust/validation-packet.md).

- Un totale rientra nella tolleranza se la differenza assoluta non supera `tolerance`, pari a un centesimo per default. `matches` è vero solo per i totali forniti: non dice nulla su `not_compared`.
- Una mappa vuota genera `InvalidInputError` sul campo `expected`. Se tutte le colonne di un fornitore sono state scartate, il confronto fallisce. Confronta `not_compared` con i totali esportati dal fornitore per trovare colonne perse.
- Il confronto verifica solo i totali forniti, non rende pagabile l'esecuzione. `payable` riprende `result.is_payable`. Anche con tutti i totali corrispondenti possono esserci blocchi, per fatti mancanti o requisiti irrisolti. Leggi `result.blockers` e `payable` separatamente da `matches`.

```python
--8<-- "docs/examples/comparison/example.py"
```

::: ccnl_engine.results.compare_totals

::: ccnl_engine.results.TOTALS

::: ccnl_engine.results.TotalsComparison

::: ccnl_engine.results.TotalDifference

::: ccnl_engine.results.ProviderItem

::: ccnl_engine.results.UnreconciledItem

::: ccnl_engine.results.RequiredFact

::: ccnl_engine.results.FactEnforcement
