# CCNL Metalmeccanica - Cooperative

| | |
|---|---|
| **CNEL code** | `C016` |
| **Sector** | metalmeccanico cooperativo |
| **Family** | `metalmeccanica` |
| **Tax sector** | `industria` |
| **Last renewal** | 2025-07-22 |
| **Workers** | 13,145 |
| **Ruleset version** | `2026.2` |
| **Readiness** | 📝 Draft |
| **Clauses modelled** | 24 of 225 |

[← Contracts index](index.md)

??? note "Signatories"
    - Legacoop Produzione e Servizi
    - Confcooperative Lavoro e Servizi
    - AGI Produzione e Lavoro
    - FIM-CISL
    - FIOM-CGIL
    - UILM-UIL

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
| **Rule provenance** | 67 verified / 6 derived / 0 assumed / 0 missing | Payable rules of the file by the evidence behind each value ([statuses](../trust/provenance.md#provenance-status)) |
| **Readiness** | 📝 Draft | Who checked the values; a draft is not paid in `operational` mode ([levels](../trust/what-is-verified.md#the-three-levels)) |

## Freshness

| | |
|---|---|
| **Last renewal** | 2025-07-22 |
| **Last review** | 2026-12-23 |
| **Latest salary tranche** | 2028-06-01 |

## Review history

| Date | Reviewer | Outcome |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | corrected |
| 2026-11-07 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-13 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-16 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-11 | claude-opus-5-5 (ai) | confirmed |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | confirmed |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |

??? note "Review 2026-10-18: claude-opus-5-5"
    **Scope:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Titolo IV - Retribuzione ed altri istituti economici, Art. 7 - Tredicesima mensilità (p. 123): "il lavoratore ha diritto a tanti dodicesimi dell'ammontare della 13° mensilità quanti sono i mesi di anzianità di servizio presso l'azienda. La frazione di mese superiore a 15 giorni va considerata a questi effetti come mese intero.". Added: more_than 15 (the file applied the engine default, at least 15 days).

??? note "Review 2026-11-07: claude-opus-5-5"
    **Scope:** The monthly values of the levels against the primary tables (text layer).

    - 36 values found verbatim on the cited pages and marked verified; 0 left as they were (derived or not on a text page).

??? note "Review 2026-11-13: claude-opus-5-5"
    **Scope:** Allegato 10 artt. 1, 2 and 8 of the C016 coordinated text of 16 January 2025 (CNEL 211353, PDF pp. 189 and 192, scanned pages read on the images) and art. 5 of the 2025 renewal (CNEL 242518).

    - The 85/90/95% table is C016's own (not only Federmeccanica's): limitation apprenticeship_from_federmeccanica removed; added the 30 and 24 month tracks of the same table.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Number of monthly pays: the article on the additional months located in the cited file by sha256.

    - Sourced: 13 monthly pays.

??? note "Review 2026-11-16: claude-opus-5-5"
    **Scope:** Apprentice pay (allegato 10, art. 8, PDF p. 177): the elements the percentage applies to, read in the cited file by sha256.

    - apprenticeship_pct_relevant IND_FUN = false: La percentualizzazione riguarda solo il minimo contrattuale; indennità di funzione B3 separata (qualifica B3 non apprendibile se non prevista).
    - Clause: La retribuzione sarà quella minima contrattuale del livello di inquadramento corrispondente alla qualifica
professionale da conseguire ragguagliata, in coerenza con il percorso formativo che si conclude al termine
dell’apprendistato, alle percentuali e relativi periodi di applicazione come riportato nella tabella in calce,
fatte salve diverse intese fra le Parti contraenti.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night_early], bands[1:night], bands[4:holiday], bands[5:holiday_compensatory_rest], bands[6:sunday], bands[7:rest_day], bands[8:night_holiday], bands[9:night_holiday_compensatory_rest].
    - Left out: bands[2:night_shift]: more night_shift bands the engine cannot tell apart; bands[3:night_shift]: more night_shift bands the engine cannot tell apart; bands[10:night_holiday_shift]: more night_holiday_shift bands the engine cannot tell apart; bands[11:night_holiday_shift]: more night_holiday_shift bands the engine cannot tell apart; bands[12:night_holiday_shift_compensatory_rest]: more night_holiday_shift_compensatory_rest bands the engine cannot tell apart; bands[13:night_holiday_shift_compensatory_rest]: more night_holiday_shift_compensatory_rest bands the engine cannot tell apart; travel: kind quotas applied by hand.

??? note "Review 2026-11-28: claude-opus-5-5"
    **Scope:** The INPS sector of a metalworking cooperative di produzione e lavoro: L. 88/1989 art. 49 and D.Lgs. 148/2015 art. 10, by sha256.

    - The industria rates apply to a manufacturing cooperative: the limitation is resolved.

??? note "Review 2026-12-11: claude-opus-5-5"
    **Scope:** Notice article and adjacent PDF pages compared against the agreement level codes and dated sources.

    - The cited 2025 coordinated text is relied on for the 2025 renewal.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The forfait trasferta quotas of art. 7 lett. B from June 2025 and June 2026.

    - The quotas stopped at June 2024 (49.68 / 12.89 / 23.90). The CCNL of 22 July 2025 (p. 41) sets 50.67 / 13.15 / 24.38 from 1 June 2025; the verbale of 23 June 2026 (p. 2) sets 51.68 / 13.40 / 24.86 from 1 June 2026. The verbale restates the 2025 meal and overnight as 13.14 and 24.37: the signed CCNL values are kept.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The ferie of art. 10 of the CCNL of 22 July 2025 (p. 103).

    - Every worker had 20 days from a secondary page. Art. 10 adds 1 day after 5 years of service, 2 after 16 and 5 after 22: 21, 22 and 25 days on a five-day week.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The overtime rates of art. 7 of the CCNL of 22 July 2025 (p. 100).

    - The bundle had night overtime at 30%, holiday overtime at 30% and night holiday overtime at 50%, from a secondary page, and no 30% after the first two hours. The table of art. 7 sets 25% for the first 2 hours and 30% after; night overtime 50% (shift workers 40% for the first 2 hours, 45% after); holiday overtime 55%; night holiday overtime 75% (shift workers 65%). The variants with compensatory rest (35%, 55% / 50%) are not modelled.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The elemento perequativo of Sez. Quarta Tit. IV art. 13.

    - The bundle paid no elemento perequativo. Art. 13 pays 485 EUR in June until 2025 and, from 1 January 2026, 500 EUR with a floor of 200 up to a differential of 650 and 850 less the differential between 650 and 850.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The Previdenza Cooperativa contributions of Sez. Quarta Tit. IV art. 15.

    - The bundle had no pension fund. Art. 15 sets Previdenza Cooperativa at 2% of the minimum from the employer (2.2% for a member under 35 enrolled from June 2021, 2.3% for all from June 2025) and at least 1.2% from the worker.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** The Dircoop Open health fund of art. 16 and Allegati 6 and 6-bis.

    - The bundle had no health fund. Art. 16 and Allegato 6 set Dircoop Open at 156 EUR a year from October 2017, 180 from 2025, 215.4 from 2026, 243 from 2027 and 270.6 from 2028, all from the employer.

??? note "Review 2026-12-19: claude-opus-5-5"
    **Scope:** Art. 7 of the CCNL of 22 July 2025 (PDF p. 101), the banca ore.

    - The bundle had no rule for the overtime hours the worker banks: art. 7 pays 'la maggiorazione onnicomprensiva pari al 50% di quella prevista', the hours going to the Conto ore.

??? note "Review 2026-12-22: claude-opus-5-6"
    **Scope:** The daily hour threshold of the overtime bands: which hours of the day it counts.

    - Art. 7 (p. 100): overtime is the work 'eseguito dopo l'orario giornaliero', so the 'prime due ore' (25%, turnisti at night 40%) and the 'ore successive' (30%, 45%) are those of a day; the engine now places them from the events of the day.
    - Saturday overtime (p. 100) had no band and took the weekday one: past two hours the clause pays 50%, not 30%. OT_SABATO and OT_SABATO_OLTRE_2_ORE added.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** 4 October in the list of the holidays, edition of February 2026, PDF p. 102.

    - 4 October searched on 23 December 2026: the edition of February 2026 (PDF p. 102, sha256 50e98d09...) has a closed list of holidays without it.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The passages of level by the months at it (Section four, Title II art. 1 point 1.2, p. 51).

    - A worker past the months of a passage was paid at the level before with no word on it.

??? note "Review 2026-12-23: claude-opus-5-6"
    **Scope:** The Sunday of a worker who rests on another day: Art. 7, rows d), f) and m), PDF pp. 100, and art. 9, PDF p. 101 (page images).

    - The overtime on a Sunday of who rests on another day was paid as the overtime of a weekday. The Sundays are festive days, and the table has rows of its own for the festive overtime with a compensatory rest: 35% by day, 55% at night, 50% at night in shifts.

