# CCNL Industrie Cineaudiovisive (ANICA)

| | |
|---|---|
| **CNEL code** | `G111` |
| **Sector** | Cinema e audiovisivo |
| **Family** | `spettacolo-media` |
| **Tax sector** | `spettacolo` |
| **Last renewal** | 2025-07-23 |
| **Workers** | 8,038 |
| **Ruleset version** | `2025.1` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 19 of 74 |

[← Contracts index](index.md)

??? note "Signatories"
    - ANICA
    - SLC-CGIL
    - FISTEL-CISL
    - UILCOM-UIL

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
| **Rule provenance** | 87 verified / 3 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-07-23 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-10-31 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-06 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 26 Gratifica natalizia o 13° mensilità (p. 19): "Nel caso di inizio o cessazione del rapporto di lavoro durante il corso dell'anno, il lavoratore ha diritto a tanti dodicesimi della gratifica natalizia per quanti sono i mesi di servizio prestato presso l'azienda. Le frazioni di mese superiori a 15 giorni sono considerate come mese intero di servizio.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-10-31: claude-opus-5-5"
    **Scope:** The comporto and the sick pay of the CCNL counted over several illnesses (work_rules.sickness_rules), read on the signed text.

    - Art. 35 of the CCNL 9.7.2019 (pp. 24-26, OCR of the signed scan): comporto 12 months, whole pay for 3, 5 or 8 months and half for 3, 4 or 4 by seniority, the absences of the 24 months before each new episode summed. The file kept 270 days of one illness at 100% with an unpaid carenza: corrected to a cumulation over two years with three seniority bands.

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** Values a primary-text verification found different from the printed tables (text layer).

    - 36 values corrected to the amounts printed on the cited pages.

??? note "Review 2026-11-08: gpt-6-sol"
    **Scope:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 19 values read identically by both readings and equal to the file.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 70 (Asfor Cinema) and Allegato n. 1 (Salute Sempre) of the CCNL of 23 July 2025.

    - Read both clauses on the page images. The file modelled no fund and stated that no public data existed: added the Asfor Cinema contribution (0,2% of the minimo, twelve months) and the Salute Sempre health fund (10 EUR a month, permanent workers after probation), and closed bilateral_funds_not_modelled.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night_early], bands[8:night_shift], bands[9:night_early].
    - Left out: bands[2:holiday]: more holiday bands the engine cannot tell apart; bands[3:holiday]: more holiday bands the engine cannot tell apart; bands[4:sunday]: more sunday bands the engine cannot tell apart; bands[5:sunday]: more sunday bands the engine cannot tell apart; bands[6:rest_day]: more rest_day bands the engine cannot tell apart; bands[7:rest_day]: more rest_day bands the engine cannot tell apart.
    - Sector agreements as EmployerProfile.subsector: distribuzione, produzione, doppiaggio, sviluppo_stampa, teatri_di_posa. Holiday, Sunday with moved rest and rest-day work 60% in the other sectors and 50% in the doppiaggio; the night from 21 in distribuzione, produzione and doppiaggio (from 22 in sviluppo e stampa); the 30% periodic night shift of the impiegati in the teatri di posa only. Hours paid apart: holiday and rest day; night, early night, night shift and Sunday with moved rest pay the premium only.
    - Art. 48 lett. d (PDF p. 34): trasferta 10% of the daily pay for a mission from 12 to 24 hours, times the days beyond.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** INPS regime of the film and audiovisual production employees: FPLS rates and wage-integration fund.

    - Cinema production employees are FPLS-insured and in the FIS, not the CIGO: tax_sector spettacolo. The fixed-term IDIS and additional NASpI of the FPLS remain a narrow limitation.

