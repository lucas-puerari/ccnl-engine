# CCNL per i lavoratori dell'industria conciaria (UNIC)

| | |
|---|---|
| **CNEL code** | `B101` |
| **Sector** | industria |
| **Family** | `pelli-calzature` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-03-07 |
| **Workers** | 19,318 |
| **Ruleset version** | `2026.1` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 9 of 147 |

[← Contracts index](index.md)

??? note "Signatories"
    - UNIC
    - FILCTEM-CGIL
    - FEMCA-CISL
    - UILTEC-UIL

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
| **Rule provenance** | 70 verified / 1 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-03-07 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2026-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-10 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-11 | claude-opus-5-5 (ai) | corrected |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-10-12 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-10 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-13 | gpt-6-sol (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | flagged |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-10: claude-opus-5-5"
    **Scope:** Whole file. The values checked were not recorded; no value was marked verified.

    - The review recorded no list of the documents it read.

??? note "Review 2026-10-11: claude-opus-5-5"
    **Scope:** Every payable rule of the file (98 records) read again in the signed texts: the renewal of 7 March 2024 and the CCNL testo definitivo of 21 January 2021 deposited at CNEL (B101), which the 2024 renewal leaves unchanged for these articles.

    - 96 records match their source and are verified; the two corrected rules below are verified too. The 34 records that cited the mysolution.it summary sheet now cite the CNEL testo definitivo. Pages are physical PDF pages (the printed page of the CNEL text is two lower).
    - Corrected: the leave tiers of Art. 42 start after the 10th and the 15th year (120 and 180 months), not 132 and 192.
    - Corrected: Art. 51 b) deducts unworked hours by the ratio 173 / working hours of the month, and Art. 50 keeps 1/25 for Sunday holidays, so the absence rule is by_month_hours instead of by_25.
    - Not modelled, each underpaying: night overtime after the first hour (76%), the 25% and 35% bands for daytime overtime beyond 48 hours, and the sickness tiers of 10 and 12 months for longer service.
    - The IND_FUNZIONE clause is Art. 46 g), not Art. 47.
    - No renewal signed after 7 March 2024; the contract expired on 30 June 2026 and a renewal is under negotiation.

??? note "Review 2026-10-12: claude-opus-5-5"
    **Scope:** Overtime bands of art. 35 and the sickness rule of art. 60, follow-ups of the review of 2026-10-11.

    - Overtime: the 25% (49th weekly hour), 35% (beyond) and 76% (night after the first hour) bands were missing; added, the night threshold read per day.
    - Sickness: only the band up to 3 years was modelled, per episode and on the gross pay; now three seniority bands within 36 months, on the net pay, with the restart after 4 months without sickness (derived: months of 30 days, band edges read on completed months).

??? note "Review 2026-10-12: claude-opus-5-5"
    **Scope:** Special cases of the comporto (art. 60 B as rewritten on 7 March 2024).

    - The longer comporto of the malattie invalidanti (+2, +3, +4 months) and the hospital stays over 5 days left out of the comporto (60 days at most) are now modelled; the restart from the 16th day of a hospital stay and the periodic checks stay a limitation.

??? note "Review 2026-10-12: claude-opus-5-5"
    **Scope:** Restart of the sickness treatment from the 16th day of a hospital stay (art. 60 C).

    - From the 16th day of a hospital stay the treatment starts anew (full pay again): modelled with hospital_restart_day 16.

??? note "Review 2026-10-12: claude-opus-5-5"
    **Scope:** Restart 12 months after the end of the full pay and periodic checks (art. 60).

    - The last special cases of art. 60 are modelled: the restart 12 months after the full pay ended and the periodic checks out of the comporto; the limitation sickness_special_cases is closed.

??? note "Review 2026-11-01: claude-opus-5-5"
    **Scope:** The notice clause (Art. 83 (preavviso); Art. 26 (classificazione), PDF p. 51, p. 88).

    - Notice bands by level, category and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Data fixes proposed by one session from the signed text and confirmed by a second independent session.

    - Closed rol_not_accrued.

