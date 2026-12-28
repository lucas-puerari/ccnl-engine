# CCNL per i lavoratori dell'industria tessile, abbigliamento, moda (SMI)

| | |
|---|---|
| **CNEL code** | `D014` |
| **Sector** | industria |
| **Family** | `tessile-moda` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-11-11 |
| **Workers** | 157,917 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 22 of 218 |

[← Contracts index](index.md)

??? note "Signatories"
    - SMI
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

0 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 59 verified / 3 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-11-11 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 1 values found verbatim on the cited pages and marked verified; 40 left as they were (derived or not on a text page).

??? note "Review 2026-11-07: gpt-6-sol"
    **Scope:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 40 values read identically by both readings and equal to the file.

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer.

    - Added work_rules.insured_absence.maternity.
    - Added work_rules.insured_absence.injury.

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image.

    - The injury rule had no top-up of the INAIL indemnity; added: {"integration_rate": "1", "net_basis": true}

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of the CCNL; the pay bands across episodes stay under the engine limitation sickness_cumulation_window.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Arts. 36, 38, 39, 44-45, 48, 93, 100 and 109 of the testo coordinato of 31 January 2022 (CNEL 187819) by sha256; the renewal of 11 November 2024 leaves them in force until its new chapters of 2028.

    - Replaced the unsourced overtime rates (25/50/50%) with art. 36 (35/45/56/61/66%); added the art. 38 and 39 supplements, the trasferta refund and the ratei rule.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - Art. 36 (p. 56): 'prime 5 ore settimanali 35%, per ore successive 45%' on the 40-hour week of art. 30 ("L'orario di lavoro normalmente è di 40 ore settimanali"). OT_DIURNO_EXTRA had threshold 5 (overtime hours) where the engine reads total weekly hours: with weekly_hours_before stated it paid 45% from the first overtime hour. Now 45.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** Wording of the sickness records against the current model, with the comporto window and the pay-band wording checked on the texts.

    - The finding of the review 2026-11-15-ai-tessile-smi-comporto-window says the pay bands across episodes 'stay under the engine limitation sickness_cumulation_window'. That limitation is resolved and no longer names this bundle: the comporto is summed over 909 days (sickness_rules.comporto_windows, 394 days; renewal of 11 November 2024, PDF p. 19, read by OCR: 'riferimento ai 909 giorni di calendario immediatamente precedenti. Il periodo di conservazione del posto di 13 mesi è pari a 394 giorni di calendario') and the pay bands count by illness as the text says ('corresponsione dell’intera retribuzione per i primi 4 mesi di ogni malattia', art. 101 of the testo definitivo 2022, PDF p. 102, sha256 77c269b3; coverage note COMPORTO OF SEVERAL ILLNESSES). The dated review is left as written; this record supersedes its wording. No value changed.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 62 B and D of the renewal of 11 November 2024 (PDF pp. 18-20), the sick pay from 1 January 2025.

    - The bundle paid 60% of the carenza and 75% of the INPS days to day 180: from 2025 the carenza is 100%, or 66%/50% for the second and later short events of the year, and the operai get the whole net pay to day 180 and 50% to the comporto.
    - Impiegati had the operai rules: four months of each illness in full, then half.
    - The 456 days of a worker with a disability added.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** The notice of the renewal of 11 November 2024 (PDF pp. 10, 14, 19, 34-35, on the page image) and, for the levels and the apprentices, arts. 31 B and 52 of the text of 2022 (PDF pp. 47, 70).

    - The renewal replaces the three articles of 2022 (operai one or two working weeks, intermedi and impiegati in months from the middle or end of the month) with one table by level and service from 1 January 2025: the 2022 terms are not in force and are not encoded.
    - The renewal strikes out the operai exception of art. 29: the early resignation of any fixed-term worker is at half.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Previmoda: the renewal of 11 November 2024 (pp. 25-26, page images) and Allegati H and L of the 2022 text (PDF pp. 218-221), with the enrolment fee of the fund's nota informativa in force from 1 July 2026 (p. 8).

    - The fund was not modelled: employer 2.24% and 2.54% from July 2026, insurance included, worker 1.50% of the ERN, and the one-off fee of 5 EUR each.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Arts. 45 and 81 of the CCNL of 2022 (PDF pp. 67 and 90, page image of p. 67) and p. 27 of the renewal of 11 November 2024 (page image), on the deduction of an unpaid absence; Arts. 61 and 101 (PDF pp. 77 and 102, page images) and art. 94 (PDF p. 98, text of the deposited PDF), on the daily quota of a sick or injured day.

    - The file held 1/26 without a source and no clause of the CCNL states it: an unpaid absence was refused.
    - Art. 45 divides the monthly pay by the working hours of the month, weekday holidays included.
    - The sickness and injury clauses state no daily quota: the sick day keeps 1/26, declared, so the amounts of sickness and injury stay as they were.
    - Art. 61 tops the INAIL indemnity up to the whole net pay from the first day, whatever the quota.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The Sunday of a worker who rests on another day: arts. 36 (PDF p. 56) and 39 (PDF pp. 58-59), page images.

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days of the CCNL with no exception for a rest on another day: 61% by day, 66% at night.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 33 (PDF p. 50): the hours of the full-time day, for an absence of less than a day.

    - The hours of the month were not countable without the day: 8 hours by the clause. An absence of hours was refused.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** How long the maternity top-up lasts: arts. 95, 102 and 112 (PDF pp. 99, 103, 108); renewal of 11 November 2024 (PDF p. 34).

    - The clause says five months and the file counted 150 days: the top-up ended up to three days early.
    - The renewal of 2024 repeats the five months. Its nota a verbale n. 1 leaves the INPS quotas of the thirteenth out of the top-up: not modelled, said in the note.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The quotas of the thirteenth in the INPS maternity indemnity: nota a verbale n. 1 of arts. 95, 102 and 112 (PDF pp. 99, 103, 108), art. 93 (PDF p. 97); renewal of 11 November 2024 (PDF pp. 33-34, page images).

    - The whole INPS indemnity was set against the top-up, the quota of the thirteenth included: the note leaves the quota out of the top-up. It is withheld from the thirteenth, so it is not paid twice.
    - The text of 2022 has the same note: the rule is not new in the renewal of 2024.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The nota a verbale on the quotas of the thirteenth in the INPS sickness indemnity, read on the images of PDF p. 99 of the text of 2022 and p. 21 of the renewal of 2024.

    - The whole INPS indemnity was set against the net pay, its quota of the thirteenth included: the top-up was too low, and the thirteenth was paid whole beside that quota.
    - It moves an operaio with the pay of the month before the illness stated (SicknessEpisode.inps_base): without it the indemnity is of the daily pay alone and holds no quota. INPS pays the impiegati nothing.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `8` | Grade 8 — department head/supervisor with managerial functions | € 2,518.68 | 2027-01-01 |
