# `ccnl_engine.results`

The types read from a result: its assurance, blockers, decisions and
issues, the model limitations, the capability gaps, the runs a year left
out, the ledger account kinds and the remittance lines.

## Assurance and payability

See [reading a result](../trust/reading-a-result.md) for payability, blockers,
decisions and assurance axes.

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

## JSON form of a result

`result_to_json` writes a `PeriodResult`, a `CompetenceYearResult` or a
`TaxYearResult` as JSON, with the same tagged values as a request: every
field under `result` and, under `derived`, `is_payable`,
`is_net_pay_payable`, `is_employer_cost_complete`, `blockers`, `notices`
and the totals, which a reader outside Python could not compute. The JSON is output
only: a result is recomputed from its request, not read back.

::: ccnl_engine.results.result_to_json

::: ccnl_engine.results.ExtraMonthProgress

::: ccnl_engine.results.PayslipLine

::: ccnl_engine.results.Progressives

::: ccnl_engine.results.VoceUnit

::: ccnl_engine.results.VoceSide

## Comparing with another payroll

A comparison validates only the supplied totals. Always check `result.is_payable` and `result.blockers` separately.

`compare_totals` compares the eight totals of a run with the payslip of
another payroll computed from the same facts: build the request with
`request_from_json` or the input types, run it, pass the other payroll's
totals by name (`TOTALS`), and read one `TotalDifference` per total, the
totals left out (`not_compared`) and whether the run is payable. The
perimeter of each total is the one of the
[validation packets](../trust/validation-packet.md).

What a comparison does and does not say:

- A total is **within tolerance** when the absolute difference between the
  engine and the supplied value is at most `tolerance` (one cent by
  default). `matches` is true when every *supplied* total is within
  tolerance: it says nothing about the totals in `not_compared`.
- An empty mapping raises `InvalidInputError` (field `expected`): a provider
  row whose columns were all dropped is an error, never a successful
  comparison. Check `not_compared` against the totals your provider exports,
  so that a dropped column shows up.
- A match does not make the run payable. `payable` copies the result's
  `is_payable`, and the result can carry blockers (missing facts,
  unresolved requirements) while every supplied total matches, as in the
  example below: read `payable` and `result.blockers` apart from `matches`.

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
