# Validation packets

A validation packet records one case on which the engine is compared with an
output it did not compute. It is the unit of the certification protocol:
every external comparison that counts toward readiness is a packet, and the
schema gate (`scripts/provenance/check.py --schema`) rejects an incomplete
one. Packets live in
`tests/knowledge/ccnl_engine/period/validation_packet/`, one JSON file each.

## What a packet declares

| Section | Fields | Purpose |
|---|---|---|
| `artifact` | `id`, `kind`, `sha256` | What the engine is compared with, pinned by its hash. `kind` is `provider_output`, `official_worked_example`, `hand_oracle` or `engine_provisional` |
| `provenance` | `source`, `obtained_on`, `independence`, `anonymisation`, `retention` | Where the artifact comes from, why it is independent of the engine and of the sources of the bundle, how personal data were removed and the right to keep it |
| `inputs` | `scenario` and the facts of a request (`ccnl_id`, `level_code`, `year`, `month`, `headcount`, `contract_type`, residence, hire and termination dates, hours, events...) with the keys of an observed payslip replay | Every fact that rebuilds the case, so a provider can compute it and the engine can replay it |
| `outputs` | per output: `output`, `value`, `perimeter`, `tolerance`, `rounding`, `result`, `explanation` | One entry per compared total |
| `review` | `reviewer`, `date`, `owner`, `review_by` | Who checked the comparison, who answers for it, when it is looked at again |
| `versions` | `engine`, `bundle`, `provider` | What the comparison ran on |

`scenario` is one of `ordinary_month`, `partial_month`, `variable`,
`extra_month`, `annual_conguaglio`, `termination` and `employer_cost`.

The inputs also state the facts a payable case needs beyond the payslip:
`family_composition` (`none`), `employment_sector`, `contractual_funds`,
`provincial_pay_element`, `tfr_fund` (fund, revaluations and advances at
31 December of the year before), the seniority, and optional `inail_rate`
(a non-negative decimal string in per mille from the employer's INAIL position,
or `"not_applicable"` only when no premium is owed), and `opening`
(`zero_balances_at_january`: the tax year opens with imported balances that
carry nothing from the year before, and the months before the run are
computed on the same facts). A packet then blocks only on what the engine
does not compute yet and on the INAIL position where its source does not
supply one. The 42 synthetic pilot packets have no source for an employer's
INAIL rate or exemption, so none states `inail_rate`: all 42 remain
non-payable; 14 block on that fact alone (`missing_fact` `inail_rate`, on the
employer cost only). An INPS contribution total that excludes INAIL is not
proof of exemption. A provider must supply the actual employer position before
those packets can be used to validate a complete employer cost.

## Each output on its own

`output` is one of the eight totals of the definition of done: `base_salary`,
`gross`, `employee_contributions`, `employer_contributions`, `tax`, `net`,
`tfr`, `employer_cost`. A rate is no total: an INPS rate never covers the
contributions, a base salary never the gross, a net never the employer cost.
Each entry states the `perimeter` of its total (what it includes), a
`tolerance` in euro with cents and the `rounding` the artifact applies
(`half_up_cents`, `half_even_cents`, `truncate_cents`, `whole_euro`).

`result` is the outcome of the comparison:

| Result | Covers the output | Required |
|---|---|---|
| `match` | yes | |
| `explained_difference` | yes | `explanation` |
| `engine_bug` | no | `explanation` (the fix) |
| `artifact_error` | no | `explanation` (why the artifact is wrong) |
| `pending` | no | |

## From packets to readiness

A valid packet adds, for each output it matched or explained, the triple
`(ccnl, output, independence)` to the [validation matrix](validation-matrix.md).
The independence follows from `artifact.kind`: a `provider_output` and an
`official_worked_example` stand for a provider output, a `hand_oracle` for a
hand oracle, and an `engine_provisional` packet (an input packet the engine
has computed while it waits for a provider) covers nothing. The readiness
gate reads those triples, so a packet is the way an output of a `production`
CCNL leaves the `provider output` list of
`scripts/provenance/readiness/baseline.json`.

## The packets of the production CCNLs

