# CCNL Trasporto a Fune (Funivie Terrestri ed Aeree) - ANEF

| | |
|---|---|
| **CNEL code** | `I911` |
| **Sector** | Trasporto a fune |
| **Family** | `trasporti-logistica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-05-16 |
| **Workers** | 6,364 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 6 of 102 |

[← Contracts index](index.md)

??? note "Signatories"
    - ANEF
    - FILT-CGIL
    - FIT-CISL
    - UILTRASPORTI
    - SAVT

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ✅ |
| **Limits of this contract** | — |

1 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 43 verified / 12 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-05-16 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-03-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-05 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-17 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-05: claude-opus-5-5"
    **Scope:** The Quadri function allowance of Art. 5 (PDF p. 15) of the 2025 coordinated text, text layer, and Art. 5 c. 3 of the 2019 text (p. 13).

    - Art. 5 c. 3: EUR 118.79 a month to the workers of levels I super and I recognised in writing as Quadri, not absorbed by an individual superminimo; unchanged by the renewals of 19 July 2022 and 16 May 2025.

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 42 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Open limitations claimed to be no longer gaps: one session read the clauses and the data, a second independent session checked the claim.

    - quadri_function_allowance: Art. 5(1),(3) pays EUR 118.79 monthly to employer-recognised quadri of levels I super and I, without absorbing an individual superminimo or prejudicing second-level payments. funivie-anef.json already defines IND_FUNZIONE_QUADRO on both 1S and 1 at 118.79/month with role='quadro'

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Transitional seniority rule of art. 19 and Allegato 3.1 against the research of a separate model session; text layer of the source.

    - Only the increment maturing on 30 April 2016 keeps the Allegato 3.1 amount; the caller states it as an earned increment.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.
    - Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; bands[2:rest_day]: quote skipped; bands[3:sunday]: quote skipped; bands[4:sunday]: quote skipped; none.shift_work: skipped.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:rest_day], none.shift_work.
    - Left out: bands[3:sunday]: more sunday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; travel: kind expenses_only applied by hand.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Arts. 14, 18 and 26 of the CCNL of 6 June 2019 (CNEL 105982, text layer) by sha256; the renewal of 19 July 2022 (CNEL 153559, OCR) does not amend them.

    - Night and holiday bands computed; the holidays on the rest day and 4 November.

??? note "Review 2026-12-17: claude-opus-5-5"
    **Scope:** Art. 34 of the coordinated text (p. 34) by sha256 and art. 10 of RDL 13 novembre 1924 n. 1825 on Normattiva, for work_rules.notice.

    - Art. 34 c. 1 bands encoded; the RDL art. 10 terms added for dismissed impiegati and quadri by the worker-favourable reading the maintainer chose on 2026-12-17; the c. 2 exemption left to the caller.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime: art. 14, PDF p. 26 (page image); artt. 18 and 26, p. 27 and 29 (text layer).

    - 20% and 50% match the text; the source was a company summary.
    - No rule said that the assegni personali enter the hour, and a worker with one was refused: art. 18 c. 2 d holds them.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1S` | 1° livello Super (parametro 210) | € 2,410.99 | 2028-03-01 |
