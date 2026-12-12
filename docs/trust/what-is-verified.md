# What is verified

A payroll simulation can fail at three independent levels. ccnl-engine makes each
layer explicit so you know which questions you can answer and which you cannot.

---

## Layer 1 : Software correctness

**The engine applies its modelled rules consistently.**

This is the layer the test suite proves. It means: given rule R and input I,
the engine always returns the output the rule specifies. It says nothing about
whether R is the right rule.

Evidence:

- 100% branch coverage: every branch of `src/ccnl_engine` runs in the test suite
- `mypy --strict`: the type system rules out entire classes of logic error
- Mutation testing (`mutmut`, weekly CI job): the money-moving modules
  (contributions, IRPEF and its deductions, the trattamento integrativo,
  the additional 1% IVS, the INPS minimum base, the per-run withholding,
  the ledger, rounding and the payability assessment) are mutated and the
  tests of those modules must kill at least 93% of the mutants; 805 of 855
  (94.2%) on 8 October 2026.  The survivors are mostly the trace text of
  decisions (source labels, input names).  A pull request that changes one
  of those modules runs the same campaign on the modules it changes, with
  the same minimum, so a regression cannot merge before the next weekly
  run: 218 of 227 (96.0%) on the deduction and assessment rules changed on
  15 October 2026.  Every campaign records its commit, date, minimum and
  modules in `mutants/mutation-score.json`, kept as a workflow artifact: a
  score without its perimeter and its date is not quoted.  A campaign of
  the whole perimeter also writes `scripts/quality/mutation/record.json`,
  versioned with the code, with the score of every module.  Each module
  must reach 93% on its own, or the floor `baseline.json` gives it: a
  strong module never hides a weak one in the core.  Scored alone on 24
  October 2026, the trattamento integrativo rules reached 77.4%, hidden
  until then by the 96.4% of the core; they took a floor like the other
  money-path modules below 93%.  By 24 October 2026 every module of the
  perimeter reached 93% alone and `baseline.json` holds no floor: tests
  were added where a module's survivors showed an unchecked argument or
  boundary, and the tests that already exercised a module but were not in
  the mutmut selection joined it.  A surviving mutant that changes nothing
  the module computes is classified, with its reason, in
  `scripts/quality/mutation/equivalent.json` and counts neither as killed
  nor as survived.  A test keeps the record on the current perimeter and
  on the minimum of the workflow.  The perimeter also
  holds the five event handlers that move money (overtime and work-time
  supplements, sick pay, travel allowances, arrears, termination funds and
  TFR).  They entered below 93%, so each keeps its own floor in
  `scripts/quality/mutation/baseline.json`, its score on 15 October 2026
  (travel 67.8%, termination 86.2%, overtime 86.8%, arrears 87.8%, sick
  pay 90.6%): a score can rise, never fall, and the floor follows it.
  Termination reached 100% on 16 October 2026 (138 of 138 mutants killed),
  once tests traced each bilateral fund and TFR settlement entry to its
  pay item and its policy; it left the baseline and now counts in the
  93% minimum of the core. Travel followed on the same day (219 of 219,
  from 67.8%): tests now cover the night allowance from 18 hours included
  and in the TFR base, the exempt and taxable parts of the item, the
  decision trace, and the errors of an amount not in force or not stated;
  two equivalent mutants were removed by dropping a default argument and a
  redundant guard. Overtime and supplements reached 98.5% (134 of 136, from
  86.8%): tests now cover the PdR income ceiling at 80,000 EUR included,
  the INPS and TFR bases a PdR above it keeps, the premium a bonus is
  withheld apart as (art. 23 c. 2 lett. b) DPR 600/1973) against a renewal
  increment and a night supplement taxed with the period, and the policy
  and band decision traced. The two survivors are equivalent: they send a
  contract renewal through the PdR ceiling, where its own regime (33,000
  EUR) already taxes it as ordinary income. Arrears reached 100% (164 of
  164, from 87.8%): tests now trace arrears of the year (ordinary IRPEF,
  INPS), of an earlier year (separate tax) and of an unknown one (separate
  tax as a simulation, with its missing fact) to their decision, item and
  policy, and the error of a year not yet begun. Sick pay reached 100%
  (159 of 159, from 90.6%): tests now cover the seniority in the daily
  quota, the units of each class of days, the INPS share INPS pays directly
  (not advanced), the carenza paid by the employer alone, a worker paid by
  the hour (no sick hours deducted) and a carenza left on a Sunday at the
  start of a month. The baseline is empty: the five handlers count in the
  93% minimum of the core.  The core twelve scored 859 of
  917 (93.7%) that day.  On 31 October 2026 the perimeter took the rest
  of the money path: the end of the employment (notice, NASpI
  contribution), the deductions from the net pay, the leave, the sickness
  and the INPS-insured absences entered at 93% or more after new tests,
  and 65 further modules of contributions, TFR, tax credits, surtaxes,
  withholdings, IRPEF, variable pay, extra months, pay and working time
  entered together, 61 of them below 93% with the floor of their score
  that day in `baseline.json` (from 50.0% to 92.8%): no regression of
  theirs can merge, and each floor rises as tests kill its survivors.
  On 19 October 2026 the perimeter grew to the money path of every run:
  the pay chain elements and their proration, the contributions service,
  the IRPEF taxable and computation services and the separate taxation,
  the extra-month settlement and liquidation, the TFR revaluation and
  provision. Proration (96.9%) and separate taxation (100%) count in the
  93% of the core; the other eight entered below it and keep a floor in
  `baseline.json` at their score that day (pay chain elements 62.5%,
  extra-month liquidation 65.2%, TFR provision 75.0%, extra-month
  settlement 80.3%, TFR revaluation 82.5%, contributions 83.1%, IRPEF
  computation 84.8%, IRPEF taxable 88.0%). The checker's default minimum is
  93%, the one the workflows enforce.
- Validation matrix: [Validation matrix](validation-matrix.md), generated
  in CI from the reference cases, the observed payslip replay, the sector
  oracles and the review log, crosses for each CCNL the source,
  independence, cycle, relationship, variables, thresholds, outputs,
  outcome and freshness of its evidence. Outputs are split into complete
  totals, components of a total and rates: only a compared total counts
  for readiness, so fixed allowances never stand for the gross and an
  INPS rate never for the amount of the contributions.