??? note "Review 2026-12-06: claude-opus-5-5"
    **Scope:** FPLS fixed terms: IDIS 1%, 1.10% additional NASpI, the workers admitted, and the sickness and maternity ceiling of 120 euro a day.

    - Every fixed term owes the IDIS 1% and the 1.10% additional NASpI by maintainer decision of 2026-12-06 (circ. 56/2024 p. 8 code list): modelled, limitation fpls_fixed_term_rates closed.
    - The 120 euro daily ceiling of the fixed-term sickness and maternity contributions (circ. 6/2026 p. 11) is modelled as the net of the R808/R809 recovery by maintainer decision of 2026-12-06.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 2 of the Testo unificato of the CCNL of 23 July 2025, definitive signed text (PDF pp. 49-50, page images), with the classification for the levels of the fonici and capisquadra (pp. 6-8, page images).

    - Both terms of the operai are working days and the Saturday of a short week is one of them: a day is a sixth of the week on any week.
    - The earlier note left the clause out for want of a start and of the resignation terms: the page has both.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Art. 2 of the Testo unificato (PDF p. 50, page image): the row of the impiegati and the fonici with exactly five years of service.

    - The day of the fifth year took the row 'fino a 5 anni' for either party, while 'da 5 a 10 anni' names it too. A dismissal on that day now takes the longer notice; a resignation keeps the shorter.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The holidays paid on a Sunday: Art. 28 of the signed text of 23 July 2025, PDF p. 23 (page image), and of the 2019 text, PDF p. 20.

    - Art. 28 letter B) lists the Santo Patrono as item 5) and San Francesco (4 Ottobre) as item 7), confirms 16 August (San Rocco) as a holiday and pays 'una delle suddette festività' on a Sunday a 26th: the three were missing.
    - The rule cited the expired text of 2019; it now cites the signed text of 2025. The treatment of 4 November was not read again.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Overtime rates of the sector agreements of the signed text of 23 July 2025, PDF pp. 51-54, and art. 18, p. 13 (page images).

    - The file had 25%, 50%, 65% and 75% for every sector, from a secondary table. No sector agreement prints them: each has its own rates, three of them by the hour of the day.
    - U_NIGHT_0 now names the five sectors, with the same rate: a run that states no sector is told so, and is priced with the first one.
    - Declared readings: the 35% of the impiegati of the teatri di posa replaces the 30% alone; their overtime at night takes the rates of the straordinario feriale; the sixth day has one rate for all its hours.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Art. 34, Infortuni sul lavoro e malattie professionali (PDF p. 26-27, page image), on the pay of a work injury.

    - The file had no injury rule: the run paid the waiting days at the 60% of the law and no top-up.
    - Art. 34 pays the whole gross pay less the INAIL indemnity to the recovery and names no advance.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `7S` | Livello 7 Super (QA — Quadro) | € 2,909.42 | 2028-01-01 |
| `7` | Livello 7 (QB — Quadro) | € 2,786.30 | 2028-01-01 |
| `6S` | Livello 6 Super | € 2,527.34 | 2028-01-01 |
| `6` | Livello 6 | € 2,446.56 | 2028-01-01 |
| `5S` | Livello 5 Super | € 2,226.23 | 2028-01-01 |
| `5` | Livello 5 | € 2,171.58 | 2028-01-01 |
| `4S` | Livello 4 Super | € 2,103.30 | 2028-01-01 |
| `4` | Livello 4 | € 1,980.32 | 2028-01-01 |
| `3` | Livello 3 | € 1,789.31 | 2028-01-01 |
| `2` | Livello 2 | € 1,595.18 | 2028-01-01 |
| `1` | Livello 1 | € 1,421.34 | 2028-01-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `1` | € 12.65 |
| `2` | € 13.17 |
| `3` | € 13.94 |
| `4` | € 14.46 |
| `4S` | € 14.46 |
| `5` | € 16.01 |
| `5S` | € 16.79 |
| `6` | € 17.56 |
| `6S` | € 17.56 |
| `7` | € 19.37 |
| `7S` | € 20.17 |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

### Without monetary impact

