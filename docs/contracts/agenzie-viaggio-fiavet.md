# CCNL Agenzie di Viaggio e Turismo — Fiavet/Confcommercio

| | |
|---|---|
| **CNEL code** | `H052` |
| **Sector** | Turismo (agenzie di viaggio) |
| **Family** | `turismo` |
| **Tax sector** | `terziario` |
| **Last renewal** | 2024-07-26 |
| **Workers** | 562,729 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 11 of 125 |

[← Contracts index](index.md)

??? note "Signatories"
    - Fiavet (Federazione Italiana Associazioni Imprese Viaggi e Turismo)
    - Confcommercio
    - Filcams-CGIL
    - Fisascat-CISL
    - Uiltucs-UIL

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
| **Rule provenance** | 64 verified / 9 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-26 |
| **Last review** | 2026-12-25 |
| **Latest salary tranche** | 2027-12-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-06 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-07 | gpt-6-sol (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-13 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | gpt-6-sol (ai) | confirmed |
| 2026-12-25 | claude-opus-5-6 (ai) | corrected |
| 2026-12-25 | gpt-6-sol (ai) | flagged |

??? note "Review 2026-11-06: claude-opus-5-5"
    **Scope:** Apprentice seniority: artt. 64, 143 and 155 of the 2019 text (pp. 33, 57, 61).

    - APPRENTICE SENIORITY (CCNL Imprese di viaggi of 24 July 2019: art. 64 c. 1, p. 33; art. 143 c. 1 c), p. 57; art. 155, p. 61): the apprentice is paid a percentage of 'la normale retribuzione dei lavoratori qualificati di pari livello', whose voci include 'eventuali scatti di anzianità', and the six triennial increments count 'l'anzianità di servizio prestata senza interruzione': the level increments, scaled by the percentage.

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 10 values found verbatim on the cited pages and marked verified; 50 left as they were (derived or not on a text page).

??? note "Review 2026-11-07: gpt-6-sol"
    **Scope:** Monthly minimums: the June 2024 paga base and the tranche increments, read from the page by two independent sessions of another model without being told the expected value.

    - 60 values equal to the printed paga base or to the paga base plus the printed increments up to that date.

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Holidays falling on a Sunday: the clause proposed by a separate model from the targeted research, its quote checked on the downloaded text.

    - work_rules.sunday_holidays: 04-25, 05-01, 06-02, 01-01, 01-06, easter_monday, 08-15, 11-01, 12-08, 12-25, 12-26, patron, 11-04

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 14 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:holiday], bands[1:sunday], none.shift_work, none.night_work.
    - Left out: travel: kind share applied by hand; none.rest_day_premium: skipped.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Travel allowance, art. 184 cc. 2-6 (PDF p. 72), read in the cited file by sha256.

    - Applied: the diaria as a share of the daily pay, with the partial day, habitual travel and abroad rates.

??? note "Review 2026-12-04: claude-opus-5-5"
    **Scope:** Minimi from July 2024 to December 2027 against the signed ipotesi of 26 July 2024 (CNEL 194646), art. 147, read on the page image.

    - 50 minimi equal to the table of art. 147 (p. 29).
    - The signatories read on p. 1 and p. 42 are FIAVET, Confcommercio, Filcams, Fisascat, Uiltucs: Federviaggio does not sign this CCNL.
    - The 11 rules citing the 2019 CNEL PDF (now 404) are not rewritten by the 2024 text and stay as they were.

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** Coverage notes and provenance texts that named a resolved or removed limitation, or called unmodelled what the file now models: wording only, no value changed.

    - The note said the supplements on ordinary night and holiday hours were left to the caller; U_HOLIDAY_0 and U_SUNDAY_1 now pay holiday and Sunday work, only ordinary night hours stay with the caller.

