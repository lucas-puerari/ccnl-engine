# Reading a result

Start with the [trust overview](index.md) for links to the evidence pages.

A payroll result answers one question for an integration: can this amount be
paid as it is? The answer is `result.is_payable`, and `result.blockers` says
why not. Both come from `result.assurance`, a `ResultAssurance` derived from
the run; neither is set by the caller.

The answer is fail-closed. A run is payable only when every capability it
requires is computed on facts the caller supplied, or ruled out by a
decision of the run. A default never decides a capability: a fact left to
its default is not the fact it stands for.

| Field | Answers |
|---|---|
| `result.is_payable` | Can the amounts of this result be paid as computed? |
| `result.blockers` | What stops them, one `ResultBlocker` per reason |
| `result.assurance` | The axes the answer is derived from: calculation, coverage, evidence, rulesets, mode, limitations |
| `result.rulesets` | Which rulesets (CCNL, tax, INPS, variable pay, surtax) the run read, each a `RulesetAssurance` with identity, hash, kind and readiness |

`CompetenceYearResult` exposes the same four fields for the whole year: each axis is the
worst of its runs, rulesets, blockers and limitations are listed once each, and the year is
payable only when every run is.

## Result signals

Every result carries its own assurance:

```
PeriodResult
 ├── is_payable           whether the amounts can be paid as computed
 ├── blockers             every reason they cannot, machine-readable
 ├── assurance            calculation, coverage, evidence, rulesets, payability
 ├── rulesets             rulesets the executed rules came from
 ├── issues               conditions that lowered the calculation axis
 ├── decisions            what each capability decided, from which inputs
 ├── capability_report    applicable capabilities the run did not cover
 └── bundle_version       knowledge-base version of the calculation
```

`CompetenceYearResult` exposes the same assurance for the whole year (each axis the
worst of its runs, rulesets and blockers listed once, payable only when every
run is), the issues of its runs (each once) and their decisions in payment
order.

### 1. Payability

`result.is_payable` answers "can these amounts be relied upon as they are?".
A result is payable only when nothing blocks it; each `ResultBlocker` has a
stable `code`, the `feature` it concerns, a machine-readable `detail`, a
`remediation` and the `totals` it leaves unreliable. Each total has its own
answer: `result.is_net_pay_payable` for the net pay of the worker and
`result.is_employer_cost_complete` for `period_employer_cost`. An amount the
CCNL owes for every worker and the engine does not compute (the mètaSalute
health fund of the Metalmeccanico CCNL) leaves the employer cost short: the
net pay can be paid, the cost cannot be reported as complete. So does an INAIL
rate the employer does not state (`EmployerProfile.inail_rate`), unless it
states `InailCoverage.NOT_APPLICABLE` or the sector sets the rate.

```python
if not result.is_payable:
    for blocker in result.blockers:
        print(blocker.code.value, blocker.feature, blocker.detail)
```

