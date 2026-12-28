# CCNL Radiotelevisivo — Settore Radiofonico

| | |
|---|---|
| **CNEL code** | `G091` |
| **Sector** | radiotelevisione — settore radiofonico |
| **Family** | `spettacolo-media` |
| **Tax sector** | `spettacolo` |
| **Last renewal** | 2026-01-08 |
| **Workers** | 12,941 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | not surveyed |

[← Contracts index](index.md)

??? note "Signatories"
    - Confindustria Radio Televisioni
    - ANICA
    - SLC-CGIL
    - FISTEL-CISL
    - UIL-COM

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
| **Rule provenance** | 35 verified / 0 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2026-01-08 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2027-06-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-17 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-01 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-04 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | gpt-6-sol (ai) | confirmed |

??? note "Review 2026-10-17: claude-opus-5-5"
    **Scope:** The minimi tabellari of the Settore radiofonico against the tables of the renewal published by Confindustria Radio Televisioni.

    - The minimi of the 6 levels from 2026-01-01 to 2027-06-01 (PDF p. 2, text layer; the same tables are in the consolidated CCNL 2026, PDF pp. 74-75) match the file and move from assumed to verified.
    - The ruleset names this source, published by Confindustria Radio Televisioni, the employer signatory: source_type contracting_party instead of estimated.

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 45 - Tredicesima mensilità (p. 76): "Nel caso di inizio del rapporto durante il corso dell’anno, il lavoratore avrà diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità per quanti sono i mesi di servizio prestati nell’Azienda. Le frazioni di mese superiori a 15 giorni saranno da considerare mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-11-01: claude-opus-5-5"
    **Scope:** The notice clause (Art. 64 - Preavviso di licenziamento e dimissioni, p. 86).

    - Notice bands by level and service checked against the PDF by a separate session (delegated search and independent verification): work_rules.notice.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256.

    - Applied: work_rules.parental_hourly.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: travel.
    - Left out: bands[0:night]: quote skipped; bands[1:holiday]: quote skipped; bands[2:sunday]: quote skipped; bands[3:night_holiday]: quote skipped; bands[4:day_shift]: quote skipped; bands[5:night_shift]: quote skipped.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Whether apprentices accrue seniority increments.

    - The signed texts read are silent on the seniority of apprentices and the law sets no amount: apprentice_seniority declared an unsourced residual (SILENT criterion).

??? note "Review 2026-12-04: claude-opus-5-5"
    **Scope:** Values without a verified source, read against the signed texts by a pi job; quotes located by sha256 and page.

    - 8 values equal to the signed texts: additional_months[2026-01-01], levels[1].fixed_allowances[CONTINGENZA], levels[2].fixed_allowances[CONTINGENZA], levels[3].fixed_allowances[CONTINGENZA], levels[4].fixed_allowances[CONTINGENZA], levels[5].fixed_allowances[CONTINGENZA], levels[6].fixed_allowances[CONTINGENZA], seniority_increments

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** The quote of pay per day and per hour (art. 45 of the CCNL 2023, art. 43 of the text of 8 January 2026) and, for the radiofonico sector, the supplements of arts. 41-44.

    - The file had no overtime band, no night, holiday or shift supplement and no rule for holidays on Sunday.
    - Arts. 41-45 of the CCNL 2023 (arts. 41-43 of the text of 8 January 2026) are common to the televisivo and radiofonico sectors: the bands are those of the televisivo file.
    - The file had no absence rule and the hourly divisor 173 was assumed.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority.

    - The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** The INPS position of the broadcasters' employees: FPLS enrolment, CIGO or FIS, minor rates.

    - The file used the industria rates, with CIGO and no malattia for impiegati; the broadcasters pay FIS and CIGS and every FPLS worker pays malattia: the terziario totals match.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** The FPLS solidarity and daily bands against INPS circ. 6/2026 par. 10.

    - The FPLS rules above the massimali were a limitation: the spettacolo sector models them.

??? note "Review 2026-12-06: claude-opus-5-5"
    **Scope:** FPLS fixed terms: IDIS 1%, 1.10% additional NASpI and the sickness and maternity ceiling of 120 euro a day.

    - Every fixed term owes the IDIS 1% and the 1.10% additional NASpI (maintainer decision of 2026-12-06 on circ. 56/2024 p. 8): modelled through parameters.fpls_discontinuity; permanent workers unchanged.
    - The 120 euro daily ceiling of the fixed-term sickness and maternity contributions (circ. 6/2026 p. 11) is modelled as the net of the R808/R809 recovery by maintainer decision of 2026-12-06.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** The weekly hour thresholds of the overtime bands (total hours already worked in the week, OvertimeEvent.weekly_hours_before) against the signed text.

    - Art. 44 (p. 31): 'Le prestazioni straordinarie oltre le 48 ore settimanali saranno compensate con le seguenti maggiorazioni. 34% in orario diurno; 44% in orario notturno; 54% in orario festivo; 74% in orario festivo notturno.' The *_OLTRE_48 bands had threshold 8 (overtime hours) where the engine reads total weekly hours: now 48.

