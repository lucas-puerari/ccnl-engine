# CCNL Autostrade e Trafori Concessionari

| | |
|---|---|
| **CNEL code** | `I192` |
| **Sector** | autostrade e trafori — addetti alle concessionarie autostradali |
| **Family** | `trasporti-logistica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2023-01-01 |
| **Workers** | 13,687 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 6 of 76 |

[← Contracts index](index.md)

??? note "Signatories"
    - AISCAT
    - FILT-CGIL
    - FIT-CISL
    - UILTRASPORTI

## Coverage

Derived from the capability registry. The scenario features and the ones outside the input are the same for every contract: see the [capability matrix](capability-matrix.md).

| | Core payroll path of a contract |
|---|---|
| ✅ | Every core capability is computed from bundled rules and request facts |
| ⚠️ | The contract's data leave a core capability partial: see **Limits** |

| | |
|---|---|
| **Core payroll path** | ⚠️ |
| **Limits of this contract** | base_salary |

2 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 66 verified / 93 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-01-01 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-11-29 | claude-opus-5-5 (ai) | corrected |
| 2026-12-13 | claude-opus-5-5 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-06: claude-opus-5-5"
    **Scope:** Art. 10 apprenticeship of the stesura of 5 July 2024 (pp. 20-21, OCR). Art. 32 c. 1 elements of the retribuzione (p. 54, OCR).

    - Apprentices are paid 80/85/95% over 36 months, not 100% and not by under-classification as the note claimed.
    - Apprentices accrue the level seniority increments, scaled by the apprenticeship percentage (art. 32 c. 1 a) puts them in the stipendio).

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** Minimi tabellari 2023-2025 (p. 168) and I.D.R. 2021 (p. 169) of the 5 July 2024 text, read on the page image.

    - The 2023-2024 minimums were shifted by one tranche (the 1/8/2023 amounts dated 1 January 2023, and so on) and the August tranches were missing: periods rebuilt on the printed dates 31/07/2023, 1/8/2023, 1/1/2024, 1/8/2024, 1/1/2025.
    - Cent errors on C plus, B1 plus and B plus corrected to the printed amounts.
    - I.D.R. 2021 is due from December 2021: before January 2024 it is the printed amount of the level, not zero (D 10,14, not 10,13).

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto of several illnesses, against the research of a separate model session; quote checked on the OCR of the source.

    - Added the comporto window; the pay bands of the CCNL are recorded as a limitation.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Apprentice pay (art. 6 e art. 22, PDF p. 33): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant CONTINGENZA = true: Art. 22 include contingenza e elemento differenziato 1997; gli altri elementi non vi figurano (IDR 2021 successivo, funzione separata); EDR 1991 non identificato nell’elenco art. 22.
    - apprenticeship_pct_relevant EDR_1997 = true: Art. 22 include contingenza e elemento differenziato 1997; gli altri elementi non vi figurano (IDR 2021 successivo, funzione separata); EDR 1991 non identificato nell’elenco art. 22.
    - apprenticeship_pct_relevant IND_FUNZIONE = false: Art. 22 include contingenza e elemento differenziato 1997; gli altri elementi non vi figurano (IDR 2021 successivo, funzione separata); EDR 1991 non identificato nell’elenco art. 22.
    - Clause: Per quanto concerne la retribuzione, come definita all’art. 22, la stessa sarà ero-
gata con le seguenti modalità:
    - 80% per i primi12 mesi;
    - 85% per i secondi 12 mesi;
    - 95% per i successivi mesi.

   Agli apprendisti, oltre l’indicato trattamento economico, spetta ogni altro isti-
   tuto economico — normativo, previsto dal presente c.c.n.l. per i lavoratori a
   tempo indeterminato

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** The clause on the fraction of a month of the extra-month ratei, located in the cited file by sha256.

    - Sourced: parameters.accrual_rule.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The elements the apprenticeship percentage applies to.

    - The percentage applies to the retribuzione of art. 32 c. 1 (stipendio and contingenza; the elemento differenziato 1997 in the earlier art. 22, review of 2026-11-16); the EDR 1991 and the IDR 2021 are not in it: apprenticeship_pct_relevant false, paid in full.

??? note "Review 2026-11-29: claude-opus-5-5"
    **Scope:** Art. 21 cc. 5 and 8 of the accordo of 26 June 2026 (PDF pp. 17-18, scan), as quoted in the sickness note.

    - Art. 21 c. 5: 100% for 183 (213) days and 75% for 182 (213) more within the comporto of 365 (426) days over 547 days: modelled as a cumulation with window_days, replacing the 180-day full pay.

??? note "Review 2026-11-29: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:holiday], bands[1:night_holiday], bands[2:night_shift], bands[3:night_holiday_shift].

??? note "Review 2026-12-13: claude-opus-5-5"
    **Scope:** The notice, proposed by a separate model from the signed text in force in 2026 and checked on its pages.

    - Notice article read on PDF p. 64–65: every band of the table and the resignation rule checked against the proposal; 18 bands encoded.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The tables of 2024 and 2025 are tranches of the CCNL of 18 July 2023, signed before the window: no 5% tax before August 2026.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The una tantum of the renewal of 26 June 2026, pp. 49-50, read on the page images, and art. 10 of the stesura of 5 July 2024, pp. 20-21.

    - The one-off of July 2026 was missing: 700.00 at level C for the months from July 2025 to June 2026, 60 or 70% to a part time.
    - Not a share of the hours: a part time of 20 hours takes 70%, one of 10 hours 60%.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime: art. 35, PDF p. 63, and art. 68, p. 133 (page images); artt. 67, 74, 75, 77 and 78, p. 132 and 155 to 159 (text layer).

    - The overtime hour left out 1/12 of the 13th and of the premio annuo (art. 35 c. 2).
    - The hour held the E.D.R. of 1992 and the I.D.R., which art. 74 c. 1 and art. 75 leave out.
    - No rule said that the superminimo enters the hour, and a worker with one was refused.
    - 30%, 50%, 65% and 85% match the text.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The una tantum of 26 June 2026 of the five sezioni speciali, pp. 49-50, read on the page images, and the names of the sections, p. 3 of the stesura of 5 July 2024.

    - Every worker was paid the table of sezione 1: at level C 700.00 against 339.58 in sezione 2, 433.24 in sezione 3, 477.68 in sezione 4 and none in sezione 5.
    - Sections 2 to 5 have their own minimi and clauses too (pp. 23-24 and 47-48 of the renewal, pp. 178-197 of the stesura): not read into this file, so a run of those sections is not payable.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The hour of the workers on shifts and of the part-time staff, art. 35 cc. 1, 2 and 5, p. 63, page image.

    - Overtime of a worker on shifts was over 167 and not 170, and that of a part-time worker held 1/12 of the 13th and of the premio annuo, which c. 5 leaves out: a notice said so, the amount was wrong.
    - The note to art. 35 puts cc. 1, 2, 3 and 5 aside for the companies of ACAP.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `AQ` | Livello AQ (Quadro) | € 3,430.84 | 2028-01-01 |
| `A` | Livello A | € 3,430.84 | 2028-01-01 |
| `A1` | Livello A1 | € 3,065.88 | 2028-01-01 |
| `B+` | Livello B Superiore | € 2,803.04 | 2028-01-01 |
| `B` | Livello B | € 2,700.85 | 2028-01-01 |
| `B1+` | Livello B1 Superiore | € 2,569.52 | 2028-01-01 |
| `B1` | Livello B1 | € 2,467.30 | 2028-01-01 |
| `C+` | Livello C Superiore | € 2,262.89 | 2028-01-01 |
| `C` | Livello C | € 2,160.70 | 2028-01-01 |
| `C1` | Livello C1 | € 1,970.92 | 2028-01-01 |
| `D` | Livello D | € 1,459.92 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 9 increments

| Level | Increment (monthly) |
|---|---:|
| `D` | € 24.17 |
| `C1` | € 25.49 |
| `C` | € 26.47 |
| `C+` | € 26.47 |
| `B1` | € 28.59 |
| `B1+` | € 28.59 |
| `B` | € 30.68 |
| `B+` | € 30.68 |
| `A1` | € 33.58 |
| `A` | € 36.48 |
| `AQ` | € 36.48 |

## Apprenticeship

**professionalizzante** (type: `percentage`)

Destination levels: `D`, `C1`, `C`, `C+`, `B1`, `B1+`, `B`, `B+`, `A1`, `A`, `AQ`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.80 | not applicable |
| 12 | 24 | 0.85 | not applicable |
| 24 | 36 | 0.95 | not applicable |
| 36 | end of track | 1.00 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "autostrade-trafori/apprenticeship_full_pay_passthrough · base_salary · impact yes · resolved"
    APPRENTICESHIP (Art. 10 cc. 7-8, pp. 20-21 of the stesura signed 5 July 2024): 36 months for every profile, paid 80% the first 12 months, 85% the next 12, 95% after; the renewal of 26 June 2026 does not amend art. 10.

    **Applies when:** `base_salary` applies.

    **Remediation:** Resolved: percentages of art. 10, read on 2026-11-06.

!!! warning "autostrade-trafori/sections_two_to_five_paid_as_section_one · base_salary · impact yes · open"
    SECTIONS 2 TO 5: only the una tantum of July 2026 follows the sezione speciale of the employer. The minimi, the seniority increments, the overtime, holiday and night percentages, the ferie, the extra months and the ASTRI fund of this file are those of sezione 1. At level C sezione 2 the minimo and the contingenza are 1,448.92 (renewal of 26 June 2026, p. 23), while the engine pays 2,593.63 of gross in July 2026 before the una tantum. Tables: renewal pp. 23-24 and 47-48; clauses: stesura of 5 July 2024 pp. 178-197.

    **Applies when:** `base_salary` applies.

    **Remediation:** Model the minimi and the clauses of sections 2 to 5, by EmployerProfile.subsector.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| 2023 CCNL: tranches 01/01/2023, 01/06/2023, 01/01/2024, 01/01/2025. 2026 CCNL renewal: tranches 01/08/2026, 01/01/2027, 01/08/2027, 01/01/2028. Fixed components: contingenza (frozen 1991), EDR 1991 (13m), EDR 1997 (frozen), IDR 2021 (from 01/08/2023). Research via AI-assisted extraction from AISCAT/CCNL sources. | tabella_retributiva | 2023-01-01 | [↗](https://www.aiscat.it/contratto-collettivo-autostrade-trafori) |

??? note "Coverage notes"
    CCNL I192 — Autostrade e Trafori Concessionari. Split model: paga base (minimo tabellare) + CONTINGENZA (frozen, 14m) + EDR 1991 (13m, EUR 10.33 uniform) + EDR 1997 (frozen, 14m, per-level) + IDR 2021 (14m, 2 tranches). AQ level has additional Indennità di Funzione EUR 72.30/month (14m). Seniority: 9 biennali.
    
    Contract covers two renewal periods: 2023 CCNL (01/01/2023–01/01/2025) and 2026 CCNL (01/08/2026–01/01/2028 open). Gap period 01/01/2025–01/08/2026 modeled at 2023 final-tranche values (inter-contract ultrattività).
    
    INPS: uses 2026-industria.json (TaxSector.INDUSTRIA). Divisor 167 derived from contract sources.
    
    Levels B+, B1+, C+ are parametrically derived as D × param/100 for the 2023 contract tranches (params: B+=192, B1+=176, C+=155). Verified against D values to within rounding. 2026 contract values taken from research agent sources.
    
    IDR 2021: modeled as 0.00 for 01/01/2023–01/08/2023 (element not yet established in first 2023 tranches). Period 1 values from 01/08/2023; period 2 from 01/01/2024 onwards.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 21 cc. 5, 8 (accordo 26 giugno 2026, scanned), PDF p. 17-18, https://www.filtcgil.it/images/CCNL_Filiera_AT_Accordo_rinnovo_26062026.pdf, sha256 17fb36b98ed7359b9b46111225a4cc30936fb97e8e62e6cbffbad71341bdddd7): 'per anzianità di servizio fino a 10 anni: conservazione del posto per 365 giorni e corresponsione dell'intera retribuzione per 183 giorni e del 75% di essa per altri 182 giorni; per anzianità di servizio oltre 10 anni: conservazione del posto per 426 giorni e corresponsione dell'intera retribuzione per 213 giorni e del 75% di essa per altri 213 giorni. [...] si terrà conto delle assenze complessivamente verificatesi nei 547 giorni continuativi precedenti ogni ultimo episodio morboso.' Modelled as sickness_rules.cumulation (365 or 426 days, with the pay bands, within the 547 days before the day).
    
    SICKNESS PAY BANDS (art. 21 c. 5): 100% for 183 days and 75% for 182 more (213 and 213 above 10 years of seniority), counted with the comporto over the 547 days before each last illness (sickness_rules.cumulation, bands with window_days 547).
    
    HOUR OF THE WORKERS ON SHIFTS (art. 35 c. 1): the hour is over 170 when the event states in_periodic_shift, over 167 when it does not. The companies of ACAP follow the protocol of 19 June 1976, not read: their hour is not modelled.
    

## Raw data

The contract file this page is generated from: [`agreement/autostrade-trafori.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/autostrade-trafori.json).

## Usage example

```python
--8<-- "docs/examples/agreement/autostrade-trafori/example.py"
```
