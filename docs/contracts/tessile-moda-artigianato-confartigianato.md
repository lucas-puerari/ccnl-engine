# CCNL Area Tessile-Moda e Chimica-Ceramica — Artigianato

| | |
|---|---|
| **CNEL code** | `V751` |
| **Sector** | tessile moda chimica ceramica artigianato |
| **Family** | `tessile-moda` |
| **Tax sector** | `artigianato` |
| **Last renewal** | 2024-07-16 |
| **Workers** | 143,396 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | not surveyed |

[← Contracts index](index.md)

??? note "Signatories"
    - CNA Federmoda
    - CNA Produzione
    - CNA Artistico e Tradizionale
    - CNA Servizi alla Comunità
    - Confartigianato Moda
    - Confartigianato Chimica
    - Confartigianato Ceramica
    - Casartigiani
    - CLAAI
    - Filctem CGIL
    - Femca CISL
    - Uiltec UIL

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

2 documented simplification(s) and 0 missing feature(s): see [CCNL-specific coverage notes](#known-simplifications). For engine-wide limitations, inspect the [result](../trust/reading-a-result.md#model-limitations).

## Assurance

| Axis | Value | What it says |
|---|---|---|
| **Extraction method** | 🤖 AI-assisted | How the values were read from the sources |
| **Rule provenance** | 89 verified / 8 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-16 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2026-10-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** base_salary of levels 1-6 and 6S, all four tranches (2024-07-01, 2025-01-01, 2025-10-01, 2026-10-01), against the Settore tessile abbigliamento table of the Verbale integrativo of 22 July 2024 published by Filctem CGIL (signatory).

    - Levels 1-6: all 24 periods match the 'Nuovi minimi contrattuali' table of the Settore tessile abbigliamento (Verbale integrativo 22 July 2024, p. 2, scanned PDF read by OCR and visual check) except level 5 from 2026-10-01: the table prints 1.813,56 (1.751,06 + the printed increment 62,50), the file had 1813.50.
    - Level 6S: the file stores the printed 6s minimo plus the quadri indennità di funzione of EUR 20,66 (art. 119 CCNL 14 Dec 2017; 6° super = quadri per art. 29). All four periods equal printed minimo + 20.66 and are recorded as derived on the CCNL text; the indennità is not repeated in the 2024 renewal and is assumed unchanged.
    - The minimi are conglobated tabellare amounts (single 'Retribuzione tabellare' column, no separate contingenza or EDR), consistent with the file's conglobated model.
    - The file models only the Settore tessile abbigliamento table. The same verbale prints distinct tables for calzaturiero (from 2026-10-01 and for level 6/6s already from 2024), lavorazioni a mano e su misura, pulitintolavanderie, occhialeria, chimica-concia-gomma-plastica-vetro and ceramica; those are not modelled.
    - Corrected to the printed table: 5 2026-10-01: 1813.50 -> 1813.56.

??? note "Review 2026-10-31: claude-opus-5-5"
    **Scope:** The sick pay and the comporto of the CCNL (work_rules.sickness_rules), read on the signed text.

    - Art. 109 (pp. 126-127), operai Tessile, Abbigliamento, Calzaturiero: 80% for days 1-7, the first 3 not paid for an illness under 8 days, 100% of the net pay for days 8-180; Art. 97 (p. 116): 12 months. The file had a flat 80% and no carenza: corrected. Art. 97 holds both a 21-month and a 24-month paragraph on several illnesses, so no window is stored (note).

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** The Nuovi minimi contrattuali of the chimica, concia, gomma, plastica, vetro (p. 5) and ceramica, terracotta, gres, decorazione di piastrelle (p. 6) tables of the verbale integrativo of 22 July 2024, page images.

    - Chimica (p. 5): the 32 minimi of levels 1-7 and 5s for 1 July 2024, 1 January 2025, 1 October 2025 and 1 October 2026 read on the page image and added as the base_salary_by_subsector chimica of levels 1-6 and the chimica levels 5s and 7.
    - Ceramica (p. 6): the 28 minimi of levels A-G for the same four tranches read on the page image and added as the ceramica levels A-G.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** FSBA ordinary contribution, art. 3 of the 2024 regulation, read on the text layer (analysis by a separate model session).

    - Added parameters.solidarity_fund FSBA: 0.45%+0.15% up to 15 employees, 0.75%+0.25% above, on the INPS base, fixed terms included.

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** Art. 67 and 68 of the stesura of 16 July 2024 (pp. 89-90, 94-96), tables read on the page images.

    - Added the increments and the apprenticeship tracks of the chimica and ceramica sub-sectors.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** INPS circ. 140/2012 par. 3.3 on the apprentice contribution, against the research of a separate model session.

    - The cuneo reductions (0.91) do not apply to apprentices: the artigianato apprentice rates of the bundle are confirmed.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: bands[0:night], bands[1:holiday], bands[2:holiday_compensatory_rest], bands[3:day_shift], bands[4:night_shift], bands[5:night], bands[6:night_shift], bands[7:holiday], bands[8:sunday], bands[9:night_holiday_shift].
    - Left out: bands[10:rest_day]: quote skipped; travel: kind share applied by hand.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The window the comporto is counted over.

    - Art. 97 (PDF p. 99): 12 months of comporto, summed over 21 months across illnesses; arts. 109 (pp. 108-109) and 118 (p. 114) set the pay bands without a window across episodes.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** The INPS rates of the artigianato employees against the INPS tables of 2007 and 2013 and circ. 70/2023.

    - The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json).

