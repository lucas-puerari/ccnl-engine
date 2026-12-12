# ccnl-engine

The open, auditable second opinion for Italian payroll. CCNL-aware gross-to-net and
employer cost, versioned rules, provenance, and an explicit status on every result,
for payroll and HR teams that want to verify and explain a payslip.

[**Demo**](../demo/) · [**GitHub**](https://github.com/lucas-puerari/ccnl-engine) · [**CCNL coverage**](contracts/index.md)

!!! warning "Version"
    These pages, the demo and the README follow the `main` branch, which is
    not released yet. The latest release on PyPI, 0.5.1, has a different API
    (no `PayrollEngine`, no `is_payable`): compare
    `ccnl_engine.engine_version` with the
    [release notes](https://github.com/lucas-puerari/ccnl-engine/releases).

---

## Four pillars

| Pillar | What it covers |
|---|---|
| **Domain** | How Italian labor law and CCNLs are represented as typed models |
| **Rules** | The versioned knowledge base: CCNL tables, INPS rates, IRPEF brackets |
| **Engine** | How rules are applied to produce a reproducible payroll figure |
| **Trust** | Provenance, calculation status, versioning, and reference cases that make results verifiable |

---

## Documentation

| Section | Description |
|---|---|
| [Get started](getting-started/index.md) | Install, quickstart, and first payroll in 10 lines |
| [Domain](domain/index.md) | What CCNLs are, Italian labor law, employment types |
| [Rules](rules/index.md) | The versioned knowledge base: CCNL JSON schema, INPS, IRPEF, surtax |
| [Engine](engine/index.md) | How to use `PayrollEngine` — pay components, fiscal, domestic work |
| [Trust](trust/index.md) | Provenance, calculation status, capability report, versioning, quality gates |
| [Data operations](trust/data-operations.md) | Update policy, release notes, error reporting, version compatibility |
| [Correctness layers](trust/what-is-verified.md) | Software, source, and case correctness — what each layer means and how to read them |
| [Contracts](contracts/index.md) | Every bundled contract by readiness tier: salary tables, sources, coverage |
| [API reference](api/index.md) | Full reference for every public type and function |

---

## Why trust a number from this engine?

Every result carries three verifiability layers:

1. **Provenance**: each rule links to its primary source document (CCNL article,
   INPS circular, tax schedule) with a URL, section, and verification status.
2. **Versioning**: `result.bundle_version` records the knowledge-base version
   and `ccnl_engine.engine_version` the code; a figure is reproduced by
   running its stored request on the release that wrote it (see
   [Upgrades](engine/integration.md#upgrades)).
3. **Assurance and decisions**: `result.is_payable` says whether the amounts
   can be paid as computed and `result.blockers` why not (an issue, a missing
   fact, a capability not computed, a rule without a located source, a
   caller-supplied rule, and in `operational` mode a CCNL ruleset that is not
   `production`); `result.assurance` holds the calculation, coverage and
   evidence axes, `result.rulesets` the rulesets read with their readiness,
   and `result.decisions` what each capability decided and from which
   inputs. An unknown normative fact never yields a payable result.

```python
if not result.is_payable:
    for blocker in result.blockers:
        print(blocker.code.value, blocker.feature, blocker.detail)
for decision in result.decisions:
    print(decision.capability, decision.reason_code, decision.amount)
```

See the [explanation example](examples.md#trust-why-this-number) for a full
walkthrough.

---

## Scope

**Gross and net (L1, L2):**

- IRPEF gross and net (Art. 11-13 TUIR), work income deductions,
  *trattamento integrativo* (Art. 1 D.L. 3/2020)
- Regional and municipal income tax surcharges
  (*addizionale regionale e comunale IRPEF*)
- INPS contributions (employee and employer), resolved by headcount tier
- TFR accrual
- Contractual employer funds
- Part-time scaling, seniority increments, fixed allowances
- Apprenticeship contracts (under-classification and percentage tracks)
- Fixed-term contracts (NASpI *addizionale*)
- Domestic work (flat per-hour contributions, non-withholding employer)

Second-level elements of the employer's own company or territorial
agreement are a caller input: `EmployerProfile.second_level_elements` (see
[Second level](engine/second-level.md)). The provincial tables a CCNL
bundles are read from `PeriodFacts.work_province`.

What each contract computes, and its limits, is in the
[capability matrix](contracts/capability-matrix.md).

**Work rules (L3):**

Work events are part of the run: pass them in `PeriodFacts.events` and they
change gross, net and employer cost according to their treatment. See
[Work rules](engine/work-rules.md).

- Overtime pay (lavoro straordinario) with the CCNL band or a caller multiplier: `OvertimeEvent`
- Night, holiday and shift supplements, with the 2026 substitute tax:
  `NightShiftEvent`, `HolidayWorkEvent`, `ShiftWorkEvent`
- Unpaid absences and sickness: `AbsenceEvent`, `SicknessEpisode`, `SickLeaveEvent` (override)
- Maternity leave and work injury: `MaternityLeaveEvent`, `WorkInjuryEvent`
- Bonuses (ordinary, *premio di risultato* with its flat tax, renewal
  increments): `BonusEvent`
- Welfare and fringe benefits: `WelfareEvent`, `FringeEvent`

**Further facts:**

- Family-dependent deductions (Art. 12 TUIR): `PeriodFacts.family_composition`
  with dated dependency intervals (omitted, the deductions are undecided and
  the result not payable; `FamilyComposition()` states no dependant), and `PeriodInput.current_year`
  (`CurrentYearTaxFacts`) for the income beyond this employment
- Regional and municipal surtax: `PeriodFacts.regione` and `comune_belfiore`
  (omitted, the surtax is undecided and the result not payable; a code
  without a table makes the result `incomplete`)
- Prior-year income and written waivers for the substitute-tax regimes:
  `PriorYearTaxFacts`

---

## Disclaimer

Not legal or tax advice. Always verify results against official sources or a
qualified payroll professional.
