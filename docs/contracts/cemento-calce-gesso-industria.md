# CCNL Cemento, Calce e Gesso — Industria (Federbeton)

| | |
|---|---|
| **CNEL code** | `F032` |
| **Sector** | industria del cemento calce e gesso |
| **Family** | `materiali-estrattive` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-05-08 |
| **Workers** | 9,963 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 12 of 167 |

[← Contracts index](index.md)

??? note "Signatories"
    - Federbeton
    - FILLEA-CGIL
    - FILCA-CISL
    - FENEAL-UIL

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

0 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 68 verified / 31 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-05-08 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-10-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 49 - Tredicesima mensilita' o gratifica natalizia (p. 141): "Agli effetti di cui sopra la frazione di mese non superiore a 15 giorni non va considerata, mentre va considerata come mese intero la frazione di mese superiore ai 15 giorni.". Match: more_than 15.

??? note "Review 2026-11-01: claude-opus-5-5"
    **Scope:** The notice clause (Art. 76, Preavviso di licenziamento e di dimissioni, p. 184-185).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 69 values found verbatim on the cited pages and marked verified; 4 left as they were (derived or not on a text page).

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 01-01, 01-06, 04-25, 05-01, 06-02, 08-15, 11-01, 11-04, 12-08, 12-25, 12-26, easter_monday, patron; divisor 26

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Whether and how apprentices accrue seniority increments.

    - Art. 25 (CCNL 8 May 2025, PDF p. 62): the apprentice is paid the minimum (minimo tabellare, ex contingenza, EDR) of the level of each period, without increments; for a worker kept on, the apprenticeship counts in the seniority for every institute.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, supplements, overtime by category, shifts and trasferta.

    - Art. 71 (PDF pp. 173-174): the table from 2023, operai / intermedi / impiegati; the overtime bands held the impiegati column for everyone and now split operai (60%, 60%, 70%) and impiegati (75%, 75%, 100%); 30% to the night guardiania.
    - Art. 70 (PDF p. 116): shifts, night 42%, day 5.5% to 7% by date; art. 75 (PDF pp. 181-182): trasferta 22% / 10% of 8/175 of the monthly pay.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Annual leave, art. 46.

    - The bundle gave 20 days at every seniority; art. 46 adds 2 days beyond 15 years.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Sickness pay and comporto, art. 55.

    - The bundle paid 100% for the whole 420-day comporto of one episode; art. 55 pays 8 months in full and 4 at half, summing the episodes within 30 months.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Arts. 29 B and 44 of the CCNL 2025 (PDF pp. 105 and 135), the indennità di funzione.

    - The bundle paid the 41.32 indennità di funzione to every AD3 worker; arts. 29 B and 44 pay it to the quadri only, a subset of the third level of the area direttiva. Now role 'quadro'.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 44 of the CCNL of 8 May 2025 (PDF pp. 133-135), the minimi of every level at the four dates and their start dates.

    - Every cell of the minimi table matches, AE1 with the superminimo collettivo of 7.75 (p. 135); each tranche is the minimo before it plus the increase of p. 133.
    - The increases table dates the second and third tranches 01/12/2026 and 01/12/2027, the minimi table 01/10/2026 and 01/10/2027. Maintainer decision of 2026-12-19 (general criterion: worker-favourable reading): October, as the bundle had; the press of the renewal gives 1 October too.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Arts. 76 and 50 (PDF pp. 185 and 141-142): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the 13th: the rateo rests on the civil code. The amount does not change.
    - tfr_base was unset, as if the text were silent: the CCNL lists the TFR pay without the indemnity. It stays out of the base.

??? note "Review 2026-12-23: gpt-6-sol"
    **Scope:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given.
    - Confirmed: one sentence of art. 76 measures the debt of either party, and the TFR list of art. 50 is closed ('esclusivamente') and leaves the indemnity out.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `AD3` | Area Direttiva 3 — Quadro con responsabilita direttive superiori (Art. 2095 c.c.) | € 2,710.23 | 2027-10-01 |
