# CCNL per i dipendenti dalle aziende di lavorazione della foglia di tabacco secco allo stato sciolto

| | |
|---|---|
| **CNEL code** | `E042` |
| **Sector** | lavorazione foglia di tabacco |
| **Family** | `alimentare` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-07-02 |
| **Workers** | 243 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 11 of 83 |

[← Contracts index](index.md)

??? note "Signatories"
    - APTI
    - FLAI-CGIL
    - FAI-CISL
    - UILA-UIL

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
| **Extraction method** | 🧑 Manual | How the values were read from the sources |
| **Rule provenance** | 48 verified / 25 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-07-02 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-09-18 | maintainer (human) | flagged |
| 2026-10-17 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-09-18: maintainer"
    **Scope:** Whole file. The values checked were not recorded.

    - The review recorded no list of the documents it read.
    - Confidence set to needs_review: values to re-check.

??? note "Review 2026-10-17: claude-opus-5-5"
    **Scope:** The minimi of the nine categories against Allegato A of the accordo di rinnovo of 2 July 2025.

    - Allegato A (p. 13 of the signed scan, read by OCR and on the page image): the 36 minimi of the nine categories from January 2025 to January 2028 match the file (3°B from 1/1/2027 is printed '1420,1').
    - The ruleset names this source, published by UILA-UIL, a signatory: source_type contracting_party instead of estimated.
    - The contingenza and EDR of each category (18 rules) are not in the accordo and stay assumed.

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Articolo 33 - 13a e 14a MENSILITÀ (p. 43): "il lavoratore non in prova ha diritto a tanti dodicesimi dell’ammontare della 13a e della 14a mensilità per quanti sono i mesi interi di servizio prestati. Le frazioni di mese superiori a 15 giorni saranno calcolate come mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** Art. 34 operai of the 2 July 2025 renewal, read on the page image, against the research of a separate model session.

    - The file had no sickness rule; the operai rule is added (100% from day 1 to day 180, comporto 180 days).
    - The renewal strikes 'netta' from the main clause: the separate research quoted it as net, the image shows it struck; the gross basis is used.

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** Art. 34 impiegati of the CCNL 2021-2024 (p. 45), kept by the 2025 renewal.

    - Added work_rules.sickness_rules_by_category for impiegati and quadri.

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** Art. 6 (apprentices) and art. 34 (impiegati a tempo indeterminato) of the CCNL 2021-2024, kept by the 2025 renewal.

    - Added work_rules.apprentice_sickness_rules (50% for 180 days a year).
    - The impiegati and quadri rule covers only permanent contracts (permanent_only).

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 6 (apprentices) and Art. 34 (comporto extensions) of the 2 July 2025 renewal, read on the page images of p. 4 and p. 8-9.

    - The renewal raises the apprentice sickness treatment of Art. 6 from 50% to 100% of the normal pay; the file kept 50% and said the renewal left it unchanged.
    - The serious-illness and L. 68/99 comporto extensions are unpaid: the sickness_rules limitation is narrowed to the life-saving therapy days.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 6 table of durations and the level 5 sentence, CCNL 2021-2024 p. 23, kept by the 2025 renewal.

    - Destination level 5 had no apprenticeship track; added the 24-month track (level 6 for 6 months, then level 5).

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:holiday], bands[2:rest_day], bands[3:sunday], bands[4:night_shift], none.shift_work.
    - Left out: travel: kind share applied by hand.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Readings the texts leave open, settled by the maintainer decisions of 2026-12-05: edr_unsourced.

    - The EDR is that of the Protocollo interconfederale of 31 July 1992 (lire 20,000, 10,33 euro), as the tables in use show it (maintainer decision of 2026-12-05).