Known simplifications of the model are part of the answer:
`result.assurance.limitations` lists the model limitations that apply to the
run, and an open one that can move an amount is an `open_limitation` blocker
(see [Model limitations](reading-a-result.md#model-limitations)).

An unknown normative fact never yields a payable result: the rule it drives
is not applied and an issue says why. See [Assurance](reading-a-result.md) for the
payability rules, the axes and what the bundle gives today.

### 2. Decisions

`result.decisions` records every decision a capability took: its
`reason_code`, the normalized `inputs` it read, the rule and rule version
applied, the normative source and the amount. A capability that ran and found
nothing due still records a decision with amount 0.
Every posted amount rests on at least one decision: the base stages (pay
chain, INPS, TFR, IRPEF) record one each, and a rate or amount the caller
supplies in place of a rule is recorded with origin `caller_supplied`. See
[Decisions](reading-a-result.md).

### 3. Capability report

`result.capability_report` compares what the run executed with the capability
registry of the tax year, the single source of coverage (see the
[capability matrix](../contracts/capability-matrix.md)). `scope` says, for
every capability, whether it is `applicable` to the run, `not_applicable` or
`outside_input` (the request has no field for the fact that would make it
apply). Only an applicable capability can leave a gap: `unsupported` (the
engine does not compute it), `unresolved`, `partial_result` or
`partial_implementation`. Each gap blocks payability. Its `status` is the
coverage axis of the assurance, and `rule_sources` gives the weakest
provenance status of the rules each executed capability read; see
[Assurance](reading-a-result.md).


## Fail-closed payability

What a run must cover comes from the capability registry of the fiscal year
(`knowledge/capability/registry/<year>.json`) and from the run itself:

- every capability that applies to the run (its predicate holds: a core
  stage, an event the request declares, the run that closes the employment)
  must be computed in full; otherwise it is a coverage gap;
- every capability whose registry entry declares `applicability_facts` is
  required in every run. It must be ruled out by a decision of the run, or
  decided on the supplied facts. When no decision rules it out and one of
  those facts is left to its default, each such fact is an
  `UnresolvedRequirement` in `result.capability_report.unresolved` and a
  `requirement_unresolved` blocker. A decision the capability took on other
  facts does not resolve it: posting an installment of last year's surtax
  does not decide this year's.

The required capabilities and their applicability facts today:

| Capability | Applicability fact | Ruled out by |
|---|---|---|
| `addizionale_regionale` | `facts.regione` | a supplied region, or an employer that is not a withholding agent |
| `addizionale_comunale` | `facts.comune_belfiore` | a supplied municipality, or an employer that is not a withholding agent |
| `family_deductions` | `facts.family_composition` | a supplied composition (`FamilyComposition()` states that there is no dependant), or an employer that is not a withholding agent |

A household employer is not a withholding agent (art. 23 c. 1 DPR
600/1973): its run decides that no surtax and no deduction is due, so it
needs neither fact. A resident owes both surtaxes when net IRPEF is due
(D.Lgs. 446/1997 art. 50 c. 2, D.Lgs. 360/1998 art. 1 c. 4), so an unknown
residence cannot stand for "no surtax". The run also records a
`residence_unknown` decision on each surtax whose code is missing
(incomplete, amount `None`, `inputs["fact"]` naming the fact), so its
calculation is `incomplete` too; see
[Surtax decisions](../engine/surtax.md#surtax-decisions).

The registry rejects an applicability fact that is not one of the facts the
capability reads, one on a capability that is not `decided`, and one the
request has no reader for.

## Payability rules

A result is payable only when it has no blocker. Each of the following adds
one, once per cause: a capability with a missing fact or an unresolved
requirement reports only those, and one with an issue or a non-final decision
does not report its gap as well.

| `BlockerCode` | `feature` | `detail` | Raised when |
|---|---|---|---|
| `calculation_issue` | capability (`None` for the whole run) | issue code | The run raised an issue whose cause is a condition (`IssueCause.CONDITION`: an assumption, a caller figure that differs from the rule, an unrecovered shortfall) |
| `missing_rule` | capability (`None` for the whole run) | issue code | The run raised an issue whose cause is a rule or data the bundle or the engine lacks (`IssueCause.RULE`): supplying facts does not resolve it |
| `calculation_issue` | capability | decision reason | A decision is not `final`; a decision of a capability an issue names a missing fact of is `provisional`, its reason kept, until the fact is supplied (`missing_fact` stays the one blocker of that capability) |
| `missing_fact` | capability (`None` for the whole run, e.g. `opening_state`) | fact name, a key of `ccnl_engine.results.PUBLIC_FACTS` | An issue names a fact the calculation needs and the request did not supply; the remediation names the public field (`Employment.seniority`) |
| `requirement_unresolved` | capability | fact path | No decision ruled out a required capability and its applicability fact (e.g. `facts.regione`) was left to its default |
| `capability_not_computed` | capability | gap kind | A capability that applies to the run is unsupported, unresolved or partial |
| `rule_source_weak` | capability | `assumed` or `missing` | An executed capability read a rule weaker than the evidence its registry entry accepts (`derived` for every capability today), or no rule of the run carries a record |
| `caller_supplied_rule` | capability | field names | The caller supplied a rate or multiplier in place of a bundled rule |
| `open_limitation` | capability | limitation id | An open [model limitation](#model-limitations) with monetary impact `yes` or `unknown` applies to the run |
| `run_not_computed` | rule name (`base_salary`) | run id | Competence or tax year only: a run was left out because the bundle holds no base salary of its level on its competence date; see `ContractSummary.validity` |
| `ruleset_conflict` | `None` | `id@version` | Competence or tax year only: two runs read the same ruleset version with a different hash, kind, readiness, confidence or review date (a custom repository whose data changed between runs); both contents stay in `rulesets` |
| `ruleset_not_production` | `None` | ruleset id | `operational` mode only: a ruleset that tracks readiness (today, the CCNL) is not `production` with a `verified` confidence, or its `verification.review_due` is before the payment date of the run (see [Readiness](reading-a-result.md#review-date-at-run-time)); `no_ruleset_tracks_readiness` when the CCNL has no ruleset identity |

A `derived` rule (taken from a cited document location, with no recorded
human check) lowers the evidence axis but does not block on its own. Only
<!-- trust:rules-verified -->9937<!-- /trust:rules-verified --> payable rules of
the bundle are `verified`, so requiring `verified` would block almost every
result; the evidence axis keeps the difference visible instead.

Each blocker also carries a `remediation` sentence for a human reader. Branch
on `code`, `feature` and `detail`, not on the sentence.

### What the bundle gives

A result is payable when every fact it reads is stated and every rule it
executes is at least `derived`. Two CCNLs reach it in CI: Metalmeccanico
Federmeccanica, a `reviewed` ruleset the tests read as `production`, in
`operational` mode, and Concia
UNIC, a `reviewed` one, in `simulation`
(`tests/integration/ccnl_engine/api/test_engine_modes.py`, whose employer
owes no INAIL premium). The ordinary month of the Federmeccanica validation
packet is payable in `operational` with an INAIL rate stated, and its
employer cost is blocked without one
(`tests/integration/ccnl_engine/contribution/test_inail_employer_cost.py`).

Stating only the common facts is not enough. For the first level of each
CCNL, a regular run of June 2026 with no event, for a new hire whose
residence and empty family are stated, is not payable:

- a fact the engine does not assume is still missing: the opening state of
  the year, the other employers and the income of the current year, the TFR
  destination of a company under the Tesoreria rule, and the INAIL rate of
  the employer's position (on the employer cost only) unless the sector
  sets one;
- a rule the run executes is `assumed`: the municipal surtax of a comune with
  no delibera for the year and, for most CCNLs, the base salary, since
  <!-- trust:extra-months-assumed -->0 of 137<!-- /trust:extra-months-assumed -->
  CCNLs cite no clause for their number of monthly payments;
- for some CCNLs, an `open_limitation` that concerns every ordinary month (an
  INPS rate reused from another sector, a salary table read from a proxy
  source).

Without the residence or the family, each run also carries a
`requirement_unresolved` blocker per unknown fact. None has a coverage gap:
the capabilities the engine does not compute (health funds, maternity,
...) do not apply to an ordinary month or are outside the request (see the
[capability matrix](../contracts/capability-matrix.md)). The bundle holds
<!-- trust:rules-missing -->0<!-- /trust:rules-missing --> `missing` rules
(see [Provenance](provenance.md#current-counts)); a run that reads one also
raises a `rule_source_missing` issue and is `incomplete`.

Use an amount for payment only when its result says `is_payable`. In
`operational` mode every run also carries a `ruleset_not_production` blocker
unless its CCNL is `production` and its review is not overdue on the payment
date (see
[Readiness](reading-a-result.md#simulation-and-operational-modes)).

## Defaults of the public inputs

Every field with a default in the public input types (the request and plan
types of `ccnl_engine`, the facts of `ccnl_engine.inputs`, the events of
`ccnl_engine.events`) is classified in
`ccnl_engine.default.policies`, and
`tests/integration/ccnl_engine/default/test_policies.py`
fails on a defaulted field
without a classification, or on a classification without its field:

- `absence_is_fact`: the default is the fact. No event happened, the
  employment has not ended, the worker waived no regime, declared no
  certified disability and no sole-parent condition, and exercised no
  contributory option.
- `requires_fact`: the default stands for a fact the caller has not stated.
  Each entry names the capability the fact feeds and how a run honours it:
  - `requirement`: an applicability fact of the registry (residence,
    family composition), so a `requirement_unresolved` blocker;
  - `reported`: the run reports the fact as missing when the capability
    needs it, with a `missing_fact` blocker or an input error (seniority,
    category, contribution history, sector, employer activity, prior-year
    income, current-year income with a dependant, signing date of a
    renewal, reference period of renewal arrears, contributable hours of a
    domestic CCNL, a child's birth date, the own income, residency,
    cohabitation and share of a dependant that may qualify for an art. 12
    TUIR deduction,
    the apprenticeship track among several, the additional 1% IVS other
    employers withheld when their base is imported and a run settles the
    1%, the INAIL rate of the employer's position where the sector sets
    none, on the employer cost only, the opening state of a run that is not the first of an employment
    whose start is stated, the INPS base of other employments when the INPS
    rules carry a massimale or a 1% threshold, the TFR fund at 31 December
    of the year before on a December run, the Fondo Tesoreria destination
    of the TFR, the revaluations and the advances of the TFR fund and the
    TFR quotas of imported balances when the engine settles the TFR at the
    termination, the first day of the imported sickness history and the
    exemption of a short absence when a CCNL counting several sickness
    episodes needs them, the income beyond the employment when a somma
    esente is due, the full time of an employment whose weekly hours are
    stated, the roles of a worker on a level with an allowance restricted
    to a role, the enrolment in a pension fund of every CCNL but domestic
    work, the
    suspension of accrual of an absence that could change a rateo, the
    renewals and the NASpI exclusion of a fixed-term contract);
  - `pending`: not honoured yet. The default still selects a branch without
    a blocker. Treat these fields as required and state them.

The `pending` fields:

| Field | What the default does today |
|---|---|
| `Employment.employment_period` | A full month and full ratei, even for a hire or a termination within the month (a run after the first still needs its opening state) |
| `Employment.weekly_hours` | Full time (a domestic CCNL raises without it) |

A `pending` field becomes `requirement` or `reported` when its default can
be told apart from a stated value (a field that defaults to `True` or `0`
cannot) and the run blocks on it, or leaves the registry when its default
is removed. For every `requires_fact` field, the run that states the fact
has at most the blockers of the run that leaves it to its default
(`tests/integration/ccnl_engine/api/test_default_facts.py`, on the request pairs
of `tests/integration/ccnl_engine/default/builders.py`): a false default is never the one
path that looks payable. `Dependent.dependent_from` and `dependent_until` have no
default: `None` states an open end. `OpeningBalances.inps_bases`, `surtax_obligations` and
`recoveries` have no default: an import states what the previous provider
determined, `()` when there is nothing, and a closed run of a competence
year without its INPS base is an input error. The opening state is judged
on its content, not on the default: `PeriodState.zero()` passed
explicitly after the start of the employment blocks as the default does,
and so does every run that descends from it (`PeriodState.history_known`
is `False` on its closing state). A run a year left out without pay rules
blocks the runs after it and the conguaglio of its year
(`PeriodState.uncomputed_runs`). See
[Opening state and imported balances](../engine/opening-state.md).

## Model limitations

A known simplification of the model is data, not a comment. The registry has
<!-- trust:limitations-total -->214<!-- /trust:limitations-total --> `ModelLimitation`
entries: one per `simplification` note of a CCNL file that can move an
amount, and <!-- trust:limitations-engine -->36<!-- /trust:limitations-engine -->
engine limitations of code paths several CCNLs share
(`knowledge/limitation/engine.json`: the apprenticeship midpoint and
the apprentice seniority increment, both resolved; a percentage
apprenticeship reducing an allowance whose `apprenticeship_pct_relevant` flag
the data leaves at its default; two sickness paths).
A CCNL whose midpoint components are unsourced carries its own
`<ccnl_id>/apprenticeship_midpoint_components` limitation. A CCNL that declares no
apprentice seniority amount carries its own `<ccnl_id>/apprentice_seniority`
limitation, recorded when an apprentice has matured increments the level
pays. Each entry has a stable `id`, the `capability` and `variant` it
limits, the `rulesets` and dates it affects, a `monetary_impact` (`yes`,
`no`, `unknown`), a `status` (`open`, `resolved`), its `source` and a
`remediation`.

The <!-- trust:simplification-notes -->226<!-- /trust:simplification-notes -->
simplification notes of the bundle each state their impact on what the engine
computes from the bundle:
<!-- trust:simplification-yes -->119<!-- /trust:simplification-yes --> `yes`,
<!-- trust:simplification-unknown -->59<!-- /trust:simplification-unknown --> `unknown`
and <!-- trust:simplification-no -->48<!-- /trust:simplification-no --> `no` (the
engine refuses the case, or takes the value from the caller). A file whose
note can move an amount without declaring a limitation does not load, so the
bundle build fails on an unmapped note.

A limitation applies to a run only when its predicate holds. Its trigger
classifies it by obligation:

- <!-- trust:limitations-owed -->6<!-- /trust:limitations-owed -->
  limitations are `owed`: an amount the CCNL owes for every worker it scopes
  that the engine does not compute (a health or bilateral fund, a provincial
  element owed in every province). They apply to every run of the CCNL
  within their scope, whatever capability the run applies;
- otherwise the capability it limits applies to the run (an overtime
  limitation needs an overtime event);
- the run date, contract type, level, worker category, run kind and seniority
  fall within its `applies_when` scope (an unknown category or seniority does
  not rule a run out; one scoped by `hired_by` concerns only who was hired by
  that day, or whose `Employment.legacy_pay_element` is `True`);
- an engine limitation applies only when the run takes its code path, and the
  run records the traversal (an apprentice in a midpoint period of a CCNL
  whose midpoint components are unsourced);
- <!-- trust:limitations-outside-input -->89<!-- /trust:limitations-outside-input -->
  limitations depend on a fact the request cannot express (a hire date before
  a transitional regime, a fund the worker joins, a sector section): they are
  documented on the contract page and never recorded on a run. An amount
  owed for every worker is never `outside_input`, even when the request has
  no field for it: it is `owed`.

Every applicable limitation is listed in `result.assurance.limitations`; an
open one with impact `yes` or `unknown` adds an `open_limitation` blocker.
The limitation names the `totals` it can make wrong (`net_pay`,
`employer_cost`, both by default) and its blocker carries them: a fund only
the employer pays leaves `is_employer_cost_complete` false and
`is_net_pay_payable` true, and `is_payable` false.
Open limitations with an impact also lower the capability they limit to
`partial` in the [capability matrix](../contracts/capability-matrix.md), and
each contract page lists its limitations under "Known simplifications".

## Assurance axes

| Axis | Type | Derived from |
|---|---|---|
| `calculation` | `CalculationStatus` | Worst status of `result.issues` and `result.decisions`; `final` when there are none |
| `coverage` | `CoverageStatus` | `result.capability_report.status`: gaps and unresolved requirements |
| `evidence` | `EvidenceStatus` | Weakest provenance of the payable rules the run read (`verified`, `derived`, `assumed`, `missing`); `missing` when none carries a record |
| `rulesets` | `tuple[RulesetAssurance, ...]` | Identity, version, hash, kind, readiness and confidence of the CCNL ruleset and of each ruleset a payable rule was read from |
| `mode` | `EngineMode` | `simulation` (default) or `operational`, from the engine |
| `payability` | `Payability` | `payable` exactly when `blockers` is empty; `is_net_pay_payable` and `is_employer_cost_complete` read the `totals` of each blocker |
| `limitations` | `tuple[ModelLimitation, ...]` | The model limitations that apply to the run, open or resolved, whatever their impact |

### Calculation

| Status | Meaning |
|---|---|
| `final` | Every capability decided from known rules and facts. |
| `provisional` | Computed, but a decision rests on an assumption that may change the amounts. |
| `incomplete` | At least one amount could not be determined. |
| `rejected` | The inputs cannot produce a meaningful result. |

`result.decisions` records what each capability decided and on which rule, so
a result can be explained line by line whatever its status.

Issues that lower the calculation axis include:

| Code | Status | When |
|---|---|---|
| `rule_source_missing` | `incomplete` | An executed capability read a payable rule whose provenance status is `missing` |
| `pay_category_unknown` | `incomplete` | The CCNL pays the operai by the hour and the impiegati by the month (construction), the level fixes no category and none was declared: the amounts are those of a worker paid by the month. It stands for every other issue that asks for the category |
| `premium_category_unknown` | `incomplete` | The CCNL sets the premium of some work of the run by worker category, the level fixes no category and none was declared: the hours are paid without the premium. A run without that work has no such issue |
| `seniority_category_unknown` | `incomplete` | The CCNL sets the seniority increments of the level by worker category (Servizi postali, Multiservizi, Cooperative e consorzi agricoli), the seniority is stated, the level fixes no category and none was declared: the increments are left out of the pay. When operai and impiegati have the same amount it is paid and there is no such issue |
| `allowance_hire_date_unknown` | `incomplete` | The level has allowances of the workers in service on a day (FISM art. 46, Autoscuole, Logistica) and `Employment.employment_period` is not stated: the amounts shown leave them out |
| `frozen_increments_unknown` | `incomplete` | The worker was in service when the CCNL froze the increments already matured, which that staff keeps (Aziende termali art. 36: 31 December 1979; FISM: 31 December 2015), and `SeniorityFact.earned` is not stated: the amount shown is the one of the later staff. The message names the category too when it is not known |
| `seniority_kept_from_higher_level` | `final` | The CCNL keeps the matured increments at the amounts of the level left (Turismo, Commercio, Multiservizi) and the last change recorded left a higher level: the increments are paid at its amounts. Right for a move down for good; on a return to the level of the contract state the first day of the higher duties as `SeniorityFact.promotion` |
| `absence_holiday_category_unknown` | `incomplete` | The CCNL tops up a holiday in a sickness or a maternity leave for some categories only (Aziende termali art. 30: the operai, on the patron saint's day), the day falls in the absence, is not paid in full otherwise, and the category is not known: it is paid without the top-up |
| `employer_rate_category_assumed` | `provisional` | The sector sets INPS employer rates by worker category (artigianato: impiegati and quadri 24.71%), the level fixes no category and none was declared, so the general rate (26.93%, the operai rate) applied |
| `somma_esente_band_assumed` | `provisional` | The worker has employment income from other employers this tax year; the percentage of the somma esente is taken on the income of this employer alone |
| `withholding_shortfall_unrecovered` | `provisional` | The pay of the run cannot cover the tax due; the worker must be told the amount |
| `personal_withholding_residual` | `provisional` | A garnishment or salary assignment is still due at the end of the employment; the engine does not withhold it on the TFR the run settles |

### Coverage

`result.capability_report` compares the capability registry of the fiscal
year with what the calculation observed. The registry is the single source
of coverage: the same entries drive the contracts index and the
[capability matrix](../contracts/capability-matrix.md). Each entry declares
its implementation (`native`, `caller_supplied`, `partial`, `unsupported`),
an applicability predicate, the handler that decides and traces it, the
facts it reads and the weakest evidence its rules may have.
`capability_report.scope` gives each capability as `applicable`,
`not_applicable` or `outside_input` for the run. Only an applicable
capability can leave a `CapabilityGap`, and each gap is a
`capability_not_computed` blocker. `capability_report.unresolved` lists the
required capabilities left undecided by a default (see
[Fail-closed payability](#fail-closed-payability)).

| `status` | When |
|---|---|
| `complete` | No gaps and no unresolved requirement |
| `partial` | Every gap is a `partial_result` (a capability implemented in full came out partial) or a `partial_implementation` (sickness, foreign tax credit, ... executed) |
| `incomplete` | An unresolved requirement, or any other gap: an applicable capability is `unsupported` (residual leave on the run that closes the employment) or `unresolved` |

`rule_sources` maps each executed capability that reads bundled rules to the
weakest provenance status among them. Capabilities computed only from
caller-declared amounts do not appear.
`caller_supplied` maps each capability that used a rate or an amount the
caller supplied in place of a rule (an overtime hourly rate or explicit
multiplier, a sickness integration rate) to the event fields it took; see
[Decisions](decisions.md#caller-supplied-values).

## Reading the assurance

```python
from datetime import date

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.inputs import Permanent

engine = PayrollEngine.bundled()
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(regione="IT-25"),  # municipality and family unknown
    )
)

if not result.is_payable:
    for blocker in result.blockers:
        print(blocker.code.value, blocker.feature, blocker.detail)
# among others (the seniority is unknown too):
# → requirement_unresolved addizionale_comunale facts.comune_belfiore
# → requirement_unresolved family_deductions facts.family_composition

for requirement in result.capability_report.unresolved:
    print(requirement.feature, requirement.fact)

assurance = result.assurance
print(assurance.calculation, assurance.coverage, assurance.evidence)
for ruleset in result.rulesets:
    print(ruleset.id, ruleset.kind, ruleset.readiness, ruleset.source_hash[:12])
```

## Simulation and operational modes

`PayrollEngine.bundled(mode=...)` chooses how readiness acts on payability.
Both modes compute the same amounts.

| Mode | Readiness |
|---|---|
| `simulation` (default) | Reported in `result.rulesets`, not enforced. A result can be payable while its CCNL is `exploratory`: payability says every rule the run needed was known, sourced and applied, not that a person checked the values. |
| `operational` | Enforced: each ruleset that tracks a tier and is not `is_production` adds a `ruleset_not_production` blocker naming its id. So does a `production` ruleset whose `verification.review_due` falls before the payment date of the run (see [Review date](#review-date-at-run-time)). A run whose CCNL has no ruleset identity fails closed. |

An operational engine returns the result with its blockers instead of
refusing before the calculation, so the amounts and every other blocker stay
inspectable. With <!-- trust:readiness-production -->27<!-- /trust:readiness-production -->
`production` rulesets, only those CCNLs are payable in operational mode: the
gate opens one CCNL at a time, as each is promoted.

### Review date at run time

A `production` tier holds until the next review is due. Each CCNL records
that day in `verification.review_due`, and `RulesetAssurance.review_due`
carries it into every run. In `operational` mode a run whose payment date is
later than `review_due` does not count the CCNL as production: it gets the
same `ruleset_not_production` blocker (detail: the ruleset id), with a
remediation that names the review date and the payment date. The due day
itself is still in time. An installed wheel therefore stops paying a CCNL
whose review lapsed, even though the deadline gate of CI and of the
release (`scripts/provenance/check.py --deadlines`) no longer runs against
it.

`RulesetAssurance.is_production` stays a property of the file, so
`inspect_ruleset` reports the tier before any run; use
`RulesetAssurance.review_overdue(day)` to check a date yourself. `simulation`
mode ignores the review date, as it ignores the tier.

For line-level attribution and reproducibility, see [Decisions and versioning](decisions.md).