Every `production` CCNL has a packet for each scenario: the three pilots
(`commercio-confcommercio` level 4, `metalmeccanico-federmeccanica` C3,
`edilizia-ance-impiegati` level 4) and
`pubblici-esercizi-fipe-angem-ristorazione-collettiva` level 4,
`turismo-federalberghi` level 5 and `pubblici-esercizi-fipe-angem` level 4,
42 input packets of an impiegato hired on 1
January 2025, resident in IT-25 / A005, ready to hand to a payroll
provider. The `employer_cost` packets enrol the worker in the pension fund
of the CCNL with 60 employees and compare the employer side only. The
`variable` packets of `edilizia-ance-impiegati` and of the ristorazione
collettiva state the hourly rate of their overtime, since the bundle has no
verified hourly base for those CCNLs. A test keeps the packets on the
`production` tier: a CCNL promoted to it gets its packets in the same
change.

Until a provider computes them they are `engine_provisional`: valid, with
`result` `pending`, covering nothing, and pinned to what the engine computes
today by `tests/knowledge/ccnl_engine/period/validation_packet/test_packets.py`.
After a change of the engine that is meant, rewrite their values with the
reason they move; each rewritten packet records it with the day in its
`review` (`rewritten_because`), and a packet whose values hold is untouched:

```bash
uv run python -m tests.knowledge.ccnl_engine.period.validation_packet.runner \
    --reason "why the values move"
```

When a provider output arrives, the packet takes its `artifact` (kind,
`sha256`), `provenance`, `versions.provider`, the values of the provider and
a `result` per output; only then does it cover anything.

## How to record a provider reconciliation (Federmeccanica C3)

Use `metalmeccanico-federmeccanica_ordinary_month.json`: permanent full-time
impiegato, March 2026, 20 employees, no dependants, IT-25/A005; January
opening balances zero, January and February replayed with the same inputs.
`inputs.inail_rate = "9.5"` per mille is **illustrative**, not an attested
employer position (see `assumptions`); obtain the real position and agree the
same rate with the provider before closing. If it differs, change the input
and recompute the hand oracle and provisional packet with a dated reason.
The hand calculation and automatic comparison are in
`test_federmeccanica_reconciliation.py`. It reads the sourced C3 minimum
(Verbale 12 June 2025, p. 1), empty fixed allowances/EDR, industria 2026
INPS and tax tables, and mètaSalute. The engine's eight provisional figures
are **not** provider evidence.

`provider: null` and `provider_status: pending_provider` must remain until
an independent provider supplies a retained, hashed output. Then record:

```json
{
  "provider_status": "reconciled",
  "provider": {
    "totals": {"base_salary": "...", "gross": "...", "employee_contributions": "...", "employer_contributions": "...", "tax": "...", "net": "...", "tfr": "...", "employer_cost": "..."},
    "progressivi": {"opening": "...", "jan_feb": "...", "march": "..."},
    "excluded_items": [],
    "perimeter": {"base_salary": "...", "gross": "...", "employee_contributions": "...", "employer_contributions": "...", "tax": "...", "net": "...", "tfr": "...", "employer_cost": "..."},
    "tolerances": {"base_salary": "0.01", "gross": "0.01", "employee_contributions": "0.01", "employer_contributions": "0.01", "tax": "0.01", "net": "0.01", "tfr": "0.01", "employer_cost": "0.01"},
    "date": "YYYY-MM-DD", "reason": "...", "closure_evidence": "...",
    "artifact_sha256": "64 lowercase hexadecimal characters", "provider_version": "..."
  }
}
```

Document excluded items even if the list is empty; specify the basis for
each total (INAIL, mètaSalute, surtaxes, 13th month and TFR included or
excluded), rounding, progressivi and any variance. Keep the provider artifact
and its SHA-256, date, reviewer, version, anonymisation and retention in the
packet provenance/review. The test refuses missing fields or mismatched totals
via `compare_totals` at each stated tolerance. Only after **all eight** match
(or individually documented explained differences with closure evidence) may
the standard packet artifact be changed to `provider_output` and its output
results to `match`/`explained_difference`. Never label a hand calculation or
an unverified illustrative INAIL rate as an independent provider payslip.