??? note "Review 2026-12-07: claude-opus-5-5"
    **Scope:** The holidays falling on a Sunday, a Saturday or another holiday (Art. 49, 111 and 115).

    - The file had no clause for the holidays on a Sunday: Art. 111 pays the operai 8 hours, Art. 115 the impiegati 1/26, also on a Saturday and on another holiday.

??? note "Review 2026-12-07: claude-opus-5-5"
    **Scope:** The sector tables of the verbale of 22 July 2024, the levels each table prints, art. 68 administrative apprentices, arts. 119-120 quadri allowances.

    - Verbale pp. 2-4 (page images): calzaturiero, lavorazioni a mano e su misura, pulitintolavanderie and occhialeria minimi for the five columns; each column equals the 1 December 2022 minimo plus the printed aumenti retributivi. Modelled as base_salary_by_subsector from 1 July 2024.
    - The occhialeria scale prints no 6s, chimica no 6s, ceramica only A-G: those levels are rejected for those sectors instead of being paid the tessile table.
    - Art. 68 pp. 93, 95: the impiegati amministrativi of all sectors take 3 years at 70, 70, 75, 80, 85, 90%; modelled as a track the run names.
    - Art. 30 p. 54: chimica level 7 is the quadri level; art. 120 p. 134: EUR 51.60 indennità di funzione absorbing up to half of the superminimo. Art. 119 p. 133: 20.66 for the occhialeria quadri on level 6 (role).
    - Lavorazioni a mano e su misura 6S takes the art. 119 indennità of 20.66 like the abbigliamento it belongs to: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading).