!!! note ""
    SIMPLIFICATION: Apprenticeship provisions not modeled (primary CCNL text not publicly available). Field left empty.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.lavoro-economia.it/contratti-collettivi/ccnl.aspx?c=153 | altro | 2025-07-23 | [↗](https://www.lavoro-economia.it/contratti-collettivi/ccnl.aspx?c=153) |

??? note "Coverage notes"
    Salary model: conglobated (paga base unica, nessuna contingenza/EDR separata). Source: lavoro-economia.it c=153 (CNEL G111), tabella Jul 2026.
    
    Hourly divisor 173 (industria standard, confirmed from lavoro-economia.it). Daily divisor: 26.
    
    Additional months: 14 (tredicesima + quattordicesima). UILCOM informativa 24/07/2025.
    
    Seniority: 5 scatti biennali (cadence_months=24, maximum_count=5). Amounts from published table Jul 2026.
    
    Salary periods: 5 tranches — Jan 2025 (+45 at L4), Jan 2026 (+45 at L4), Jul 2026 (+90, published anchor), Jul 2027 (+90), Jan 2028 (+90). Source: quotidianopiu.it + lavoro-economia.it.
    
    Non-Jul-2026 salary values computed parametrically: each level scaled by the L4 ratio at each tranche. Published Jul 2026 values are the direct source; others are derived.
    
    FUNDS (CCNL of 23 July 2025, ANICA): Asfor Cinema (art. 70, p. 41), 0,2% of the minimo tabellare for every employee 'per ogni mese solare', paid by the employer (twelve months); Salute Sempre (Allegato n. 1, p. 56), 10 EUR a month (120 a year) paid by the employer for the workers 'a tempo indeterminato al superamento del periodo di prova' (apprentices included: their contract is permanent, D.Lgs. 81/2015 art. 41), with the 10% INPS solidarity contribution. The employer names the funds it pays (EmployerProfile.contractual_funds); a firm with its own health plan 'non inferiore' is exempt from Salute Sempre, and neither fund owes an element in its place.
    
    SICKNESS INPS REGIME: the employees insured with the Fondo pensioni lavoratori dello spettacolo, operai and impiegati alike, have their own INPS sickness indemnity (INPS circ. 132/2021): from the fourth day, 60% up to the 20th day and 80% from the 21st to the 180th (regime 'spettacolo'), with 40 daily contributions from 1 January of the year before (SicknessEpisode.daily_contributions).
    
    TERMINATION NOTICE, special cases not read: the notice of the operai may not overlap the ferie (art. 2, p. 49), which the engine moves for a whole CCNL and not for a category; the service as operaio counts in full after the passage to impiegato (art. 4, p. 50): it is in the recognised service the caller states (Employment.seniority); the party that receives the notice of an impiegato may end the employment at once and owe nothing for the days left (p. 50): the run is not told so and counts them as not worked. Levels 5 and 5S ask whether the worker is a fonico (Employment.roles, with fonico or empty).
    
    INPS: the employees of film and audiovisual production are insured with the Fondo pensioni lavoratori dello spettacolo (FPLS): IVS 33% (23.81 employer, 9.19 worker; INPS circ. 154/2014 pp. 3-4) up to the annual massimale, and for the workers enrolled before 1996 the daily massimale of 892 euro in 2026 with the 5% solidarity above it (circ. 6/2026 p. 10); sickness 2.22% (circ. 124/2017 p. 6). Film production is not in the CIGO of art. 10 D.Lgs. 148/2015, whose letter e) names only the 'noleggio e distribuzione dei film e di sviluppo e stampa di pellicola cinematografica': a producer with at least one employee is in the FIS (art. 29 c. 2-bis), which INPS lists for the FPLS workers (circ. 56/2024 p. 6: 0.50% up to five employees, 0.80% above). The spettacolo sector holds these rates (contribution/<year>/spettacolo.json).
    
    FPLS FIXED TERM (D.Lgs. 175/2023 art. 7; INPS circ. 56/2024 pp. 3-8): from 1 January 2024 the employer of a fixed-term FPLS worker owes the discontinuity contribution IDIS of 1% and the additional NASpI at 1.10% in place of 1.40% (0.5 points more at each renewal, the c. 29 exclusions unchanged), both on the whole INPS base without the massimale. Circ. 56/2024 p. 8 excludes only the qualification codes of racecourses, gaming, betting and sport; the FPLS qualifications of the film production, distribution, dubbing, development and sound-stage employees (group A 011-142, 155-158, 201, 203-205, 231, 232, INPS circ. 83/2016 all. 1) are none of them. By maintainer decision of 2026-12-06 every fixed term of this CCNL owes the regime, the generic operai of code 205 included, which the D.M. 25 July 2023 list does not name (parameters.fpls_discontinuity). Permanent workers keep their rates (circ. 56/2024 p. 7).
    
    FPLS FIXED-TERM SICKNESS AND MATERNITY CEILING (L. 106/2022 art. 10 c. 1; INPS circ. 6/2026 p. 11): the sickness (2.22%) and maternity (0.46%) contributions of a fixed-term FPLS worker fall on the daily pay up to 120 euro in 2026, the excess paid being recovered in the UniEmens flow (codes R808 and R809). By maintainer decision of 2026-12-06 the run charges the net: the two contributions on min(INPS base of the run, 120 x FPLS days), the days being 26 times the share of the calendar days of the month the employment covers, an extra month paid apart taking its month of payment (spettacolo inps.fpls.fixed_term_minor_ceiling).
    

## Raw data

The contract file this page is generated from: [`agreement/cinema-audiovisivi-industria.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/cinema-audiovisivi-industria.json).

## Usage example

```python
--8<-- "docs/examples/agreement/cinema-audiovisivi-industria/example.py"
```
