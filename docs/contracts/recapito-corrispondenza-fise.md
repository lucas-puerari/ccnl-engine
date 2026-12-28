# CCNL Recapito Corrispondenza (FISE-ARE)

| | |
|---|---|
| **CNEL code** | `K711` |
| **Sector** | Recapito corrispondenza e spedizioni |
| **Family** | `servizi-postali` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2023-11-14 |
| **Workers** | 3,105 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | not surveyed |

[← Contracts index](index.md)

??? note "Signatories"
    - FISE-ARE
    - SLC-CGIL
    - SLP-CISL
    - UILPOSTE-UIL

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ✅ |
| **Limits of this contract** | termination_notice |

1 documented simplification(s) and 1 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 44 verified / 12 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-11-14 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2026-06-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |

??? note "Review 2026-11-07: gpt-6-sol"
    **Scope:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 32 values read identically by both readings and equal to the file.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of art. 46 (12 months within the 36 before the last day).

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, easter, easter_monday, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, patron

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night_shift], bands[2:holiday], bands[3:holiday_compensatory_rest], bands[4:sunday], bands[5:rest_day].
    - Left out: travel: kind expenses_only applied by hand.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Arts. 40 and 41 of the CCNL 2010-2012 (PDF p. 41), read in the cited file by sha256; the renewals of 2015 and 2023 do not amend them.

    - Sourced: parameters.accrual_rule, with the quattordicesima apart.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 46 c. 11, Infortunio, points 1 and 2 (PDF p. 45, page image), on the pay of a work injury.

    - The file had no injury rule: the run paid the waiting days at the 60% of the law and no top-up.
    - Art. 46 gives impiegati and operai the whole pay from the first day to the recovery, out of the probation; the advance is due to the operai who ask for it.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime: art. 18, PDF p. 29 (page image); artt. 20 and 21, p. 31 (text layer); the renewal of 2023 by OCR.

    - Weekday overtime was 30%: 25%.
    - Overtime on a holiday or a rest day was 50%: 65%.
    - Overtime on a holiday at night was 70%: 75%.
    - 50% at night matches.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The months the quattordicesima accrues over, its pay and its day of payment, Art. 41 c. 2 - Quattordicesima mensilità, p. 41 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.
    - The clause names no day of the pay the quattordicesima equals ('in atto al 30 giugno' and the like are not in it): the pay of July, when it is paid from 1 July, is a declared reading. The engine took that of June.
    - Added the day of payment of the same clause, by 10 July: a year plan paid it in June.

??? note "Review 2026-12-24: gpt-6-sol"
    **Scope:** Blind reading of the clause by a separate model on the text layer of p. 41 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the clause names the twelve months, 1 July to 30 June.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.
    - Not settled by the clause: it gives no day of the pay the quattordicesima equals. Its own reading is the pay at the payment, with low confidence; the file declares the same.
    - MATCH: paid by 10 July.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1` | Livello 1 | € 2,224.51 | 2026-06-01 |
| `2` | Livello 2 | € 2,006.77 | 2026-06-01 |
| `3S` | Livello 3 Super | € 1,791.30 | 2026-06-01 |
| `3` | Livello 3 | € 1,687.29 | 2026-06-01 |
| `4` | Livello 4 | € 1,600.99 | 2026-06-01 |
| `5S` | Livello 5 Super | € 1,489.70 | 2026-06-01 |
| `5` | Livello 5 | € 1,446.71 | 2026-06-01 |
| `6` | Livello 6 | € 1,359.91 | 2026-06-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 8 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 36.15 |
| `2` | € 33.05 |
| `3S` | € 32.54 |
| `3` | € 31.50 |
| `4` | € 30.47 |
| `5S` | € 29.70 |
| `5` | € 29.44 |
| `6` | € 28.41 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

### Without monetary impact

!!! note ""
    SIMPLIFICATION: apprenticeship type and percentages not publicly available from any free source (paywalled). Modelled as apprenticeship: [] with no rules defined.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.redigo.info/2023/11/20/ccnl-recapito-corrispondenza-fise-nuove-tabelle-dal-rinnovo-di-novembre-2023/ | tabella_retributiva | 2023-11-14 | [↗](https://www.redigo.info/2023/11/20/ccnl-recapito-corrispondenza-fise-nuove-tabelle-dal-rinnovo-di-novembre-2023/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=26 | tabella_retributiva | 2023-11-14 | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=26) |

??? note "Coverage notes"
    CCNL Recapito Corrispondenza (FISE-ARE) signed 14/11/2023 by FISE-ARE, SLC-CGIL, SLP-CISL, UILPOSTE-UIL.
    
    Salary model: split — base_salary = paga tabellare + contingenza combined (rolled); EDR=10.33 as fixed_allowance. GOAL.md CCNL research confirms this structure from ilccnl.it cross-check.
    
    8 levels (1 highest, 6 lowest): 1, 2, 3S, 3, 4, 5S, 5, 6. 4 tranches: 01/02/2024, 01/09/2024, 01/07/2025, 01/06/2026. Values from redigo.info (14/11/2023 renewal article).
    
    Hourly divisor 173 confirmed from ilccnl.it cross-check (4 levels). Back-calc: 2224.51+10.33=2234.84 / 173 = 12.92 EUR/h for level 1 at Jun 2026.
    
    Additional months: 14 (tredicesima + quattordicesima) confirmed from GOAL.md research.
    
    Seniority: biennale (cadence=24), maximum 8 scatti. Per-level amounts from lavoro-economia.it (c=26), confirmed against kitech at Jun 2026 (L1=36.15, L2=33.05, L3S=32.54, L3=31.50, L4=30.47, L5S=29.70, L5=29.44, L6=28.41).
    
    Levels 1Q (Quadri), Operatore A (1650), Operatore B (1540) exist from Jun 2026 only — no prior tranche history. Not modelled to avoid open-ended periods with single-tranche data.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 46, Norme comuni c. 1, CCNL 8 febbraio 2011 (CNEL archive, PDF in base64), PDF p. 46, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/43, sha256 aaec9fe6e382a0a0c1ae7988384c34e66d6696bf2d79d21d157dbb133d8a70d5; the 2023 renewal leaves the article unchanged): 'Il diritto alla conservazione del posto viene a cessare qualora il lavoratore anche con più periodi di infermità superi in complesso i 12 mesi di assenza nell'arco di 36 mesi consecutivi. A tal fine si procede al cumulo dei periodi di assenza per malattie verificatesi nell'arco temporale degli ultimi 36 mesi che precedono l'ultimo giorno d'assenza per malattia.' Modelled as sickness_rules.comporto_windows (365 days within 36 months).
    

## Raw data

The contract file this page is generated from: [`agreement/recapito-corrispondenza-fise.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/recapito-corrispondenza-fise.json).

## Usage example

```python
--8<-- "docs/examples/agreement/recapito-corrispondenza-fise/example.py"
```
