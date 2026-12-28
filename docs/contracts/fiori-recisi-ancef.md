# CCNL Fiori Freschi Recisi, Verde e Piante Ornamentali (ANCEF)

| | |
|---|---|
| **CNEL code** | `H201` |
| **Sector** | Fiori recisi, verde e piante ornamentali (import-export) |
| **Family** | `commercio` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2023-03-30 |
| **Workers** | 1,341 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 5 of 76 |

[← Contracts index](index.md)

??? note "Signatories"
    - ANCEF
    - FLAI-CGIL
    - FISASCAT-CISL
    - UIL Tucs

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
| **Rule provenance** | 42 verified / 6 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2023-03-30 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2026-01-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-14 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Articolo 46 - 13° Mensilità (p. 29): "Nel caso di inizio o di cessazione del rapporto di lavoro durante il corso dell’anno, e sempre che sia superato il periodo di prova, il lavoratore avrà diritto a tanti dodicesimi dell’ammontare della tredicesima mensilità per quanti sono i mesi di servizio prestati nell’azienda, intendendo per mese intero, le frazioni pari o superiori a 15 giorni.". Added: at_least 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-11-08: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 30 values found verbatim on the cited pages and marked verified; 2 left as they were (derived or not on a text page).

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 29 of the CCNL 2023-2026 (permits, 39-hour week, March payout).

    - The file had the ferie but no permit: added the 32 hours of ex festivita and 40 of reduction, their absorption by the 39-hour week and the payout with the March pay of the next year.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Ferie at termination and the day and hour quotas of the CCNL 2023-2026.

    - The file had no basis for the leave left at termination: added the twelfths (15 days or more a month), the 1/26 day and the 1/170 hour.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Articolo 31 - Giorni festivi (holiday on a Sunday).

    - The file had no clause for a holiday falling on a Sunday, so its further daily quota was not paid: added the clause with the holidays the text lists and 4 November.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Artt. 31 and 33 of the CCNL 2023-2026.

    - Corrected the holiday (55%) and night (70%) overtime bands, added the night-holiday band (75%), the 48th-hour threshold and the 50% ordinary holiday premium; the premiums are on the retribuzione globale.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 30 of the CCNL 2023-2026.

    - Added the rest-day premium of Art. 30: 50% of the hourly quota of the retribuzione globale, the hours compensated by rest.

??? note "Review 2026-11-14: claude-opus-5-5"
    **Scope:** Art. 54 of the CCNL 2023-2026.

    - The file had no fund: added Fondo EST and its element in place.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: none.night_work, none.shift_work.
    - Left out: travel: kind bands applied by hand.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Whether apprentices accrue seniority increments.

    - The signed texts read are silent on the seniority of apprentices and the law sets no amount: apprentice_seniority declared an unsourced residual (SILENT criterion).

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Travel allowance of art. 39.

    - Art. 39 lett. d (PDF p. 24): percentages of the daily retribuzione globale by mission hours, Italy and abroad; the allowance is compensatory within the IRPEF exempt values and pay above them (TFR above the exempt amount).

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority.

    - The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).

??? note "Review 2026-12-11: claude-opus-5-5"
    **Scope:** Art. 64 notice for every level, both causes and the five- and ten-year service ceilings.

    - All four rows and three service columns are calendar days. Art. 64 does not stipulate a special start or inclusion of the indemnity in the TFR base.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Regulation of Fondo Est, arts. 3, 4.1 and 4.2, on the contribution in a month without pay.

    - A month of 2026 wholly in an unpaid leave charged the employer 10.00 EUR and the 10% of solidarity, and the worker 2.00 EUR. Nothing is due: the regulation suspends the contribution.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal that set the tables in force was signed before the window of L. 199/2025 art. 1 c. 7: no 5% tax and no notice.
    - Signed before 1 January 2024: the tranches of 2024, 2025 and 2026 are taxed as usual.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The months the quattordicesima accrues over, Articolo 47 - 14° Mensilità, p. 29 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.

??? note "Review 2026-12-24: gpt-6-sol"
    **Scope:** Blind reading of the clause by a separate model on the text layer of p. 29 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `Q` | Quadro | € 2,700.25 | 2026-01-01 |
| `1S` | 1° Super | € 2,460.21 | 2026-01-01 |
| `1` | 1° livello | € 2,185.36 | 2026-01-01 |
| `2` | 2° livello | € 1,920.48 | 2026-01-01 |
| `3` | 3° livello | € 1,792.57 | 2026-01-01 |
| `4` | 4° livello | € 1,655.26 | 2026-01-01 |
| `5` | 5° livello | € 1,576.97 | 2026-01-01 |
| `6` | 6° livello | € 1,478.65 | 2026-01-01 |

## Seniority increments

**Cadence:** every 36 months

**Maximum:** 10 increments

| Level | Increment (monthly) |
|---|---:|
| `Q` | € 34.70 |
| `1S` | € 30.30 |
| `1` | € 29.50 |
| `2` | € 26.90 |
| `3` | € 25.00 |
| `4` | € 23.70 |
| `5` | € 23.10 |
| `6` | € 22.40 |

## Apprenticeship

**professionalizzante - dest livelli 1-2** (type: `under_classification`)

Destination levels: `1`, `2`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 18 | not applicable | 2 |
| 18 | end of track | not applicable | 1 |

**professionalizzante - dest livelli 3-4** (type: `under_classification`)

Destination levels: `3`, `4`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 15 | not applicable | 2 |
| 15 | end of track | not applicable | 1 |

