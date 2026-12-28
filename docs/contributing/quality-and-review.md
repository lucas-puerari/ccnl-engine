# Quality and review

Maintain verification evidence before promoting a ruleset.

## Software correctness evidence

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
  15 October 2026.  The mutants are shared among parallel jobs, a module
  whole in one of them, and scored together: the count and the minimum are
  those of a single run.  Every campaign records its commit, date, minimum and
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
- Validation matrix: [Validation matrix](../trust/validation-matrix.md), generated
  in CI from the reference cases, the observed payslip replay, the sector
  oracles and the review log, crosses for each CCNL the source,
  independence, cycle, relationship, variables, thresholds, outputs,
  outcome and freshness of its evidence. Outputs are split into complete
  totals, components of a total and rates: only a compared total counts
  for readiness, so fixed allowances never stand for the gross and an
  INPS rate never for the amount of the contributions.
- Reference table cases: cases in `tests/knowledge/ccnl_engine/period/reference_case/`
  run one regular period through `PayrollEngine` and assert, to the cent,
  the base salary, fixed allowances and period gross stated by the cited
  table. They do not check net pay, contributions, taxes or employer cost.
  See [current case counts](../trust/what-is-verified.md#what-is-not-verified).
- Release parity: `.github/workflows/quality-gates.yml` holds every gate
  of `main` (lint, types, complexity, the generated-document drift checks,
  the full suite with 100% coverage, the API and knowledge tests on Python
  3.13 and 3.14, docs build, security scan, provenance gates, public
  snippets, and the build of the wheel and sdist smoke-tested on Python
  3.12, 3.13 and 3.14). Pull requests and the release call the same
  workflow; the suite runs in groups of files on parallel machines
  (`scripts/quality/test_shard/groups.py`) and the coverage of the groups is
  combined before the 100% check; the release publishes the distribution it built and tested,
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

## Promotion criteria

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
   [Provenance](../trust/provenance.md#a-label-never-outruns-its-evidence)).
7. Record the owner in `verification.owner` and the date the next review is
   due in `verification.review_due`, after the date of the last entry of the
   review log: a `reviewed` CCNL is a candidate for `production`, so it is
   monitored from the start (see the [Review plan](../trust/review-plan.md)).
8. Set `verification.readiness = "reviewed"` in the CCNL JSON.

### `reviewed` → `production`

In addition to the `reviewed` criteria:

0. The CCNL must be complete in the [completeness report](../trust/completeness.md):
   its census read from the text, every requirement row closed, no weak
   payable rule and no open limitation, declared residuals aside.
   `scripts/completeness/report.py --check` fails a `production` CCNL that
   is not. The nine CCNLs promoted before this rule went back to
   `reviewed` on 17 December 2026, when no CCNL was complete yet: the
   promotion had checked the tables, the reference case and the totals of
   an ordinary month, not every clause of the text.

1. All L2 values (INPS sector, apprenticeship rules, TFR) must be verified
   against primary sources.
2. At least one reference case must exist in `tests/knowledge/ccnl_engine/period/reference_case/`
   sourced from a real payslip (anonymised) or an official regulatory example,
   not a synthetic scenario (for a CCNL with neither, a
   [payslip generated by another program](#a-payslip-generated-by-another-program),
   weaker evidence): a `verified` case (see
   [Reference case verification status](quality-and-review.md#reference-case-verification-status)).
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
   `Totals` column of the [Validation matrix](../trust/validation-matrix.md).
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
   entry unless its body justifies it with an `allow-growth:` line. The
   only reason for an entry is a CCNL whose pay table no independent
   program holds, with no payslip and no official example: see
   [A pay entered by us](#a-pay-entered-by-us).
4. An owner must be recorded in `verification.owner`, and the review in the
   [review log](#review-log).
5. An update-policy entry must exist: who monitors CCNL renewals, and within
   what target window the ruleset is updated after a renewal. Record the
   date the next review is due in `verification.review_due`, after the date
   of the last entry of the review log.
6. Set `verification.readiness = "production"` in the CCNL JSON.

## Review log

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
| `rechecks` | Ids of earlier entries whose checked values this one compared with the sources again (optional) |
| `outcome` | `confirmed`, `corrected`, `flagged` (values left to re-check) or `demoted` |
| `sources` | URL and sha256 of each document the review read |
| `findings` | The differences the review found, or notes on its scope |
| `divergences` | Each difference from an independent output (a payslip, an official cost table), closed by a decision |

`checked` is written from the questions and the answers of the reading, never
from the lists of earlier entries. One exception to the append-only rule: on 26
December 2026 the `checked` and `rechecks` lists that had been copied from
earlier entries were cut to what was read, and names the file no longer has
were replaced with the present ones. Each entry says so in a dated finding.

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

## What a review records

`verified` means checked by the review process of the project, not
checked by an independent person. Today every review of the bundle is an
AI review (`reviewer_kind` `ai`, `claude-opus-5-5`), and the owner of every
ruleset is the role `maintainer`. When the run that extracted a value also
reviews it, an interpretation error shared by both survives the review;
only an output the engine did not produce (a `verified` reference case,
see the [validation matrix](../trust/validation-matrix.md)) breaks that dependency.

So that the log says how far each review stands from the extraction, every
entry of a `reviewed` or `production` CCNL dated from 24 October 2026 must
record its `sources`, the fields or values it `checked` and its
`independence`; for a `production` CCNL the independence cannot be
`same_process`, unless a later entry rechecked it: a `separate_model` or
`human` review, dated on or after it, that names it in `rechecks` and
lists in its `checked` every value the earlier entry checked. The log
keeps both entries. Older entries predate the fields and do not state them:
read their `scope` and `findings` instead.

## Enforcement

- **Load time.** A schema-0.6 CCNL without a record on a level, salary
  period, allowance, seniority block or additional-months period does not
  load. No CCNL, tax, INPS or surtax file loads with a label that outruns
  its evidence (see [provenance](../trust/provenance.md#a-label-never-outruns-its-evidence)): the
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
  is not payable. See [Assurance](../trust/reading-a-result.md).

## Evidence for promotion

Promoting a rule to `verified`, or a CCNL to readiness `production`, is a
human task: no script raises a status. The schema gate requires:

| Claim | Fields |
|---|---|
| Rule `verified` | A citation, `extraction.verified_by`, `extraction.verified_at`, an exact location (`location.page` or `location.section`), and `location.source_document.sha256`, the sha256 of the document file the value was read from; in a CCNL file, an `extraction.review_id` that names an entry of `verification.reviews` |
| CCNL readiness `reviewed` | `confidence` `verified`, an entry in `verification.reviews`, no `assumed` or `missing` payable rule in the CCNL file, `verification.owner` and `verification.review_due` after the last review |
| CCNL readiness `production` | The `reviewed` evidence |

## Updating the evidence baseline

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
`PayrollEngine`. But for those on a
[generated payslip](#a-payslip-generated-by-another-program), they are reference table cases, not full payslips: a case
asserts only the values its source states (base salary, fixed allowances and
period gross from the cited table), to the cent, and never net pay,
contributions, taxes or employer cost. Full-payslip oracles, computed by hand from primary
sources for the whole payslip, are separate fixtures; see
[Software correctness evidence](#software-correctness-evidence).


Reference cases declare how far their expected values can be trusted with a
top-level `verification` field:

| Value | Meaning | `source` |
|---|---|---|
| `verified` | Expected values checked against an independent source (a real payslip, an official worked example or, for a CCNL with neither, a [generated payslip](#a-payslip-generated-by-another-program)) | Required, with `kind`, an immutable reference, `verified_by`, `verified_at` and `independence` |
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
`kind` of output (`observed_payslip`, `official_worked_example` or
`provider_output`), an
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

#### A payslip generated by another program

A CCNL with no real payslip and no official example may be compared with a
payslip that another payroll program computed on fictitious data: a
`verified` case whose `source.kind` is `provider_output`. It is weaker
evidence than a real payslip: nobody was paid with it, the program may share
our reading of a rule, and what we typed into it proves nothing. So it is
counted apart (`verification.generated_cases`, the axis `program_compared`)
and never called an observed payslip.

The comparison is recorded once, in a
[validation packet](../trust/validation-packet.md) that `source.path` names:
program and version, with the ISO date of its tables, in `versions.provider`,
the `sha256` of the payslip, the inputs, the amounts of the engine and the
result of each total. A total that follows from values we typed (pay table,
rates) is `pending` there, with the reason, and covers nothing. The case adds
the amounts of the payslip (`expected`) and the causes of each difference.
`scripts/provenance/reference_case/generated.py` requires:

- gross, employee contributions, tax, net and TFR, with a `tolerance` of at
  most 0.05; tax, net and TFR worked out by the program, so never `pending`;
- for each total the packet explains, `differences`: a list of causes by
  total, each with `amount` (engine less payslip), `document`, `page` and
  `quote`, which add up to the whole difference. The engine must keep giving
  the amount of the packet, to the cent.

A CCNL with a real payslip or an official example keeps that one: the gate
refuses a generated payslip beside it.

#### A pay entered by us

By a decision of the maintainer of 27 December 2026, a CCNL that no payslip,
official example or program table covers (ANASTE first) may be `production` when:

- a `separate_model` review has read the whole pay table on the signed text;
- the program computed contributions, tax, net and TFR on the pay entered by us,
  every difference explained to the cent, and a `source_linked` case holds the pay;
- base salary, gross and employer cost stay `pending` in the packet and listed in
  `scripts/provenance/readiness/baseline.json`, and a note of the file says that no
  independent source confirms the pay.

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