??? note "Review 2026-12-13: claude-opus-5-5"
    **Scope:** The notice of art. 189-190, proposed by a separate model from the deposited CCNL of 2019 and checked against it and the renewal of 2024.

    - Art. 189 (PDF pp. 73-74) read; the 2024 renewal (OCR of the signed scan) amends no notice term. Encoded: 15 bands over 10 levels.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The pay of the professionalising apprentices, art. 64 of the signed FIAVET CCNL of 24 July 2019 (p. 33).

    - The third year at 90% ran without end. Art. 64: 'primo anno: 80%; secondo anno: 85%; terzo anno: 90%; dal quarto anno: 95%', the 95% applying to apprenticeships longer than 36 months and to the fourth annuity of seasonal cycles. Month 36 on is now paid at 95%.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The sickness top-up of art. 165 of the signed FIAVET CCNL of 24 July 2019 (pp. 64-65).

    - The bundle topped up to 100% from day 4. Art. 165 c. 1 b): 'il cento per cento della normale retribuzione per i primi tre giorni (periodi di carenza); il settantacinque per cento della normale retribuzione per i giorni dal quarto al ventesimo; il cento per cento della normale retribuzione per i giorni dal ventunesimo in poi.' Days 4-20 now reach 75%, day 21 on 100%.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The health funds of arts. 139 and 161: the 2019 text and the renewal of 26 July 2024.

    - The bundle had no health fund. Art. 161 enrols the permanent non-quadri in Fondo EST: 10 EUR a month from the employer (13 from January 2027) and 2 from the worker, or an element of 16 EUR on 14 months when the firm does not pay. Art. 139 enrols the quadri in Qu.A.S.: 340 EUR a year from the employer (360 from 2025, 380 from 2026) and 50 from the quadro, plus an enrolment fee of 340.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The hourly divisor of art. 146 for the 45-hour week.

    - Every worker took 172. Art. 146 sets 192 for the staff with a normal week of 45 hours (the discontinuous staff of art. 106 c. 4) and 172 for the 40-hour week.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The Quadrifor contribution of art. 141.

    - The bundle had no Quadrifor contribution. Art. 141 enrols the quadri at 75 EUR a year, 50 from the employer and 25 from the quadro.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The apprentice training outside the shift of art. 65 c. 4.

    - The bundle did not pay the training hours outside the shift. Art. 65 c. 4 pays them, out of the working time.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The Fondo EST enrolment fees of art. 161 cc. 2-3.

    - The Fondo EST had no enrolment fee. Art. 161 c. 2 of the 2019 text (p. 62) charges 15 EUR for a full-time worker and c. 3 8 EUR for a part-timer, from the employer.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** Fon.Te. rates and enrolment fee: art. 160 c. 3 of the CCNL of 24 July 2019 (p. 62) against the fund's operating instructions of 28 November 2025 (p. 11); the 2024 renewal does not touch them.

    - The enrolment fee of art. 160 c. 3, 11.88 EUR of the employer and 3.62 of the worker, was not modelled. The rates of the bundle (0.55% each of the TFR base) match the clause.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Regulation of Fondo Est, arts. 3, 4.1 and 4.2, on the contribution in a month without pay.

    - A month of 2026 wholly in an unpaid leave charged the employer 10.00 EUR and the 10% of solidarity, and the worker 2.00 EUR. Nothing is due: the regulation suspends the contribution.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The enrolment fee of Fondo Est: art. 161 cc. 2-3 (2019 text, p. 62) against par. 4.1.3 (p. 5) of the regulation of the fund in force from 26 November 2026.

    - The fee was charged at every hiring. The regulation leaves out the 'dipendenti già iscritti in precedenza al Fondo': none is charged for a worker stated as enrolled before. Not stated, it is charged as before, now with a notice of the amount.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** Arts. 54 and 55: the category each level admits, on the page images of the signed renewal of 2024 (pp. 18-23) and of the CCNL of 24 July 2019 (PDF pp. 28-30).

    - Levels 3 to 6 were reserved to the impiegati: a driver of level 5 stated as operaio was refused, and one whose category was not stated was taken for an impiegato, with the INPS sickness base and rate of an impiegato.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** What QuAS charges in the year a quadro is enrolled: the regulations of 2026 and 2025 on the page images (art. 3 and the tables), the guide for the firms of November 2026 (pp. 13, 17, 19, 22), the FAQ of the fund and the article of the agreement.

    - The worker's yearly 50.00 is due whole in the year of the enrolment, not a twelfth a month: a quadro hired on 10 March 2026 bore 41.70 and bears 50.00, all in the payslip of March.
    - The employer's share follows the table of the regulation, by months left with the 15th as the last day: hired on 10 March 2026, 10 months, 316.67, charged in March; hired on 20 March, 9 months, 285.00, where the file charged 10.
    - A quadro enrolled in an earlier year is charged as before, a twelfth a month.