| `AD2` | Area Direttiva 2 — Lavoratori con funzioni direttive di secondo livello | € 2,426.28 | 2027-10-01 |
| `AD1` | Area Direttiva 1 — Lavoratori con funzioni direttive di primo livello | € 2,219.77 | 2027-10-01 |
| `AC3` | Area Concettuale 3 — Lavoratori con responsabilita di coordinamento complesso | € 2,103.67 | 2027-10-01 |
| `AC2` | Area Concettuale 2 — Lavoratori con elevata autonomia e responsabilita funzionale | € 2,026.26 | 2027-10-01 |
| `AC1` | Area Concettuale 1 — Lavoratori con funzioni di natura concettuale e autonomia decisionale | € 1,922.99 | 2027-10-01 |
| `AS3` | Area Specialistica 3 — Lavoratori altamente specializzati o con funzioni di riferimento | € 1,806.82 | 2027-10-01 |
| `AS2` | Area Specialistica 2 — Lavoratori specializzati con autonomia operativa | € 1,729.41 | 2027-10-01 |
| `AS1` | Area Specialistica 1 — Lavoratori specializzati con competenze tecniche | € 1,664.89 | 2027-10-01 |
| `AQ2` | Area Qualificata 2 — Lavoratori con qualifica professionale specializzata | € 1,561.62 | 2027-10-01 |
| `AQ1` | Area Qualificata 1 — Lavoratori con qualifica professionale di base | € 1,497.04 | 2027-10-01 |
| `AE1` | Area Esecutiva 1 — Lavoratori addetti a mansioni esecutive semplici | € 1,299.90 | 2027-10-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `AE1` | € 7.70 |
| `AQ1` | € 8.30 |
| `AQ2` | € 8.50 |
| `AS1` | € 8.90 |
| `AS2` | € 9.10 |
| `AS3` | € 9.30 |
| `AC1` | € 9.80 |
| `AC2` | € 10.70 |
| `AC3` | € 11.00 |
| `AD1` | € 11.50 |
| `AD2` | € 13.00 |
| `AD3` | € 14.80 |

## Apprenticeship

**professionalizzante_24_mesi** (type: `under_classification`)

Destination levels: `AQ2`, `AS1`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 2 |
| 12 | end of track | not applicable | 1 |

**professionalizzante_tre_periodi** (type: `under_classification`)

Destination levels: `AS2`, `AS3`, `AC1`, `AC2`, `AC3`, `AD1`, `AD2`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 2 |
| 12 | 24 | not applicable | 1 |
| 24 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.fenealuil.it/wp-content/uploads/2026/02/CEMENTO_STAMPA-CCNL_2025-NO-UGL.pdf | altro | 2025-05-08 | [↗](https://www.fenealuil.it/wp-content/uploads/2026/02/CEMENTO_STAMPA-CCNL_2025-NO-UGL.pdf) |

??? note "Coverage notes"
    CCNL signed 08/05/2025, valid 01/01/2025-31/12/2027 (Federbeton+FILLEA-CGIL+FILCA-CISL+FENEAL-UIL). Source: official PDF 248 pages.
    
    SPLIT model: paga base (Art. 44) + contingenza frozen Nov 1991 (Art. 45) + EDR 10.33 EUR all levels. Three separate components; only paga base changes at each tranche.
    
    PRE-RENEWAL RECOVERY: a +120 EUR recovery (at param 140 reference) was granted in Dec 2024, prior to the May 2025 renewal. The 31/12/2024 column already includes this recovery. Engine models from this base forward.
    
    TRANCHE AMOUNTS (Art. 44): increases proportional to param indices. Reference param=140 (AS3): +60 EUR (01/10/2025), +60 EUR (01/10/2026), +55 EUR (01/10/2027). All-level amounts confirmed from the PDF.
    
    AREA DIRETTIVA 3 (AD3, Quadro): indennita di funzione +41.32 EUR/month (Art. 15). Modelled as INDENNITA_FUNZIONE fixed allowance, months_per_year=13.
    
    AREA ESECUTIVA 1 (AE1): superminimum collettivo di gruppo +7.75 EUR/month treated as paga base for contractual purposes (Art. 44). Added to paga base values in this file.
    
    SENIORITY (Art. 48): 5 biennali (24-month) scatti. Per-level EUR amounts confirmed from Art. 48 of the PDF.
    
    ADDITIONAL MONTHS: 13 (tredicesima only).
    
    HOURLY DIVISOR: 175.
    
    APPRENTICE SENIORITY (art. 25, CCNL 8 May 2025, PDF p. 62): in each period the apprentice is paid the 'retribuzione corrispondente a quella minima contrattuale (minimo tabellare, ex indennità di contingenza e EDR)' of the level, without increments (apprentice_amount 0); 'il periodo di apprendistato, per il lavoratore confermato a tempo indeterminato, verrà computato nell’anzianità di servizio [...] ai fini di tutti gli istituti' (apprenticeship_credit_share 1).
    
    COMPORTO OF SEVERAL ILLNESSES (art. 55, PDF p. 148-149, https://www.fenealuil.it/wp-content/uploads/2026/02/CEMENTO_STAMPA-CCNL_2025-NO-UGL.pdf, sha256 0577ad1f914031470abf63b59ffc33b0eff779311bbe10fe670a28b3b0823f97): 'il lavoratore non in prova ha diritto alla conservazione del posto per un periodo complessivo di 14 mesi di calendario, raggiunti anche con più periodi di assenza, nell'ambito dei 30 mesi di calendario immediatamente precedenti.' Modelled as sickness_rules.comporto_windows: 426 days within the 30 months before the day; 14 months as 426 days (x 365/12).
    

## Raw data

The contract file this page is generated from: [`agreement/cemento-calce-gesso-industria.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/cemento-calce-gesso-industria.json).

## Usage example

```python
--8<-- "docs/examples/agreement/cemento-calce-gesso-industria/example.py"
```
