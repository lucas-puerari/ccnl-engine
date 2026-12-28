# CCNL Ceramica Industria (Confindustria-Assopiastrelle)

| | |
|---|---|
| **CNEL code** | `B122` |
| **Sector** | ceramica |
| **Family** | `chimica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2024-07-22 |
| **Workers** | 26,969 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 6 of 103 |

[← Contracts index](index.md)

??? note "Signatories"
    - Confindustria Ceramica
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
| **Rule provenance** | 64 verified / 9 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2024-07-22 |
| **Last review** | 2026-12-24 |
| **Latest salary tranche** | 2027-06-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-10 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-24 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 72 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Review 2026-11-15: claude-opus-5-5"
    **Scope:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source text.

    - Added the comporto window of the CCNL.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Parental leave by the hour (art. 32 c. 1-bis D.Lgs. 151/2001): the clause located in the cited file by sha256, read from the OCR of the page where the PDF is scanned.

    - Applied: work_rules.parental_hourly.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The holidays falling on a Sunday and the ex festività of 4 November.

    - PDF p. 53 (scanned, OCR): a holiday of letters b) and c) on a Sunday is paid a day of retribuzione di fatto; 4 November is paid 8/173 with the August pay.
    - The patron saint and the turnisti of the semicontinuous night shift (rest days in place of the pay) are not modelled.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Whether apprentices accrue seniority increments.

    - The signed texts read are silent on the seniority of apprentices and the law sets no amount: apprentice_seniority declared an unsourced residual (SILENT criterion).

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The elements the apprenticeship percentage applies to.

    - Accordo apprendistato 17 luglio 2012, art. 7 (PDF p. 7): 95% of the minimo di categoria and the indennità di posizione organizzativa: IPO apprenticeship_pct_relevant true on every level.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, supplements, shifts and overtime of art. 25.

    - Art. 25 (CCNL 2014, scanned, PDF pp. 48-49, read on the page image): A) operai and B) impiegati/qualifiche speciali; the overtime bands held 15/30/40% against 26% by day, 57% / 72% at night and on a holiday beyond 8 hours: corrected by category.
    - Not modelled: the 20% of the Sunday day shifts of the continuous cycle, the 12% of the multi-week schedule, the 30% of the first 120 hours over 2024 a year, and the 1.5% of minimo and IPO of the two daily shifts (letter C).
    - Art. 45 (PDF p. 58): a tredicesima of the retribuzione di fatto, ratei by months with more than 15 days: additional_months 13 and accrual_rule verified. Art. 44: a gratifica feriale in July of 12% of minimo and IPO, not modelled. Art. 42: trasferta 25% (20% after a month) of the daily pay for the operai and 15% of minimo and IPO for the impiegati, over 24 hours: needs an allowance by category.

??? note "Review 2026-12-05: claude-opus-5-5"
    **Scope:** Residuals the signed texts leave open, settled by the maintainer decisions of 2026-12-05: apprentice_seniority.

    - The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).

??? note "Review 2026-12-10: claude-opus-5-5"
    **Scope:** Art. 44 gratifica feriale, art. 42 c) travel hours, art. 21 annual hours premium.

    - Art. 44 (PDF p. 58, read on the page image): in July a gratifica feriale of 12% of minimo contrattuale and IPO, twelfths for a start or end within the year from 1 July to 30 June (fraction over 15 days whole), 100% of the twelfths of pregnancy, puerperium, sickness and injury: modelled as parameters.holiday_bonus; it was not modelled before. The renewals of 2016, 2020 and 2024 do not amend it. Art. 67 (PDF p. 77) lists the gratifica feriale in the TFR base.
    - Art. 42 point 1 c) (PDF p. 57): 50% of the hourly pay of minimo and IPO for the travel hours outside the schedule, operai only: travel_hours_share 0.5 on the CCNL hourly base, which also holds the scatti (approximation in the transformation); paid also on a one-day mission, the 24-hour condition following d) only.
    - Art. 21 c. 30 as amended by the 2024 renewal (p. 4): 30% of the pay of the first 120 hours over 2024 a year (2530 for the discontinui), paid at year end or termination, out of the TFR base by art. 67: not computed, recorded as a coverage note with the caller's route (BonusEvent kind 'bonus').
    - Art. 45: additional_months 13 confirmed; the provenance now cites the CNEL text of this bundle and points to holiday_bonus for art. 44.

??? note "Review 2026-12-16: claude-opus-5-5"
    **Scope:** The termination notice of art. 49, from a proposal by gpt-6-sol on the CNEL text of 2014 and the renewals of 2016, 2020 and 2024.

    - The operai days and the D, C, B-A table match the page images of pp. 65-66; the 2020 abrogation removes the extra indemnity on retirement or comporto, not the notice terms.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The holidays paid on a Sunday: art. 34, PDF p. 53.

    - Page image: art. 34 letter c) lists the 'S. Patrono della località dove ha sede lo stabilimento o l'azienda' and pays 'una festività di cui alle lettere b) e c)' on a Sunday a day of pay; the turnisti of the semicontinuous shifts are left out, not told apart.
    - The divisor (L. 90/1954 and the CCNL absences) was not read again.

??? note "Review 2026-12-24: claude-opus-5-6"
    **Scope:** The top-up of the compulsory maternity leave: Art. 39 - Trattamento in caso di maternità/paternità, PDF p. 57 (page image).

    - The file had no maternity rule: the run paid the INPS indemnity alone, with the notice that the treatment of the CCNL was not modelled.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A` | Level A — quadri and workers with maximum autonomy and managerial responsibility | € 2,793.96 | 2027-06-01 |