??? note "Review 2026-12-16: claude-opus-5-5"
    **Scope:** The notice of art. 39 and the categories of level 3B (art. 12) against the signed CCNL 2021-2024, and the renewal of 2 July 2025 for changes to art. 39.

    - Art. 39 (PDF p. 47): operai one week from any day; impiegati 2, 3, 4 months, the same on resignation, from the middle or the end of the month.
    - Corrected: level 3B named only impiegato; art. 12 profile B lists operai too, so the level names no category.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 34, impiegati, of the CCNL 2021-2024 (PDF p. 45): the seniority of the third band.

    - Corrected: 'da 5 a 10 anni' and 'di oltre 10 anni': 121 to 120 months; the band from 5 years was already at 60.
    - The higher band was granted up to a month late: completed months are counted, so the seniority exceeds N years from 12 x N.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The holidays paid on a Sunday: Articolo 16 - Riposo settimanale e giorni festivi; Articolo 15, PDF p. 31, 34-35.

    - Art. 16 lists the 'Festa del S. Patrono del luogo' and pays 'una delle sopraddette giornate festive' on a Sunday a 26th.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** 4 October in the list of the holidays, text 2025-2028 of the renewal of 2 July 2025, PDF p. 35.

    - 4 October searched on 23 December 2026: the text 2025-2028 of the renewal of 2 July 2025 (PDF p. 35, sha256 b52fa670...) has a closed list of holidays without it.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Arts. 6 (PDF pp. 23-24) and 12 (pp. 27-30) of the text 2025-2028, read on the images of the pages.

    - The apprentices counted A and B of categories 4 and 3 as two levels. The scale has seven categories and the table of art. 6 has one row for level 4 and one for level 3.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The overtime bands and the hourly base: arts. 16 and 17 (PDF pp. 35-37) and 24 and 25 (PDF p. 39) of the text 2025-2028, page images of pp. 36 and 39; arts. 16 and 23 (pp. 27 and 29) of the text 2017-2020.

    - The hourly base left out the contingenza: art. 24 lists it with the minimo and the seniority.
    - The four rates are confirmed: 30%, 45%, 50% and 55%.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `1S` | Categoria Super — funzioni direttive di particolare rilievo | € 2,271.18 | 2028-01-01 |
