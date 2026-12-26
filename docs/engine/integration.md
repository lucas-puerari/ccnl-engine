# Integrating the engine

How to run ccnl-engine inside a service: one engine per process, what it
reads and caches, how it rounds, what to persist, how to upgrade, and which
personal data a persisted state can hold.

## One engine per process

Create the engine once and reuse it for every calculation:

```python
from ccnl_engine import PayrollEngine

ENGINE = PayrollEngine.bundled()  # or PayrollEngine(repository=..., mode=...)
```

The engine holds no state between calls: the state of a worker travels in
the request (`opening_state`) and in the result (`closing_state`). Every
calculation runs in its own decimal context (28 digits, the context is
local to the call and to the thread), so calls from several threads do not
interfere. The totals a result derives when read (`annual_net`, `paid_gross`,
`remittance_summary()` and the others) and `result_to_json()` run in the same
context, so the caller's `decimal.getcontext()` changes no cent. The knowledge bundle is read lazily, parsed and checked against
its manifest hash once per process, and kept in process-wide caches of
frozen models that no call mutates.

## Facts a scenario needs

`engine.required_facts(request)` computes the run of a `PeriodInput` and
returns the facts it needs and was not given (`RequiredFact`): the public
field, the fact, the capability it feeds, how the engine honours it, the
consequence of leaving it out and, for an enumeration, the values to ask
for. A fact is `missing` when a blocker of the run names it, and `assumed`
when the run took the field's default for a fact the engine does not yet
report on a capability it decided. Ask the caller for an `assumed` fact
when it may apply rather than deducing it. The JSON shape of a request is
checked apart, by `validate_request_json`.

The registry of input defaults still honours ten facts by their default
alone (`pending`). Each is surfaced as `assumed` when its capability is
decided:

| Field | What the default assumes | Ask when |
|---|---|---|
| `Employment.employment_period` | a full month and full ratei | the employment starts or ends in the year |
| `Employment.weekly_hours` | full time | part time, unless the days of `WorkPattern` state it |
| `Employment.qualifying_shifts`, `Employment.weekly_shifts` | no rotation of 15 or more shifts | a CCNL grants PAR hours by rotation (Federmeccanica art. 5) |
| `Employment.legacy_pay_element` | the hire date decides | the recognised seniority alone reaches back to a day by which the CCNL left an element to who was in service (Chimica affini PMI art. 22, before 6 February 1987) |
| `SeniorityFact.birth_date` | an adult hire | a CCNL counts increments from an age |
| `EmploymentPeriod.uninterrupted_service_started_on` | service uninterrupted since the hire | a conventional seniority or a break |
| `SeniorityFact.career_months` | the service months | a career-gated allowance or loyalty award |
| `EmployerProfile.patron_saint_day` | no local holiday | sickness or leave across the patron saint's day, and a CCNL that pays it on a Sunday (the run then gives a notice) |
| `PeriodFacts.holidays_as_permit` | each holiday on a Sunday paid, and each former festivity the CCNL pays to who works on it (Portieri art. 79) | the worker takes one as a paid permit or has a rest day in its place, where the CCNL gives the choice (Cooperative sociali, 4 November; FISM; Formazione professionale; Portieri, the four former festivities) |
| `EmployerProfile.flexibility_programme_month` | calendar-year permits | a programme of flexibility |
| `FixedTerm.peak_period` | not a peak-period contract | a fixed term under a CCNL that spares them (Pubblici esercizi art. 114 c. 5) |
| `FixedTerm.first_term_ends_on` | a term never extended | a term was extended and the fund of the CCNL reads the length first agreed (FISM, health fund) |

## Adding the facts of a payslip

`plan.with_events(3, absence)` returns the plan with the absence added to
March: the run keeps its facts, or the plan's `default_facts`, and adds
the events. An entry of `periods` replaces the default facts for its run,
so a change of residence or family is stated there.

## Annual payment order

`CompetenceYearPlan` and `TaxYearPlan` require payment dates to close
competence months in order, even when a December payment falls in the next
tax year. Payments on the same date use run order; multiple runs in one
competence month may have different dates. The complete pending sequence
is validated against the opening state's closed runs before the first
payslip is calculated. For a late December payment, close it before January
of the next competence year. Out-of-order payment with separate competence
and cash transitions is not supported.