| `B1` | Level B1 — workers with high professional skill or specialisation and full IPO | € 2,515.17 | 2027-06-01 |
| `B2` | Level B2 — workers with high professional skill or specialisation, without IPO | € 2,515.17 | 2027-06-01 |
| `C1` | Level C1 — workers with basic technical or managerial responsibility and full IPO | € 2,194.75 | 2027-06-01 |
| `C2` | Level C2 — workers with basic technical or managerial responsibility and reduced IPO | € 2,194.75 | 2027-06-01 |
| `C3` | Level C3 — workers with basic technical or managerial responsibility, without IPO | € 2,194.75 | 2027-06-01 |
| `D1` | Level D1 — workers with medium-complexity operative functions and full IPO | € 1,972.36 | 2027-06-01 |
| `D2` | Level D2 — workers with medium-complexity operative functions and reduced IPO | € 1,972.36 | 2027-06-01 |
| `D3` | Level D3 — workers with medium-complexity operative functions, without IPO | € 1,972.36 | 2027-06-01 |
| `E1` | Level E1 — workers with executive duties and position IPO allowance (CCNL IPO art.) | € 1,783.43 | 2027-06-01 |
| `E2` | Level E2 — workers with executive duties, standardised operative tasks | € 1,783.43 | 2027-06-01 |
| `F` | Level F — entry-level workers performing basic operations | € 1,666.45 | 2027-06-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `A` | € 19.63 |
| `B1` | € 17.56 |
| `B2` | € 17.56 |
| `C1` | € 12.91 |
| `C2` | € 12.91 |
| `C3` | € 12.91 |
| `D1` | € 12.14 |
| `D2` | € 12.14 |
| `D3` | € 12.14 |
| `E1` | € 8.78 |
| `E2` | € 8.78 |
| `F` | € 7.75 |

## Apprenticeship

**qualificazione_professionale** (type: `percentage`)

Destination levels: `A`, `B1`, `B2`, `C1`, `C2`, `C3`, `D1`, `D2`, `D3`, `E1`, `E2`, `F`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | end of track | 0.95 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "ceramica-industria-confindustria/apprentice_seniority_amount · seniority · impact unknown · resolved"
    APPRENTICE INCREMENT: apprentice_amount=null. No confirmation from any accessible primary source for B122 industria. The EUR 6 value is confirmed only for CCNL Ceramica Artigianato (V751), not B122. Italian CCNLs frequently exclude apprentices from seniority accrual during the training period (D.Lgs 81/2015 Art. 47), so null may be the correct answer rather than a gap. Verification requires full CCNL text (Arts. 80-82 of the July 2024 rinnovo), which is not publicly machine-readable.

    **Applies when:** `seniority` applies; contract type in apprentice.

    **Remediation:** Resolved as a duplicate of ceramica-industria-confindustria/apprentice_seniority, which stays open (review of 2026-10-30): both track the missing parameters.seniority_increments.apprentice_amount, which makes seniority_first_cadence pay apprentices no increment.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027_TABELLE.pdf | tabella_retributiva | 2024-07-22 | [↗](https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027_TABELLE.pdf) |