| `1` | 1a Categoria — funzioni direttive amministrative o tecniche | € 2,106.68 | 2028-01-01 |
| `2` | 2a Categoria — funzioni di concetto con coordinamento | € 1,847.04 | 2028-01-01 |
| `3A` | 3a Categoria A — compiti esecutivi tecnici o amministrativi con iniziativa | € 1,625.55 | 2028-01-01 |
| `3B` | 3a Categoria B — compiti esecutivi tecnici o amministrativi | € 1,462.16 | 2028-01-01 |
| `4A` | 4a Categoria A — qualificazione per il processo di lavorazione del tabacco | € 1,334.90 | 2028-01-01 |
| `4B` | 4a Categoria B — conoscenze tecnico-pratiche di controllo o produzione | € 1,279.29 | 2028-01-01 |
| `5` | 5a Categoria — mansioni operative standard | € 1,242.28 | 2028-01-01 |
| `6` | 6a Categoria — mansioni semplici di prima assunzione | € 1,115.90 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1S` | € 17.00 |
| `1` | € 17.00 |
| `2` | € 15.00 |
| `3A` | € 14.00 |
| `3B` | € 13.00 |
| `4A` | € 12.00 |
| `4B` | € 12.00 |
| `5` | € 11.00 |
| `6` | € 10.00 |

## Apprenticeship

**apprendistato professionalizzante (livello 4B)** (type: `under_classification`)

Destination levels: `4B`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 2 |
| 10 | 22 | not applicable | 1 |
| 22 | end of track | not applicable | 0 |

**apprendistato professionalizzante (livello 4A)** (type: `under_classification`)

Destination levels: `4A`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 3 |
| 10 | 22 | not applicable | 2 |
| 22 | end of track | not applicable | 0 |

**apprendistato professionalizzante (livello 3B)** (type: `under_classification`)

Destination levels: `3B`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 3 |
| 10 | 22 | not applicable | 1 |
| 22 | end of track | not applicable | 0 |

**apprendistato professionalizzante (livello 3A)** (type: `under_classification`)

Destination levels: `3A`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 4 |
| 10 | 22 | not applicable | 2 |
| 22 | end of track | not applicable | 0 |

**apprendistato professionalizzante (livello 2)** (type: `under_classification`)

Destination levels: `2`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 3 |
| 10 | 22 | not applicable | 1 |
| 22 | end of track | not applicable | 0 |

**apprendistato professionalizzante (livello 1)** (type: `under_classification`)

Destination levels: `1`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 2 |
| 10 | 20 | not applicable | 1 |
| 20 | end of track | not applicable | 0 |

**apprendistato professionalizzante (livello 5)** (type: `under_classification`)

Destination levels: `5`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | not applicable | 1 |
| 6 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| CCNL Tabacco Lavorazione foglia 2025-2028 — Accordo 02/07/2025 | altro | — | [↗](https://www.uila.eu/web/wp-content/uploads/2022/04/Accordo-rinnovo-ccnl-nazionale-tabacco-sciolto-2025-2028-02-07-25.pdf) |
| CCNL Tabacco (Lavorazione) — lavoro-economia.it | tabella_retributiva | — | [↗](https://www.lavoro-economia.it/ccnl/ccnl.aspx?c=25) |

??? note "Coverage notes"
    SALARY MODEL: split. base_salary = minimo tabellare (4 tranches: +60 at 4A on 01/01/2025, +50 on 01/01/2026, +50 on 01/01/2027, +40 on 01/01/2028). 50/50 parametric formula verified against published Allegato A table.
    
    CONTINGENZA: per-level amounts frozen at 01/11/1991 (Allegato B, CCNL 2021). EDR 10.33 EUR uniform for all levels (Accordo Interconfederale 31/07/1992).
    
    APPRENTICESHIP (Art. 6): under_classification for destinations 2, 3A, 3B, 4A, 4B (36 months, 10/12/14), level 1 (36 months, 10/10/16) and level 5 (24 months: level 6 for the first 6 months, level 5 from the second period). Level 1S is not an apprenticeship destination. The levels below are counted on the seven categories of art. 12: A and B of categories 4 and 3 are one level each, paid at A where the category is the lower one; the other readings and their amounts are in the provenance of the tracks.
    
    APPRENTICE SENIORITY (Art. 6, p. 23 of the CCNL 2021-2024): a third of the apprenticeship counts for the aumenti periodici of the confirmed apprentice; no increment during it (seniority_increments.apprentice_amount 0.00).
    
    SICKNESS (Art. 34, renewal 2 July 2025 p. 8-9, CCNL 2021-2024 p. 44-45): modelled the operai rule (100% of the retribuzione normale from day 1 to day 180, comporto 180 days), the permanent impiegati and quadri rule (12 months, full and half stipendio 4+4, 5+5 or 6+6 months by seniority, interruptions summed unless one year apart) and the apprentices' 100% of the normal pay for at most 6 months a year (art. 6 as amended by the renewal). The serious-illness extension of the fixed operai to 12 months and the +90 days for certified disability (L. 68/99) keep the job 'senza corresponsione della retribuzione': they change no amount of the payslip. The certified life-saving therapy days are left out of the comporto ('non sono considerati ed inclusi ... ai fini del computo dei periodi di comporto', CCNL 2021-2024 p. 45): the operai are paid 'fino al termine massimo del 180° giorno di malattia', a count of sick days the clause does not touch, so for them it keeps the job without pay. For the impiegati those days leave the comporto only: the full and half stipendio months count every sick day, therapy included, as the clause speaks of the comporto alone (maintainer's decision of 2026-11-29). The sentence 'per le malattie che superano i sei giorni ... 100% della retribuzione normale netta anche per i giorni di carenza' was left unchanged by the renewal, while the main clause dropped 'netta': the gross basis of the main clause is used.
    
    TERMINATION NOTICE: art. 39, operai one week and impiegati 2, 3, 4 months by service, the same on resignation. Level 3B holds impiegati and operai: the worker's category (Employment.category) selects the ladder.
    
    SENIORITY: cadence 24 months, maximum 5 scatti. Amounts from Article 32 of the 2025 renewal. Operai amounts roughly doubled vs 2021 CCNL (4A/B: 5.68->12.00, 5: 5.42->11.00, 6: 5.16->10.00).
    
    EDR 10.33 a month on every level (the elemento distinto della retribuzione of the Protocollo of 31 July 1992, lire 20,000): kept as the salary tables in use show it, but no signed text of the CCNL, of its renewals or of the parties' tables quantifies it, and art. 23 lists only minimo, contingenza and scatti. The EDR is that of the Protocollo interconfederale of 31 July 1992 (lire 20,000, 10,33 euro), as the tables in use show it (maintainer decision of 2026-12-05).
    

## Raw data

The contract file this page is generated from: [`agreement/tabacco-apti.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/tabacco-apti.json).

## Usage example

```python
--8<-- "docs/examples/agreement/tabacco-apti/example.py"
```