| `7` | Grade 7 — managers with managerial responsibility | € 2,376.10 | 2027-01-01 |
| `6` | Grade 6 — managers and technicians with area responsibility | € 2,229.13 | 2027-01-01 |
| `5` | Grade 5 — junior managers and specialist technicians | € 2,088.36 | 2027-01-01 |
| `4` | Grade 4 — highly specialist workers and skilled clerical employees | € 1,986.95 | 2027-01-01 |
| `3S` | Grade 3 super — specialist workers with autonomy and executive clerical employees | € 1,941.98 | 2027-01-01 |
| `3` | Grade 3 — specialist workers and routine clerical employees | € 1,899.25 | 2027-01-01 |
| `2S` | Grade 2 super — qualified workers with executive autonomy | € 1,843.81 | 2027-01-01 |
| `2` | Grade 2 — basic qualified workers | € 1,803.70 | 2027-01-01 |
| `1` | Grade 1 — elementary operations requiring no prior experience | € 1,560.00 | 2027-01-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 4 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 6.71 |
| `2` | € 7.23 |
| `2S` | € 7.23 |
| `3` | € 7.75 |
| `3S` | € 7.75 |
| `4` | € 8.26 |
| `5` | € 9.81 |
| `6` | € 10.33 |
| `7` | € 11.88 |
| `8` | € 12.91 |

## Apprenticeship

**prof_L6_L8** (type: `under_classification`)

Destination levels: `6`, `7`, `8`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 15 | not applicable | 2 |
| 15 | 30 | not applicable | 1 |
| 30 | end of track | not applicable | 0 |

**prof_L5** (type: `under_classification`)

Destination levels: `5`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 15 | not applicable | 3 |
| 15 | 30 | not applicable | 1 |
| 30 | end of track | not applicable | 0 |

**prof_L4** (type: `under_classification`)

Destination levels: `4`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 15 | not applicable | 4 |
| 15 | 30 | not applicable | 2 |
| 30 | end of track | not applicable | 0 |

**prof_L3S** (type: `under_classification`)

Destination levels: `3S`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 4 |
| 12 | 30 | not applicable | 3 |
| 30 | end of track | not applicable | 0 |

**prof_L3** (type: `under_classification`)

Destination levels: `3`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 3 |
| 12 | 30 | not applicable | 2 |
| 30 | end of track | not applicable | 0 |

**prof_L2S** (type: `under_classification`)

Destination levels: `2S`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 2 |
| 12 | end of track | not applicable | 0 |

**prof_L2** (type: `under_classification`)