??? note "Review 2026-12-07: claude-opus-5-5"
    **Scope:** Art. 85 (trasferte) and art. 67 (5s increment) of the stesura of 16 July 2024 against the page images.

    - The trasferta had no CCNL rule: chimica, vetro operai and vetro impiegati are priced, tessile and ceramica take the agreed amount; vetro is its own sub-sector, and the 5s increment of 16.01 is of vetro only.
    - TRASFERTA (art. 85, stesura 16 July 2024, https://www.confartigianatovicenza.it/wp-content/uploads/2026/01/01_CCNL-Area-Moda-Chimica-16.07.2024_stesura-definitiva.pdf, sha256 a42631366ff40865c48517ad61ee7b93002a1a938945946741cff3161d30f310, PDF pp. 112-113, read on the page images): chimica, concia, gomma and plastica 50% of the monthly pay over 25 per day of a mission over 12 hours (35% after the first month, 20% after the second and for habitual travel); vetro operai 20% of the minimo over 25 past 24 hours (15% after the first month and for habitual travel); vetro impiegati 40% over 12 hours up to day 6, 25% from day 7 to day 30, 20% from day 31 or for habitual travel (work_rules.travel_allowance, by_subsector vetro). Tessile/moda and ceramica leave the diaria to company or territorial agreement: the caller states it as TravelAllowanceEvent.daily_amount, and a trasferta without it is paid none with a notice that does not block. The second month starts on day 31, the day after the 7-30 band ends: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading: a calendar month may run past day 30, and the 25% then lasts no longer than the text's band). Vetro is its own sub-sector (maintainer decision of 2026-12-07): it takes the chimica tables, increments and apprenticeship, and its own trasferta and 5s increment. Art. 67 prints '5° S 16,01 solo settore vetro' and no amount for the 5s of chimica, concia, gomma and plastica, which the minimi of the verbale of 22 July 2024 (p. 5) still list: the 5s of vetro takes 16.01, the 5s of chimica the 15.49 of level 5, maintainer decision of 2026-12-07 (general criterion: worker-favourable reading: an increment rather than none for a level the table prints).

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - Art. 43 Area Tessile/Moda (PDF p. 77, OCR of the scanned signed text): '30% per le prime 4 ore; 35% per le successive ore', overtime being the work 'oltre le 8 ore giornaliere e le 40 settimanali'. Both bands were coded OT_DIURNO and the second had threshold 4 where the engine reads total weekly hours: it is now OT_DIURNO_EXTRA with threshold 44 (4 hours read per week, maintainer decision of 2026-12-06 (general criterion: worker-favourable reading)).
    - Not changed here: the same article sets straordinario notturno, festivo and notturno-festivo at 50%, while OT_NOTTURNO (33%) and OT_FESTIVO (35%) carry the rates of non-overtime night and Sunday/holiday work.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** The night, holiday and night-holiday overtime bands against art. 43 of the signed text; the sickness note on the comporto window against the current model.

    - Art. 43 (PDF p. 77, read on the page image): 'lavoro straordinario notturno: 50%; lavoro straordinario festivo: 50%; lavoro straordinario notturno-festivo: 50%'. OT_NOTTURNO (0.33) and OT_FESTIVO (0.35) carried the ordinary night and day holiday rates of the table below, so night and holiday overtime were underpaid: both corrected to 0.50. OT_NOTTURNO_FESTIVO 0.50 confirmed and sourced. The same three rates are in the 2017 text (art. 43).
    - Art. 43 counts Sundays and compensatory rest days as festivi: OT_FESTIVO now also applies to Sunday overtime, which the engine otherwise paid with the weekday bands (30%).
    - The sickness provenance note said no comporto window was stored under the limitation sickness_cumulation_window; the bundle stores 365 days over 21 months (review of 2026-11-28) and the limitation is resolved. Wording rewritten, no value changed.
    - Not changed (outside this review): the overtime bands carry no subsectors, so the chimica, vetro and ceramica sub-sectors take the Tessile/Moda rates, while art. 43 prints their own table (PDF p. 77: 25% day, 65% night, 60% holiday, 70% night holiday overtime).

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** The overtime rates of the chimica, vetro and ceramica sub-sectors against art. 43 of the signed text.

    - The overtime bands named no sub-sector, so the chimica, vetro and ceramica sub-sectors took the Tessile/Moda rates (30% and 35% past the fourth hour, 50% night, holiday and night holiday).
    - Art. 43, Settore Chimica, Gomma-Plastica, Vetro (PDF pp. 77-78, read on the page images): daytime overtime 25%, night overtime 65%, holiday or Sunday overtime 60%, night holiday overtime 70%, which also takes Sunday night overtime (row 4 pays Sunday with holiday overtime; worker-favourable criterion of 2026-12-06); every hour past 40 a week is overtime. Added as bands of the sub-sectors chimica and vetro.
    - Art. 43, Settore Ceramica, Terracotta, Gres e Decorazione di Piastrelle (PDF p. 78): daytime overtime 24%, night overtime 45%, holiday overtime (past the eighth hour) 45%; no night holiday row, set to 45% by the non-cumulation clause (the higher of 45% and 45%); Sunday overtime 45% by the worker-favourable criterion of 2026-12-06. The figures 25/65/60/70 belong to chimica and vetro only.
    - Both sub-sectors pay one daytime rate past 40 hours: a band at the 44-hour threshold with the same rate replaces the 35% tier of Tessile/Moda. A run that states no sub-sector is priced with Tessile/Moda, as before. The 2017 text (CNA, art. 43, PDF pp. 69-70) prints the same two tables.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 103 of the text of 16 July 2024 (PDF pp. 121-123), with art. 97 on sickness (p. 116) and the end of the apprenticeship (p. 97), all on the page images.

    - The tables are all in calendar days: the weeks of the earlier note are not in this text.
    - The article has five tables by sector, two of them by service; the sentence that counts the notice for the TFR closes the textile area, occhialeria included, and is not in the chemical and ceramics sectors.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 103 (PDF pp. 121-123, page images): the tables, read a second time by an independent reader, and the sentence on the TFR.

    - The days of every table agree with the second reading.
    - The provenance now says that the indemnity in the TFR base is a worker-favourable reading: the sentence names the period of notice alone.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 110, Malattia professionale e infortunio sul lavoro (operai, Area Tessile-Moda), PDF pp. 127; 132; 117; 118-119, on the page images: the pay of a work injury.

    - Arts. 98, 110 and 118 pay a work injury in full, by sector and category: none of it was in the file, and a work injury was paid the measures of the law alone.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 98, PDF pp. 116-118, on the page images: the sickness pay of the chemical, glass and ceramics sectors.

    - The three sectors were paid as the operai of the textile area (art. 109): short illnesses too little, the first three days of the ceramics operai too much (80% for 65%), the impiegati of ceramics out of the law.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** Art. 29 (PDF p. 28) and art. 119 (p. 133) read on the page images.

    - The 20.66 asked for the role 'quadro_occhialeria' beside the category: a quadro of level 6 stated by the category alone was not paid it. The role is replaced by the category.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A` | Livello A (ceramica, terracotta, gres, decorazione di piastrelle only) | € 2,024.66 | 2026-10-01 |
| `B` | Livello B (ceramica, terracotta, gres, decorazione di piastrelle only) | € 1,847.98 | 2026-10-01 |
| `C` | Livello C (ceramica, terracotta, gres, decorazione di piastrelle only) | € 1,749.90 | 2026-10-01 |
| `D` | Livello D (ceramica, terracotta, gres, decorazione di piastrelle only) | € 1,680.80 | 2026-10-01 |
| `E` | Livello E (ceramica, terracotta, gres, decorazione di piastrelle only) | € 1,620.75 | 2026-10-01 |
| `F` | Livello F (ceramica, terracotta, gres, decorazione di piastrelle only) | € 1,567.76 | 2026-10-01 |
| `G` | Livello G (ceramica, terracotta, gres, decorazione di piastrelle only) | € 1,478.11 | 2026-10-01 |
| `7` | Livello 7 (chimica, concia, gomma, plastica, vetro only) | € 2,282.09 | 2026-10-01 |
| `6S` | Level 6S — senior manager / technical director (incl. function allowance EUR 20.66) | € 2,133.07 | 2026-10-01 |
| `6` | Level 6 — skilled technician / senior clerical employee | € 1,978.15 | 2026-10-01 |
| `5s` | Livello 5s (chimica, concia, gomma, plastica, vetro only) | € 2,012.99 | 2026-10-01 |
| `5` | Level 5 — specialist operator / clerical employee | € 1,813.56 | 2026-10-01 |
| `4` | Level 4 — highly qualified operator | € 1,675.42 | 2026-10-01 |
| `3` | Level 3 — specialist operator | € 1,606.03 | 2026-10-01 |
| `2` | Level 2 — qualified operator | € 1,538.39 | 2026-10-01 |
| `1` | Level 1 — basic operator | € 1,454.41 | 2026-10-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 4 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 7.23 |
| `2` | € 7.75 |
| `3` | € 8.26 |
| `4` | € 9.30 |
| `5` | € 10.85 |
| `6` | € 12.91 |
| `6S` | € 15.49 |

## Apprenticeship

**gruppo_1_abb** (type: `percentage`)

Destination levels: `4`, `5`, `6`, `6S`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.70 | not applicable |
| 12 | 24 | 0.75 | not applicable |
| 24 | 36 | 0.85 | not applicable |
| 36 | 42 | 0.88 | not applicable |
| 42 | 54 | 0.93 | not applicable |
| 54 | end of track | 1.00 | not applicable |

**gruppo_2_abb** (type: `percentage`)

Destination levels: `3`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.70 | not applicable |
| 12 | 24 | 0.75 | not applicable |
| 24 | 36 | 0.91 | not applicable |
| 36 | 42 | 0.96 | not applicable |
| 42 | end of track | 1.00 | not applicable |

**gruppo_3_abb** (type: `percentage`)

Destination levels: `2`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.70 | not applicable |
| 12 | 18 | 0.75 | not applicable |
| 18 | 24 | 0.96 | not applicable |
| 24 | end of track | 1.00 | not applicable |

**gruppo_1_chimica** (type: `percentage`)

Destination levels: `5s`, `6`, `7`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.70 | not applicable |
| 6 | 12 | 0.70 | not applicable |
| 12 | 18 | 0.75 | not applicable |
| 18 | 24 | 0.75 | not applicable |
| 24 | 30 | 0.85 | not applicable |
| 30 | 36 | 0.85 | not applicable |
| 36 | 42 | 0.90 | not applicable |
| 42 | 48 | 0.90 | not applicable |
| 48 | 54 | 0.95 | not applicable |
| 54 | end of track | 1.00 | not applicable |

**gruppo_2_chimica** (type: `percentage`)

Destination levels: `4`, `5`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.70 | not applicable |
| 6 | 12 | 0.70 | not applicable |
| 12 | 18 | 0.75 | not applicable |
| 18 | 24 | 0.75 | not applicable |
| 24 | 30 | 0.80 | not applicable |
| 30 | 36 | 0.80 | not applicable |
| 36 | 42 | 0.90 | not applicable |
| 42 | end of track | 1.00 | not applicable |

**gruppo_3_chimica** (type: `percentage`)

Destination levels: `2`, `3`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.70 | not applicable |
| 6 | 12 | 0.70 | not applicable |
| 12 | 18 | 0.75 | not applicable |
| 18 | 24 | 0.75 | not applicable |
| 24 | 30 | 0.80 | not applicable |
| 30 | end of track | 1.00 | not applicable |

**gruppo_1_ceramica** (type: `percentage`)

Destination levels: `A`, `B`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.70 | not applicable |
| 6 | 12 | 0.70 | not applicable |
| 12 | 18 | 0.75 | not applicable |
| 18 | 24 | 0.75 | not applicable |
| 24 | 30 | 0.85 | not applicable |
| 30 | 36 | 0.85 | not applicable |
| 36 | 42 | 0.85 | not applicable |
| 42 | 48 | 0.85 | not applicable |
| 48 | 54 | 0.95 | not applicable |
| 54 | end of track | 1.00 | not applicable |

**gruppo_2_ceramica** (type: `percentage`)

Destination levels: `C`, `D`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.70 | not applicable |
| 6 | 12 | 0.70 | not applicable |
| 12 | 18 | 0.75 | not applicable |
| 18 | 24 | 0.75 | not applicable |
| 24 | 30 | 0.85 | not applicable |
| 30 | 36 | 0.85 | not applicable |
| 36 | 42 | 0.90 | not applicable |
| 42 | end of track | 1.00 | not applicable |

**gruppo_3_ceramica** (type: `percentage`)

Destination levels: `E`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.70 | not applicable |
| 6 | 12 | 0.70 | not applicable |
| 12 | 18 | 0.75 | not applicable |
| 18 | 24 | 0.75 | not applicable |
| 24 | 30 | 0.80 | not applicable |
| 30 | end of track | 1.00 | not applicable |

**impiegati_amministrativi** (type: `percentage`)

Destination levels: `2`, `3`, `4`, `5`, `5s`, `6`, `6S`, `7`, `A`, `B`, `C`, `D`, `E`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.70 | not applicable |
| 6 | 12 | 0.70 | not applicable |
| 12 | 18 | 0.75 | not applicable |
| 18 | 24 | 0.80 | not applicable |
| 24 | 30 | 0.85 | not applicable |
| 30 | 36 | 0.90 | not applicable |
| 36 | end of track | 1.00 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "tessile-moda-artigianato-confartigianato/chimica_ceramica_subsectors · base_salary · impact yes · resolved"
    SUB-SECTORS (verbale integrativo of 22 July 2024, pp. 2-6): EmployerProfile.subsector chooses the table: none or tessile_abbigliamento for tessile abbigliamento, calzaturiero, lavorazioni_a_mano (a mano e su misura), pulitintolavanderie and occhialeria (levels 1-6, the 6S of the first three with the quadri indennità of 20.66 conglobated), chimica (chimica, concia, gomma and plastica: levels 1-7 and 5s), vetro (the same table, its own trasferta and 5s increment) and ceramica (levels A-G). A level the sector's table does not print is rejected (Level.absent_subsectors: no 6S for chimica, vetro, ceramica and occhialeria, no 1-6 for ceramica). Chimica, vetro and ceramica take their own increments and apprenticeship groups; the other sectors keep the tessile ones.

    **Applies when:** a fact the request cannot express: never recorded on a run.

    **Remediation:** Resolved (review of 2026-12-07): the four other sector tables are modelled from the page images, checked against the printed increases, and the levels a table lacks are rejected.

!!! note "tessile-moda-artigianato-confartigianato/chimica_ceramica_level_rules · seniority · impact yes · resolved"
    SUB-SECTOR RULES (chimica and ceramica, art. 67-68, stesura 16 July 2024 pp. 89-95, 133-134): five biennial increments by sector and level and three apprenticeship groups each; apprentices 6 EUR per increment from 2025. The impiegati amministrativi of every sector take the track impiegati_amministrativi (3 years, 70-90%) when Apprentice.track names it. The quadri of chimica (level 7) take the art. 120 indennità di funzione of 51.60, the occhialeria quadri on level 6 the art. 119 one of 20.66 (role quadro), both absorbing up to half of the individual superminimo; ceramica prints no level allowance. The levels holding several categories read Employment.category, as the LEVEL CATEGORY note says.

    **Applies when:** `seniority` applies; level in 5s, 7, A, B, C, D, E, F, G.

    **Remediation:** Resolved (review of 2026-12-07): the administrative track, the chimica quadri allowance and the occhialeria quadri allowance are modelled; the category stays a fact of the worker.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| SOURCE: kitech.it cited as accessible URL proxy; primary source is FEMCA CISL Bergamo salary sheet (local PDF, 4 tranches Jul 2024–Oct 2026) against which all values were verified. | tabella_retributiva | 2024-07-16 | [↗](https://www.kitech.it/ccnl/tessile-abbigliamento-artigianato) |
| SOURCE: EBER Allegato 2 'Sintesi codifica contratti INPS e CNEL' — CNEL code V751, INPS code 003. Cross-validated: acconciatura H515 matches repo. | altro | — | [↗](https://www.eber.org) |
| SOURCE: Rinnovo signed 16 luglio 2024. Confirms Art. 68 Section 7 retribution 'Omissis' (unchanged from 2017 base). Apprentice seniority raised to 6.00 from 2025-01-01 for hires after 17 Jul 2024. | altro | 2024-07-16 | [↗](https://olympus.uniurb.it) |
| SOURCE: CNA PDF base CCNL 2017-12-14 — Art. 67 seniority amounts (per-level), Art. 68 apprenticeship percentages (3 gruppi, unchanged in 2024 rinnovo). Signatories from signature page. | altro | 2017-12-14 | [↗](https://www.cna.it) |

??? note "Coverage notes"
    SALARY MODEL: conglobated (minimi tabellari conglobati). Back-calculation: L3 Jan 2025 = 1502.03/173 = 8.68 EUR/h; L4 Jan 2025 = 1566.69/173 = 9.05 EUR/h; L6 Jan 2025 = 1849.57/173 = 10.69 EUR/h — consistent divisor 173 across levels confirms conglobated model.
    
    CNEL CODE: V751 confirmed from EBER (Ente Bilaterale Emilia-Romagna) 'Allegato 2 — Sintesi codifica contratti INPS e CNEL', INPS code 003. D025 found on lavoro-economia.it refers to the older separate 'Area Tessile-Moda' pre-unification entry; V751 covers the current unified area contract (tessile+chimica+ceramica).
    
    TRANCHE DATES: four tranches — 2024-07-01 (retroactive from renewal 16 Jul 2024), 2025-01-01, 2025-10-01, 2026-10-01. Source: FEMCA CISL Bergamo salary sheet, cross-checked kitech.it.
    
    HOURLY DIVISOR: 173, derived from 40-hour work week (Art. 9 CCNL tessile-moda artigianato). Formula: 40 h/week × 52/12 = 173.33 rounded to 173 per contract.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). Source: ilccnl.it / CNA PDF art. mensilità aggiuntive.
    
    SENIORITY: biennale (every 24 months), maximum 4 scatti. Per-level amounts from Art. 67 CNA PDF 2017 (primary source): 6S=15.49, 6=12.91, 5=10.85, 4=9.30, 3=8.26, 2=7.75, 1=7.23 EUR. Unchanged in 2024 rinnovo.
    
    APPRENTICE SENIORITY: raised from 5.16 to 6.00 EUR by 2024 rinnovo (Art. 25), effective 2025-01-01 for new hires after 17 Jul 2024. Modelled as uniform 6.00 from 2025-01-01 (pre-Jul-2024 hires staying at 5.16 not separately tracked — minor simplification for new engagements).
    
    APPRENTICESHIP: 3 gruppi (Art. 68 CNA PDF 2017, Section 7 retribution marked 'Omissis' in 2024 rinnovo = unchanged). Gruppo 1 (destination levels 4-6S, max 54 months), Gruppo 2 (destination level 3, max 42 months), Gruppo 3 (destination level 2, max 24 months). Level 1 has no apprenticeship track.
    
    Level 6S indennità di funzione (EUR 20.66) confirmed fixed across all four tranches. Verification 2026-09-09: web sources show L6S minimi (without indennità) as 1922.59/1975.32/2039.91/2112.41 (Jul 2024/Jan 2025/Oct 2025/Oct 2026); file stores 1943.25/1995.98/2060.57/2133.07 — difference exactly 20.66 EUR at every tranche (kitech.it Oct 2025 confirmation plus back-check against all 4 tranches). Indennità conglobata in base_salary (no separate fixed_allowances entry).
    
    APPRENTICE SENIORITY: 5.16 EUR a biennium (Art. 67, p. 78) until 2024, 6.00 from 1 January 2025 (renewal of 16 July 2024, p. 23, 'non rapportato alla percentuale di progressione retributiva'); the apprentices in service on 16 July 2024 keep the 5.16 (apprentice_cohort), read from the hire date of the employment.
    
    LEVEL CATEGORY (Art. 29, CCNL text 2017 p. 26; stesura 2024 p. 28): 'Ferma restando la ripartizione del personale nelle qualifiche "operai", "intermedi", "impiegati", "quadri"', levels 2-4 hold impiegati and operai, level 5 impiegati and intermedi, and the Occhialeria and Chimica/Ceramica scales are their own: the category is a fact of the worker the run reads from Employment.category (the INPS rate of the artigianato differs for the impiegati). Level 6S is the quadri (Level.category).
    
    INPS: reuses 2026-artigianato.json (ARTIGIANATO sector).
    
    APPRENTICE INPS RATES (artigianato): 10% of L. 296/2006 art. 1 c. 773 plus the 1.61% NASpI and integrativo, 11.61% for the employer (3.11% and 4.61% in the first two years of a firm up to 9 employees) and 5.84% for the worker. The 0.91 reduction of the artisan employers does not apply to apprentices: 'sul contributo per gli apprendisti non trovano applicazione le riduzioni del cuneo contributivo di cui alle leggi n. 388/2000 e n. 266/2005' (INPS circ. 140/2012 par. 3.3, https://servizi2.inps.it/servizi/Bussola/VisualizzaDoc.aspx?sVirtualURL=/Circolari/Circolare%20numero%20140%20del%2014-12-2012.htm, sha256 67d04317e66825fdb2cf6aa0b3106e644d76461e3e6ec17cd456b307948701a7). The wage-integration contribution of the sector is the FSBA, paid outside INPS (F24, code EBNA), not part of the INPS employer rate.
    
    SICKNESS WINDOW (Area Tessile/Moda, art. 97, PDF p. 99): the job is kept for 12 months, and the obligation ends 'ove nell'arco di 21 mesi si raggiunga il limite predetto anche con più malattie' (sickness_rules.comporto_windows: 365 days over 21 months). The pay bands of arts. 109 and 118 name no window across episodes: they are counted on the episode and its relapses. The chimica and ceramica sub-sectors of the same CCNL have comporto rules of their own, not modelled (see the sub-sector note).
    
    TERMINATION NOTICE (art. 103 of the text of 16 July 2024), by sector: EmployerProfile.subsector selects the table and a run that states none is asked (tessile_abbigliamento for the textile and clothing companies). Not read: the notice may not overlap the ferie and, in the textile area, the marriage leave; in the chemical, glass and ceramics sectors the impiegato who leaves for age limits has a notice only past 20 years of service, the indemnity of piecework is on the mean of three months and that of a continuous shift takes a third of its percentage (pp. 122-123); the 10 days of the apprentices of occhialeria hold for a withdrawal during the training too, where the run takes the days of the level; a sickness does not interrupt the notice at the end of an apprenticeship (p. 97), which the run of the textile area suspends; an operaio of level 5 of the textile area has no term in the table.
    
    INPS RATES: the employer and worker INPS rates of the sector (artigianato) are totals no 2026 INPS or association table confirms: the only component split found is the INPS guide of 2012 and the 2026 totals come from a software house page that does not prove its year. The contributions of every run rest on them. The artigianato rates are sourced on the INPS tables of 2007 (circ. 136/2007 allegato 2) and 2013 (Tabella 4.1), with the Fondo garanzia 0.20% of circ. 70/2023; their continuity to 2026 is the maintainer decision of 2026-12-05 (contribution/2026/artigianato.json).
    
    TRASFERTA (art. 85, stesura 16 July 2024, https://www.confartigianatovicenza.it/wp-content/uploads/2026/01/01_CCNL-Area-Moda-Chimica-16.07.2024_stesura-definitiva.pdf, sha256 a42631366ff40865c48517ad61ee7b93002a1a938945946741cff3161d30f310, PDF pp. 112-113, read on the page images): chimica, concia, gomma and plastica 50% of the monthly pay over 25 per day of a mission over 12 hours (35% after the first month, 20% after the second and for habitual travel); vetro operai 20% of the minimo over 25 past 24 hours (15% after the first month and for habitual travel); vetro impiegati 40% over 12 hours up to day 6, 25% from day 7 to day 30, 20% from day 31 or for habitual travel (work_rules.travel_allowance, by_subsector vetro). Tessile/moda and ceramica leave the diaria to company or territorial agreement: the caller states it as TravelAllowanceEvent.daily_amount, and a trasferta without it is paid none with a notice that does not block. The second month starts on day 31, the day after the 7-30 band ends: maintainer decision of 2026-12-07 (general criterion: worker-favourable reading: a calendar month may run past day 30, and the 25% then lasts no longer than the text's band). Vetro is its own sub-sector (maintainer decision of 2026-12-07): it takes the chimica tables, increments and apprenticeship, and its own trasferta and 5s increment. Art. 67 prints '5° S 16,01 solo settore vetro' and no amount for the 5s of chimica, concia, gomma and plastica, which the minimi of the verbale of 22 July 2024 (p. 5) still list: the 5s of vetro takes 16.01, the 5s of chimica the 15.49 of level 5, maintainer decision of 2026-12-07 (general criterion: worker-favourable reading: an increment rather than none for a level the table prints).
    

## Raw data

The contract file this page is generated from: [`agreement/tessile-moda-artigianato-confartigianato.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/tessile-moda-artigianato-confartigianato.json).

## Usage example

```python
--8<-- "docs/examples/agreement/tessile-moda-artigianato-confartigianato/example.py"
```