??? note "Review 2026-11-10: claude-opus-5-5"
    **Scope:** Art. 31 b) and Art. 35 weekly weekday overtime bands, CNEL B101 PDF physical pp. 56, 58.

    - The 25% band begins after 48 actual weekly hours and the 35% band after 49. The first eight overtime hours follow the 40-hour weekly standard; night daily tiers are not split by the weekly resolver.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night], bands[2:holiday], bands[3:rest_day], bands[4:sunday], bands[5:day_shift], bands[6:night_shift], bands[7:night_holiday_shift], bands[8:night_holiday_shift_compensatory_rest].
    - Art. 54 (PDF pp. 70-71): the trasferta allowance as a share of the daily pay, 50% over 12 hours, 35% after a month, 20% after two months or for habitual travel, reduced without an overnight stay; out of every institute.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The overtime tiers of art. 35 against the engine's handling of weekly and daily tiers.

    - The weekly and daily tiers are all in the overtime bands; the engine splits the weekly ones from weekly_hours_before and flags overtime_tier_not_applied when a tier cannot be placed, as for Federmeccanica. The CCNL limitation described that run-level behaviour, not a missing rule: turned into an info note.

??? note "Review 2026-12-13: gpt-6-sol"
    **Scope:** Independent recheck, by a separate model, of the values the same-process reviews from 24 October 2026 checked: Art. 31 b) and Art. 35 weekly weekday overtime bands, CNEL B101 PDF physical pp. 56, 58.

    - R1 (2026-11-10-ai-weekly-overtime) — **MATCH**: 15% weekly hours 41–48, 25% hour 49, 35% from hour 50; CNEL SHA-256 matches; 2024–2026 renewal does not modify these clauses. Night per-day interpretation in the same array is **UNVERIFIABLE** (outside R1's weekly scope).

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** The daily hour threshold of the overtime bands: which hours of the day it counts.

    - Art. 35 row 8 (p. 58) pays night overtime 61% '1a ora' and 76% 'ore successive' without saying over what the first hour is counted. The daily count of the review that added the band is kept and the engine now applies it; the possible weekly count is recorded in the provenance as the alternative.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Previmoda: art. 56 of the CCNL of 21 January 2021 (PDF pp. 72-73), which the renewal of 7 March 2024 does not touch (read by OCR), with the enrolment fee of the fund's nota informativa in force from 1 July 2026 (p. 8).

    - The fund was not modelled: employer 2.00% plus 0.20% of insurance, worker 1.50% of the minimi tabellari, and the one-off fee of 5 EUR each.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Arts. 83 and 84 (PDF pp. 88-89): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause does not name the 13th: the rateo rests on the civil code. The amount does not change.
    - tfr_base was unset, as if the text were silent: the CCNL lists the TFR pay without the indemnity. It stays out of the base.

??? note "Review 2026-12-23: gpt-6-sol"
    **Scope:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; its quotes were then looked up in the text.

    - Not confirmed by the text, nor denied: the clause does not say whether the ratei of the extra months enter. The run counts them by art. 2121 c.c., which the model was not given. Art. 46 (PDF p. 65) does list the 13th among the 'elementi aggiuntivi alla retribuzione'.
    - Confirmed: the TFR list of art. 84 is closed ('esclusivamente') and leaves the indemnity out.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 83, table c) and the sentence below it (PDF p. 88, read on the page image); art. 26, categories A and B (PDF pp. 48-49).

    - The bands of levels A, B1 and B2 were for a dismissal only: a resignation reported a missing band. The text halves the terms on a resignation: 1 month up to 5 years, 1 month and a half up to 10, 2 months beyond.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The holidays paid on a Sunday: Art. 38 - Riposo settimanale e giorni festivi; Art. 46; Art. 50, PDF p. 60, 67-69.

    - Art. 38 letter c) item 8) lists the 'giorno del Santo Patrono del luogo ove ha sede lo stabilimento' and pays 'una delle festività di cui alle lettere b) e c)' on a Sunday; art. 50, divisor 25 on the pay of art. 46 c. 1.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Arts. 50, 51 b) and 60 (PDF pp. 69, 70 and 75-78, page images of pp. 69 and 77, the rest in the text of the PDF), on the daily quota of a sick or injured day.

    - The sick day followed the hours of the month, which no clause gives it: it goes to 1/26, declared.
    - Art. 60 is silent on the quota of a sick, injured, maternity or paternity day, so the reading is ours. The other one is the working hours of the month: at level D1 in 2026 the maternity leave of 10-31 March leaves 1,989.08 instead of 1,981.42, and the injury of 4-13 March 1,612.58 instead of 1,667.72.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Arts. 25 b (PDF p. 40) and 26 (p. 48) of the definitive text of 21 January 2021 and art. 25 b of the consolidated text 2023-2026 (CNEL 216342, PDF p. 17), read on the images of the pages; the renewal of 7 March 2024 searched on its OCR for a change of art. 25.

    - The periods of the apprentices came from a summary of 2017 and lasted 18, 17, 16 and 14 months. The signed table gives 12 months to every destination but E2, which has 10.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 31 a1) (PDF p. 56): the hours of the full-time day, for an absence of less than a day.

    - The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A` | Livello A — quadri, direttivi con elevata autonomia decisionale | € 2,937.60 | 2026-01-01 |
| `B1` | Livello B1 — operai e impiegati con elevata specializzazione | € 2,494.04 | 2026-01-01 |
| `B2` | Livello B2 — operai e impiegati specializzati | € 2,494.04 | 2026-01-01 |
| `C1` | Livello C1 — operai e impiegati qualificati con funzioni di coordinamento | € 2,234.82 | 2026-01-01 |
| `C2` | Livello C2 — operai e impiegati qualificati | € 2,234.82 | 2026-01-01 |
| `D1` | Livello D1 — operai e impiegati con mansioni di concetto specializzate | € 2,041.99 | 2026-01-01 |
| `D2` | Livello D2 — operai e impiegati con mansioni di concetto | € 2,041.99 | 2026-01-01 |
| `E1` | Livello E1 — operai e impiegati qualificati con mansioni operative specializzate | € 1,783.71 | 2026-01-01 |
| `E2` | Livello E2 — operai e impiegati con mansioni operative qualificate | € 1,783.71 | 2026-01-01 |
| `E3` | Livello E3 — operai e impiegati con mansioni operative generiche specializzate | € 1,783.71 | 2026-01-01 |
| `F1` | Livello F1 — lavoratori in periodo di prima formazione (parametro 100) | € 1,689.30 | 2026-01-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 19.63 |
| `B1` | € 19.63 |
| `B2` | € 17.56 |
| `C1` | € 14.46 |
| `C2` | € 13.94 |
| `D1` | € 13.94 |
| `D2` | € 12.65 |
| `E1` | € 11.88 |
| `E2` | € 11.88 |
| `E3` | € 10.33 |
| `F1` | € 10.33 |

## Apprenticeship

**professionalizzante_36** (type: `under_classification`)

Destination levels: `A`, `B1`, `B2`, `C1`, `C2`, `D1`, `D2`, `E1`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 2 |
| 12 | 24 | not applicable | 1 |
| 24 | end of track | not applicable | 0 |

**professionalizzante_E2** (type: `under_classification`)

Destination levels: `E2`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | not applicable | 2 |
| 10 | 20 | not applicable | 1 |
| 20 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

### Without monetary impact

!!! note ""
    DAILY DIVISOR: Art. 51 b) of the CCNL testo definitivo 21/01/2021 (CNEL B101, physical pp. 69-70) deducts the normal hours not worked by the ratio 173 / working hours of the month; Art. 50 keeps the quota of 1/25 for the holidays falling on a Sunday. Modelled as by_month_hours: one share per Monday to Friday out of the Mondays to Fridays of the month.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.filctemcgil.it/images/download/CONTRATTI/concia/240307_CONCIA_RINNOVO%20CCNL%202023-2026.pdf | altro | 2024-03-07 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/concia/240307_CONCIA_RINNOVO%20CCNL%202023-2026.pdf) |
| https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/148617 | altro | 2021-01-21 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/148617) |

??? note "Coverage notes"
    SALARY MODEL: split. base_salary = minimo tabellare (Allegato n. 1, CCNL 07/03/2024). EDR = 10.33 EUR (Accordo 31/07/1992, all levels). IPO = Indennità di posizione organizzativa, level-specific time series per tranche (levels B1, C1, D1, E1, E2). IND_FUNZIONE = 25.82 EUR (level A only, Indennità di funzione, art. 47 CCNL 2017). Back-calculation: D1 total 01/01/2026 = 2041.99+123.67+10.33 = 2175.99; kitech confirms 2176.00 (rounding). B1 total = 2494.04+222.01+10.33 = 2726.38; kitech confirms 2726.38. A total = 2937.60+25.82+10.33 = 2973.75; kitech confirms 2973.75.
    
    DECORRENZA: economic decorrenza 01/07/2023; first tranche 01/03/2024. Arretrati for 2023-07-01 to 2024-03-01 paid as lump sum. Series starts at 2024-03-01. SIMPLIFICATION: pre-tranche salary not modeled.
    
    HOURLY DIVISOR: contract states 'quota oraria = retribuzione mensile / 173' (Allegato n. 1). Cross-check: 40h/week × 52 / 12 = 173.3; divisor 173 verified. Source: primary CCNL PDF filctemcgil.it.
    
    IPO CROSS-CHECK: MySolution 2017 IPO at 01/05/2019: B1=182.63, C1=91.62, D1=103.98, E1=128.23, E2=73.02. Allegato n.1 pre-renewal (30/06/2023): B1=192.63, C1=96.62, D1=108.98, E1=135.73, E2=75.52. Deltas B1+10.00, C1+5.00, D1+5.00, E1+7.50, E2+2.50 — all clean round figures consistent with 2019-2023 renewal cycle.
    
    APPRENTICESHIP (art. 25 b, PDF p. 40 of the definitive text of 21 January 2021): three periods of 12 months, of 10 to E2. Two steps below, then one, then the pay of the destination; a step is a category with its organisational position (art. 26, p. 48). In the third period the apprentice is still classified one step below: only the pay is that of the destination.
    
    OVERTIME: Art. 35 weekday weekly bands (15% through the 48th hour, 25% for the 49th, 35% after) split automatically when OvertimeEvent.weekly_hours_before is supplied. Night overtime is 61% for the first hour of the day and 76% after (OT_NOTTURNO_EXTRA, hour_threshold_per_day 1), split from the overtime events of the day. Holiday overtime is 71%. Premiums do not accumulate ('la maggiore assorbe la minore', p. 57).
    
    SICKNESS: seniority bands of art. 60 modelled as a cumulation (8, 10, 12 months of comporto within 36 months; 3, 4, 5 months in full and the rest at half, on the net pay); restarts after 4 months without sickness, from the 16th day of a hospital stay (within the episode) and 12 months after the end of the full pay; comporto 2, 3, 4 months longer for an invalidating disease; hospital stays over 5 days (60 at most) and periodic checks of an oncological illness left out of the comporto.
    
    APPRENTICE SENIORITY (Art. 25, p. 41 of the CCNL testo definitivo 21 January 2021, CNEL B101 n. 148617, sha256 e5f478479583edd9fd8614480cc5ee5d6dc130ad29271067522ed444c8bd9cde): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal livello di appartenenza': seniority_increments.apprentice_level_amount. The renewal of 2024 was not read for a change of the article.
    
    SENIORITY: biennial (cadence_months=24), maximum 5 increments, amounts per level from Art. 48 of the CCNL testo definitivo 21/01/2021 (CNEL B101, physical p. 67), which the 2024 renewal leaves unchanged.
    

## Raw data

The contract file this page is generated from: [`agreement/concia-unic.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/concia-unic.json).

## Usage example

```python
--8<-- "docs/examples/agreement/concia-unic/example.py"
```