Destination levels: `2`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | not applicable | 1 |
| 12 | end of track | not applicable | 0 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.sistemamodaitalia.com/ | altro | 2024-11-11 | [↗](https://www.sistemamodaitalia.com/) |
| https://www.lexplain.it/tabelle-retributive-ccnl-tessile-abbigliamento-smi/ | tabella_retributiva | — | [↗](https://www.lexplain.it/tabelle-retributive-ccnl-tessile-abbigliamento-smi/) |
| https://www.kitech.it/tabelle-retributive-tessile-abbigliamento | tabella_retributiva | — | [↗](https://www.kitech.it/tabelle-retributive-tessile-abbigliamento) |

??? note "Coverage notes"
    DECEMBER 2024 TRANCHE (renewal of 11 November 2024, Tabella E.R.N. p. 37): the ERN of each level from December 2024 is read off the table (level 1 1.379,36, not the 1401.94 the parameters gave).
    
    Level 8 function allowance: the total ERN published on lexplain.it (2,316.33) includes the function allowance (EUR 51.65). base_salary = ERN - 51.65 = 2,264.68 (pre-Dec 2024) and 2,457.72 (Jan 2026). Source kitech.it reports minimum and total separately for Level 8. Verification: combined increase (Dec2024+Jan2026) at Level 8 = EUR 193.04, expected proportional = 126.74% × 152.24 = EUR 193.12 (delta < 0.1 EUR). Interpretation confirmed.
    
    VV.PP. (Travelling and Area Salespeople): not modelled. Special category with their own rates (1st cat.: 1,932.91/1,932.91 pre-Dec 2024; 2nd cat.: 1,823.07); excluded due to complexity.
    
    Seniority increments (Art. 46 CCNL): amounts confirmed via ilccnl.it (updated 2024-11-12, day after renewal signing), which lists per-level hourly increment in the salary table: L1=6.71, L2=7.23, L2S=7.23, L3=7.75 EUR — matching lexplain.it values exactly. L4-L8 values (8.26, 9.81, 10.33, 11.88, 12.91 EUR) from lexplain.it Art. 46 table (published 2024-08-26), consistent with the confirmed lower-level pattern. November 2024 renewal announcements do not mention changes to scatti amounts; Art. 46 specifies a fixed amount "non rinnovato in aumento" per renewal. Verified 2026-09-09.
    
    Source for pre-Dec 2024 tables: lexplain.it, retrieved September 2026. Source for Jan 2026 tables: kitech.it, retrieved September 2026. Source for TEM and effective dates: SMI press release (sistemamodaitalia.com), November 2024.
    
    APPRENTICESHIP: sotto-inquadramento. Group A (L4-L8) 36m total: 0-15m = 2 full levels below dest, 15-30m = 1 full level below, 30-36m+ = dest. Note: 'full level' skips S-variants, so levels_below in order arithmetic: L6-L8 → 2/1, L5 → 3/1, L4 → 4/2. Group B (L3/3S) 36m: 0-12m at L1, 12-30m at L2, 30m+ at dest. Group B (L2/2S) 36m: 0-12m at L1, then dest. L1 excluded as destination. Source: CCNL SMI (CNEL D014) + Gruppo24ORE scheda Oct 2023 + MySolution sintesi 2017. SIMPLIFICATION: MySolution notes 3S second period uses L2 pay (not L3).
    
    JANUARY 2027 TRANCHE: +60.96 at L8 basis, proportional to parametri. Values from rinnovo 11/11/2024 (Chapter VI column 'da gennaio 2027'). Source: studiobergonzini.it ipotesi 11/11/2024 PDF.
    
    APPRENTICE SENIORITY (Art. 31 B, p. 47 of the CCNL testo definitivo 2022, CNEL deposit 187819, https://azstcnesa0002prodwe001.blob.core.windows.net/archivio-contratti/archivio%2F2022%2Ff3495dfe-2d54-44fa-8603-be436ddfe900%2F20308.pdf, sha256 77c269b3fa0d3d87efeb86e44ecd7b344f55cb3d125205d283e6ac58b97fb2b1): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal livello di appartenenza': seniority_increments.apprentice_level_amount.
    
    COMPORTO OF SEVERAL ILLNESSES (Malattia - conservazione del posto, PDF p. 18, https://www.filctemcgil.it/images/download/CONTRATTI/tessile_abbigliamento/241111-TESSILE_RINNOVO%20CCNL2024-2027.pdf, sha256 58c099d2ebc5e86dfc136be93593d792a104c94458a96b5b2c66c93b9d78e8e3): 'il periodo di conservazione del posto si considera nell'ambito di un periodo mobile da determinare con riferimento ai 909 giorni di calendario immediatamente precedenti. Il periodo di conservazione del posto di 13 mesi è pari a 394 giorni di calendario.' Modelled as sickness_rules.comporto_windows: 394 days within 909 days before the day. The pay bands count by illness ('per i primi quattro mesi di ogni malattia'); those of the quadri are not stated.
    
    TERMINATION NOTICE, special cases not read: the month of the assistants of cotton spinning (coadiutori di assistenti di filatura, Capitolo VIII, p. 171 of the text of 2022), the terms of the travelling salespeople (Allegato, art. 16, p. 207), and the ferie and the marriage leave a notice may not overlap (renewal of 2024, p. 35).
    

## Raw data

The contract file this page is generated from: [`agreement/tessile-smi.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/tessile-smi.json).

## Usage example

```python
--8<-- "docs/examples/agreement/tessile-smi/example.py"
```