| `1` | 1° livello (parametro 195) | € 2,238.88 | 2028-03-01 |
| `2` | 2° livello (parametro 176) | € 2,020.97 | 2028-03-01 |
| `3` | 3° livello (parametro 160) | € 1,836.94 | 2028-03-01 |
| `4` | 4° livello (parametro 145) | € 1,664.59 | 2028-03-01 |
| `5` | 5° livello (parametro 130) | € 1,492.75 | 2028-03-01 |
| `6` | 6° livello (parametro 120) | € 1,377.94 | 2028-03-01 |
| `7` | 7° livello (parametro 100) | € 1,148.35 | 2028-03-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1S` | € 70.00 |
| `1` | € 65.00 |
| `2` | € 60.00 |
| `3` | € 55.00 |
| `4` | € 50.00 |
| `5` | € 45.00 |
| `6` | € 40.00 |
| `7` | € 35.00 |

## Apprenticeship

**professionalizzante** (type: `under_classification`)

Destination levels: `1`, `2`, `3`, `4`, `5`, `6`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 24 | not applicable | 1 |
| 24 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "funivie-anef/pre_2016_seniority_cohort · seniority · impact yes · resolved"
    SENIORITY OF THE STAFF IN SERVICE ON 30 APRIL 2016 (art. 19 norma transitoria, PDF p. 28, and Allegato 3.1, PDF p. 49, https://www.fitcisl.org/wp-content/uploads/2025/10/CCNL-Impianti-a-Fune-testo-unico-coordinato.pdf, sha256 24f5d87b3468ae8a25bb494f42cf3431764d1740e4cf4b5b3525c573cee62482): 'Al personale in forza al 30 aprile 2016 sarà riconosciuto lo scatto di anzianità - in corso di maturazione - nel valore economico previsto dalla tabella allegata (All. 3.1), anche in caso di passaggi di livello'; the later increments follow Allegato 3. Allegato 3.1: 1S 81.00, 1 75.00, 2 68.00, 3 62.00, 4 56.00, 5 50.00, 6 47.00, 7 39.00. The data pays Allegato 3; for such a worker the caller states the increment matured at the Allegato 3.1 amount as Employment EarnedIncrements.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved: art. 19 and Allegato 3.1 read on 2026-11-15; the 3.1 increment is a worker fact (EarnedIncrements).

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.funiviearabba.it/wp-content/uploads/2025/12/Sintesi-CCNL-ANEF.pdf | altro | 2025-05-16 | [↗](https://www.funiviearabba.it/wp-content/uploads/2025/12/Sintesi-CCNL-ANEF.pdf) |

??? note "Coverage notes"
    Salary model: split. base_salary = paga base (Allegato 1). fixed_allowances = contingenza (per-level, Allegato 2). No EDR: ilccnl.it Oct-2025 table shows Terzo Elemento = 0.00; totals confirm base + contingenza only (e.g. 2179.27 + 528.67 = 2707.94).
    
    8 livelli retributivi (parametri 210/195/176/160/145/130/120/100 per Art. 18). Sintesi: '8 categorie professionali e altrettanti livelli retributivi'.
    
    Hourly divisor 173 from Art. 18 of the 2025 CCNL text (confirmed thaler.it and lavoro-economia.it).
    
    Additional months: 14 (tredicesima natalizia + quattordicesima luglio, confirmed thaler.it and lavoro-economia.it).
    
    Seniority from Allegato 3 (new-hire amounts, biennale cadence, max 5 scatti). Double-sourced: ilccnl.it Oct-2025 column confirms 1S=70, 1=65, 2=60, 3=55. Allegato 3.1 (pre-30/04/2016 cohort grandfathered amounts) not modelled.
    
    Tranche dates (Allegato 1): 2025-05-01, 2025-10-01, 2027-03-01, 2028-03-01.
    
    Headcount not verified; no CNEL/ADAPT figure located for I911. INPS-CNEL mapping: I911.
    
    tax_sector=industria: ANEF funivie operators are classified under ATECO H (trasporti) which INPS maps to the industria contribution table. No dedicated 'funivie' or 'trasporto-fune' TaxSector exists in the engine enum; industria is the correct proxy for this transport-infrastructure category.
    
    Apprenticeship destinations limited to levels 1-6. Level 1S excluded: Quadro status per L. 190/1985 is a person-status designation acquired through individual deed, not a contractually defined apprenticeship destination.
    
    APPRENTICE SENIORITY (Art. 11 c. 13, p. 20 of the CCNL Impianti a fune, testo unico coordinato, https://www.fitcisl.org/wp-content/uploads/2025/10/CCNL-Impianti-a-Fune-testo-unico-coordinato.pdf, sha256 24f5d87b3468ae8a25bb494f42cf3431764d1740e4cf4b5b3525c573cee62482): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche con riferimento agli aumenti periodici di anzianità che saranno corrisposti nelle misure previste dal livello di appartenenza': seniority_increments.apprentice_level_amount.
    
    TERMINATION NOTICE (art. 34, derived): the CCNL bands of 60, 30 and 15 days, and for a dismissed impiegato or quadro the longer RDL 1825/1924 art. 10 terms by category and service, levels I super-I, II-III and IV-VII read as its three categories (maintainer decision of 2026-12-17, until the legal check). A dismissal needs Employment.category. The art. 34 c. 2 exemption of a resignation during a protected absence is the caller's: state NoticeIndemnityEvent.withheld_from_worker False.
    

## Raw data

The contract file this page is generated from: [`agreement/funivie-anef.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/funivie-anef.json).

## Usage example

```python
--8<-- "docs/examples/agreement/funivie-anef/example.py"
```