??? note "Coverage notes"
    SALARY MODEL: conglobated tabular minimum (single base pay absorbing contingency and EDR) + IPO (Organisational Position Allowance) as a separate fixed_allowance for the levels that receive it. Source: official FILCTEM-CGIL tables (PDF signed 22/07/2024, PIASTRELLE sub-sector). REFRACTORY MATERIALS has tables identical to PIASTRELLE.
    
    HOURLY_DIVISOR: 173 hours/month (40h weeks × 52/12 = 173.33 rounded). Verified on lavoro-economia.it for CCNL B122.
    
    SENIORITY: 5 biennial increments (cadence 24 months, maximum 5). Amounts from kitech.it (B122, primary levels). Amounts for B2, C2, C3, D2, D3, E2 confirmed equal to B1, C1, D1, E1 respectively: kitech.it (B122, 2026-07-01) shows B1=B2=17.56, C1=C2=C3=12.91, D1=D2=D3=12.14, E1=E2=8.78 EUR. All sub-levels within a grade share the same scatto amount per CCNL B122 category rule (same tabular minimum, standard practice for CCNL ceramica); not confirmed from a primary source.
    
    APPRENTICESHIP: 95% of destination level (base + IPO) for full contract duration. Confirmed by ISFOL official monitoring report (old.isfol.it, citing the ceramica apprendistato agreement of 17/07/2012): 'La retribuzione dell’apprendista per tutta la durata del contratto formativo di qualificazione è fissata nella misura del 95% del livello salariale (minimo di categoria più indennità di posizione)'. The 22/07/2024 renewal modifies Arts. 75 and 80-82 but independent sources confirm no change to apprenticeship structure. Maximum legal duration per D.Lgs 81/2015 Art. 44.
    
    SUB-SECTORS: CCNL B122 covers Tiles (porcelain and stoneware), Refractory Materials, Sanitary Ceramics and Tableware. This file models PIASTRELLE (and REFRATTARI, which has identical tables); CERAMICA SANITARIA E STOVIGLIERIA is the sibling ceramica-sanitaria-stoviglieria-confindustria.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 37 (CNEL 2014, scanned), PDF p. 60, https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/68, sha256 6a62203105c06f3b9d53b1278bce2271beb9a1dcd9a6538b336b461b0a19c154): '8 mesi per anzianità di servizio fino a 3 anni compiuti; 10 mesi [...] oltre i 3 e fino a 6 anni compiuti; 12 mesi [...] oltre i 6 anni compiuti. [...] In caso di più assenze i periodi di conservazione del posto suindicati si intendono riferiti ad un arco temporale pari a 36 mesi.' Modelled as sickness_rules.comporto_windows; 8, 10 and 12 months as 243, 304 and 365 days; the 'arco temporale' read as the 36 months before the day; the hospital stays (up to 60 days) and the life-saving therapy days left out of the count are not modelled.
    
    APPRENTICESHIP PERCENTAGE (accordo apprendistato 17 luglio 2012, Confindustria Ceramica, art. 7, PDF p. 7): 'Il trattamento retributivo dell’apprendista [...] viene fissato nella misura del 95% del livello salariale (minimo di categoria più indennità di posizione organizzativa)': the percentage applies to the minimum and to the IPO (apprenticeship_pct_relevant).
    
    ANNUAL HOURS PREMIUM (art. 21 as amended by the renewal of 22 July 2024, p. 4, https://www.filctemcgil.it/images/download/CONTRATTI/ceramica_piastrelle/240722_CERAMICHE_RINNOVO_1LUGLIO2023_30GIUGNO2027.pdf, sha256 b3ba1b4418666d8e2dfb9e98787a93006734fb1b887feba2159f0058cdb5593d): at the end of each calendar year, or at the termination, 'un importo pari al 30% della retribuzione relativa alle sole prime 120 ore prestate oltre il limite globale annuo convenzionalmente stabilito in 2024 ore (2530 per i lavoratori discontinui di cui all'art. 22)', the 2024 hours counting ferie, holidays on working days, paid assemblies and union permits, bereavement, the rest days and annual reduction of art. 35, blood and marrow donation, the birth permits of art. 39 and the conto ore permits. Art. 21 c. 32: the 2024 hours and the 120 are reproportioned for a hire, a termination or a zero-hour CIG within the year. Not computed: the engine keeps no annual count of the hours worked and credited. The caller pays it as a BonusEvent (kind 'bonus') of December or of the termination month: 30% x the hourly pay x min(120, hours over the limit); ordinary IRPEF and INPS, out of the TFR base, which art. 67 (PDF p. 77) limits to the elements it lists.
    
    TERMINATION NOTICE (art. 49 of the coordinated text of 2014, as amended in 2020): operai 6, 8, 12 calendar days up to 5, 10, over 10 years, from any day; qualifiche speciali (role qualifica_speciale) and impiegati, from the next 16th or 1st, cat. D 1, 1.5, 2 months, C 1.5, 2.5, 3, B-A 3, 4, 5, below 5, 10, over 10 years; the same for resignation; indemnity in the TFR base.
    
    APPRENTICE SENIORITY: the CCNL text read for this ruleset does not state whether apprentices accrue the level seniority increments or an amount of their own, and no apprentice amount is modelled. The engine pays no increment during the apprenticeship (provisional); the run is affected when the apprentice has matured increments the level pays. The apprentices accrue the seniority increments of their level like the qualified workers: the apprentice is an employee without a term (D.Lgs. 81/2015 art. 41 c. 1) and the texts read rule no amount of their own (maintainer decision of 2026-12-05, parameters.seniority_increments.apprentice_level_amount).
    

## Raw data

The contract file this page is generated from: [`agreement/ceramica-industria-confindustria.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/ceramica-industria-confindustria.json).

## Usage example

```python
--8<-- "docs/examples/agreement/ceramica-industria-confindustria/example.py"
```