`engine.plan_payments(plan)` returns the calendar of the plan: every run
with the date the CCNL fixes (Commercio: the quattordicesima on 1 July, the
tredicesima on 24 December) or the plan names, in the order the year computes
them (payment date, then run order on the same day), the runs a state already
closed included. It checks the plan as the calculation does: payment dates
out of competence order raise the same `InvalidInputError`.
`engine.remaining_payments(plan, state)` returns only the runs `state` has
not closed, empty once the year is done. `engine.calculate_next_period(plan, state)` computes the first run
`state` has not closed exactly as the whole year computes it; feed its
`closing_state` back for the run after it. Build a `PeriodInput` by hand
only for a payslip outside a plan.

## Cost of a run

The first calculation of a process loads the CCNL and the tax year it
needs; later ones read the caches. On a laptop (Apple silicon, CPython
3.12) a regular month of Commercio level 4 took about 80 ms cold and
1.4 ms warm. Measure on your own hardware: the figures are an order of
magnitude, not a promise. To keep the first run of a batch off the
critical path, compute one run per CCNL and tax year you serve at start-up;
that also surfaces a damaged bundle (`DataIntegrityError`) at deploy time,
not during payroll.

## Rounding

Amounts are `Decimal`, never `float`. A monetary result (a rate times a
base, a bracket, a proportion) is rounded to the cent half up when it is
computed; sums of rounded amounts are not rounded again. The net is not
rounded to the euro: an arrotondamento netto in busta is outside the
engine (see [Perimeter and tolerance](../trust/what-is-verified.md)).

## What to persist

For each payslip keep:

- the request JSON (`request_to_json`) and the result JSON
  (`result_to_json`), which carries the payslip lines, the progressivi and
  the remittance lines;
- the closing state JSON
  (`stored_state_to_json(stored_closing_state(result))`), which opens the
  next run and names its producer: the engine version and the
  `bundle_version` of the repository the run read, the injected one when
  you inject one;
- `engine_version`, `bundle_version` and, from `result.rulesets`, the id,
  version and source hash of each ruleset the run read.

Balances imported from another provider are stored the same way, with
`stored_imported_state(engine.import_opening_balances(...))`: their
producer is the import, with no `bundle_version`. Reading a stored state
(`stored_state_from_json`) and writing it again keeps its producer; a
later engine never stamps its own versions on it. A stored state of an
earlier schema is migrated when read, and the migration is recorded in
`StoredState.migrations` with the version of the engine that applied it. A
stored request is not migrated: `ccnl_engine.inputs.request_from_json`
accepts only the current request schema (`REQUEST_SCHEMA_VERSION`) and
raises `InvalidInputError` on any other. A result is never read back;
recompute it from its request.

## Upgrades

The package is in alpha (see
[Versioning and support](../trust/data-operations.md#versioning-and-support)):
pin an exact version and read the
[release notes](https://github.com/lucas-puerari/ccnl-engine/releases).
Two operations replay a stored payslip, and they answer different
questions.

**Historical replay: what did we compute then?** Install the release that
wrote the artifact (its `engine_version`) and run its stored request JSON
again. The request, the code and the bundle are those of the original run,
so the result is the same; that release also reads the request whatever
the current schema is.

**Cross-release comparison: what does the new release compute?** Rebuild
the request for the new release with its input types, from your own
normalised facts (employment, employer, events, opening state), not from
the stored JSON: a request of an earlier schema does not read, and a
release can add or change the facts a request carries. Run the same
facts on both releases and compare the totals of the two results with
`ccnl_engine.results.compare_totals`, and with your own payslips.

For every execution record both versions:

- `ccnl_engine.engine_version`: the version of the installed package, the
  code (also in the result JSON as `engine_version`);
- `result.bundle_version` (and `ccnl_engine.bundle_version`): the series of
  the bundled data and the first 12 hex digits of the digest of its
  manifest, which lists the content hash of every data file.

The bundle digest changes when any data file changes, and only then. Two
executions with the same `bundle_version` and different results differ by
code. Two with the same `engine_version` and different `bundle_version`
differ by data. A release usually changes both: then the digest says only
that the data changed, not which part of the difference the data caused.
`result.rulesets` narrows it: the source hash of each ruleset the run read
(the CCNL, the INPS, tax and surtax files) says which of them changed.
Tracing the rest needs the decisions of the two results
(`result.decisions`) side by side.

## Personal data

The engine logs nothing and writes nothing: it computes from what it is
given. What you persist can hold personal data, and a state can hold
special categories of data (GDPR art. 9): a sickness episode or a
maternity leave in the state of a run is health data. Store states and
requests with the protections those data need, and keep exception texts
(which can quote input values) out of shared logs.