## Salary table

Latest effective values per level (monthly gross, EUR).

| Level | Description | Base salary (monthly) | Effective from |
|---|---|---:|:---:|
| `A1` | Livello A1 — quadro superiore, massima responsabilita gestionale | € 3,177.92 | 2028-06-01 |
| `B3` | Livello B3 — quadro intermedio, caposquadra o coordinatore di gruppo | € 2,883.46 | 2028-06-01 |
| `B2` | Livello B2 — specialista senior o responsabile di funzione | € 2,651.95 | 2028-06-01 |
| `B1` | Livello B1 — specialista o tecnico con responsabilita di progetto | € 2,471.90 | 2028-06-01 |
| `C3` | Livello C3 — tecnico o impiegato di concetto con autonomia operativa | € 2,306.18 | 2028-06-01 |
| `C2` | Livello C2 — operatore polivalente, mansioni di concetto | € 2,153.36 | 2028-06-01 |
| `C1` | Livello C1 — operatore specializzato, mansioni tecnico-pratiche | € 2,108.77 | 2028-06-01 |
| `D2` | Livello D2 — operatore qualificato, mansioni esecutive | € 2,064.18 | 2028-06-01 |
| `D1` | Livello D1 — operatore comune, mansioni semplici e ripetitive | € 1,861.42 | 2028-06-01 |