- Reference table cases: <!-- trust:reference-cases -->37<!-- /trust:reference-cases -->
  cases in `tests/knowledge/ccnl_engine/period/reference_case/`, each running one regular period through
  `PayrollEngine` and asserting, to the cent, the three values its cited
  salary table states: base salary, fixed allowances and period gross. They
  do not check net pay, contributions, taxes or employer cost.
  <!-- trust:reference-cases-source-linked -->31<!-- /trust:reference-cases-source-linked -->
  are `source_linked` (they cite the table they model) and
  <!-- trust:reference-cases-verified -->6<!-- /trust:reference-cases-verified -->
  are `verified` against an independent payslip or official worked example.
- Release parity: `.github/workflows/quality-gates.yml` holds every gate
  of `main` (lint, types, complexity, the generated-document drift checks,
  the full suite with 100% coverage, the API and knowledge tests on Python
  3.13 and 3.14, docs build, security scan, provenance gates, public
  snippets, and the build of the wheel and sdist smoke-tested on Python
  3.12, 3.13 and 3.14). Pull requests and the release call the same
  workflow; the release publishes the distribution it built and tested,
  and only after the full mutation campaign passes on the tagged commit
  (`.github/workflows/mutation.yml`, called by the release).
- Validation dossier: each GitHub release attaches `dossier.json` and
  `dossier.md` (`scripts/distribution/dossier/generate.py`), so the
  evidence outlives the CI artifacts: commit, version and the hashes of
  `uv.lock` and of the bundle manifest; the outcome of the gates; the
  mutation campaign of the same commit (refused when it measured another
  commit or perimeter); the output-by-independence coverage of each
  `production` CCNL; the baselines and exceptions still open; the
  deadlines and staleness of the next 60 days; the accepted variances with
  owner and review date; the verified reference cases and the validation
  packets with their provider; and who signed the CCNLs off.
  Both are blocked while `scripts/provenance/check.py --deadlines` finds a
  CCNL past its `review_due`, an accepted variance past its `review_by`
  or a divergence without an owner.
- Freshness: `.github/workflows/freshness.yml` runs every week. It fails
  on the deadlines of the next 60 days (`--deadlines --within 60`), so the
  work opens before the date, and publishes two reports in the job
  summary: the staleness of each ruleset
  (`scripts/provenance/staleness/report.py`: reviews due, pay tranches
  starting, pay tables running out, rulesets ending or provisional, yearly
  data missing for the coming year, a municipal surtax file older than a
  month) and the state of each source
  (`scripts/provenance/source/check.py`: each URL fetched once, its
  SHA-256 compared with the one on record, nothing written back).
- Sector oracles: a year and a termination on 30 June of each contribution
  sector of the `production` CCNLs (industria: Metalmeccanico C3 with a
  weekday overtime; terziario: Terziario Confesercenti IV, fourteen
  payments; edilizia: ANCE operaio of the 1st level with the 4.95%, the
  Cassa Edile accrual and Prevedi), and of further `production` CCNLs (Studi
  Professionali 4th level, 10 employees, with the solidarity fund of the
  attività professionali; Turismo Federalberghi 4th level, 10 employees,
  with the tranche of May; Chimica Farmaceutica D1, 50 employees, with the
  tranche of July; Industria Alimentare 3rd level, 50 employees, with the
  EDR outside the quattordicesima; Distribuzione Moderna Organizzata IV, 50
  employees, with the tranche of November; Pubblici Esercizi and
  Ristorazione Collettiva 4th level, 10 employees, with the tranches of June
  and September and the 0.77% sickness supplement; Metalmeccanico Confapi
  5th level, 50 employees, with the tranche of June; ANCE impiegato of the
  3rd level, 30 employees, with the EDR outside the TFR and the Prevedi
  contributo contrattuale on the ratei; and the Metalmeccanico C3 on 20 of
  40 weekly hours, for part time, and as a professionalizzante apprentice at
  85%, and on a fixed term of the year with the 1.40% NASpI addition, and
  with nine days of sickness in March, and hired on 10 March and leaving on
  20 October, with the partial months at 1/26 a day), in
  `tests/knowledge/ccnl_engine/period/sector/`. Every payment (gross, worker
  INPS, employer contributions with the solidarity contribution on the
  pension fund, TFR accrued net of the 0.50%, employer cost) and the year
  (taxable, IRPEF, credits, surtax withheld at the termination, net cash,
  TFR, employer cost) are compared to the cent with hand oracles written
  from the cited tables and statutes, and so is the assurance: the amounts
  each CCNL owes and the engine does not compute leave the employer cost
  short, and the net pay too where they reach the worker. These oracles read
  the same primary sources as the bundle: they check the pipeline, not the
  sources, and are no independent output.