??? note "Review 2026-12-11: claude-opus-5-5"
    **Scope:** Art. 51 sickness, CCNL text of 2026, PDF pp. 78-79.

    - 15 months of comporto in 36; full net pay six months, half net pay six months only where INPS does not pay.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** The daily hour threshold of the overtime bands: which hours of the day it counts.

    - Art. 44 (2023 text, p. 31; art. 42 of the 2026 text, PDF p. 71, read on the page): the occasional overtime takes the second rates 'dopo la 1ª ora giornaliera' of work past the normal schedule, whatever its kind. The engine now places the first hour from the events of the day.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Arts. 64 and 65 (PDF p. 86, page image): the pay of the indemnity in lieu of notice and its place in the TFR, against arts. 2118 and 2121 c.c. (Normattiva).

    - The provenance said that the ratei of the extra months are set only where the text states them, while the run always pays them. The clause names the rateo of the 13th. The amount does not change.
    - tfr_base was unset, as if the text were silent: the CCNL lists the TFR pay without the indemnity. It stays out of the base.

??? note "Review 2026-12-23: gpt-6-sol"
    **Scope:** Blind reading by a separate model of the text named in the sources alone: on which pay the notice not given is owed by the employer and by the worker, and whether the indemnity is in the TFR. The model was asked what the clauses say and leave open, without the reading of this file; the PDF has no text layer, and the clauses the findings rest on were then read on the page images (PDF p. 86).

    - Confirmed: art. 64 names the rateo of the 13th and measures the debt of either party; the TFR list of art. 65 does not name the indemnity.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `6` | 6° livello | € 1,751.23 | 2027-06-01 |
| `5` | 5° livello | € 1,571.02 | 2027-06-01 |
| `4` | 4° livello | € 1,292.26 | 2027-06-01 |
| `3` | 3° livello | € 1,103.70 | 2027-06-01 |
| `2` | 2° livello | € 931.68 | 2027-06-01 |
| `1` | 1° livello | € 778.55 | 2027-06-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 12.39 |
| `2` | € 12.91 |
| `3` | € 15.49 |
| `4` | € 16.01 |
| `5` | € 18.08 |
| `6` | € 19.63 |

## Apprenticeship

**professionalizzante_breve** (type: `percentage`)

Destination levels: `2`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.80 | not applicable |
| 6 | 12 | 0.80 | not applicable |
| 12 | 18 | 0.85 | not applicable |
| 18 | end of track | 0.90 | not applicable |

**professionalizzante_esteso** (type: `percentage`)

Destination levels: `3`, `4`, `5`, `6`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 6 | 0.80 | not applicable |
| 6 | 12 | 0.80 | not applicable |
| 12 | 18 | 0.85 | not applicable |
| 18 | 24 | 0.90 | not applicable |
| 24 | 30 | 0.95 | not applicable |
| 30 | 36 | 0.95 | not applicable |
| 36 | end of track | 1.00 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