**professionalizzante - dest livello 5** (type: `under_classification`)

Destination levels: `5`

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
| https://www.ccnlportatili.it/ccnl/fiori-recisi/ | altro | 2023-03-30 | [↗](https://www.ccnlportatili.it/ccnl/fiori-recisi/) |
| https://www.redigo.info/tabelle-retributive/fiori-recisi-ancef | tabella_retributiva | 2023-03-30 | [↗](https://www.redigo.info/tabelle-retributive/fiori-recisi-ancef) |
| https://olympus.uniurb.it/index.php?option=com_content&view=article&id=29864 | altro | 2023-03-30 | [↗](https://olympus.uniurb.it/index.php?option=com_content&view=article&id=29864) |

??? note "Coverage notes"
    CCNL signed 30/03/2023 by ANCEF, FLAI-CGIL, FISASCAT-CISL, UIL Tucs. Valid 01/01/2023-31/12/2026.
    
    Salary model: conglobated. ilccnl.it shows contingenza=0 and EDR=0 for all levels at 2026-01-01. No split components.
    
    8 levels (highest to lowest): Q, 1S, 1, 2, 3, 4, 5, 6. 4 tranches: 01/01/2023, 01/01/2024, 01/01/2025, 01/01/2026.
    
    Salary values at all 4 tranches confirmed from redigo.info tabelle retributive (structured table, all 8 levels).
    
    Additional months: 14. Art. 38 (tredicesima) + Art. 39 (quattordicesima). Confirmed from FISASCAT announcement.
    
    Hourly divisor: 170. Art. 45 of the CCNL. Confirmed from ccnlportatili.it and ilccnl.it.
    
    Seniority (Art. 48): triennale cadence (36 months), maximum 10 scatti. Per-level amounts confirmed from ccnlportatili.it; Q and 1S and levels 1-2 amounts cross-checked against ilccnl.it (Q=34.70, 1S=30.30, 1=29.50, 2=26.90).
    
    Apprenticeship (Art. 15): under_classification. Durations by destination group confirmed from olympus.uniurb.it (2023 renewal): L1-L2=36mo, L3-L4=30mo, L5=27mo. L5 structure (12mo at lb=1, then lb=0) confirmed from esterinocafasso.it 2023 renewal coverage.
    
    Headcount: 1,341 workers (ADAPT 18 Rapporto CNEL, 2022 UniEmens data). FISASCAT quotes ~15,000 addetti del settore — this is sector-wide (including florists and growers under other CCNLs); ADAPT figure is INPS code H201 only.
    
    L1-L2 and L3-L4 apprenticeship pay progression (2 levels below for first half, 1 level below for second half) confirmed from 2023 renewal news (UILTuCS / farecontrattazione.adapt.it): "due livelli inferiori alla mansione per la prima metà, un livello inferiore per la seconda metà." For L5: 12mo at level 6, then level 5 (from olympus.uniurb.it). Modelled as under_classification tracks (levels_below 2 then 1; L5 1 then 0). Durations are confirmed from olympus.uniurb.it; the internal half-split structure is not independently confirmed from the 2023 CCNL primary text for L1-L4 (review of 2026-10-30)
    
    tax_sector=terziario: ANCEF represents importers and wholesalers of cut flowers (commercio all'ingrosso). The INPS sector code is terziario (commercial trade, ATECO G). Terziario rates (FISASCAT/Confcommercio). This is consistent and confirmed — no dedicated floricoltura INPS sector code exists for the importing/wholesale sub-sector.
    
    PERMITS (Art. 29, CCNL 2023-2026, p. 21): 32 hours of ex festività and 40 hours of reduction a year; a 39-hour week, the employer's alternative to 40, absorbs the 32 hours and 16 of the 40 (full_time_weekly_hours); the hours not taken within the year are paid with the retribuzione di fatto of the March pay of the next year (the engine carries them to March and pays what is left then). The text does not say how the hours accrue in a partial year: no month rule, the balance of a partial year is marked inexact.
    
    LEAVE AT TERMINATION (CCNL 2023-2026 pp. 22 and 27): ferie in twelfths, a fraction of fifteen days or more counting as a month, each day paid at the monthly pay over 26; the permit hours left at the hourly quota (1/170).
    
    HOLIDAY ON A SUNDAY (Articolo 31 - Giorni festivi, p. 21-22): a listed holiday falling on a Sunday pays a further daily quota (1/26 of the monthly pay); 4 November, celebrated on the first Sunday of November, takes the same treatment.
    
    OVERTIME (Art. 33): on the retribuzione globale, 30% from the 41st to the 48th weekly hour, 55% beyond, 55% on holidays, 70% at night (22-6), 75% at night on holidays; work on a holiday paid with 50% (Art. 31). The bands previously had 50% for holiday and night overtime and no night-holiday band.
    
    FUNDS (art. 54): Fondo EST for the permanent workers, 10 EUR by the employer and 2 by the worker a month, else an element of 16 EUR for 14 months (read in the TFR base as normal pay). The fixed terms and the seasonal workers are left to the next renewal.
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own, and no apprentice amount is modelled. The engine pays no increment during the apprenticeship (provisional); the run is affected when the apprentice has matured increments the level pays. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    

## Raw data

The contract file this page is generated from: [`agreement/fiori-recisi-ancef.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/fiori-recisi-ancef.json).

## Usage example

```python
--8<-- "docs/examples/agreement/fiori-recisi-ancef/example.py"
```