??? note "Review 2026-12-24: gpt-6-sol"
    **Scope:** Blind reading of the first year in QuAS by a separate model, on the pages alone: regulations of 2026 and 2025 with the images of the tables, guide for the firms, FAQ and the article of the agreement. It saw neither our data nor our reading.

    - MATCH: the worker's share of the first year is whole, 50.00, and the firm's is divided by the table: 10 months, 317.00, for 10 March, 9 for 20 March, 11 for 16 January, none from 16 December. It read the same rule in the regulation of 2025.
    - MATCH: nothing more and nothing back for who leaves in the year; part-timers, fixed terms and the trial period owe the same; a passage to quadro counts from its own day; the first employer of the year pays the year and a second one owes and withholds nothing.
    - MATCH: art. 139 of 2019: silent on the first year, no mention of the regulation. The page of the renewal of 2024 could not be downloaded again and it did not read it.
    - NOT SETTLED for it: the payslip of the withholding. No text names it; it is sure only that the whole 50.00 is of the worker and that the firm pays it at once. The payslip of the enrolment stays a declared reading.
    - DIFFERENT, only on the cost of the firm: for a quadro enrolled in an earlier year whom a new firm hires on 15 June 2026 it prefers the whole 380.00 to the 222.00 of the table, on the words 'primo anno di iscrizione a QuAS', and calls the texts ambiguous. Kept on the table, as the guide counts every enrolment begun during the year (p. 19).
    - OPEN: a quadro of an earlier year who leaves in March still owes the fund the whole 50.00; no text says who bears the part not yet withheld. The run withholds a twelfth a month, as before.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The months the quattordicesima accrues over, Art. 158 cc. 3-4 - Quattordicesima mensilità, p. 28 (text layer).

    - Added the twelve months of the quattordicesima, July to June. The run of June computed them already; a run of July, which counted August to July and read the pay of July, is now refused.

??? note "Review 2026-12-24: gpt-6-sol"
    **Scope:** Blind reading of the clause by a separate model on the text layer of p. 28 alone: the months, the day and the pay of the quattordicesima, and a worker hired on 17 March 2026. It saw neither our data nor our reading.

    - MATCH: the twelve months before 1 July, so July to June, with high confidence; the clause gives them by the day and does not name the first and the last month.
    - MATCH: a worker hired on 17 March 2026 does not count July 2026, and a payment in the July payslip does not change the months.

??? note "Review 2026-12-25: claude-opus-5-6"
    **Scope:** The element a firm that omits the Fondo Est owes, art. 161 c. 12 (p. 63), and the pay of the hour, arts. 116, 143 and 146 (pp. 48 and 56).

    - The 16.00 a month was paid as a sum apart: the overtime, the notice and the sickness did not hold it. It is now pay of the month. The 13th and the 14th stay 16.00.

??? note "Review 2026-12-25: gpt-6-sol"
    **Scope:** The same clauses, on the text of the pages with open questions, without this file nor its answers.

    - Confirmed, arts. 161 c. 12, 143, 146 and 116: 16.00 for 14 payments, in the hour and in the 30%, 130.21 for ten hours; a superminimo of 100 is in both, 136.56.
    - OPEN: the clause is silent on the part time and on the apprentices. The reader finds the 16.00 better grounded whole; the engine follows the law, D.Lgs. 81/2015 art. 7 c. 2.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `QA` | Quadro A — Top management function | € 2,495.21 | 2027-12-01 |
| `QB` | Quadro B — Management function | € 2,310.11 | 2027-12-01 |
| `1` | Level 1 — Conceptual employee with managerial functions | € 2,152.33 | 2027-12-01 |
| `2` | Level 2 — Conceptual employee | € 1,967.21 | 2027-12-01 |
| `3` | Level 3 — Qualified employee | € 1,855.32 | 2027-12-01 |
| `4` | Level 4 — Employee | € 1,750.69 | 2027-12-01 |
| `5` | Level 5 — Executive tasks with practical preparation | € 1,641.83 | 2027-12-01 |
| `6S` | Level 6S — Practical and technical skills, work of normal complexity | € 1,578.72 | 2027-12-01 |
| `6` | Level 6 — Caretakers, doorkeepers and simple attendance | € 1,556.35 | 2027-12-01 |
| `7` | Level 7 — Auxiliary staff | € 1,458.41 | 2027-12-01 |