- Observed payslip replay: each of the 74 records (70 transcribed payslips, two worked examples of a
  Cassa Edile and two example payslips of a payroll package) in
  `tests/knowledge/ccnl_engine/period/observed_payslip/` states in `replay`
  whether it is `full`, `partial` or `not_replayable`, and why. A
  replayable record builds its request from the observed facts alone,
  only through the fields of the public API that
  `scripts/provenance/replay/check.py` lists (no generic override can force
  an output), and pins each value it compares with the field it was read
  from, a tolerance and, for the employer cost and the TFR, the perimeter
  of the total. A `partial` record names each fact the request cannot state
  in `unknown_inputs`, with the totals, components and rates that fact
  `affects`, and compares none of them; a `full` record has no unknown fact
  and compares every complete output, or states why one is outside its
  perimeter. The schema gate applies those rules, and the validation
  matrix credits only the records that pass them.
  `test_observed_replay.py` runs each through `PayrollEngine` and fails on
  any difference that `known_differences` does not list with its reason,
  owner and `accepted_until` date. Eleven payslips of 2026 replay in part:
  four of commercio and two of metalmeccanico (the base salary, the
  contingenza and, where the payslip prints its composition and the
  headcount is stated, the worker's INPS rate), one of industria turistica
  (the pay table), the two worked examples of an operaio edile the Cassa
  Edile di Vicenza published for January and March 2026 (the worker's INPS
  rate), and two May 2026 payslips of a Funzioni Locali employer printed
  by a payroll package (the tabellare: the individual elements and the
  TFS or TFR regime are unknown, so the indennità di comparto and the
  INPS rate are not compared). Six payslips of 2026 are `not_replayable`
  because their part-time, partial month or termination moves every
  printed value; for five of them the headcount was also inferred from the
  rate compared.
  None replays in full: superminimi, provincial elements and flat overtime
  have no field in the request. 39 are of years before the bundle's tax
  years.
- Legal scenario tests: selected rules (IRPEF, regional and municipal
  surtaxes, substitute-tax regimes, apprenticeship scaling, the withholding
  schedule and others) checked against hand-derived values, in the
  knowledge tests under `tests/knowledge/ccnl_engine/`.

Full-payslip oracles are kept apart from the reference table cases and from
the rule oracles, as `oracles_payslip_*.py` in
`tests/knowledge/ccnl_engine/period/`, and run in
`test_full_payslip_concia.py` there. The first oracle
covers the first candidate group for `production`: CCNL Concia UNIC, level
D2, a whole 2026 competence year with the industria tax and INPS rulesets,
the family deduction rules (no dependant) and the Sardegna and Alghero
surtaxes. Every expected figure is computed by
hand in plain Python from a cited source (the signed renewal and its salary
table, the TUIR, L. 207/2024, L. 199/2025, the INPS rates, the MEF surtax
tables), never from engine output: salary items, employee INPS and TFR
base of each payment, gross, INPS, taxable, IRPEF and net of the year, the
closing state, and the surtax balance and acconto left for the next year. Employer
contributions are not covered: the bundle holds them as one aggregate rate,
not as primary-sourced components. Some inputs of this oracle (the EDR, the
number of additional months, the employee IVS rate) are not read from a
fetched primary text; the fixture says which. The oracle is hand-computed,
not `verified`: no payslip issued by a payroll provider was compared.

Metamorphic tests in `tests/knowledge/ccnl_engine/period/services/test_metamorphic_concia.py`
check relations that need no expected amount: an unknown fact is not a known
zero, a bonus moves only its axes, the order of independent events and the
split of a year at an exported state change nothing, and the public totals
are the sums of the postings. A relation the engine does not meet yet is a
strict `xfail` that names the rule; none is left today.

A wrong rule shared by the engine and a hand calculation that follows the
same reading still goes undetected.

Software correctness is a necessary condition for the other layers, not a
sufficient one. A perfectly correct engine can still return a wrong number if the
rule it follows is wrong or incomplete.

---

## Layer 2 : Source correctness

**The modelled rules correspond to the current authoritative sources.**

This is the layer the readiness tier measures. It is independent of code quality:
a bug-free implementation of an outdated salary table is source-incorrect.

| Readiness | What it means for source correctness |
|---|---|
| `exploratory` | Rules extracted from sources; key values not yet cleared by a recorded review |
| `reviewed` | L1 values (base salary, seniority, additional months) checked against primary sources by a recorded review (AI or human) |
| `production` | All L1+L2 values verified, at least one reference case from an independent source |

Source correctness is ruleset-scoped, but today only the CCNL rulesets carry a
readiness tier: the tax, INPS and surtax files record provenance per rule and
no tier, and report `readiness = None` in `result.rulesets`. In the default
`simulation` mode the tier is reported next to `result.is_payable`, not
enforced; in `operational` mode a CCNL that is not `production` adds a
`ruleset_not_production` blocker.

Bundled CCNL rulesets at `production`:
<!-- trust:readiness-production -->6<!-- /trust:readiness-production -->.
Payable rules with provenance status `verified`:
<!-- trust:rules-verified -->8206<!-- /trust:rules-verified -->
(see [Provenance](what-is-verified.md#current-counts)).
See [Readiness](what-is-verified.md) for promotion criteria and the current
distribution.

---

## Layer 3 : Case completeness

**The user's scenario falls within the engine's modelled scope.**

This is what `result.is_payable`, `result.blockers`, `result.issues`,
`result.decisions` and `result.capability_report` communicate. A scenario is case-complete when every
relevant feature is computed from known rules and facts. It is case-incomplete
when a feature the scenario needs is not modelled in the CCNL data, or when a
fact it depends on was not supplied.

```python
for issue in result.issues:
    print(issue.code, issue.status)
# rinnovo_eligibility_unknown  provisional   ← 2025 income not declared
# regional_surtax_unknown      incomplete    ← no table for the region code
for gap in result.capability_report.gaps:
    print(gap.feature, gap.kind.value)
```

The distinction between an omitted input and an unknown fact is important:

- an unstated region code or family composition leaves the required
  capability unresolved and adds a `requirement_unresolved` blocker;
- a fact a rule needs but that is not known (prior-year income, sector,
  employer activity, the signing date of a renewal) makes the rule fall back
  to ordinary taxation and the result `provisional` and not payable, with a
  `missing_fact` blocker that names the fact.

Case completeness is the user's responsibility: only the caller knows whether
their scenario requires overtime, family deductions, or second-level agreements.
The engine's job is to report every gap, not to silently ignore it.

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

## Ruleset readiness

`readiness` is a three-tier classification on each CCNL ruleset that answers
one question: *for what use context is this ruleset cleared?*

It is separate from `verification.confidence` (which measures how verified
individual data values are) and from functional coverage (which capabilities
of the [capability registry](../contracts/capability-matrix.md) the engine
computes). A ruleset can have every capability it needs covered while
remaining `exploratory` because all values were extracted by an automated
tool and no human has checked them.

### The three tiers

### `exploratory` 🧪

The ruleset has been extracted and traced to a source, but no recorded
review has cleared the key salary-table values against the primary document.

**Safe for:** demos, research, prototyping, internal tooling where figures are
clearly labelled as unverified estimates.

**Not safe for:** any interface that shows a net salary to an end user as if
it were authoritative; any decision that relies on the figure being correct.

### `reviewed` 👁

At least the L1 values (base salary per level, seniority table, additional
months, hourly divisor) have been cross-checked against the primary CCNL
document by a recorded review (an AI review today, see
[What a review records](#what-a-review-records)), and the source URL is
recorded in the JSON.

The tier also requires `verification.confidence = "verified"` and no
`assumed` or `missing` payable rule in the CCNL file (salary tables,
allowances, seniority, extra months and their accrual, overtime, absence and
sickness rules, employer funds): a review cannot clear a value no source
backs.

**Safe for:** product simulations with an explicit disclaimer that names the
verification scope and date; workforce-planning and offer-modelling tools.

**Not safe for:** operational flows that present figures without a disclaimer;
any context where the user cannot see the readiness tier.

### `production` 🏭

Full review: all L1 and L2 values verified, at least one `verified`
reference case from an independent source (official payslip or regulatory
document, anonymised), an owner role assigned, and a review date.

**Safe for:** operational flows that gate payment on `is_payable` and show
the readiness and review date next to the figures; a second opinion next to
a payroll provider's own calculation.

**Not certified:** production does not mean a person signed the values (the
reviews are AI reviews), nor that every total was matched against an
independent provider output. Keep your own disclaimer and verify the amounts
before paying them.

### Promotion criteria

### `exploratory` → `reviewed`

A reviewer, a person or an AI model, must:

1. Open the primary CCNL source document (URL recorded in `meta.sources`).
2. Confirm every base salary amount for each level against the table in the
   document.
3. Confirm the seniority table amounts and cadence.
4. Confirm `additional_months`, `hourly_divisor`, and any fixed allowances.
5. Append an entry to the [review log](#review-log), mark each checked value
   `verified` with the `review_id` of that entry, and set
   `verification.confidence = "verified"`.
6. Source every `assumed` or `missing` payable rule of the CCNL file: each
   must be `derived` or `verified` (see
   [Provenance](what-is-verified.md#a-label-never-outruns-its-evidence)).
7. Record the owner in `verification.owner` and the date the next review is
   due in `verification.review_due`, after the date of the last entry of the
   review log: a `reviewed` CCNL is a candidate for `production`, so it is
   monitored from the start (see the [Review plan](review-plan.md)).
8. Set `verification.readiness = "reviewed"` in the CCNL JSON.

### `reviewed` → `production`

In addition to the `reviewed` criteria:

1. All L2 values (INPS sector, apprenticeship rules, TFR) must be verified
   against primary sources.
2. At least one reference case must exist in `tests/knowledge/ccnl_engine/period/reference_case/`
   sourced from a real payslip (anonymised) or an official regulatory example,
   not a synthetic scenario: a `verified` case (see
   [Reference case verification status](what-is-verified.md#reference-case-verification-status)).
   The schema gate of `scripts/provenance/check.py` enforces it: a
   `production` CCNL without a valid reference case fails, and so does one
   without a `verified` case. No CCNL is exempt: the nine CCNLs promoted
   before the rule, whose cases were only `source_linked`, went back to
   `reviewed` on 24 October 2026, so `operational` mode no longer pays
   them, until an independent output backs each one. Turismo Federalberghi
   and Pubblici Esercizi FIPE returned to `production` the same day, each
   with a `verified` case from a real 2026 payslip (p72, p73) whose
   full-time paga base the engine matches to the cent.
   `python scripts/provenance/check.py --index` prints the cases of each CCNL
   with its readiness, status and axes.
3. Its evidence must cover every complete output of the definition of done
   for operational use (base salary, gross, employee contributions,
   employer contributions, tax, net pay, TFR, employer cost) in the
   `Totals` column of the [Validation matrix](validation-matrix.md).
   Contributions are two outputs, not one: their bases and roundings can
   diverge on the two sides. A component (fixed allowances, a taxable
   base, a tax credit) or a rate (an INPS rate, the hourly percentages)
   is listed in its own column and never covers the total it belongs to.
   The schema gate reads explicit `(CCNL, output, independence)` pairs at
   two levels: any evidence, and a `provider output`, the only evidence
   independent of the sources the bundle was read from (a hand oracle
   recomputes the same sources). It fails a `production` CCNL that misses
   an output, at either level, that
   `scripts/provenance/readiness/baseline.json` does not list for it. The
   list holds what each `production` CCNL still misses and only shrinks:
   `scripts/quality/baseline/check.py` fails a pull request that adds an
   entry unless its body justifies it with an `allow-growth:` line;
   today no `production` CCNL covers every total with a provider output.
4. An owner must be recorded in `verification.owner`, and the review in the
   [review log](#review-log).
5. An update-policy entry must exist: who monitors CCNL renewals, and within
   what target window the ruleset is updated after a renewal. Record the
   date the next review is due in `verification.review_due`, after the date
   of the last entry of the review log.
6. Set `verification.readiness = "production"` in the CCNL JSON.

### Review log

`verification.reviews` lists the reviews of a CCNL file, oldest first. An
entry is appended for each review and never rewritten, so the file keeps its
whole history. A person and an AI model record a review with the same
fields:

| Field | Content |
|---|---|
| `id` | Identifier of the entry, unique in the file |
| `date` | Day of the review |
| `reviewer` | Role of the person (`maintainer`), or identifier of the model |
| `reviewer_kind` | `human` or `ai` |
| `scope` | What the review checked: the whole file, or which rules |
| `independence` | `same_process` (the run that extracted the values), `separate_session`, `separate_model` or `human` |
| `checked` | The fields or values compared with the sources, e.g. `levels[C3].base_salary 2026-06-01` |
| `outcome` | `confirmed`, `corrected`, `flagged` (values left to re-check) or `demoted` |
| `sources` | URL and sha256 of each document the review read |
| `findings` | The differences the review found, or notes on its scope |
| `divergences` | Each difference from an independent output (a payslip, an official cost table), closed by a decision |

A divergence never stays open. Its `decision` is one of:

| Decision | Meaning | Required |
|---|---|---|
| `engine_bug` | The engine was wrong and is fixed | `evidence` names the regression test |
| `source_context_missing` | The output omits a fact the comparison needs | `limitation` names a limitation of the file that blocks the runs concerned |
| `accepted_external_variance` | The difference is explained and kept | `review_by`, the date it is looked at again |
| `external_artifact_error` | The output is incoherent for the case compared (another year, another scope) and is no evidence | `evidence` names the document read |

Each divergence also states its `subject` (both values) and `cause`. The
owner of the ruleset answers for it. A file whose divergence names a
limitation it does not declare does not load. An unexplained difference is
never evidence of correctness: until it is closed it is a finding of a
`flagged` review, not a match.

Each value the review checked is `verified` and points to the entry with
`extraction.review_id`. An AI review is cleared by the owner when the pull
request that records it is merged; the log does not repeat it. Each
[contract page](../contracts/index.md) renders its log as a review history.

The INPS rates of a sector are verified against a table of the year when one
exists. Where none exists, the owner accepted on 2026-10-10 a reconstruction
by component from a table of the year of a sibling sector and the statutes of
the components that differ: the INPS rates of the industria in genere for
2026 are built from the 2026 table of the industria edile (Assimpredil ANCE)
and the CIGO and CIGS of D.Lgs. 148/2015 arts. 13 and 23.
The INPS rates of the artigianato for 2026 are built the same way from the
same table and the exemptions of L. 388/2000 art. 120 and L. 266/2005 art.
1 c. 361, but stay `derived`: the CUAF of the artigianato and the maternità
and malattia of a non-construction craft firm have no primary source of the
year.
The INPS rates of the industria edile for 2026 are verified on the same
Assimpredil ANCE table. The terziario has no table of the year: the owner
accepted on 2026-10-13 the allegato of INPS circ. 117/2022, still in force,
as the source of its components, with the FIS and CIGS of D.Lgs. 148/2015
arts. 29 and 23 in force in 2026.

The schema gate (`scripts/provenance/check.py --schema`) rejects a
`reviewed` or `production` ruleset with an `assumed` or `missing` payable
rule in its file or without `confidence` `verified`, and a `production`
ruleset without the fields above. These errors have no baseline.

### What a review records

`verified` means checked by the review process of the project, not
checked by an independent person. Today every review of the bundle is an
AI review (`reviewer_kind` `ai`, `claude-opus-5-5`), and the owner of every
ruleset is the role `maintainer`. When the run that extracted a value also
reviews it, an interpretation error shared by both survives the review;
only an output the engine did not produce (a `verified` reference case,
see the [validation matrix](validation-matrix.md)) breaks that dependency.

So that the log says how far each review stands from the extraction, every
entry of a `reviewed` or `production` CCNL dated from 24 October 2026 must
record its `sources`, the fields or values it `checked` and its
`independence`; for a `production` CCNL the independence cannot be
`same_process`. Older entries predate the fields and do not state them:
read their `scope` and `findings` instead.

### Current status

Distribution across the
<!-- trust:ccnl-total -->136<!-- /trust:ccnl-total --> bundled CCNL rulesets,
generated from the data by `scripts/documentation/trust_count/generate.py` (CI fails when
it drifts):

<!-- trust:readiness-table -->

| Readiness | CCNL rulesets |
|---|---:|
| `exploratory` | 113 |
| `reviewed` | 17 |
| `production` | 6 |

<!-- /trust:readiness-table -->

The <!-- trust:readiness-reviewed -->17<!-- /trust:readiness-reviewed -->
`reviewed` rulesets: <!-- trust:readiness-reviewed-list -->`alimentari-federalimentare`, `chimica-farmaceutica-federchimica`, `concia-unic`, `cooperative-sociali`, `dmo-federdistribuzione`, `edilizia-ance`, `funzioni-centrali-aran`, `funzioni-locali-aran`, `lavoro-domestico-convivente`, `lavoro-domestico-convivente-orario-ridotto`, `lavoro-domestico-non-convivente`, `logistica-trasporto-confetra`, `logistica-trasporto-confetra-viaggiante`, `metalmeccanico-confapi`, `sanita-aran`, `studi-professionali-confprofessioni`, `terziario-confesercenti`<!-- /trust:readiness-reviewed-list -->.
Each [contract page](../contracts/index.md) shows its own tier.

In October 2026 fifteen rulesets `reviewed` on a file-level review were
lowered to `exploratory`: each still read `assumed` or `missing` payable rules
and none recorded a `verified` confidence. Their review log keeps the
file-level review that promoted them; a ruleset returns to `reviewed` once its weak rules are sourced and its
confidence is `verified`, as the ones listed above did.

`reviewed` records a file-level review, not a per-value one. Of the `reviewed`
rulesets, <!-- trust:reviewed-with-reviewer -->17<!-- /trust:reviewed-with-reviewer -->
hold an entry in the review log, and
<!-- trust:reviewed-confidence-verified -->17<!-- /trust:reviewed-confidence-verified -->
set `verification.confidence = "verified"` (step 5 of the criteria above).
A per-value review is recorded only by the provenance status `verified` of a
payable rule, and <!-- trust:rules-verified -->8206<!-- /trust:rules-verified -->
payable rules of the bundle have it (see
[Provenance](what-is-verified.md#provenance-status)).

### Readiness in the public API

Readiness is part of the public contract, before and after a run:

| Question | Field |
|---|---|
| Which contracts exist, and how far is each cleared? | `engine.list_contracts()`: `ContractSummary.readiness` |
| From which date does the bundle hold every rule of a CCNL? | `ContractSummary.validity` (`first_day`, `last_day`) |
| What exactly is the ruleset of one CCNL? | `engine.inspect_ruleset(ccnl_id)`: `RulesetAssurance` (identity, `source_hash`, `readiness`, `confidence`) |
| Which kinds of evidence back it, apart? | `RulesetAssurance.axes`: `AssuranceAxes` (`source_checked`, `externally_compared`, `human_signed_off`) |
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

Only CCNL rulesets carry a tier. Tax, INPS and surtax rulesets report
`readiness = None` (not tracked) and the `verification_status` of their
identity as `confidence`; their evidence is the provenance of each rule (see
[Provenance](what-is-verified.md#provenance-status)).

`RulesetAssurance.confidence_contradicts_readiness` is `True` when a
`reviewed` or `production` tier is not backed by
`verification.confidence = "verified"` (step 5 of the criteria above). The
schema gate rejects such a tier in the bundle, so the flag is `False` for
every bundled ruleset. `RulesetAssurance.is_production` requires both the
`production` tier and a confidence that agrees.

### Assurance axes

The tier summarises several kinds of evidence; `RulesetAssurance.axes`
keeps them apart, so a caller can tell what a tier does not say:

| Axis | True when |
|---|---|
| `source_checked` | `confidence` is `verified` and a review recorded the sources it read |
| `externally_compared` | at least one `verified` reference case compares the engine with an output it did not produce (`verification.verified_cases`, kept equal to the cases by the schema gate) |
| `human_signed_off` | a review records a person, independent of the extraction (`independence` `human`) |

That the implementation is tested is a property of the release, not of a
ruleset: the full suite, with 100% branch coverage, runs on the commit that
builds the bundle. Today no CCNL has `human_signed_off`: every review of the
bundle is an AI review. `axes` is `None` for the tax, INPS and surtax
rulesets, which track no tier.

## Provenance

Every payable rule in the knowledge base carries a provenance record: where
the value comes from and how far that source backs it. The record is
machine-readable, so callers can inspect which article or table produced a
figure, and the engine can refuse to present an amount as reliable when no
source backs it.

### Payable rules

A payable rule is a bundled value that the payroll run reads to compute a
posted amount.

| Rule | Where it lives | Record |
|---|---|---|
| Salary table | `agreement/*.json`: `levels[].base_salary.periods[]` | Per period, or inherited from the level |
| Fixed allowance | `agreement/*.json`: `levels[].fixed_allowances[]` | Per allowance, or inherited from the level |
| Seniority increments | `agreement/*.json`: `parameters.seniority_increments` | Per block |
| Extra-month entitlement | `agreement/*.json`: `parameters.additional_months.periods[]` | Per period |
| Extra-month accrual threshold | `agreement/*.json`: `parameters.accrual_rule` | Per rule; a CCNL without the field is listed as `missing` (the engine default applies) |
| First-tier overtime bands | `agreement/*.json`: `work_rules.time_supplements.overtime_bands[]` with code `OT_*`, kind `percentage`, no hour threshold and no context condition | Per band |
| Absence rule (daily quota of partial months and sick days) | `agreement/*.json`: `work_rules.absence_rules` | Per rule |
| Sickness rule | `agreement/*.json`: `work_rules.sickness_rules` | Per rule |
| INPS sick-pay indemnity bands | `sickness/indemnity/rates.json`: `bands`, `regimes[<id>]` | Sibling `bands_provenance`; one `provenance` per regime |
| IRPEF brackets | `sector/<year>/<sector>.json`: `irpef_brackets` | Sibling `irpef_brackets_provenance` |
| Art. 13 work deduction, its minimum | `sector/<year>/<sector>.json`: `work_deduction`, `work_deduction.minimum` | Per block |
| Trattamento integrativo, ulteriore detrazione | `sector/<year>/<sector>.json` | Per block |
| Somma esente | `tax_credit/somma_esente/<year>.json`: `somma_esente` | Per block |
| TFR divisor, additional IVS deduction | `sector/<year>/<sector>.json`: `tfr`, `tfr.additional_ivs` | Per block |
| Fixed-term addizionale NASpI | `sector/<year>/<sector>.json`: `fixed_term_additional_rate`, `fixed_term_renewal_increment`, `fixed_term_exempt_categories` | One sibling `fixed_term_additional_rate_provenance` for the three |
| INPS rates, 1% additional IVS | `contribution/<year>/<sector>.json`: `inps`, `inps.employee_additional`, `apprentice`, `domestic_contributions` | Per block |
| Regional and municipal surtax | `surtax/regional/<year>.json`, `comunale-<year>.json` | Per table (file-level `provenance`); an entry may override it |
| Art. 12 family deductions | `family/<year>.json`: `spouse`, `children`, `other_dependents` | Per block |
| Fringe-benefit thresholds, PdR limits | `variable_pay/2026.json`: `fringe_benefit`, `pdr` | Per block |
| Substitute-tax regimes | `variable_pay/2026.json`: `rinnovo`, `notte_festivi_turni` | Their `source` location with `source_status` |

CCNL rules carry one record per rule, because each salary tranche and
allowance is read from its own row of a table. Fiscal values are statutory
parameters stated once per block (the brackets of one comma, the constants
of one article), so their record is per block: a record per bracket would
repeat the same citation, and a record per file would mix blocks with
different backing (for example the public administration fixed-term
exemption, cited from commentary, sits next to the IRPEF brackets of the
law). The surtax
tables come from one MEF publication each, so they carry one record per
table instead of one per municipality.

A sub-block of a fiscal block that carries its own record (the Art. 13
minimum, the TFR additional IVS, the 1% employee IVS) is a payable rule of
its own, with the capabilities of its block: the inventory walks every
nested record of a block, not a fixed list of keys. The per-row records of
the surtax tables are the exception: the inventory keeps one rule per
table, while a run reports the record of the row it read.

Bundled values the run does not read are not payable: the other CCNL work
rules (overtime bands beyond an hour threshold, conditional or paid per hour
or per shift, leave), apprenticeship tracks, the Art. 15 deductions and the
`sterilizzazione_detrazioni` block. That block holds the 440 EUR reduction of
art. 16-ter c. 5-bis TUIR (L. 199/2025 art. 1 c. 4), which lowers only the
19% oneri, party donations and catastrophe premiums: the payroll computes
none of them, so the reduction never touches the Art. 12 and Art. 13
deductions or the ulteriore detrazione.

### The provenance record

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

| Field | Description |
|---|---|
| `status` | `verified`, `derived`, `assumed` or `missing` (see below) |
| `location.source_document` | The document: `document_id`, `title`, `kind`, `url`, `published_on`. The `document_id` with `published_on` identifies the version |
| `location.section` / `page` / `quote` | Article, comma or table; page; verbatim excerpt |
| `extraction` | Method, validity (`effective_from` / `effective_until`) and reviewer (`verified_by` / `verified_at`). Optional: when absent, the validity is the one of the period or ruleset that holds the rule |
| `transformation` | How the source text became the stored value, when not verbatim |
| `note` | Free-form context, such as a known simplification |

Document kinds: `gazzetta`, `cnel`, `inps_circolare`, `legge`, `dpr`, `dl`,
`dlgs` and `amministrazione` (MEF, Agenzia delle Entrate) are official;
`associazione`, `tabella_retributiva`, `rivista` and `altro` are secondary.
Authority is a separate axis from the status: a `derived` value may come
from a secondary document.

### Provenance status

| Status | Meaning | Record requirements |
|---|---|---|
| `verified` | A named reviewer, a person or an AI model, checked the value against the cited location on a recorded date | A citation (below), `extraction.verified_by` and `extraction.verified_at`; in a CCNL file, `extraction.review_id` |
| `derived` | Taken or computed from a cited document location, without a recorded check | A citation (below) |
| `assumed` | Adopted without a located citation: an unchecked AI extraction, a reconstruction or estimate, or a value whose clause was never located | `location` optional |
| `missing` | No source backs the value | no `location` |

The model rejects a record whose status disagrees with what it records.

### A label never outruns its evidence

A `derived` or `verified` record claims a located source, so the loaders
and the schema gate reject it when:

- it has no **citation**: an http(s) `location.source_document.url` and a
  `location.section` or `location.page` (the article and comma, or the
  page of the table). A title without a URL, or a URL without a clause, is
  not a citation;
- the ruleset of its file declares `source_type: "estimated"`: the file
  says its values are approximated without a primary source, so no rule in
  it can be read from one;
- its `note` or `transformation` records an estimate.

`extraction.verification_status: "unverified"` is not a reason: it is what
`derived` means, a value read from a cited location without a recorded
check. A record that fails is `assumed`, keeping its location, quote and
transformation, and its note says why.
`scripts/provenance/demote.py` applies the rule to the whole bundle
(every provenance record of every data file, payable or not, and the
`source_status` of the substitute-tax regimes) and rehashes the files it
changes; it only lowers labels. A record raised back to `derived` after
its source is located must drop that note, which the gate reads as an
estimate.
Nothing becomes `verified` without a named reviewer and a date. The
reviewer is a person, named by role (`maintainer`), or an AI model, named by
its identifier (e.g. `claude-opus-5-5`) in `verified_by`. In a CCNL file the
record also names the entry of the
[review log](what-is-verified.md#review-log) that records the review
(`extraction.review_id`). The legacy `extraction.verification_status:
"verified"` alone, or an entry of the review log, does not say which value
was checked by whom, so such records are `derived`.

A statutory block that is the same for every sector lives in a year file
of its own, with an `official_primary` ruleset, rather than in the
`estimated` sector files: the somma esente of L. 207/2024 art. 1 cc. 4-5
(`tax_credit/somma_esente/<year>.json`, ruleset `tax/<year>/somma-esente`)
is `derived`, its record quoting the Gazzetta Ufficiale text of the two
commi and saying in `transformation` how the bands store them. The loader
merges it into the rules of every sector, and a sector file that carries
its own copy does not load. The IRPEF brackets, the Art. 13 deduction and
the other credits stay in the sector files, `assumed`, until their text
is quoted the same way.

`scripts/provenance/assign.py` assigns the status of existing
records from what they record and fills the fiscal blocks from the citations
in each file's notes and ruleset source (or, where the data records none,
the rule model docstrings; the record then says so in `transformation`).
The script is idempotent and rehashes the files it changes.

### Current counts

Generated from the bundle by `scripts/documentation/trust_count/generate.py`; CI fails
when they drift.

<!-- trust:provenance-table -->

| Status | CCNL rules | Fiscal blocks | Total |
|---|---:|---:|---:|
| `verified` | 7 819 | 387 | 8 206 |
| `derived` | 2 810 | 50 | 2 860 |
| `assumed` | 0 | 146 | 146 |
| `missing` | 0 | 0 | 0 |

<!-- /trust:provenance-table -->

Of the <!-- trust:rules-missing -->0<!-- /trust:rules-missing --> `missing`
rules, <!-- trust:accrual-missing -->0<!-- /trust:accrual-missing --> are
extra-month accrual thresholds of CCNLs whose signed clause is not in the
bundle. `assumed` covers every rule of a ruleset that declares
`source_type: "estimated"` (the 2026 sector tax and INPS files and a few
CCNLs), the
AI-extracted CCNL values (including
<!-- trust:accrual-assumed -->0<!-- /trust:accrual-assumed --> accrual
thresholds read from signed texts, each with its article and quote),
extra-month counts with no located clause, the
edilizia INPS proxy, the PA apprentice placeholder, the PA
fixed-term exemption and the regional surtax table.
`python scripts/provenance/check.py --rules` prints the same counts.

### Enforcement

- **Load time.** A schema-0.6 CCNL without a record on a level, salary
  period, allowance, seniority block or additional-months period does not
  load. No CCNL, tax, INPS or surtax file loads with a label that outruns
  its evidence (see [above](#a-label-never-outruns-its-evidence)): the
  loader raises `DataIntegrityError`.
- **CI, schema gate.** `scripts/provenance/check.py --schema` fails when
  any payable rule of the bundle has no record or an unknown status, and
  lists every `missing` record. It also fails when a record lacks the
  evidence its status or readiness claims (see below), when a label
  outruns its evidence, when a `reviewed` or `production` CCNL has an
  `assumed` or `missing` payable rule in its own file or a `confidence`
  other than `verified`, or when a CCNL ruleset id is not `ccnl/<ccnl_id>`.
  These errors have no baseline: the gate rejects every one.
  `tests/knowledge/ccnl_engine/bundle/validators/test_data_quality.py` runs the same inventory.
- **CI, evidence gate.** `scripts/provenance/check.py --evidence`
  compares the bundle with the shrink-only baseline
  `scripts/provenance/baseline.json`, which lists every `assumed` or
  `missing` payable rule and every open model limitation. It judges each
  rule, never the weakest status of a capability, and fails on a rule or a
  limitation the baseline does not list, on a rule
  weaker than its baseline status, and on a baseline entry that no longer
  holds. The counts per capability and per CCNL therefore never grow; the
  gate prints them, and the [capability matrix](../contracts/capability-matrix.md)
  shows them for each capability and each CCNL.
- **Run time.** A capability that executed and read a `missing` rule adds a
  `rule_source_missing` issue naming the rule, and the result is
  `incomplete`. `result.capability_report.rule_sources` holds, for each
  executed capability, the weakest status among the rules it read; an
  `assumed` or `missing` one is a `rule_source_weak` blocker and the result
  is not payable. See [Assurance](reading-a-result.md).

### Evidence for promotion

Promoting a rule to `verified`, or a CCNL to readiness `production`, is a
human task: no script raises a status. The schema gate requires:

| Claim | Fields |
|---|---|
| Rule `verified` | A citation, `extraction.verified_by`, `extraction.verified_at`, an exact location (`location.page` or `location.section`), and `location.source_document.sha256`, the sha256 of the document file the value was read from; in a CCNL file, an `extraction.review_id` that names an entry of `verification.reviews` |
| CCNL readiness `reviewed` | `confidence` `verified`, an entry in `verification.reviews`, no `assumed` or `missing` payable rule in the CCNL file, `verification.owner` and `verification.review_due` after the last review |
| CCNL readiness `production` | The `reviewed` evidence |

### Updating the evidence baseline

After sourcing a rule or resolving a limitation, shrink the baseline and commit it with the data change:

```bash
python scripts/provenance/check.py --update-baseline
```

The command refuses to add an entry. A new `assumed` or `missing` rule (for
example a new CCNL without `parameters.accrual_rule`, which is listed as
`missing`) is accepted only with an explicit flag, and the pull request
must justify the baseline diff:

```bash
python scripts/provenance/check.py --update-baseline --allow-growth
```

### Reading provenance

```python
from ccnl_engine.catalog.loaders import load_ccnl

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

A `PeriodResult` links back to its sources through `result.bundle_version`,
the rulesets in `result.rulesets`, the `rule` and `rule_version` of each
decision in `result.decisions`, and the per-capability statuses in
`result.capability_report.rule_sources`. The full
JSON of each contract, provenance included, is shown on its page under
[Contracts](../contracts/index.md).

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
closes it (see [Readiness](what-is-verified.md#review-log)).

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
| Ordinary month, full time | Hand oracles on every production CCNL; real payslips pin the base salary | In scope |
| Extra month (tredicesima, quattordicesima) | Hand oracles on every production CCNL | In scope |
| Annual conguaglio | Hand oracles; one real conguaglio checks two rule functions | In scope, compared on the totals of December |
| Termination | Hand oracles; TFR of an employment started before 2001 blocks | In scope from 2001 hires |
| Part time | Hand oracles on metalmeccanico-federmeccanica only; two real part-time payslips are not replayable | Out of scope until a public output covers a production CCNL other than metalmeccanico |
| Apprenticeship | Hand oracles on metalmeccanico-federmeccanica only; the TFR guarantee fund compensation is an open limitation with a monetary impact | Out of scope |
| Fixed term | Hand oracles on metalmeccanico-federmeccanica only | Out of scope |
| Hire or termination mid-month | Hand oracles on metalmeccanico-federmeccanica only | Out of scope |
| Sickness | Hand oracles on metalmeccanico-federmeccanica only; open limitations on every production CCNL | Out of scope (see below) |
| Maternity | Unit-level pilots only, no scenario and no replayed payslip | Out of scope |
| Several regions or comuni | Every validation packet uses one region and one comune | Out of scope |

### Sickness limitations

One limitation of `knowledge/limitation/engine.json` keeps sickness out of
scope on the production CCNLs:

- `sickness_cumulation_window`: covers five of the six production CCNLs
  and closes with the comporto window of each CCNL sourced in its file.

The INPS share is computed on the INPS daily base the episode states
(`SicknessEpisode.inps_base`, see
[Work rules](../engine/work-rules.md#inps-daily-base)); a sick month is
compared only when the packet states it.

Until it closes, a sick month is compared, if at all, only on the gross
and the employer-paid integration, never on contributions or net.

## Reference case verification status

This is a hard rule:

> Every new feature must ship with a `provenance` entry on the relevant JSON
> rule and tests whose expected values come from a source independent of the
> engine: a signed table, an official worked example or a hand calculation
> formulated differently.

Expected values copied from engine output detect regressions only, never a
systematic error, so they are not accepted as proof of correctness.
Reference cases live in `tests/knowledge/ccnl_engine/period/reference_case/` and
`tests/integration/ccnl_engine/api/test_reference_cases.py` runs each one through
`PayrollEngine`. They are reference table cases, not full payslips: a case
asserts only the values its source states (base salary, fixed allowances and
period gross from the cited table), to the cent, and never net pay,
contributions, taxes or employer cost. Of the
<!-- trust:reference-cases -->37<!-- /trust:reference-cases --> cases,
<!-- trust:reference-cases-verified -->6<!-- /trust:reference-cases-verified -->
are `verified` and
<!-- trust:reference-cases-source-linked -->31<!-- /trust:reference-cases-source-linked -->
are `source_linked`. Full-payslip oracles, computed by hand from primary
sources for the whole payslip, are separate fixtures; see
[Correctness](what-is-verified.md).


Reference cases declare how far their expected values can be trusted with a
top-level `verification` field:

| Value | Meaning | `source` |
|---|---|---|
| `verified` | Expected values checked against an independent source (a real payslip or an official worked example) | Required, with `kind`, an immutable reference, `verified_by`, `verified_at` and `independence` |
| `source_linked` | The case cites the primary source it models; expected values are not checked against a payslip | Required |

Every case lists in `axes` the complete outputs it validates
(`base_salary`, `gross`, `employee_contributions`, `employer_contributions`,
`tax`, `net`, `tfr`, `employer_cost`) and in `elements` the components of a
total (`fixed_allowances`, `contribution_base`, `taxable_income`,
`gross_irpef`, `tax_deductions`, `tax_credits`, `tax_surcharges`) or the
rates (`hourly_percentages`, `employee_inps_rate`, `employer_inps_rate`) it
pins. Each expected value belongs to a declared axis or element, and each
declared one is backed by an expected value: fixed allowances alone never
claim the `gross` axis, an INPS rate never the contributions. A `verified` case names in `source` the
`kind` of output (`observed_payslip` or `official_worked_example`), an
immutable reference to it (the `sha256` of the document or the `path` of a
file versioned in the repository), who checked it and when (`verified_by`,
`verified_at`), how its expected values were produced without the engine
(`independence`), and the `tolerance` its amounts are compared with. A case
read from the signed table the bundle models is `source_linked`, never
`verified`: it checks the transcription, not the engine.

`tests/knowledge/ccnl_engine/bundle/validators/test_data_quality.py` rejects a missing or unknown
value, a case without a `source` object, and a case whose inputs or expected
values differ from what the runner executes. In CI,
`scripts/provenance/check.py` validates every case, prints the count per
status, and rejects a modified case that drops its `source`; the same script
fails when a payable rule of the bundle has no provenance record. Expected values
are never regenerated from the engine by a script: changing one is a reviewed
edit to the JSON file.


## Quality gates

Every change to the codebase, including JSON data files, must pass these
gates; the `CI` workflow runs all of them on every pull request:

| Gate | Command | Standard |
|---|---|---|
| Tests | `uv run pytest` | 100% branch coverage of `src/ccnl_engine` |
| Lint | `uv run ruff check src/ tests/ scripts/` | Zero errors |
| Format | `uv run ruff format --check src/ tests/ scripts/` | No changes |
| Types | `uv run mypy src/ tests/` and `uv run mypy scripts/ --explicit-package-bases` | Zero errors, strict mode |
| Provenance schema | `python scripts/provenance/check.py --schema` | Every payable rule has a record with the evidence its status claims |
| Provenance evidence | `python scripts/provenance/check.py --evidence` | No new `assumed` or `missing` rule, open limitation or readiness claim; the baseline only shrinks |
| Reference cases | `python scripts/provenance/check.py tests/knowledge/ccnl_engine/period/reference_case/*.json` | Every reference case has a verification status and a source |
| Contract pages | `uv run python scripts/documentation/contract_page/generate.py --check` | Every page matches its CCNL data |
| Trust counts | `uv run python scripts/documentation/trust_count/generate.py --check` | Every count in `docs/trust/` matches the bundle |

Other workflows check the capability matrix, the contracts index, the
contract examples and the cognitive complexity of `src/`.

JSON changes in `knowledge/` (listed in `knowledge/manifest.json`) are treated as code-level changes: they
alter engine behaviour and carry the same gates as Python source.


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