## Seniority increments

**Cadence:** every 24 months

**Maximum:** 5 increments

| Level | Increment (monthly) |
|---|---:|
| `D1` | € 21.59 |
| `D2` | € 25.05 |
| `C1` | € 25.90 |
| `C2` | € 26.75 |
| `C3` | € 29.64 |
| `B1` | € 32.43 |
| `B2` | € 36.41 |
| `B3` | € 40.96 |
| `A1` | € 45.96 |

## Apprenticeship

**professionalizzante_36** (type: `percentage`)

Destination levels: `D2`, `C1`, `C2`, `C3`, `B1`, `B2`, `B3`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 12 | 0.85 | not applicable |
| 12 | 24 | 0.90 | not applicable |
| 24 | 36 | 0.95 | not applicable |
| 36 | end of track | 1.00 | not applicable |

**professionalizzante_30** (type: `percentage`)

Destination levels: `D2`, `C1`, `C2`, `C3`, `B1`, `B2`, `B3`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 10 | 0.85 | not applicable |
| 10 | 20 | 0.90 | not applicable |
| 20 | 30 | 0.95 | not applicable |
| 30 | end of track | 1.00 | not applicable |

**professionalizzante_24** (type: `percentage`)

Destination levels: `D2`, `C1`, `C2`, `C3`, `B1`, `B2`, `B3`

| From month | Until month | Percentage | Under-level |
|---:|---:|---:|---|
| 0 | 8 | 0.85 | not applicable |
| 8 | 16 | 0.90 | not applicable |
| 16 | 24 | 0.95 | not applicable |
| 24 | end of track | 1.00 | not applicable |

## Known simplifications

### CCNL-specific coverage notes

Each simplification below is a model limitation of the registry. An open limitation with a monetary impact (`yes` or `unknown`) makes every result it applies to not payable, with an `open_limitation` blocker; the result lists every applicable limitation in `assurance.limitations`.

!!! note "metalmeccanica-cooperative/cooperative_inps_rates_unverified · inps_employer · impact unknown · resolved"
    INPS: employer rates of contribution/2026/industria.json. INPS classifies an employer by its activity, a manufacturing one in the industria sector (L. 88/1989 art. 49 c. 1 lett. a), whatever its legal form; the CIGO contributions apply to the cooperative di produzione e lavoro doing work like the operai of industry (D.Lgs. 148/2015 art. 10 c. 1 lett. b), the DPR 602/1970 cooperatives excepted. A cooperative of the DPR 602/1970 list, or a socio paid on conventional wages, is outside this file.

    **Applies when:** `inps_employer` applies.

    **Remediation:** Resolved on 2026-11-28: L. 88/1989 art. 49 (normattiva, sha256 085dc633f326ca01dd65909aef9dbfab34cbb63b14174ee747e2e083993746ea) and D.Lgs. 148/2015 art. 10 (sha256 d3e317cebf7dc4fa8a683b3b1182ca0dc9616d546e518e1991744be89a668f1b): the industria rates apply.

