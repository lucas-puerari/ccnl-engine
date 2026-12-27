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
| `limits` (optional) | per limit: `limit`, `text_evidence` | What the artifact does not prove, and the text that stands for it: the [validation matrix](validation-matrix.md) lists them |

`scenario` is one of `ordinary_month`, `partial_month`, `variable`,
`extra_month`, `annual_conguaglio`, `termination` and `employer_cost`.

The inputs also state the facts a payable case needs beyond the payslip:
`family_composition` (`none`), `employment_sector`, `contractual_funds`,
`provincial_pay_element`, `territorial_elements` (the monthly amount of each
element of the local agreement the employer states, by its code), `tfr_fund` (fund, revaluations and advances at
31 December of the year before), the seniority, the `contributable_hours` of
a domestic worker (the paid hours of the month INPS is due on), and optional `inail_rate`
(a non-negative decimal string in per mille from the employer's INAIL position,
or `"not_applicable"` only when no premium is owed), and `opening`
(`zero_balances_at_january`: the tax year opens with imported balances that
carry nothing from the year before, and the months before the run are
computed on the same facts) and `leave_carried` (`none`: no leave left from the
year before; when it is not stated, the leave left at a termination is not
paid). A packet then blocks only on what the engine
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
of the CCNL with 60 employees (one for domestic work, whose employer is a
household) and compare the employer side only. The
`variable` packets of `edilizia-ance-impiegati` and of the ristorazione
collettiva state the hourly rate of their overtime, since the bundle has no
verified hourly base for those CCNLs. A test keeps the packets on the
`production` tier: a CCNL promoted to it gets its packets in the same
change.

Until a provider computes them they are `engine_provisional` (163 of the 202 today): valid, with
`result` `pending`, covering nothing, and pinned to what the engine computes
today by `tests/knowledge/ccnl_engine/period/validation_packet/test_packets.py`.
After a change of the engine that is meant, rewrite their values with the
reason they move; each rewritten packet records it with the day in its
`review` (`rewritten_because`), and a packet whose values hold is untouched:

```bash
uv run python -m tests.knowledge.ccnl_engine.period.validation_packet.runner \
    --reason "why the values move"
```

A total counts only if the program worked it out. Typed pay, own rates: INPS, tax,
net and TFR computed by the program with its own rates on a typed pay count, for the
calculation of that total. The base salary, the gross and the employer cost made of
typed amounts do not: they stay `pending`. The `provenance` says what was typed.

A scenario may have a second packet when one run cannot prove every total.
`autoscuole-unasca_ordinary_month` compares the tax, the net and the TFR on
equal pay, which was typed into the program, so its pay and its INPS stay
`pending`. `autoscuole-unasca_ordinary_month_own_table` runs the same worker
on the pay table and the INPS row of the program, with nothing typed: it
explains the base salary, the gross, the INPS totals, the TFR and the employer cost.
`aziende-termali-federterme` has the same two packets, at level 3 and at level 1.
Its CCNL has no pension fund (art. 76 II), so its `employer_cost` packet has none.
`pubblici-esercizi-fipe-angem` has them at level 5 and at level 4, both on the
INPS row of the program: at level 5 only the renewal and the two fund elements
were typed, so the base salary, the gross and the employer cost stay `pending` there.
`logistica-trasporto-confetra` has them at level 3S and at level 3, its
travelling staff both at C3: the EDR of 2021 and the EAR were typed in the
first, so its gross and its employer cost stay `pending`, while the second has the
base salary of the program equal and the two elements as the difference in gross.
`pubblici-esercizi-fipe-angem-ristorazione-collettiva` has two, March and October
2026 at level 4, computed on the pay table of the sibling CCNL with nothing typed:
the signed table gives the collective catering the same amounts in those months.
`turismo-federalberghi` has them both at level 5. In the first the pay was typed
whole: typed pay, own rates, so it counts for INPS, tax, net and TFR. The second runs
on the program's table of October 2015 with nothing typed.
`commercio-confcommercio` has them both at level 4: in the first the two elements of an
employer outside the funds were typed, 16.00 and 5.35; in the second nothing was typed.
`terziario-confesercenti` has them at level IV, on typed pay, and at level VI, on the
pay table the program has for Commercio Confcommercio, with nothing typed. The one of
`dmo-federdistribuzione`, level III, runs on that same table. The program has no table
of its own for these two CCNLs; the amounts of Commercio are the same at those levels
and dates, which was checked row by row. Two rows are not: level II (1701.07 against
1701.04 from November 2025) and the allowance of the quadri (260.77 against 260.76).
Such a packet proves the amounts and the rules of INPS, tax and TFR, not the clauses
proper to the CCNL: its `limits` list where the two texts part.

`istituzioni-servizi-socio-assistenziali-anaste` has only the first kind, at level 4:
the program has no table of this CCNL, so the pay was typed and the base salary, the
gross and the employer cost stay `pending`, a gap the readiness baseline declares.

The three ordinary months of domestic work run on the pay table and the INPS
rows of the program: no amount was typed. The INPS band was, and the hours of
the two cases of 30 hours a week, so those packets confirm the amounts an
hour, not the band nor the hours. The provider gives no employer cost: its
four components are added up by us.

When a provider output arrives, the packet takes its `artifact` (kind,
`sha256`), `provenance`, `versions.provider`, the values of the provider and
a `result` per output; only then does it cover anything.

## How to record a provider reconciliation (Federmeccanica C3)

`metalmeccanico-federmeccanica_ordinary_month.json` is the first packet a
provider has computed: permanent full-time impiegato, March 2026, 20
employees, no dependants, IT-25/A005; January opening balances zero,
January and February computed with the same inputs. The provider is
PagheOpen 02.80.34, an open-source payroll program run locally on the
synthetic inputs; its exported payslip is pinned by SHA-256. The hand
calculation and the automatic comparison are in
`test_federmeccanica_reconciliation.py`.

A provider records only the totals it computes. Totals it does not compute
stay `pending`, cover nothing and are listed in `provider.pending`; their
`value` remains the engine's. PagheOpen computes no INAIL premium per
payslip and has no mètaSalute, so `employer_contributions` and
`employer_cost` stay pending and remain in
`scripts/provenance/readiness/baseline.json`.
`inputs.inail_rate = "9.5"` per mille is still **illustrative** (see
`assumptions`): obtain a real employer position before closing those two.

`provider_status: reconciled` then carries:

```json
{
  "provider_status": "reconciled",
  "provider": {
    "totals": {"<computed output>": "..."},
    "pending": ["<output the provider does not compute>"],
    "progressivi": {"opening": "...", "jan_feb": "...", "march": "..."},
    "excluded_items": [],
    "perimeter": {"<computed output>": "..."},
    "tolerances": {"<computed output>": "0.01"},
    "date": "YYYY-MM-DD", "reason": "...", "closure_evidence": "...",
    "artifact_sha256": "64 lowercase hexadecimal characters", "provider_version": "..."
  }
}
```

`totals` and `pending` together name all eight totals, without overlap;
`perimeter` and `tolerances` name the computed ones. Document excluded
items even if the list is empty; specify the basis for each total (INAIL,
mètaSalute, surtaxes, 13th month and TFR included or excluded), rounding,
progressivi and any variance. Keep the provider artifact and its SHA-256,
date, reviewer, version, anonymisation and retention in the packet
provenance/review. The test refuses missing fields, a computed total whose
packet value differs from the provider's, a pending total marked as
covered, and totals outside the stated tolerance (`compare_totals`, each
tolerance on its own). Never label a hand calculation or an unverified
illustrative INAIL rate as an independent provider payslip.