## Seniority increments

**Cadence:** every 36 months

**Maximum:** 6 increments

| Level | Increment (monthly) |
|---|---:|
| `QA` | € 40.80 |
| `QB` | € 39.25 |
| `1` | € 37.70 |
| `2` | € 36.15 |
| `3` | € 34.86 |
| `4` | € 33.05 |
| `5` | € 32.54 |
| `6S` | € 31.25 |
| `6` | € 30.99 |
| `7` | € 30.47 |

## Apprenticeship

**standard** (type: `percentage`)

Destination levels: `1`, `2`, `3`, `4`, `5`, `6S`, `6`, `7`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.80 | not applicable |
| 12 | 24 | 0.85 | not applicable |
| 24 | 36 | 0.90 | not applicable |
| 36 | end of track | 0.95 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

### Without monetary impact

!!! note ""
    Levels QA and QB (Quadri) excluded from the apprenticeship track (apprenticeship not applicable to Quadri by law).

!!! note ""
    Layer 3 (overtime, night shifts, public holidays) out of scope. Partly superseded: work_rules now holds overtime bands (OT_DIURNO, OT_NOTTURNO, OT_FESTIVO), the supplements on ordinary holiday and Sunday work (U_HOLIDAY_0, U_SUNDAY_1), leave and sickness rules; only a supplement on ordinary night hours is left to the caller, who states it.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| Base CCNL 2019 — Art. 146 (hourly divisor 172), Art. 64 (apprendistato 80/85/90%), Art. 156 (scatti di anzianita triennali) | altro | 2019-07-11 | [↗](https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2019//20108.pdf) |
| Rinnovo 2024 — tabelle retributive tutti i livelli e tutte le tranche 2024-2027, Art. 157 tredicesima, Art. 158 quattordicesima | altro | 2024-07-26 | [↗](https://cdcpcnelblg01sa.blob.core.windows.net/archivio/2024//20108.pdf) |

??? note "Coverage notes"
    TRATTAMENTO INTEGRATIVO SPECIALE (L. 199/2025 art. 1 cc. 18-21): for the work of 1 January - 30 September 2026 of a worker who asked for it (PriorYearTaxFacts.special_supplement_requested) with 2025 employment income up to 40,000 EUR, in an employer of food service, tourism or thermal establishments (EmployerProfile.activity), the engine pays 15% of the gross pay of the night hours and of the holiday overtime (AdE circ. 26/E/2023 par. 2: 'calcolata sulla retribuzione lorda'), outside income, as a credit the employer recovers in F24 (capability special_supplement).
    
    Salary tables 2024-2027 from CCNL renewal of 26 July 2024 (CNEL PDF). Six tranches: Jun-24, Jul-24, Sep-25, Sep-26, Jun-27, Dec-27.
    
    Hourly divisor 172 from Art. 146 CCNL base 2019 (CNEL PDF doc 20108). Same basis as the Confcommercio tourism sector.
    
    14 additional monthly payments from Art. 157 (thirteenth month) and Art. 158 (fourteenth month) of the 2024 renewal.
    
    Triennial seniority increments (Art. 156 CCNL 2019): 36-month cadence, maximum 6 increments. Per-level amounts from the table attached to the 2024 renewal.
    
    Percentage-based apprenticeship from Art. 64 CCNL 2019 (OCR pages 32-33): first year 80%, second year 85%, third year 90%.
    
    CNEL code H052 confirmed from kitech.it CodiceCateg=81 (Confcommercio tourism sector, travel agencies included).
    

## Raw data

The contract file this page is generated from: [`agreement/agenzie-viaggio-fiavet.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/agenzie-viaggio-fiavet.json).

## Usage example

```python
--8<-- "docs/examples/agreement/agenzie-viaggio-fiavet/example.py"
```