### Engine-wide limitations

Inspect the [result](../trust/reading-a-result.md#model-limitations) for applicable engine-wide limitations and blockers.

## Sources

| Document | Kind | Date | URL |
|---|---|---|---|
| https://geps.it/rinnovo-ccnl-metalmeccanica-cooperative-2025-2028-10377/ | tabella_retributiva | 2025-07-22 | [↗](https://geps.it/rinnovo-ccnl-metalmeccanica-cooperative-2025-2028-10377/) |
| https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=48 | tabella_retributiva | — | [↗](https://www.kitech.it/Retribuzione-stipendio-ccnl.aspx?CodiceCateg=48) |
| https://www.fiom-cgil.it/net/cooperative/trattativa-coop/11211-ccnl-cooperative-incrementi-salariali-e-nuovi-minimi-retributivi | tabella_retributiva | 2025-07-22 | [↗](https://www.fiom-cgil.it/net/cooperative/trattativa-coop/11211-ccnl-cooperative-incrementi-salariali-e-nuovi-minimi-retributivi) |
| CCNL addetti alle aziende cooperative metalmeccaniche e impiantiste, testo coordinato sottoscritto 16 gennaio 2025 (deposito CNEL, accordo 211353) | cnel | 2025-01-16 | [↗](https://az-apim-cne-sa-0002-lgc-we.azure-api.net/ricerca-api/ricerca/pubblica/accordi/scarica/accordi/211353) |

??? note "Coverage notes"
    RENEWAL: CCNL signed 2025-07-22 by Legacoop Produzione e Servizi, Confcooperative Lavoro e Servizi, AGI Produzione e Lavoro with FIM-CISL, FIOM-CGIL and UILM-UIL. Validity 17/06/2025-30/06/2028. First tranche retroactive to 2025-06-01.
    
    CONGLOBATED MINIMUMS: base_salary values are the consolidated 'minimi contrattuali', incorporating all salary components (paga base, contingenza, EDR) into a single figure, consistent with the metalmeccanici industry practice adopted since 1993. No separate contingenza or EDR column appears in any source table.
    
    FIXED ALLOWANCES: A1 (+180 EUR indennita di funzione) and B3 (+120 EUR indennita di funzione) are paid in addition to base_salary, per kitech.it (CodiceCateg=48), which lists them as separate columns. C011 (Federmeccanica) omits these from its JSON; C016 models them explicitly for accuracy.
    
    SENIORITY: biennali scatti (cadence 24 months), maximum 5 per level. Amounts per level confirmed on kitech.it CodiceCateg=48.
    
    ADDITIONAL MONTHS: 13 (tredicesima only). No quattordicesima in any source. Consistent with C011 federmeccanica structure.
    
    APPRENTICESHIP (C016 Allegato 10, CNEL 211353, scanned pp. 189 and 192 read on the images): art. 8 'La retribuzione sarà quella minima contrattuale del livello di inquadramento corrispondente alla qualifica professionale da conseguire ragguagliata [...] alle percentuali' of the table '36 12 85% 12 90% 12 95% / 30 10 85% 10 90% 10 95% / 24 8 85% 8 90% 8 95%'. Tracks professionalizzante_36 (default), professionalizzante_30 (art. 2: 36 months reduced by 6 for a diploma EQF 4, ITS or degree relevant to the qualification) and professionalizzante_24 (D2 serial production, or any shorter contract the parties set), stated by Apprentice.track. Destinations D2 to B3 (D1 and A1 excluded, art. 1). The 2025 renewal (CNEL 242518) changes art. 5 only with an information duty. Apprentices hired before 2022 keep the classification of their contract (art. 1): not modelled, the caller states their level.
    
    HOURLY DIVISOR: 173 h/month (40 h/week standard, same as C011). Confirmed on kitech.it.
    
     Read on the OCR of the scanned page; later renewals were not read for a change of the article.
    

## Raw data

The contract file this page is generated from: [`agreement/metalmeccanica-cooperative.json`](https://github.com/lucas-puerari/ccnl-engine/blob/main/src/ccnl_engine/knowledge/agreement/metalmeccanica-cooperative.json).

## Usage example

```python
--8<-- "docs/examples/agreement/metalmeccanica-cooperative/example.py"
```
