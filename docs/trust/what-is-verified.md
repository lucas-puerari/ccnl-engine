# What is verified

A payroll simulation can fail at three independent levels. ccnl-engine makes each
layer explicit so you know which questions you can answer and which you cannot.

## Layer 1 : Software correctness

**The engine applies its modelled rules consistently.** Tests and release gates check the implementation against its model, but cannot prove the model is the right rule or that the facts supplied are complete. See [Software correctness evidence](../contributing/quality-and-review.md#software-correctness-evidence) for the gates, mutation testing and independent oracles.

---

## Layer 2 : Source correctness

**The modelled rules correspond to the current authoritative sources.** A bug-free implementation of an outdated table is still source-incorrect. Only CCNL rulesets carry a [readiness level](#the-three-levels); tax, INPS and surtax rules report per-rule [provenance](provenance.md). The bundle has <!-- trust:readiness-ai -->38<!-- /trust:readiness-ai --> CCNL rulesets verified by AI, <!-- trust:readiness-human -->0<!-- /trust:readiness-human --> verified by a person and <!-- trust:rules-verified -->10575<!-- /trust:rules-verified --> verified payable rules. In simulation mode the level is reported, not enforced; in operational mode a draft blocks payability.

---

## Layer 3 : Case completeness

**The user's scenario falls within the engine's modelled scope.** A missing rule or fact makes the result incomplete or provisional, not silently complete. Check `result.blockers`, `result.issues`, `result.decisions` and `result.capability_report` for gaps; only the caller can decide whether their scenario requires an omitted feature. See [reading a result](reading-a-result.md#fail-closed-payability) for the signals and the distinction between an unknown fact and an unstated input.

---

## Reading all three layers together

| Situation | Likely layer | Signal to check |
|---|---|---|
| Calculation crashes or gives NaN | Software correctness | Open a GitHub issue with a reproduction |
| Output differs from a real payslip | Source correctness | Check `result.rulesets` readiness, compare to sources |
| Output missing expected components | Case completeness | Read `blockers`, `issues` and `capability_report` |
| Output slightly off but plausible | Source OR case | Check both readiness and `decisions` |

No single metric collapses all three layers into one. A payable result has no
blocker, but in `simulation` mode it still requires the caller to check the
readiness of the rulesets, and in either mode case completeness against their
scenario.

## Completeness and readiness

Two words describe a contract, and they answer two questions:

| | Question | Measured by |
|---|---|---|
| **Completeness** | How much of the contract does the model hold? | Clauses of the signed text closed, out of those read (`116 of 233`), in the [completeness report](completeness.md) |
| **Readiness** | Who checked that the values are right? | One of [three levels](#the-three-levels): draft, verified by AI, verified by a person |

Completeness comes first. A contract can be complete and still be a draft,
because nobody checked its values again. A contract with open clauses cannot
be verified: the only gaps allowed are the declared ones, for example a text
not published yet.

## The three levels

| Level | `readiness` | What it takes | CCNLs |
|---|---|---|---:|
| 📝 Draft | `draft` | The values were read from the text and each names its source | <!-- trust:readiness-draft -->99<!-- /trust:readiness-draft --> |
| 🤖 Verified by AI | `ai_verified` | The model is complete, an AI review apart from the extraction checked the values on the signed text, and at least one payslip was compared with an output the engine did not produce | <!-- trust:readiness-ai -->38<!-- /trust:readiness-ai --> |
| 🧑 Verified by a person | `human_verified` | The same, and a person checked the same values again | <!-- trust:readiness-human -->0<!-- /trust:readiness-human --> |

The bundle holds <!-- trust:ccnl-total -->137<!-- /trust:ccnl-total --> CCNLs;
each [contract page](../contracts/index.md) shows its level and its clauses.
The [promotion criteria](../contributing/quality-and-review.md#promotion-criteria)
list every condition, and CI fails when a file claims a level it does not have.

What each level is good for:

- **Draft:** estimates, demos, trying the engine. Do not show the net to a
  worker as if it were certain. `operational` mode does not pay it.
- **Verified by AI:** flows that check `is_payable` and show the level and the
  review date next to the amounts, or a second opinion next to your payroll
  provider. Nobody has signed the values: keep your own disclaimer and check
  the amounts before paying them.
- **Verified by a person:** the same uses, with the check of a person behind
  the values. It still does not certify every scenario.

To accept only what a person checked, compare
`ruleset.readiness` with `RulesetReadiness.HUMAN_VERIFIED` before a run.

### Readiness in the public API

Readiness is part of the public contract, before and after a run:

| Question | Field |
|---|---|
| Which contracts exist, and who checked each one? | `engine.list_contracts()`: `ContractSummary.readiness` |
| From which date does the bundle hold every rule of a CCNL? | `ContractSummary.validity` (`first_day`, `last_day`) |
| What exactly is the ruleset of one CCNL? | `engine.inspect_ruleset(ccnl_id)`: `RulesetAssurance` (identity, `source_hash`, `readiness`) |
| What were its payslips compared with? | `RulesetAssurance.axes`: `AssuranceAxes` (`externally_compared`, `program_compared`) |
| Which rulesets did this result read? | `result.rulesets`, one `RulesetAssurance` each |
| Can the amounts of this computation be paid as computed? | `result.is_payable` and `result.blockers` |

`ContractSummary.validity` and `RulesetIdentity.effective_from` answer two
questions: the first is the span the bundled tables cover, the second the
date the agreement of the ruleset takes effect. They can differ (the
agreement of a renewal is signed before its first tranche is paid), so a
caller deciding whether a date can be computed reads `validity`
(`catalog.get_ccnl(ccnl_id).validity` for one CCNL). A competence year
leaves out the runs before the base salary of the level, and before its
seniority amount when the employment states a seniority, with a
`run_not_computed` blocker each.

Only CCNL rulesets carry a level. Tax, INPS and surtax rulesets report
`readiness = None` (not tracked); their evidence is the provenance of each rule (see
[Provenance](provenance.md#provenance-status)).

`RulesetAssurance.is_verified` is `True` above `draft`.

### Assurance axes

The level says who checked the values; `RulesetAssurance.axes` says what the
payslips of the engine were compared with:

| Axis | True when |
|---|---|
| `externally_compared` | at least one `verified` reference case compares the engine with a payslip or an official worked example (`verification.verified_cases`, kept equal to the cases by the schema gate) |
| `program_compared` | at least one compares it with a payslip another payroll program generated on fictitious data (`verification.generated_cases`, kept equal too): weaker, nobody was paid with it |

That the implementation is tested is a property of the release, not of a
ruleset: the full suite, with 100% branch coverage, runs on the commit that
builds the bundle. `axes` is `None` for the tax, INPS and surtax rulesets.

See the [provenance reference](provenance.md) for record formats, statuses and counts; maintainers should use [quality and review](../contributing/quality-and-review.md) for promotion and enforcement.

## Comparison perimeter and tolerance

What an adopter compares when it runs ccnl-engine next to its own payroll:
which amounts the engine owns, which it computes only when the request
states a fact, which the adopter adds, and how close two amounts must be
to count as the same. A comparison that ignores this page reports
differences that are not errors, or hides errors as rounding.

### What the engine owns

The eight totals of the definition of done (see
[Validation packets](validation-packet.md)): base salary, gross, employee
and employer contributions, tax, net, TFR accrual and employer cost, each
with the perimeter its packet output states.
`ccnl_engine.results.compare_totals` reads them from the ledger of a run:

| Total | Read from |
|---|---|
| `base_salary` | The base salary pay items of the tables |
| `gross` | `period_gross`: the cash earnings |
| `employee_contributions` | The employee contributions account |
| `employer_contributions` | The whole employer contributions account: INPS, and on the runs that post them the INAIL premium, the NASpI dismissal contribution and the solidarity share of a contractual fund, net of the exemptions |
| `tax` | IRPEF, surtax, substitute and separate tax withheld, less the IRPEF and surtax refunded |
| `net` | `period_net` |
| `tfr` | The TFR accrued in the company, to the pension fund and to the Fondo Tesoreria |
| `employer_cost` | `period_employer_cost` |

### What the engine computes on a stated fact

These amounts have an active path in the
[capability matrix](../contracts/capability-matrix.md): the engine
includes them when the request states the fact, so a comparison keeps
them in the provider's figures. Taking them out of the provider's totals
counts them twice. Each run records its decision under the capability
named.

| Item (capability) | Fact the request states | Totals it changes | Residual limit |
|---|---|---|---|
| INAIL premium (`inail`) | `EmployerProfile.inail_rate`, per mille; the operai agricoli take the rate the sector sets by law when none is stated | `employer_contributions`, `employer_cost` | Only the premium of the ordinary position, on the INPS base of the run, accrued month by month: the autoliquidazione is not computed |
| Contribution exemptions (`contribution_exemption`) | `Employment.contribution_exemption` (`young`, `women`, `zes`, `mothers` hires), `Employment.mothers_exemption` (IVS share of a mother of three or more), `Employment.type_b_disadvantaged` or `type_b_detainee` (type-B social cooperative, L. 381/1991 art. 4) | The hiring exemptions: `employer_contributions`, `employer_cost`. The mothers' exemption: `employee_contributions`, `tax`, `net`. Type B: both sides of the contributions, `tax`, `net`, `employer_cost` | Other incentives and the measures listed under [Contribution exemptions](../engine/pay-components-funds.md#contribution-exemptions) as not sourced or not modelled |
| Contractual una tantum (`una_tantum`) | Nothing for the installments the CCNL data carry; `Employment.employment_period` settles the months owed, `Employment.una_tantum_reduced_months` where the clause reduces them, `PriorYearTaxFacts.net_income_biennio` for the rate of the share of earlier years | `gross`, both contributions, `tax`, `net`, `tfr`, `employer_cost` | Only the una tantum the data of a CCNL carry (`una_tantum` in its file); without the employment period or the reduced months the decision is incomplete |
| Personal withholdings (`personal_withholdings`) | `Employment.personal_withholdings`: each garnishment, salary assignment or payment delegation notified | `net` only | Two deductions of the same kind share their measure under the open limitation `personal_withholding_same_kind`; nothing is withheld on the TFR of the last run (see [Garnishments and salary assignments](../engine/payroll-state-next-year.md#garnishments-and-salary-assignments)) |
| 730-4 settlement (`fiscal_adjustment`) | `Employment.tax_returns`: the lines and installments of each statement, as the statement gives them | Withheld lines: `tax`, `net`. Refunds: `net` only (paid as a credit, outside the `tax` total) | The amounts are the statement's, not recomputed; a refund is paid whole on the first pay (see [Settlement of the 730-4 statement](../engine/fiscal-adjustments.md#settlement-of-the-730-4-statement)) |
| Income from other withholding agents (`additional_irpef_base`) | `CurrentYearTaxFacts.prior_employers`, one per CU, with the same income also in `other_employment_income` | `tax`, `net`, on the conguaglio run | Only the earlier employments of the year the worker hands the CU of (see [Earlier employments of the year](../engine/fiscal-adjustments.md#earlier-employments-of-the-year-at-the-conguaglio)) |
| Art. 15 TUIR deductions (`art15_deductions`) | `CurrentYearTaxFacts.art15_expenses`: each charge the employer withheld or paid under an agreement | `tax`, `net`, on the conguaglio run | Only medical expenses (letter c) and premiums (letter f); every other art. 15 charge, and any charge the employer did not withhold or pay, stays with the adopter (see [Art. 15 deductions at the conguaglio](../engine/fiscal-adjustments.md#art-15-deductions-at-the-conguaglio)) |

A run without `inail_rate` (and without a sector rate) accrues no INAIL
premium and carries a `missing_fact` blocker on the employer cost only:
its net pay stays payable. An employer with no INAIL position states
`InailCoverage.NOT_APPLICABLE`, and its employer cost is complete without
the premium.

### What the adopter adds

The engine does not compute these, or not in the case the row names. A
comparison takes them out of the provider's figures, or adds them to the
engine's, before comparing:

| Item | Effect on the totals |
|---|---|
| INAIL premium of a run whose employer states no rate (`EmployerProfile.inail_rate`; the run has a `missing_fact` blocker on the employer cost) | Employer cost |
| Incentives and exemptions outside `contribution_exemption`, `mothers_exemption` and the type-B social cooperative | Employer contributions, employer cost |
| Supplementary health and bilateral funds of a CCNL whose data do not model them (`parameters.health_funds`; the others are computed, `contractual_funds`) | Gross or net (employee share), employer cost |
| Una tantum of a CCNL whose data do not carry it | Gross, contributions, tax, net, TFR, employer cost |
| Art. 15 TUIR charges other than the medical expenses and the premiums of letter f), and any art. 15 deduction outside the conguaglio | Tax, net |
| Rounding of the net to the euro | Net only |

Company and territorial agreements of the employer are not in that list:
state their elements as `SecondLevelElement` on the employer (see
[Second-level bargaining](../engine/second-level.md)) and the engine pays
them; their amounts rest on the adopter. The provincial tables a CCNL
bundles are read from `PeriodFacts.work_province`.

### Tolerance

| Amount | Tolerance |
|---|---|
| Base salary and fixed allowances of the tables | 0.00 EUR |
| Each line of contributions and tax | 0.01 EUR, with the rounding the packet declares (`half_up_cents`, `half_even_cents`, `truncate_cents`, `whole_euro`) |
| Totals | The sum of the tolerances of their lines |
| Net | Compared before the rounding of the net to the euro |

A difference above the tolerance is an engine bug or an error of the other
output. It is never accepted as rounding or as an "explained variance"
without a cited source and a dated review: the packet records
`explained_difference` only with its explanation, and the review that
closes it (see [Readiness](../contributing/quality-and-review.md#review-log)).

## Comparison scope by variant

Which payroll variants an adopter can compare with its own output today,
and on what evidence. A variant in scope has an oracle the engine already
matches; a variant out of scope is compared only after the evidence below
exists, and a run that needs a missing fact or an open limitation is not
payable anyway (`is_payable`, `blockers`).

The [validation matrix](validation-matrix.md) records independent outputs
from providers, published payslips and official worked examples by CCNL and
total. A match for one scenario does not validate another.

### Variants

| Variant | Evidence today | Scope |
|---|---|---|
| Ordinary month, full time | Hand oracles on every CCNL once production; real payslips pin the base salary | In scope |
| Extra month (tredicesima, quattordicesima) | Hand oracles on the CCNLs once production | In scope |
| Annual conguaglio | Hand oracles; one real conguaglio checks two rule functions | In scope, compared on the totals of December |
| Termination | Hand oracles; TFR of an employment started before 2001 blocks | In scope from 2001 hires |
| Part time | Hand oracles on metalmeccanico-federmeccanica only; two real part-time payslips are not replayable | Out of scope until a public output covers a CCNL other than metalmeccanico |
| Apprenticeship | Hand oracles on metalmeccanico-federmeccanica only; the TFR guarantee fund compensation is an open limitation with a monetary impact | Out of scope |
| Fixed term | Hand oracles on metalmeccanico-federmeccanica only | Out of scope |
| Hire or termination mid-month | Hand oracles on metalmeccanico-federmeccanica only | Out of scope |
| Sickness | Hand oracles on metalmeccanico-federmeccanica only; open limitations on the CCNLs once production | Out of scope (see below) |
| Maternity | Unit-level pilots only, no scenario and no replayed payslip | Out of scope |
| Several regions or comuni | Every validation packet uses one region and one comune | Out of scope |

### Sickness limitations

One limitation of `knowledge/limitation/engine.json` keeps sickness out of
scope on the CCNLs once production:

- `sickness_cumulation_window`: covers five of the six CCNLs that were production before 24 October 2026
  and closes with the comporto window of each CCNL sourced in its file.

For every CCNL, a day hospital of a worker without dependants is paid at the whole
INPS indemnity, not at the two fifths of a day of a stay (INPS circ. 132/2021
point 2.3): a stay of a single day is read as its own discharge.

The INPS share is computed on the INPS daily base the episode states
(`SicknessEpisode.inps_base`, see
[Sickness base](../engine/work-rules-sickness.md#inps-daily-base)); a sick month is
compared only when the packet states it.

Until it closes, a sick month is compared, if at all, only on the gross
and the employer-paid integration, never on contributions or net.

## What is not verified

The bundle has <!-- trust:reference-cases -->75<!-- /trust:reference-cases --> reference table cases: <!-- trust:reference-cases-verified -->17<!-- /trust:reference-cases-verified --> compare with a payslip or an official example, <!-- trust:reference-cases-generated -->26<!-- /trust:reference-cases-generated --> with a payslip another payroll program generated on fictitious data, and <!-- trust:reference-cases-source-linked -->32<!-- /trust:reference-cases-source-linked --> only cite the tables they model. They do not verify a full payslip. See [reference case verification](../contributing/quality-and-review.md#reference-case-verification-status) for the evidence standard.

A readiness level and a payable result do not certify every scenario or every total against an independent payslip. Comparison is limited to the [variants](#comparison-scope-by-variant) and outputs with evidence in the [validation matrix](validation-matrix.md). Unmodelled facts and open limitations remain the adopter's responsibility.

## Coverage notes and simplifications

Each contract's documentation page lists its `coverage.notes`, the
audit trail of modelling decisions. Notes marked `simplification` are the
known errors: places where the model intentionally diverges from the literal
contract text. Reading them before using a result in a sensitive context is
strongly recommended.

Example from CCNL Legno Arredamento Federlegno:

!!! warning "Known simplification"
    The third apprenticeship period pays an intermediate pay between the
    current and the destination level. The CCNL text listed in the sources
    is no longer reachable, so whether the intermediate pay covers
    contingenza and EDR or the minimum table only is unverified. The engine
    averages the whole monthly pay and records the open limitation
    `legno-arredamento-federlegno/apprenticeship_midpoint_components`, so the
    run is not payable.