No CCNL-specific simplifications are recorded.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.confindustriaradiotv.it/ | associazione | 2026-01-08 | [↗](https://www.confindustriaradiotv.it/) |

??? note "Coverage notes"
    CCNL Radiotelevisivo 2026 signed 08/01/2026 in Roma. Employer: Confindustria Radio Televisioni (pres. Antonio Marano) and ANICA (pres. Alessandro Usai). Unions: SLC-CGIL (Sindacato Lavoratori della Comunicazione), FISTEL-CISL (Federazione Informazioni Spettacolo e Telecomunicazioni), UIL-COM (UIL Comunicazione). Signatories sourced from Art. 1, page 7 of CCNL PDF.
    
    Source anchor: https://www.confindustriaradiotv.it/ is the employer association homepage; a direct PDF permalink was not published. PDF read locally as ccnl_radiotv_2026.pdf (81 MB, read 2026-09-12).
    
    SPLIT model: paga base (minimo tabellare, Art. 43) + contingenza congelata al 1° novembre 1991 (Allegato A). EDR not present in 2026 CCNL.
    
    DUAL-SECTOR contract: Settore Radiofonico (6 livelli) modelled separately from Settore Televisivo Multimediale (9 livelli) in radiotelevisive-televisivo.json because merged file violates the engine monotonicity constraint (see TV file).
    
    Radio sector has two new tranches only: 01/01/2026 and 01/06/2027. No 01/01/2028 tranche for Radio (TV has three tranches). The pre-2026 CCNL column values (from the 2022 contract) are not modelled.
    
    Apprenticeship (Art. 27): Radio L3+ table on page 43 of the PDF labels both apprenticeship rows as '2° livello CCNL' (apparent typo). Reconciled using Art. 27 page 37 cross-reference: TV L3 <-> Radio L2 (24 months), TV L4 <-> Radio L3, TV L5 <-> Radio L4, TV L6 <-> Radio L5, TV L7 <-> Radio L6. Second row is Radio L3+ (60 months). This is a source-document typo reconciled via Art. 27 intra-document cross-reference.
    
    Radio L4 scatto (16.01) verified directly from Art. 46 page 75 of CCNL PDF. Does not follow pattern Radio L3=TV L3=15.49, Radio L5=TV L4=18.08; 16.01 is explicitly listed in the Radio sector table as '4° ivello' (PDF typo).
    
    Apprenticeship open tail: the final period of each track has months_until=null as required by the engine schema (validate_open_sequence enforces open-ended last period). Radio breve track (L2, max 24 months) ends {18, null, 0.90}; esteso track (L3-L6, max 60 months) ends {36, null, 1.00}.
    
    INPS: the employees of radio and television companies, administrative and technical staff included, are insured with the FPLS (D.M. 15 March 2005, G.U. 80/2005, voce 17: 'impiegati amministrativi e tecnici dipendenti [...] dalle imprese radiofoniche, televisive o di audiovisivi'). The broadcasters have CSC 1.18.08 (ATECO 60.10/60.20, INPS circ. 80/2014 all. 1, p. 201) but are outside the CIGO of art. 10 D.Lgs. 148/2015, so they pay the FIS and, over 15 employees, the CIGS. The FPLS minor rates of a permanent worker (malattia 2.22 for every category, maternità 0.46, CUAF 0.68, NASpI 1.61, Fondo garanzia 0.20; INPS circ. 124/2017 and 56/2024) with FIS and CIGS give the same totals as the terziario totals (malattia 2.44 + maternità 0.24): the spettacolo sector holds them with the FPLS solidarity above the massimali and the daily bands of the workers enrolled by 1995 (contribution/2026/spettacolo.json).
    
    FPLS FIXED TERM (D.Lgs. 175/2023 art. 7; INPS circ. 56/2024 pp. 3-8): from 1 January 2024 the employer of a fixed-term FPLS worker owes the discontinuity contribution IDIS of 1% and the additional NASpI at 1.10% in place of 1.40% (0.5 points more at each renewal, the c. 29 exclusions unchanged), both on the whole INPS base without the massimale. Circ. 56/2024 p. 8 excludes only the qualification codes of racecourses, gaming, betting and sport; the FPLS qualifications of radio and television companies' employees (group A 011-142, 156, 201, 204, 205, INPS circ. 83/2016 all. 1) are none of them. By maintainer decision of 2026-12-06 every fixed term of this CCNL owes the regime, the generic operai of code 205 included, which the D.M. 25 July 2023 list does not name (parameters.fpls_discontinuity). Permanent workers keep their rates (circ. 56/2024 p. 7).
    
    FPLS FIXED-TERM SICKNESS AND MATERNITY CEILING (L. 106/2022 art. 10 c. 1; INPS circ. 6/2026 p. 11): the sickness (2.22%) and maternity (0.46%) contributions of a fixed-term FPLS worker fall on the daily pay up to 120 euro in 2026, the excess paid being recovered in the UniEmens flow (codes R808 and R809). By maintainer decision of 2026-12-06 the run charges the net: the two contributions on min(INPS base of the run, 120 x FPLS days), the days being 26 times the share of the calendar days of the month the employment covers, an extra month paid apart taking its month of payment (spettacolo inps.fpls.fixed_term_minor_ceiling).
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own, and no apprentice amount is modelled. The engine pays no increment during the apprenticeship (provisional); the run is affected when the apprentice has matured increments the level pays. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    

## Raw data

The contract file this page is generated from: [`agreement/radiotelevisive-radiofonico.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/radiotelevisive-radiofonico.json).

## Usage example

```python
--8<-- "docs/examples/agreement/radiotelevisive-radiofonico/example.py"
```
